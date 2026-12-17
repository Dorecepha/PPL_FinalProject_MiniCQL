"""Time-window selection and numeric aggregation for a checked series."""

from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import datetime, timezone

from engine.logic import Number


TimedValue = tuple[datetime, Number]
Selection = tuple[Number, ...] | None


def _comparison_time(time: datetime) -> datetime:
    if not isinstance(time, datetime):
        raise TypeError("time windows require an exact datetime")
    # Compare explicit offsets as instants, including repeated local wall times.
    if time.utcoffset() is not None:
        return time.astimezone(timezone.utc)
    return time


@dataclass(frozen=True)
class TimeWindow:
    """Rule 5. Runtime bounds for one series in a common time basis."""

    start: datetime | None
    end: datetime | None
    include_start: bool = field(kw_only=True)
    include_end: bool = field(kw_only=True)

    def select(self, series: Iterable[TimedValue]) -> Selection:
        """Return selected values. None represents an unknown selection."""
        points = self.select_points(series)
        return None if points is None else tuple(value for _, value in points)

    def select_points(self, series: Iterable[TimedValue]) -> tuple[TimedValue, ...] | None:
        """Return the selected timestamps and values in input order."""
        if self.start is None or self.end is None:
            return None
        start = _comparison_time(self.start)
        end = _comparison_time(self.end)
        if start > end:
            return None

        selected: list[TimedValue] = []
        for timestamp, value in series:
            time = _comparison_time(timestamp)
            after_start = time >= start if self.include_start else time > start
            before_end = time <= end if self.include_end else time < end
            if after_start and before_end:
                selected.append((timestamp, value))
        return tuple(selected)


def minimum(values: Iterable[Number] | None) -> Number:
    """Rule 6. Find the smallest known value in a selection."""
    return min((value for value in values or () if value is not None), default=None)


def maximum(values: Iterable[Number] | None) -> Number:
    """Rule 6. Find the largest known value in a selection."""
    return max((value for value in values or () if value is not None), default=None)
