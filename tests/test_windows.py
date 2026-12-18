"""Synthetic stay series for semantics rules 5 and 6."""

import time
from datetime import date, datetime, timedelta, timezone, tzinfo
from decimal import Decimal

import pytest

from engine.windows import TimeWindow, maximum, minimum


ADMISSION = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
HOUR = timedelta(hours=1)
EVENTS = (
    (ADMISSION - HOUR, 999),
    (ADMISSION, 20),
    (ADMISSION + HOUR, Decimal("22.5")),
    (ADMISSION + 2 * HOUR, 24),
    (ADMISSION + 3 * HOUR, -999),
)


@pytest.mark.parametrize(
    "include_start,include_end,expected",
    [
        (True, True, (20, Decimal("22.5"), 24)),
        (True, False, (20, Decimal("22.5"))),
        (False, True, (Decimal("22.5"), 24)),
        (False, False, (Decimal("22.5"),)),
    ],
)
def test_window_checks_each_boundary_independently(include_start, include_end, expected):
    window = TimeWindow(
        ADMISSION, ADMISSION + 2 * HOUR, include_start=include_start, include_end=include_end
    )
    assert window.select(iter(EVENTS)) == expected


@pytest.mark.parametrize(
    "include_start,include_end,expected",
    [(True, True, (20,)), (True, False, ()), (False, True, ()), (False, False, ())],
)
def test_equal_endpoints(include_start, include_end, expected):
    window = TimeWindow(
        ADMISSION, ADMISSION, include_start=include_start, include_end=include_end
    )
    assert window.select(EVENTS) == expected


@pytest.mark.parametrize(
    "start,end",
    [(None, ADMISSION), (ADMISSION, None), (ADMISSION + HOUR, ADMISSION)],
)
def test_unknown_or_reversed_bounds_produce_unknown_selection(start, end):
    window = TimeWindow(start, end, include_start=True, include_end=True)
    assert window.select(EVENTS) is None


def test_numeric_extrema_preserve_observed_zero_and_ignore_unknown_values():
    window = TimeWindow(ADMISSION, ADMISSION + 2 * HOUR, include_start=True, include_end=True)
    selected = window.select(
        [(ADMISSION, None), (ADMISSION + HOUR, 0), (ADMISSION + 2 * HOUR, Decimal("2.5"))]
    )
    assert selected == (None, 0, Decimal("2.5"))
    assert minimum(selected) == 0
    assert maximum(selected) == Decimal("2.5")


def test_empty_selection_is_distinct_from_a_selected_event_with_unknown_value():
    window = TimeWindow(ADMISSION, ADMISSION + HOUR, include_start=True, include_end=True)
    empty = window.select([])
    unmeasured = window.select([(ADMISSION, None)])
    assert empty == ()
    assert unmeasured == (None,)
    for selected in (None, empty, unmeasured):
        assert minimum(selected) is None
        assert maximum(selected) is None


def test_explicit_offsets_at_same_instant_match_closed_boundary():
    local_offset = timezone(timedelta(hours=7))
    window = TimeWindow(ADMISSION, ADMISSION, include_start=True, include_end=True)
    assert window.select([(ADMISSION.astimezone(local_offset), 20)]) == (20,)


def test_earliest_utc_instant_does_not_depend_on_host_timezone(monkeypatch):
    first = datetime.min.replace(tzinfo=timezone.utc)
    window = TimeWindow(first, first, include_start=True, include_end=True)
    # A conversion to local time west of UTC would underflow into year zero.
    try:
        with monkeypatch.context() as env:
            if hasattr(time, "tzset"):
                env.setenv("TZ", "EST5")
                time.tzset()
            assert window.select([(first, 1)]) == (1,)
    finally:
        if hasattr(time, "tzset"):
            time.tzset()


def test_closed_window_distinguishes_two_instants_in_a_repeated_local_hour():
    class RepeatedHour(tzinfo):
        def utcoffset(self, time):
            return -(4 + time.fold) * HOUR

    first = datetime(2026, 11, 1, 1, 30, tzinfo=RepeatedHour(), fold=0)
    second = first.replace(fold=1)
    window = TimeWindow(second, second, include_start=True, include_end=True)
    assert window.select([(first, 10), (second, 20)]) == (20,)


def test_date_only_event_requires_explicit_conversion():
    window = TimeWindow(ADMISSION, ADMISSION + HOUR, include_start=True, include_end=True)
    with pytest.raises(TypeError, match="exact datetime"):
        window.select([(date(2026, 1, 1), 20)])


def test_outer_window_filters_aggregate_labels():
    label = ADMISSION - 48 * HOUR
    inner = TimeWindow(label - 24 * HOUR, label, include_start=True, include_end=True)
    outer = TimeWindow(label, ADMISSION + 24 * HOUR, include_start=True, include_end=True)
    score = maximum(inner.select([(label - 24 * HOUR, 4), (label, 2)]))
    assert maximum(outer.select([(label, score)])) == 4
