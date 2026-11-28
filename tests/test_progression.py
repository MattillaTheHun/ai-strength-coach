import pytest

from coach.progression import e1rm, next_load, working_load


def test_all_sets_at_top_of_range_adds_load():
    d = next_load("Bench", [(100, 8), (100, 8)], (5, 8), increment=5)
    assert d.next_load == 105 and d.arrow == "↑"


def test_reps_inside_range_holds():
    d = next_load("Bench", [(100, 7), (100, 6)], (5, 8))
    assert d.next_load == 100 and d.arrow == "="


def test_below_range_backs_off_about_ten_percent_to_plate_step():
    d = next_load("Lateral raise", [(20, 8), (20, 7)], (10, 15))
    assert d.next_load == 15 and d.arrow == "↓"


def test_failed_heavy_single_does_not_reset_progress():
    # A 125 x 4 attempt below the range is ignored; 115 x 7 is the working set.
    assert working_load([(125, 4), (115, 7)], rep_lo=5) == 115
    d = next_load("Bench", [(125, 4), (115, 7)], (5, 8))
    assert d.next_load == 115


def test_assisted_lift_progresses_by_removing_assistance():
    d = next_load("Assisted pull-up", [(80, 10), (80, 10)], (6, 10), increment=5, assisted=True)
    assert d.next_load == 75 and d.arrow == "↑"


def test_assisted_backoff_adds_assistance():
    d = next_load("Assisted pull-up", [(70, 4), (70, 3)], (6, 10), assisted=True)
    assert d.next_load == 80 and d.arrow == "↓"


def test_bigger_increment_for_heavy_lower_lifts():
    d = next_load("Squat", [(135, 10), (135, 10)], (6, 10), increment=10)
    assert d.next_load == 145


def test_empty_log_raises():
    with pytest.raises(ValueError):
        next_load("Squat", [], (6, 10))


def test_e1rm_epley():
    assert e1rm(100, 10) == pytest.approx(133.3, abs=0.1)
