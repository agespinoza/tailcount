"""With the real files. Run `python -m tailcount download` first."""

from pathlib import Path

import pytest

from tailcount.damage import DAMAGE
from tailcount.pipeline import Stopped, run
from tailcount.publish import results

DATA = Path("data")
pytestmark = pytest.mark.skipif(not (DATA / "departures.csv").exists(), reason="not downloaded")


def test_every_row_is_accounted_for():
    published = results(run(DATA))
    rows = published["rows"]
    used = 2 * published["careful"]["stays"]
    assert used + rows["set_aside"] == rows["arrivals"] + rows["departures"]
    assert rows["set_aside"] == sum(group["rows"] for group in published["set_aside"])
    assert published["careful"]["left_before_arriving"] == 0


@pytest.mark.parametrize(
    ("damage", "check"),
    [
        ("column_renamed", "columns"),
        ("half_the_file", "size"),
        ("new_word", "known_words"),
        ("other_date_format", "dates"),
        ("sent_twice", "set_aside"),
        ("wrong_year", "set_aside"),
    ],
)
def test_a_damaged_delivery_is_never_published(damage, check):
    with pytest.raises(Stopped) as stopped:
        run(DATA, DAMAGE[damage])
    assert [failure.check for failure in stopped.value.failures] == [check]
