"""Compare Sepsis-3 row presence and onset on the public MIMIC-IV 2.2 demo."""

import argparse
import json
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import cast

import duckdb

from data.mimic_sepsis3 import prepare_reference, read_demo_stays
from data.mimic_sirs import MIMIC_CODE_REVISION
from engine.sepsis3 import evaluate_sepsis3


@dataclass(frozen=True, slots=True)
class Comparison:
    compared_stays: int
    reference_onsets: int
    evaluated_onsets: int
    missing_stays: tuple[str, ...]
    extra_stays: tuple[str, ...]
    missing_onsets: tuple[str, ...]
    extra_onsets: tuple[str, ...]
    onset_time_mismatches: tuple[str, ...]

    @property
    def matches(self) -> bool:
        return self.compared_stays > 0 and not (
            self.missing_stays or self.extra_stays or self.missing_onsets
            or self.extra_onsets or self.onset_time_mismatches
        )


def compare_onsets(
    roster: set[str], results: Iterable[tuple[str, datetime | None]],
    reference: Iterable[tuple[str, datetime]],
) -> Comparison:
    expected = {}
    for stay, onset in reference:
        if stay in expected:
            raise ValueError(f"duplicate reference stay {stay!r}")
        if stay not in roster or onset is None:
            raise ValueError(f"invalid reference onset row for stay {stay!r}")
        expected[stay] = onset

    actual = {}
    for stay, onset in results:
        if stay in actual:
            raise ValueError(f"duplicate evaluated stay {stay!r}")
        actual[stay] = onset

    shared = roster & actual.keys()
    positive = {stay: onset for stay, onset in actual.items() if onset is not None}
    return Comparison(
        len(shared), len(expected), len(positive),
        tuple(sorted(roster - actual.keys())),
        tuple(sorted(actual.keys() - roster)),
        tuple(sorted(expected.keys() - positive.keys())),
        tuple(sorted(positive.keys() - expected.keys())),
        tuple(sorted(stay for stay in expected.keys() & positive.keys()
                     if expected[stay] != positive[stay])),
    )


def main() -> int:
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("--demo-root", type=Path, default=Path("data/raw/mimic-iv-demo-2.2"))
    command.add_argument("--concept-root", type=Path,
                         default=Path("data/raw/mimic-code") / MIMIC_CODE_REVISION)
    command.add_argument("--download", action="store_true", help="cache the demo CSVs and pinned SQL")
    args = command.parse_args()
    with duckdb.connect(":memory:") as conn:
        prepare_reference(conn, args.demo_root, args.concept_root, download=args.download)
        roster = {str(stay) for stay, in conn.execute("select stay_id from mimiciv_icu.icustays").fetchall()}
        reference = conn.execute(
            "select cast(stay_id as varchar), sofa_time from mimiciv_derived.sepsis3"
        ).fetchall()
        stays = read_demo_stays(conn, args.concept_root)

    results = []
    for stay in stays:
        result = evaluate_sepsis3(
            stay.patient, stay.stay, stay.hours, stay.episodes, first_icu_hour=stay.first_icu_hour,
        )
        results.append((result.stay, cast(datetime | None, result.reports["sepsis3_onset"])))
    report = compare_onsets(roster, results, reference)
    print(json.dumps({
        "mimic_code_commit": MIMIC_CODE_REVISION,
        "demo_stays": len(roster),
        **asdict(report),
    }, indent=2))
    return 0 if report.matches else 1


if __name__ == "__main__":
    raise SystemExit(main())
