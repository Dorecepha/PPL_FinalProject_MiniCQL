"""Connect checked rules over labeled SOFA snapshots and supplied infection evidence."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from functools import cache
from pathlib import Path
from typing import cast

from engine import Input, Stay, check, evaluate, parse
from engine.checker import CheckedProgram
from engine.logic import Number
from engine.windows import _comparison_time


COMPONENTS = ("respiration", "coagulation", "liver", "cardiovascular", "cns", "renal")
_SNAPSHOT_INPUTS = (
    "pf_supported", "pf_unsupported", "platelets", "bilirubin", "map_min", "dopamine",
    "dobutamine", "epinephrine", "norepinephrine", "gcs", "creatinine", "urine_output",
)
_RULES = Path(__file__).resolve().parents[1] / "rules" / "core"
_HOUR = timedelta(hours=1)


@dataclass(frozen=True, slots=True)
class SofaHour:
    end: datetime
    measurements: Mapping[str, Number]


@dataclass(frozen=True, slots=True)
class SofaScore:
    end: datetime
    components: Mapping[str, Number]
    total: Number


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
    results = evaluate(rolling, [
        Stay(patient, stay, {}, series=series, anchors={"sofa_time": hour.end}) for hour in ordered
    ], "mimic")
    return [
        SofaScore(hour.end, {name: cast(Number, result.reports[f"{name}_24h"]) for name in COMPONENTS},
                  cast(Number, result.reports["sofa_24h"]))
        for hour, result in zip(ordered, results, strict=True)
    ]
