"""Compare the MiniCQL reference rule with pinned SIRS SQL on synthetic stays."""

import re
from datetime import datetime
from itertools import product
from pathlib import Path
from urllib.request import urlopen

import duckdb

from engine import Input, Stay, check, evaluate, parse


REVISION = "e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2"
REFERENCE = (
    f"https://raw.githubusercontent.com/MIT-LCP/mimic-code/{REVISION}"
    "/mimic-iv/concepts/score/sirs.sql"
)
RULE = Path(__file__).resolve().parents[2] / "rules" / "core" / "sirs_mimic.cql"
VARIABLES = ("temp", "hr", "resp", "paco2", "wbc", "bands")
COMPONENTS = ("Fever", "FastHeart", "FastBreath", "BadWBC")
CONTRIBUTIONS = ("FeverForScore", "HeartForScore", "BreathForScore", "WBCForScore")


def run_reference(samples):
    with urlopen(REFERENCE, timeout=15) as response:
        query = response.read().decode("utf-8")
    # The score calculation is unchanged. Replace BigQuery table qualifiers.
    query = re.sub(r"`physionet-data\.mimiciv_(?:icu|derived)\.(\w+)`", r"\1", query)

    with duckdb.connect(":memory:", config={"enable_external_access": "false"}) as conn:
        conn.execute("create table icustays (subject_id int, hadm_id int, stay_id int)")
        conn.execute(
            "create table first_day_vitalsign (stay_id int, temperature_min int,"
            " temperature_max int, heart_rate_max int, resp_rate_max int)"
        )
        conn.execute("create table first_day_bg_art (stay_id int, pco2_min int)")
        conn.execute(
            "create table first_day_lab (stay_id int, wbc_min int, wbc_max int, bands_max int)"
        )
        conn.executemany("insert into icustays values (?, ?, ?)",
                         [(i, i, i) for i in range(len(samples))])
        conn.executemany("insert into first_day_vitalsign values (?, ?, ?, ?, ?)", [
            (i, temp, temp, hr, resp)
            for i, (temp, hr, resp, _, _, _) in enumerate(samples)
            if any(value is not None for value in (temp, hr, resp))
        ])
        conn.executemany("insert into first_day_bg_art values (?, ?)", [
            (i, paco2) for i, (_, _, _, paco2, _, _) in enumerate(samples)
            if paco2 is not None
        ])
        conn.executemany("insert into first_day_lab values (?, ?, ?, ?)", [
            (i, wbc, wbc, bands) for i, (_, _, _, _, wbc, bands) in enumerate(samples)
            if wbc is not None or bands is not None
        ])
        return {row[2]: row[3:] for row in conn.execute(query).fetchall()}


def main():
    samples = list(product(
        (None, 35, 37, 39), (None, 80, 100), (None, 18, 24),
        (None, 30, 40), (None, 3, 8, 13), (None, 2, 12),
    ))
    expected = run_reference(samples)
    ast, diagnostics = parse(RULE.read_text(encoding="utf-8"))
    if ast is None:
        raise ValueError(diagnostics)
    program, diagnostics = check(ast, {
        "icu_admission": Input("time"),
        **{name: Input("series") for name in VARIABLES},
    })
    if program is None:
        raise ValueError(diagnostics)
    anchor = datetime(2026, 1, 1, 12)
    stays = [
        Stay(str(i), str(i), {}, anchors={"icu_admission": anchor},
             series={name: [(anchor, value)] for name, value in zip(VARIABLES, sample)
                     if value is not None})
        for i, sample in enumerate(samples)
    ]
    results = evaluate(program, stays, "mimic")
    if len(expected) != len(results) or {int(row.stay) for row in results} != expected.keys():
        raise AssertionError("reference and engine returned different stay sets")
    for result in results:
        components = tuple(result.reports[name] for name in COMPONENTS)
        total = sum(result.sub_rules[name] for name in CONTRIBUTIONS)
        reference = expected[int(result.stay)]
        if (total, *components) != reference or result.reports["SIRS"] is not (total >= 2):
            raise AssertionError(
                f"stay {result.stay}: engine {(total, *components)}, reference {reference}"
            )
    print(f"{len(results)} synthetic stays matched all four SIRS components and the total.")


if __name__ == "__main__":
    main()
