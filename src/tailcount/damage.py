"""Bad deliveries to rehearse with. Each one spoils a copy of the real files, in memory."""

DAMAGE = {
    "column_renamed": "alter table raw_departures rename outcome_type to outcome",
    "half_the_file": """
        delete from raw_arrivals where row > (select max(row) / 2 from raw_arrivals)
    """,
    "new_word": """
        update raw_departures set outcome_type = 'Adopted'
        where outcome_type = 'Adoption' and datetime >= '2024'
    """,
    "other_date_format": """
        update raw_arrivals
        set datetime = strftime(datetime::timestamp, '%m/%d/%Y %I:%M:%S %p')
        where datetime >= '2024'
    """,
    "sent_twice": """
        insert into raw_arrivals
        select row + (select max(row) from raw_arrivals), * exclude row from raw_arrivals
    """,
    "wrong_year": """
        update raw_departures set datetime = '2018' || datetime[5:] where datetime[:4] = '2019'
    """,
}
