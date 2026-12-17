"""Compare the six snapshot components against the pinned SOFA scorecalc SQL."""

import random
import re
from decimal import Decimal
from itertools import product
from pathlib import Path
from urllib.request import urlopen

import duckdb

from data.mimic_sirs import MIMIC_CODE_REVISION
from engine import Input, Stay, check, evaluate, parse


REFERENCE = (
    "https://raw.githubusercontent.com/MIT-LCP/mimic-code/"
    f"{MIMIC_CODE_REVISION}/mimic-iv/concepts/score/sofa.sql"
)
RULE = Path(__file__).resolve().parents[2] / "rules" / "core" / "sofa_snapshot_mimic.cql"
INPUTS = (
    ("pf_supported", "pao2fio2ratio_vent", (None, 99, 100, 199, 200, 299, 300, 399, 400)),
    ("pf_unsupported", "pao2fio2ratio_novent", (None, 68, 100, 299, 300, 399, 400)),
    ("platelets", "platelet_min", (None, 19, 20, 49, 50, 99, 100, 149, 150)),
    ("bilirubin", "bilirubin_max", (None, "1.19", "1.2", "1.95", 2, 6, "11.99", 12)),
    ("map_min", "meanbp_min", (None, 0, 69, 70, 90)),
    ("dopamine", "rate_dopamine", (None, 0, 1, 5, "5.01", 15, "15.01")),
    ("dobutamine", "rate_dobutamine", (None, 0, "0.01")),
    ("epinephrine", "rate_epinephrine", (None, 0, "0.1", "0.11")),
    ("norepinephrine", "rate_norepinephrine", (None, 0, "0.1", "0.11")),
    ("gcs", "gcs_min", (None, *range(3, 16))),
    ("creatinine", "creatinine_max", (None, "1.19", "1.2", "1.95", 2, "3.5", "4.95", 5)),
    ("urine_output", "uo_24hr", (None, 0, 199, 200, 499, 500, 600)),
)
COMPONENTS = ("respiration", "coagulation", "liver", "cardiovascular", "cns", "renal")


def sample_rows():
    """Cover each boundary, paired alternatives, and combined snapshots."""
    columns = [
        tuple(None if value is None else Decimal(value) for value in domain)
        for _, _, domain in INPUTS
    ]
    rows = {tuple(None for _ in columns): None}
    for indices in [(i,) for i in range(len(columns))] + [(0, 1), (10, 11)]:
        for combination in product(*(columns[i] for i in indices)):
            full_row = [None] * len(columns)
            for i, value in zip(indices, combination, strict=True):
                full_row[i] = value
            rows[tuple(full_row)] = None
    rng = random.Random(0)
    for _ in range(1024):
        rows[tuple(rng.choice(column) for column in columns)] = None
    return list(rows)


def main():
    with urlopen(REFERENCE, timeout=15) as response:
        source = response.read().decode("utf-8")
    projection = re.search(
        r"\bscorecalc\s+AS\s+\((.*?)\)\s*,\s*score_final\s+AS\s*\(",
        source, re.S | re.I,
    )
    if projection is None:
        raise ValueError("pinned SOFA scorecalc projection not found")

    rows = sample_rows()
    with duckdb.connect(":memory:", config={"enable_external_access": "false"}) as conn:
        fields = ", ".join(f"{name} decimal(12, 4)" for _, name, _ in INPUTS)
        conn.execute(f"create table scorecomp (id integer, {fields})")
        placeholders = ", ".join("?" for _ in range(len(INPUTS) + 1))
        conn.executemany(f"insert into scorecomp values ({placeholders})",
                         [(i, *row) for i, row in enumerate(rows)])
        expected = conn.execute(
            f"select id, {', '.join(COMPONENTS)} from ({projection.group(1)}) order by id"
        ).fetchall()

    ast, diagnostics = parse(RULE.read_text(encoding="utf-8"))
    if ast is None:
        raise ValueError(diagnostics)
    schema = {name: Input("num") for name, _, _ in INPUTS}
    program, diagnostics = check(ast, schema)
    if program is None:
        raise ValueError(diagnostics)
    stays = [
        Stay("synthetic", str(i), dict(zip(schema, row, strict=True))) for i, row in enumerate(rows)
    ]
    results = evaluate(program, stays, "mimic")
    for (i, *raw), result in zip(expected, results, strict=True):
        actual = [result.reports[f"sofa_{name}"] for name in COMPONENTS]
        if result.stay != str(i) or actual != raw:
            raise AssertionError(f"snapshot {i}: expected {raw}, got {actual}")
        strict = None if None in raw else sum(raw)
        defaulted = sum(value for value in raw if value is not None)
        if result.reports["sofa_snapshot"] != strict:
            raise AssertionError(f"snapshot {i}: strict total differs")
        if result.reports["sofa_snapshot_defaulted"] != defaulted:
            raise AssertionError(f"snapshot {i}: defaulted total differs")
    print(f"{len(results)} synthetic snapshots matched all six pinned SOFA components.")


if __name__ == "__main__":
    main()
