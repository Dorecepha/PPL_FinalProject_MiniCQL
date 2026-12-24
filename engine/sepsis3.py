"""Connect checked rules over labeled SOFA snapshots and supplied infection evidence."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from functools import cache
from pathlib import Path
from typing import cast

from engine import Candidate, Input, Stay, StayResult, check, evaluate, parse
from engine.checker import CheckedProgram
from engine.logic import Number, Truth
from engine.windows import _comparison_time


COMPONENTS = ("respiration", "coagulation", "liver", "cardiovascular", "cns", "renal")
_SNAPSHOT_INPUTS = (
    "pf_supported", "pf_unsupported", "platelets", "bilirubin", "map_min", "dopamine",
    "dobutamine", "epinephrine", "norepinephrine", "gcs", "creatinine", "urine_output",
)
_RULES = Path(__file__).resolve().parents[1] / "rules" / "core"
_HOUR = timedelta(hours=1)
_ROLLING_HOURS = 24


@dataclass(frozen=True, slots=True)
class SofaHour:
    end: datetime
    measurements: Mapping[str, Number]


@dataclass(frozen=True, slots=True)
class SofaScore:
    end: datetime
    components: Mapping[str, Number]
    total: Number


@dataclass(frozen=True, slots=True)
class InfectionEpisode:
    suspected: Truth
    suspicion_time: datetime | None
    antibiotic_time: datetime | None
    culture_time: datetime | None


@cache
def _load_rule(name: str, schema: tuple[tuple[str, Input], ...]) -> CheckedProgram:
    ast, diagnostics = parse((_RULES / name).read_text(encoding="utf-8"))
    if ast is None:
        raise ValueError(diagnostics)
    program, diagnostics = check(ast, dict(schema))
    if program is None:
        raise ValueError(diagnostics)
    return program


def score_sofa_hours(patient: str, stay: str, hours: Iterable[SofaHour]) -> list[SofaScore]:
    """Score one stay's contiguous grid of hour-end snapshots."""
    ordered = sorted(hours, key=lambda hour: _comparison_time(hour.end))
    labels = [_comparison_time(hour.end) for hour in ordered]
    if any(end - start != _HOUR for start, end in zip(labels, labels[1:])):
        raise ValueError("SOFA requires consecutive hourly labels without duplicates")
    if not ordered:
        return []

    snapshot = _load_rule(
        "sofa_snapshot_mimic.cql", tuple((name, Input("num")) for name in _SNAPSHOT_INPUTS)
    )
    raw = evaluate(snapshot, [Stay(patient, stay, hour.measurements) for hour in ordered], "mimic")
    series = {
        component: [
            (hour.end, cast(Number, result.reports[f"sofa_{component}"]))
            for hour, result in zip(ordered, raw, strict=True)
        ]
        for component in COMPONENTS
    }
    rolling = _load_rule(
        "sofa_rolling_mimic.cql",
        (("sofa_time", Input("time")), *((name, Input("series")) for name in COMPONENTS)),
    )
    # The validated grid gives the fixed rolling rule exactly this many possible labels.
    contexts = (
        Stay(
            patient, stay, {},
            series={name: values[max(0, stop - _ROLLING_HOURS):stop]
                    for name, values in series.items()},
            anchors={"sofa_time": hour.end},
        )
        for stop, hour in enumerate(ordered, 1)
    )
    results = evaluate(rolling, contexts, "mimic")
    return [
        SofaScore(hour.end, {name: cast(Number, result.reports[f"{name}_24h"]) for name in COMPONENTS},
                  cast(Number, result.reports["sofa_24h"]))
        for hour, result in zip(ordered, results, strict=True)
    ]


SEPSIS3_SCHEMA = (
    ("suspected_infection", Input("bool")), ("sofa_24h", Input("num")),
    ("suspicion_time", Input("time")), ("antibiotic_time", Input("time")),
    ("culture_time", Input("time")), ("sofa_time", Input("time")),
)


def sepsis3_candidates(
    patient: str, stay: str, hours: Iterable[SofaHour], suspicions: Iterable[InfectionEpisode],
    *, first_icu_hour: datetime,
) -> tuple[Candidate, ...]:
    """Pair every eligible rolling SOFA hour with every supplied infection episode."""
    first = _comparison_time(first_icu_hour)
    eligible_hours = [
        score for score in score_sofa_hours(patient, stay, hours)
        if _comparison_time(score.end) >= first
    ]
    return tuple(
        Candidate(
            {"suspected_infection": episode.suspected, "sofa_24h": score.total},
            {"suspicion_time": episode.suspicion_time, "antibiotic_time": episode.antibiotic_time,
             "culture_time": episode.culture_time, "sofa_time": score.end},
        )
        for episode in suspicions
        for score in eligible_hours
    )


def evaluate_sepsis3(
    patient: str, stay: str, hours: Iterable[SofaHour], suspicions: Iterable[InfectionEpisode],
    *, first_icu_hour: datetime,
) -> StayResult:
    """Evaluate reference-style onset for one stay given paired infection episodes."""
    program = _load_rule("sepsis3_mimic.cql", SEPSIS3_SCHEMA)
    candidates = sepsis3_candidates(patient, stay, hours, suspicions, first_icu_hour=first_icu_hour)
    result, = evaluate(program, [Stay(patient, stay, {}, candidates=candidates)], "mimic")
    return result
