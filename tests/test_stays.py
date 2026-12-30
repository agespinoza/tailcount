from datetime import date

from tests.shelter import arrival, cleaned, departure


def stays(db):
    return db.execute("select arrival_row, departure_row, days from stays order by 1").fetchall()


def set_aside(db):
    return db.execute("select file, row, reason from set_aside order by all").fetchall()


def test_an_arrival_and_the_next_departure_are_one_stay(tmp_path):
    db = cleaned(tmp_path, [arrival()], [departure()])
    assert stays(db) == [(1, 1, 4)]
    assert set_aside(db) == []


def test_an_animal_that_comes_back_has_separate_stays(tmp_path):
    db = cleaned(
        tmp_path,
        [arrival("2020-03-01"), arrival("2021-07-10")],
        [departure("2021-07-12"), departure("2020-03-05")],
    )
    assert stays(db) == [(1, 2, 4), (2, 1, 2)]


def test_animals_are_not_mixed(tmp_path):
    db = cleaned(tmp_path, [arrival()], [departure(animal_id="A000002")])
    assert stays(db) == []
    assert set_aside(db) == [("arrivals", 1, "no_departure"), ("departures", 1, "no_arrival")]


def test_a_repeated_row_is_used_once(tmp_path):
    db = cleaned(tmp_path, [arrival(), arrival()], [departure()])
    assert stays(db) == [(1, 1, 4)]
    assert set_aside(db) == [("arrivals", 2, "repeated")]


def test_two_arrivals_in_a_row_are_not_guessed(tmp_path):
    db = cleaned(tmp_path, [arrival("2020-03-01"), arrival("2020-03-03")], [departure()])
    assert stays(db) == [(2, 1, 2)]
    assert set_aside(db) == [("arrivals", 1, "arrived_twice")]


def test_two_departures_in_a_row_are_not_guessed(tmp_path):
    db = cleaned(tmp_path, [arrival()], [departure("2020-03-05"), departure("2020-03-09")])
    assert stays(db) == [(1, 1, 4)]
    assert set_aside(db) == [("departures", 2, "left_twice")]


def test_a_departure_without_time_goes_last_in_its_day(tmp_path):
    lost = departure("2020-03-01", "00:00:00-05:00")
    db = cleaned(tmp_path, [arrival("2020-03-01", "17:30:00.000")], [lost])
    assert stays(db) == [(1, 1, 0)]
    assert db.execute("from changes").fetchall() == [
        ("departures", 1, "time_lost", "2020-03-01T00:00:00-05:00", "2020-03-01")
    ]


def test_leaving_and_coming_back_in_the_same_minute(tmp_path):
    db = cleaned(
        tmp_path,
        [arrival("2020-03-01"), arrival("2020-03-05", "15:00:00.000")],
        [departure("2020-03-05", "15:00:00"), departure("2020-03-08")],
    )
    assert stays(db) == [(1, 1, 4), (2, 2, 3)]


def test_arriving_and_leaving_in_the_same_minute(tmp_path):
    db = cleaned(tmp_path, [arrival("2020-03-05", "15:00:00.000")], [departure("2020-03-05")])
    assert stays(db) == [(1, 1, 0)]


def test_a_birth_after_leaving_is_removed_and_written_down(tmp_path):
    db = cleaned(tmp_path, [arrival()], [departure(date_of_birth="2021-01-01")])
    assert db.execute("select age_in_months from stays").fetchone() == (None,)
    assert db.execute("select born, left_on from departures").fetchone() == (None, date(2020, 3, 5))
    assert db.execute("select rule, before, after from changes").fetchall() == [
        ("born_after_leaving", "2021-01-01", None)
    ]


def test_a_number_is_not_a_name(tmp_path):
    db = cleaned(tmp_path, [arrival(name="A000001")], [departure()])
    assert db.execute("select name from stays").fetchone() == (None,)
    assert db.execute("select rule, before from changes").fetchall() == [
        ("name_is_number", "A000001")
    ]
