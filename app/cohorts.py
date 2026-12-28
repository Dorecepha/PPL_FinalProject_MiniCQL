"""Cohorts for the local workbench."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from engine import Candidate, Input, Stay
from engine.logic import Number, Truth
from engine.sepsis3 import SEPSIS3_SCHEMA


@dataclass(frozen=True, slots=True)
class Cohort:
    name: str
    path: str
    schema: Mapping[str, Input]
    stays: tuple[Stay, ...]
    timed: bool = False
    onset: bool = False

    @property
    def comparable(self) -> bool:
        """Onset cohorts supply per-candidate inputs, so only the Run page can use them."""
        return not self.onset

    @property
    def description(self) -> str:
        source = "MIMIC-IV demo" if self.path.startswith("/mimic") else "synthetic"
        kind = "Sepsis-3 " if self.onset else "timed " if self.path == "/timed" else ""
        return f"{len(self.stays)} {source} {kind}ICU stays"


_SNAPSHOT_SCHEMA = {
    # Plausible ranges follow the reference SQL's filters (HC-12); GCS is 3-15 by definition.
    "temp": Input("num", "°C", (10, 50)), "hr": Input("num", "beats/min", (0, 300)),
    "resp": Input("num", "breaths/min", (0, 70)), "paco2": Input("num", "mmHg"),
    "wbc": Input("num", "10³/µL"), "bands": Input("num", "%", (0, 100)),
    "sbp": Input("num", "mmHg", (0, 400)), "gcs": Input("num", None, (3, 15)),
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
        **{name: Input("series", _SNAPSHOT_SCHEMA[name].unit, _SNAPSHOT_SCHEMA[name].plausible) for name in _BASELINE},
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

_DAY0 = datetime(2026, 1, 2, tzinfo=timezone.utc)


def _at(day: int, hour: int) -> datetime:
    return _DAY0 + timedelta(days=day, hours=hour)


def _onset_stay(
    index: int, episodes: tuple[tuple[Truth, datetime, datetime, datetime], ...],
    sofa: tuple[tuple[datetime, Number], ...],
) -> Stay:
    """Pair every supplied SOFA check with every infection episode, as engine/sepsis3.py does."""
    candidates = tuple(
        Candidate(
            {"suspected_infection": suspected, "sofa_24h": total},
            {"suspicion_time": suspicion, "antibiotic_time": antibiotic,
             "culture_time": culture, "sofa_time": end},
        )
        for suspected, suspicion, antibiotic, culture in episodes
        for end, total in sofa
    )
    return Stay(f"patient-{index:02}", f"onset-{index:02}", {}, candidates=candidates)


# Hand-checked against sepsis3_mimic.cql: a confirmed suspicion and a rolling SOFA of at
# least 2 inside [suspicion - 48 hours, suspicion + 24 hours]. See decision 0030.
ONSET = Cohort(
    "Onset", "/onset", dict(SEPSIS3_SCHEMA),
    (
        # The first qualifying SOFA check after suspicion.
        _onset_stay(1, ((True, _at(0, 10), _at(0, 10), _at(0, 9)),),
                    ((_at(0, 8), 1), (_at(0, 12), 2), (_at(0, 16), 3))),
        # A qualifying check 26 hours before suspicion is reported (HC-36).
        _onset_stay(2, ((True, _at(2, 10), _at(2, 10), _at(2, 9)),),
                    ((_at(1, 8), 2), (_at(2, 12), 3))),
        # The only qualifying check falls 28 hours after suspicion, outside the window.
        _onset_stay(3, ((True, _at(0, 10), _at(0, 10), _at(0, 9)),),
                    ((_at(0, 12), 1), (_at(1, 14), 3))),
        # An unknown SOFA check cannot qualify, so the next known one is reported.
        _onset_stay(4, ((True, _at(0, 10), _at(0, 10), _at(0, 9)),),
                    ((_at(0, 11), None), (_at(0, 15), 2))),
        # No confirmed suspicion: high SOFA alone is not Sepsis-3.
        _onset_stay(5, ((False, _at(0, 10), _at(0, 10), _at(0, 9)),),
                    ((_at(0, 12), 4),)),
    ),
    onset=True,
)

COHORTS = {cohort.path: cohort for cohort in (SNAPSHOT, TIMED)}
RUN_COHORTS = {cohort.path: cohort for cohort in (SNAPSHOT, TIMED, ONSET)}


def mimic_cohort(stays: Iterable[Stay]) -> Cohort:
    return Cohort("MIMIC-IV demo", "/mimic", TIMED.schema, tuple(stays), timed=True)


def mimic_onset_cohort(stays: Iterable[Stay]) -> Cohort:
    return Cohort("MIMIC-IV Sepsis-3", "/mimic-onset", dict(SEPSIS3_SCHEMA), tuple(stays), onset=True)
