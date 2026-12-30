import pytest

from tailcount.damage import DAMAGE
from tailcount.pipeline import Stopped, failures, missing_columns, run
from tests.shelter import arrival, cleaned, delivery, departure, loaded


def failed(db, stage):
    # These two look at the size of the real files, which a tiny shelter never has.
    return [f.check for f in failures(db, stage) if f.check not in ("size", "set_aside")]


def test_a_good_delivery_passes(tmp_path):
    db = cleaned(tmp_path, [arrival()], [departure()])
    assert missing_columns(db) == []
    assert failed(db, "delivery") == []
    assert failed(db, "result") == []


@pytest.mark.parametrize(
    ("arrivals", "departures", "check"),
    [
        ([arrival(animal_id="1")], [departure()], "animal_numbers"),
        ([arrival(animal_id="")], [departure()], "animal_numbers"),
        ([arrival(datetime="03/01/2020 10:00:00 AM")], [departure()], "dates"),
        ([arrival(datetime="")], [departure()], "dates"),
        ([arrival("2029-01-01")], [departure()], "dates"),
        ([arrival()], [departure(date_of_birth="March 2018")], "dates"),
        ([arrival()], [departure(outcome_type="Adopted")], "known_words"),
        ([arrival(animal_type="Dragon")], [departure()], "known_words"),
    ],
)
def test_a_bad_delivery_is_noticed(tmp_path, arrivals, departures, check):
    assert failed(loaded(tmp_path, arrivals, departures), "delivery") == [check]


def test_a_missing_column_is_named(tmp_path):
    db = loaded(tmp_path, [arrival()], [departure()])
    db.execute(DAMAGE["column_renamed"])
    assert missing_columns(db)[0].example == "departures.outcome_type"


@pytest.mark.parametrize(
    ("mistake", "check"),
    [
        ("delete from stays", "every_row_counted"),
        ("insert into set_aside values ('arrivals', 1, 'repeated')", "every_row_counted"),
        ("update stays set departed = arrived - interval 1 day", "order"),
        ("update raw_departures set animal_id = 'A000002'", "same_animal"),
    ],
)
def test_a_mistake_in_the_result_is_noticed(tmp_path, mistake, check):
    db = cleaned(tmp_path, [arrival()], [departure()])
    db.execute(mistake)
    assert failed(db, "result") == [check]


def test_a_small_file_stops_the_run(tmp_path):
    with pytest.raises(Stopped) as stopped:
        run(delivery(tmp_path, [arrival()], [departure()]))
    assert [f.check for f in stopped.value.failures] == ["size"]
