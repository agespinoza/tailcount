"""A tiny shelter: each test writes only the arrivals and departures it needs."""

import csv
from pathlib import Path

import duckdb

from tailcount.download import SOURCES
from tailcount.pipeline import find_stays, load

ARRIVAL = {
    "animal_id": "A000001",
    "name": "Luna",
    "datetime": "2020-03-01T10:00:00.000",
    "intake_type": "Stray",
    "animal_type": "Dog",
}
DEPARTURE = {
    "animal_id": "A000001",
    "name": "Luna",
    "datetime": "2020-03-05T15:00:00",
    "date_of_birth": "2018-03-01",
    "outcome_type": "Adoption",
    "animal_type": "Dog",
}


def arrival(day: str = "2020-03-01", time: str = "10:00:00.000", **other) -> dict:
    return ARRIVAL | {"datetime": f"{day}T{time}"} | other


def departure(day: str = "2020-03-05", time: str = "15:00:00", **other) -> dict:
    return DEPARTURE | {"datetime": f"{day}T{time}"} | other


def delivery(folder: Path, arrivals: list[dict], departures: list[dict]) -> Path:
    for name, rows in {"arrivals": arrivals, "departures": departures}.items():
        with (folder / f"{name}.csv").open("w", newline="") as file:
            writer = csv.DictWriter(file, SOURCES[name][1].split(","))
            writer.writeheader()
            writer.writerows(rows)
    return folder


def loaded(folder: Path, arrivals: list[dict], departures: list[dict]):
    db = duckdb.connect()
    load(db, delivery(folder, arrivals, departures))
    return db


def cleaned(folder: Path, arrivals: list[dict], departures: list[dict]):
    db = loaded(folder, arrivals, departures)
    find_stays(db)
    return db
