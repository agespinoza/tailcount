"""Turns the finished database into the small file that the web page reads."""

import duckdb

EXAMPLES = 5  # of each correction and of each reason


def results(db: duckdb.DuckDBPyConnection) -> dict:
    return {
        "rows": one(
            db,
            """
            with changed as (select distinct file, row from changes),
            aside as (select count(*) as rows, count(changed.row) as changed
                from set_aside left join changed using (file, row))
            select
              (select count(*) from raw_arrivals) as arrivals,
              (select count(*) from raw_departures) as departures,
              (select count(*) from raw_departures where outcome_type = 'Adoption') as adoptions,
              (select count(*) from changed) - aside.changed as corrected,
              aside.rows as set_aside
            from aside
            """,
        ),
        "careless": one(db, "from careless"),
        "careful": one(db, "from careful"),
        "outcomes": many(db, "from outcomes order by animal_type desc, stays desc"),
        "waits": many(db, "from waits order by animal_type desc, age"),
        "changes": [
            group | {"examples": changed(db, group["rule"])}
            for group in many(
                db, "select rule, count(*) as rows from changes group by rule order by rows desc"
            )
        ],
        "set_aside": [
            group | {"examples": left_out(db, group["reason"])}
            for group in many(
                db,
                "select reason, count(*) as rows from set_aside group by reason order by rows desc",
            )
        ],
    }


def changed(db: duckdb.DuckDBPyConnection, rule: str) -> list[dict]:
    return many(
        db,
        f"""
        select file, row, before, after from changes where rule = $value
        order by md5(row::text) limit {EXAMPLES}
        """,
        rule,
    )


def left_out(db: duckdb.DuckDBPyConnection, reason: str) -> list[dict]:
    """Shows the whole history of the animal, because the reason is in the order of its events."""
    chosen = many(
        db,
        f"""
        select file, row, animal_id
        from set_aside
        join (
          select 'arrivals' as file, row, animal_id from raw_arrivals
          union all
          select 'departures', row, animal_id from raw_departures
        ) using (file, row)
        where reason = $value
        qualify count(*) over (partition by animal_id) = 1
        order by md5(row::text) limit {EXAMPLES}
        """,
        reason,
    )
    for example in chosen:
        example["history"] = many(
            db,
            """
            select history.*, set_aside.reason
            from (
              select 'arrivals' as file, row, datetime, intake_type as what, animal_type
              from raw_arrivals where animal_id = $value
              union all
              select 'departures', row, datetime, outcome_type, animal_type
              from raw_departures where animal_id = $value
            ) history
            left join set_aside using (file, row)
            order by datetime, file, row
            """,
            example["animal_id"],
        )
    return chosen


def many(db: duckdb.DuckDBPyConnection, query: str, value: str | None = None) -> list[dict]:
    answer = db.execute(query, {"value": value} if value else None)
    names = [column[0] for column in answer.description]
    return [dict(zip(names, row, strict=True)) for row in answer.fetchall()]


def one(db: duckdb.DuckDBPyConnection, query: str) -> dict:
    return many(db, query)[0]
