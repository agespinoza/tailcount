"""Downloads the two files from the City of Austin open data portal."""

from pathlib import Path

import httpx

# The arrivals also have the address where each animal was found. It is not needed, so it is not
# requested.
SOURCES = {
    "arrivals": (
        "wter-evkm",
        "animal_id,name,datetime,intake_type,intake_condition,animal_type,sex_upon_intake,"
        "breed,color",
    ),
    "departures": (
        "9t4d-g238",
        "animal_id,date_of_birth,name,datetime,outcome_type,outcome_subtype,animal_type,"
        "sex_upon_outcome,breed,color",
    ),
}


def download(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, (dataset, columns) in SOURCES.items():
        response = httpx.stream(
            "GET",
            f"https://data.austintexas.gov/resource/{dataset}.csv",
            params={"$select": columns, "$order": ":id", "$limit": "500000"},
            timeout=120,
        )
        # An interrupted download never replaces a good file.
        part = folder / f"{name}.csv.part"
        with response as arriving, part.open("wb") as file:
            arriving.raise_for_status()
            for piece in arriving.iter_bytes():
                file.write(piece)
        part.replace(folder / f"{name}.csv")
