"""Run the SIRS P7 comparison on the public MIMIC-IV 2.2 demo."""

import argparse
import csv
import json
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from pathlib import Path

import duckdb

from data.mimic_sirs import (
    MIMIC_CODE_REVISION, build_reference, download_inputs, load_raw_tables, read_sirs_stays,
    verify_demo_files,
)
from engine import Input, StayResult, check, evaluate, parse
from evidence.differential.check_sirs_synthetic import COMPONENTS, CONTRIBUTIONS, RULE, VARIABLES


FIELDS = ("sirs", "temp_score", "heart_rate_score", "resp_score", "wbc_score")
Score = int | None
ReferenceRow = tuple[str, int, Score, Score, Score, Score]
DEFAULT_RULE = RULE.with_name("sirs_windowed.cql")
EXTREMA = ("TempMin", "TempMax", "HeartMax", "RespMax", "PaCO2Min", "WBCMin", "WBCMax", "BandsMax")
PARTIAL_INPUTS = {"FastBreath": ("RespMax", "PaCO2Min"), "BadWBC": ("WBCMin", "BandsMax")}


@dataclass(frozen=True, slots=True)
class Comparison:
    compared: int
    missing_stays: tuple[str, ...]
    extra_stays: tuple[str, ...]
    mismatched_stays: int
    field_mismatches: dict[str, int]
    flag_mismatches: int

    @property
    def matches(self) -> bool:
        return self.compared > 0 and not (self.missing_stays or self.extra_stays or self.mismatched_stays)


@dataclass(frozen=True, slots=True)
class DefaultDifferences:
    different_stays: int
    hc1_unknown_flags: int
    hc2_partial_components: int
    unexplained_stays: int


def classify_default(
    defaults: Iterable[StayResult], mimics: Iterable[StayResult]
) -> DefaultDifferences:
    """Attribute differences with windows and inputs held fixed."""
    different_stays = unknown_flags = partial_components = unexplained_stays = 0
    for default, mimic in zip(defaults, mimics, strict=True):
        if default.stay != mimic.stay:
            raise ValueError("default and mimic stay orders differ")
        if any(default.sub_rules.get(name) != mimic.sub_rules.get(name) for name in EXTREMA):
            different_stays += 1
            unexplained_stays += 1
            continue
        default_flag, mimic_flag = default.reports["SIRS"], mimic.reports["SIRS"]
        differs = default_flag != mimic_flag
        unexplained = False
        if differs:
            votes = tuple(default.sub_rules[name] for name in COMPONENTS)
            known_true = votes.count(True)
            possible_true = known_true + votes.count(None)
            if default_flag is None and mimic_flag is False and known_true < 2 <= possible_true:
                unknown_flags += 1
            else:
                unexplained = True
        for name in COMPONENTS:
            default_value, mimic_value = default.sub_rules[name], mimic.reports[name]
            if default_value == mimic_value:
                continue
            differs = True
            observed = sum(
                default.sub_rules.get(item) is not None for item in PARTIAL_INPUTS.get(name, ())
            )
            if observed == 1 and default_value is None and mimic_value is False:
                partial_components += 1
            else:
                unexplained = True
        different_stays += differs
        unexplained_stays += unexplained
    return DefaultDifferences(different_stays, unknown_flags, partial_components, unexplained_stays)


def compare_sirs(results: Iterable[StayResult], reference: Iterable[ReferenceRow]) -> Comparison:
    expected = {}
    for stay, *scores in reference:
        if stay in expected:
            raise ValueError(f"duplicate reference stay {stay!r}")
        expected[stay] = tuple(scores)

    actual = {}
    flags = {}
    for result in results:
        if result.stay in actual:
            raise ValueError(f"duplicate evaluated stay {result.stay!r}")
        total = sum(result.sub_rules[name] for name in CONTRIBUTIONS)
        components = tuple(result.reports[name] for name in COMPONENTS)
        actual[result.stay] = (total, *components)
        flags[result.stay] = result.reports["SIRS"]

    shared = expected.keys() & actual.keys()
    field_mismatches = dict.fromkeys(FIELDS, 0)
    mismatched_stays = 0
    flag_mismatches = 0
    for stay in shared:
        flag_differs = flags[stay] is not (expected[stay][0] >= 2)
        flag_mismatches += flag_differs
        mismatched_stays += expected[stay] != actual[stay] or flag_differs
        for field, reference_score, engine_score in zip(FIELDS, expected[stay], actual[stay], strict=True):
            field_mismatches[field] += reference_score != engine_score

    return Comparison(
        len(shared), tuple(sorted(expected.keys() - actual.keys())),
        tuple(sorted(actual.keys() - expected.keys())), mismatched_stays, field_mismatches,
        flag_mismatches,
    )


def _export_reference(path: Path, rows: list[ReferenceRow]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("mimic_code_commit", "stay_id", *FIELDS))
        writer.writerows((MIMIC_CODE_REVISION, *row) for row in rows)


def _load_rule(path: Path):
    ast, diagnostics = parse(path.read_text(encoding="utf-8"))
    if ast is None:
        raise ValueError(diagnostics)
    program, diagnostics = check(ast, {
        "icu_admission": Input("time"),
        **{name: Input("series") for name in VARIABLES},
    })
    if program is None:
        raise ValueError(diagnostics)
    return program


def main() -> int:
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("--demo-root", type=Path, default=Path("data/raw/mimic-iv-demo-2.2"))
    command.add_argument("--concept-root", type=Path,
                         default=Path("data/raw/mimic-code") / MIMIC_CODE_REVISION)
    command.add_argument("--download", action="store_true", help="cache the demo CSVs and pinned SQL")
    command.add_argument("--reference-csv", type=Path, help="write the pinned per-stay reference")
    args = command.parse_args()
    if args.download:
        download_inputs(args.demo_root, args.concept_root)
    verify_demo_files(args.demo_root)

    program = _load_rule(RULE)
    default_program = _load_rule(DEFAULT_RULE)
    with duckdb.connect(":memory:") as conn:
        load_raw_tables(conn, args.demo_root)
        build_reference(conn, args.concept_root)
        reference = conn.execute(
            "select cast(stay_id as varchar), sirs, temp_score, heart_rate_score, resp_score, wbc_score "
            "from mimiciv_derived.sirs order by stay_id"
        ).fetchall()
        stays = read_sirs_stays(conn)
    results = evaluate(program, stays, "mimic")
    report = compare_sirs(results, reference)
    default_report = classify_default(evaluate(default_program, stays, "default"), results)
    if args.reference_csv:
        _export_reference(args.reference_csv, reference)

    print(json.dumps({
        "mimic_code_commit": MIMIC_CODE_REVISION,
        "reference_stays": len(reference),
        "evaluated_stays": len(results),
        "compared_stays": report.compared,
        "missing_stays": len(report.missing_stays),
        "extra_stays": len(report.extra_stays),
        "mismatched_stays": report.mismatched_stays,
        "field_mismatches": report.field_mismatches,
        "flag_mismatches": report.flag_mismatches,
        "default_differences": asdict(default_report),
    }, indent=2))
    return 0 if report.matches and default_report.unexplained_stays == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
