from datetime import date, timedelta
from fractions import Fraction

import pytest

from afterglow import plan

JAN_1, DEC_31 = date(2027, 1, 1), date(2027, 12, 31)


def test_worked_example():
    assert plan.days_in_plan(JAN_1, DEC_31) == 365
    assert plan.days_in_plan(date(2027, 3, 1), DEC_31) == 306
    assert plan.pace(40, JAN_1, DEC_31) == Fraction(40, 365)
    assert plan.next_unit(40, 3) == 4
    assert plan.due_date(4, 40, JAN_1, DEC_31) == date(2027, 2, 6)
    assert plan.days_overdue(3, 40, JAN_1, DEC_31, date(2027, 3, 1)) == 23


def test_other_due_dates_given_in_the_prd():
    assert plan.due_date(7, 40, JAN_1, DEC_31) == date(2027, 3, 5)
    assert plan.due_date(1, 40, JAN_1, DEC_31) == date(2027, 1, 10)
    assert plan.due_date(1, 12, JAN_1, DEC_31) == date(2027, 1, 31)


@pytest.mark.parametrize("target", [4, 12, 24, 40, 52, 100])
@pytest.mark.parametrize("start", [JAN_1, date(2027, 7, 14), DEC_31])
def test_due_dates_never_go_back_and_end_on_the_deadline(target, start):
    dates = [plan.due_date(n, target, start, DEC_31) for n in range(1, target + 1)]
    assert dates == sorted(dates)
    assert dates[0] >= start
    assert dates[-1] == DEC_31


def test_target_larger_than_the_number_of_days():
    start, deadline = date(2027, 6, 1), date(2027, 6, 10)
    assert [plan.due_date(n, 30, start, deadline) for n in (1, 3, 4, 30)] == [
        start, start, start + timedelta(days=1), deadline,
    ]


def test_due_today_is_not_overdue():
    assert plan.days_overdue(3, 40, JAN_1, DEC_31, date(2027, 2, 6)) == 0


@pytest.mark.parametrize("progress", [40, 41])
def test_no_next_unit_once_the_target_is_reached(progress):
    assert plan.next_unit(40, progress) is None
    assert plan.days_overdue(progress, 40, JAN_1, DEC_31, DEC_31) is None
