# Tailcount

A data pipeline that accounts for every row: **used, corrected or set aside, and why.**

**Live:** [tailcount.agespinoza.com](https://tailcount.agespinoza.com/)

It takes the public records of the animal shelter in Austin, Texas (347,587 rows, October 2013 to
May 2025) and answers simple questions: how did each stay end, and how long did it last? The page is
in seven languages.

## The problem

The arrivals are in one file and the departures in another. They share only the animal's number, and
some animals came back many times. Joining the files on that number looks right and is wrong:

| | Joined without checking | Tailcount |
|---|---|---|
| Stays | 221,246 | 172,551 |
| Stays that ended in adoption | 108,997 | 83,937 |
| Animals that left before arriving | 24,912 | 0 |

The departures file has only 84,598 adoptions. No error message would warn you.

## How it works

1. **Load.** Every value is kept as the text that came, with its row number.
2. **Check the delivery.** Columns, size, dates, animal numbers and known words.
3. **Clean.** Every correction is written down: row, rule, before and after.
4. **Find the stays.** Each animal's events are put in order. A stay is an arrival whose next event is
   a departure. The rest is set aside with a reason, never guessed.
5. **Check the result.** Above all, that every row received is in exactly one place.
6. **Publish** a small JSON file for the page.

A check is a SQL query that returns the bad rows. If any returns something, the run stops and nothing
is published.

| File | What it does |
|---|---|
| `src/tailcount/pipeline.py` | The steps above. Start here. |
| `src/tailcount/sql/1_clean.sql` | Corrections and repeated rows |
| `src/tailcount/sql/2_stays.sql` | Pairs each arrival with its departure |
| `src/tailcount/sql/3_answers.sql` | The numbers on the page |
| `src/tailcount/sql/checks/` | One file for each check |
| `src/tailcount/damage.py` | Six bad deliveries to rehearse with |
| `src/tailcount/publish.py` | Writes the results, with examples |
| `web/` | The page, without a framework |

## Run it

You need [uv](https://docs.astral.sh/uv/). The download is about 42 MB, and a run takes about a second.

```sh
uv run python -m tailcount download
uv run python -m tailcount run         # writes web/results.json
uv run python -m tailcount rehearse    # writes web/rehearsals.json
uv run pytest                          # the tests with the real files need the download
python3 -m http.server -d web          # http://localhost:8000
```

## Decisions

- **Midnight means "time unknown" for departures.** 3,787 departures say exactly 00:00:00, and 3,583
  of them also carry a time zone that no other row has. Of the other 204, 78 are followed by an
  arrival of the same animal that same day, with nothing before: the time was lost there too. Placing
  these departures at the end of their day recovers 409 stays.
- **Order, not guesses.** After two arrivals in a row, nobody can know when the animal left the first
  time. One row is set aside instead of inventing a date.
- **A new word stops the run.** If the shelter started to write "Adopted" instead of "Adoption", the
  adoptions would fall without any error.
- **SQL for the data, Python for the order of the steps.** DuckDB runs inside the program, so there is
  no server to install.
- **Less data.** The arrivals file has the address where each animal was found. It is not needed, so
  it is not downloaded.

## Known limits

- The files are closed: since May 2025 the shelter uses another system, with other columns. The
  expected size and dates are written for these files.
- A departure without its time goes last in its day. If the animal came back later that same day, the
  two events are in the wrong order.
- "No departure in the file" mixes animals that were still at the shelter with departures that nobody
  recorded. The files cannot tell them apart.
- Return to owner by adoption ("Rto-Adopt", about 1% of the dogs) is counted as another ending, not
  as an adoption.

## Data

City of Austin, public domain:
[arrivals](https://data.austintexas.gov/d/wter-evkm) and
[departures](https://data.austintexas.gov/d/9t4d-g238). The city does not take part in this project.

## License

GPL-3.0-or-later.
