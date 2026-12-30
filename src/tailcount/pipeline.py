"""Runs the SQL in order: load, check the delivery, clean, find the stays, check the result.

A check is a query that returns the bad rows. If any check returns something, the run stops there
and nothing is published.
"""

from dataclasses import dataclass
from pathlib import Path

import duckdb

from tailcount.download import SOURCES

SQL = Path(__file__).parent / "sql"


@dataclass(frozen=True)
class Failure:
    check: str
    found: int  # how many bad rows
    example: str


class Stopped(Exception):
    def __init__(self, failures: list[Failure]):
        super().__init__("; ".join(f"{f.check}: {f.found} ({f.example})" for f in failures))
        self.failures = failures


def run(folder: Path, damage: str = "") -> duckdb.DuckDBPyConnection:
    """Returns the finished database, or raises Stopped. `damage` is SQL that spoils the files
    after they are loaded, to rehearse what happens with a bad delivery."""
    db = duckdb.connect()
    load(db, folder)
    db.execute(damage)

    stop_if_any(missing_columns(db))  # first, because the other checks need the columns
    stop_if_any(failures(db, "delivery"))
    find_stays(db)
    stop_if_any(failures(db, "result"))
    db.execute((SQL / "3_answers.sql").read_text())
    return db


def load(db: duckdb.DuckDBPyConnection, folder: Path) -> None:
    """Keeps every value as the text that came, and numbers the rows so each can be traced."""
    for name in SOURCES:
        file = folder / f"{name}.csv"
        db.execute(f"create table csv as from read_csv('{file}', header=true, all_varchar=true)")
        db.execute(f"create table raw_{name} as select rowid + 1 as row, * from csv")
        db.execute("drop table csv")


def find_stays(db: duckdb.DuckDBPyConnection) -> None:
    db.execute((SQL / "1_clean.sql").read_text())
    db.execute((SQL / "2_stays.sql").read_text())


def missing_columns(db: duckdb.DuckDBPyConnection) -> list[Failure]:
    missing = []
    for name, (_, columns) in SOURCES.items():
        present = {column[0] for column in db.execute(f"describe raw_{name}").fetchall()}
        missing += [f"{name}.{column}" for column in columns.split(",") if column not in present]
    return [Failure("columns", len(missing), missing[0])] if missing else []


def failures(db: duckdb.DuckDBPyConnection, stage: str) -> list[Failure]:
    failed = []
    for file in sorted((SQL / "checks" / stage).glob("*.sql")):
        bad = db.execute(file.read_text()).fetchall()
        if bad:
            failed.append(Failure(file.stem, len(bad), ", ".join(str(value) for value in bad[0])))
    return failed


def stop_if_any(failed: list[Failure]) -> None:
    if failed:
        raise Stopped(failed)
