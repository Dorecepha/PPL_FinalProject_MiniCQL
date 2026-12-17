"""Cohorts for the local workbench."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from engine import Input, Stay
from engine.logic import Number


@dataclass(frozen=True, slots=True)
class Cohort:
    name: str
    path: str
    schema: Mapping[str, Input]
    stays: tuple[Stay, ...]
    timed: bool = False

    @property
    def description(self) -> str:
        source = "MIMIC-IV demo" if self.path == "/mimic" else "synthetic"
        kind = "timed " if self.path == "/timed" else ""
        return f"{len(self.stays)} {source} {kind}ICU stays"


_SNAPSHOT_SCHEMA = {
    "temp": Input("num", "°C"), "hr": Input("num", "beats/min"),
    "resp": Input("num", "breaths/min"), "paco2": Input("num", "mmHg"),
    "wbc": Input("num", "10³/µL"), "bands": Input("num", "%"),
    "sbp": Input("num", "mmHg"), "gcs": Input("num"),
}
_SNAPSHOT_VALUES = (
    (39, 105, 24, 40, 8, 2, 95, 15),
    (39, 105, 18, 40, 8, 2, 110, 15),
    (37, 85, 22, 40, 8, 2, 95, 15),
    (37, 85, 18, 40, 8, 2, 110, 15),
    (37, 85, 24, 40, None, 2, 95, 15),
    (None, None, None, None, None, None, None, None),
)
SNAPSHOT = Cohort("Snapshot", "/", _SNAPSHOT_SCHEMA, tuple(
    Stay(f"patient-{index:02}", f"stay-{index:02}", dict(zip(_SNAPSHOT_SCHEMA, values, strict=True)))
    for index, values in enumerate(_SNAPSHOT_VALUES, 1)
))

_ADMISSION = datetime(2026, 1, 2, tzinfo=timezone.utc)
_BASELINE = {"temp": 37, "hr": 85, "resp": 18, "paco2": 40, "wbc": 8, "bands": 2}


def _timed_stay(
    index: int, changes: Mapping[str, tuple[tuple[int, Number], ...]], *, anchored: bool = True,
) -> Stay:
    series = {
        name: tuple(
            (_ADMISSION + timedelta(hours=hour), value)
            for hour, value in changes.get(name, ((0, default),))
        )
        for name, default in _BASELINE.items()
    }
    return Stay(
        f"patient-{index:02}", f"timed-{index:02}", {}, series=series,
        anchors={"icu_admission": _ADMISSION} if anchored else {},
    )


TIMED = Cohort(
    "Timed", "/timed",
    {
        "icu_admission": Input("time"),
        **{name: Input("series", _SNAPSHOT_SCHEMA[name].unit) for name in _BASELINE},
    },
    (
        _timed_stay(1, {"temp": ((0, 37), (24, 39), (25, 41)), "hr": ((0, 85), (24, 105), (25, 140))}),
        _timed_stay(2, {"temp": ((-6, 39),), "hr": ((12, 105),)}),
        _timed_stay(3, {}),
        _timed_stay(4, {}, anchored=False),
        _timed_stay(5, {"hr": ((0, 105),), "wbc": ()}),
    ),
    timed=True,
)

COHORTS = {cohort.path: cohort for cohort in (SNAPSHOT, TIMED)}


def mimic_cohort(stays: Iterable[Stay]) -> Cohort:
    return Cohort("MIMIC-IV demo", "/mimic", TIMED.schema, tuple(stays), timed=True)
