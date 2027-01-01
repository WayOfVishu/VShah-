"""Calculation rules from PRD section 6. No database, no Flask, no clock.

Everything is a whole number or an exact fraction. With floats, rounding could
push the last unit one day past the deadline.
"""

from datetime import date, timedelta
from fractions import Fraction
from math import ceil


def days_in_plan(start: date, deadline: date) -> int:
    """Both the start day and the deadline count."""
    return (deadline - start).days + 1


def pace(target: int, start: date, deadline: date) -> Fraction:
    """Planned units per day."""
    return Fraction(target, days_in_plan(start, deadline))


def due_date(n: int, target: int, start: date, deadline: date) -> date:
    """The day unit number n should be finished."""
    return start + timedelta(days=ceil(n / pace(target, start, deadline)) - 1)


def next_unit(target: int, progress: int) -> int | None:
    """The first unit not yet done, or None when the target is reached."""
    return progress + 1 if progress < target else None


def days_overdue(progress: int, target: int, start: date, deadline: date, today: date) -> int | None:
    """Days since the next unit was due. Zero or less means on schedule."""
    n = next_unit(target, progress)
    return None if n is None else (today - due_date(n, target, start, deadline)).days
