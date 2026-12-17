"""Compare rolling SOFA and Sepsis-3 onset with pinned SQL on synthetic inputs."""

import re
from datetime import datetime, timedelta
from decimal import Decimal
from urllib.request import urlopen

import duckdb

from data.mimic_sirs import MIMIC_CODE_REVISION
from engine.sepsis3 import COMPONENTS, InfectionEpisode, SofaHour, evaluate_sepsis3, score_sofa_hours
from evidence.differential.check_sofa_snapshot import INPUTS, REFERENCE


_ANCHOR = datetime(2026, 1, 1, 12)
_HOUR = timedelta(hours=1)
_ONSET_REFERENCE = (
    "https://raw.githubusercontent.com/MIT-LCP/mimic-code/"
    f"{MIMIC_CODE_REVISION}/mimic-iv/concepts/sepsis/sepsis3.sql"
)


def _fixture():
    # Sparse changes on an otherwise explicit hourly grid, including pre-ICU rows.
    measurements = (
        {-1: {"platelets": 19}},
        {0: {"bilirubin": Decimal("1.2")}},
        {25: {"platelets": 19}},
        {24: {"platelets": 19}},
        {0: {"map_min": 69}, 1: {"bilirubin": Decimal("1.2")}},
        {-24: {"platelets": 19}},
        {-1: {"pf_supported": 80}, 0: {"gcs": 8, "platelets": 19}, 1: {"urine_output": 180}},
    )
    suspicion_hours = ((48,), (0,), (0, 20), (0,), (0,), (0,), ())
    return [
        (
            stay,
            [SofaHour(_ANCHOR + hr * _HOUR, values.get(hr, {})) for hr in range(-24, 51)],
            [InfectionEpisode(True, time, time + _HOUR, time)
             for time in (_ANCHOR + hr * _HOUR for hr in suspicions)],
        )
        for stay, (values, suspicions) in enumerate(zip(measurements, suspicion_hours, strict=True), 1)
    ]


def _read_sql(url: str) -> str:
    with urlopen(url, timeout=15) as response:
        return response.read().decode("utf-8")


def _reference(fixture):
    sofa_source = _read_sql(REFERENCE)
    match = re.search(r",\s*scorecalc\s+AS\s*\(", sofa_source, re.I)
    if match is None:
        raise ValueError("pinned SOFA scorecalc stage not found")
    onset_sql = re.sub(
        r"`physionet-data\.mimiciv_derived\.(\w+)`", r"mimiciv_derived.\1",
        _read_sql(_ONSET_REFERENCE),
    )
    with duckdb.connect(":memory:", config={"enable_external_access": "false"}) as conn:
        conn.execute("create schema mimiciv_derived")
        fields = ", ".join(f"{name} decimal(12, 4)" for _, name, _ in INPUTS)
        conn.execute(
            f"create table snapshots (stay_id int, hr int, starttime timestamp, endtime timestamp, {fields})"
        )
        placeholders = ", ".join("?" for _ in range(len(INPUTS) + 4))
        conn.executemany(f"insert into snapshots values ({placeholders})", [
            (stay, int((hour.end - _ANCHOR) // _HOUR), hour.end - _HOUR, hour.end,
             *(hour.measurements.get(name) for name, _, _ in INPUTS))
            for stay, hours, _ in fixture for hour in hours
        ])
        conn.execute(
            "create table mimiciv_derived.sofa as with scorecomp as (select * from snapshots) "
            + sofa_source[match.start():]
        )
        conn.execute("""
            create table mimiciv_derived.suspicion_of_infection (
                subject_id int, stay_id int, ab_id int, antibiotic varchar,
                antibiotic_time timestamp, culture_time timestamp, suspected_infection int,
                suspected_infection_time timestamp, specimen varchar, positive_culture int
            )
        """)
        conn.executemany("insert into mimiciv_derived.suspicion_of_infection values "
                         "(?, ?, ?, 'synthetic', ?, ?, 1, ?, 'synthetic', 0)", [
            (stay, stay, i, episode.antibiotic_time, episode.culture_time, episode.suspicion_time)
            for stay, _, episodes in fixture for i, episode in enumerate(episodes)
        ])
        conn.execute("create macro datetime_sub(t, d) as t - d")
        conn.execute("create macro datetime_add(t, d) as t + d")
        conn.execute("create table expected_onsets as " + onset_sql)
        reference_onsets = dict(conn.execute("select stay_id, sofa_time from expected_onsets").fetchall())
        fields = ", ".join(f"{component}_24hours" for component in COMPONENTS)
        reference_sofa = {
            (stay, time): tuple(scores)
            for stay, time, *scores in conn.execute(
                f"select stay_id, endtime, {fields}, sofa_24hours from mimiciv_derived.sofa"
            ).fetchall()
        }
    return reference_sofa, reference_onsets


def main():
    fixture = _fixture()
    reference_sofa, reference_onsets = _reference(fixture)
    scores = {}
    onsets = {}
    for stay, hours, episodes in fixture:
        for score in score_sofa_hours(str(stay), str(stay), hours):
            if score.end >= _ANCHOR:
                scores[stay, score.end] = (*score.components.values(), score.total)
        result = evaluate_sepsis3(str(stay), str(stay), hours, episodes, first_icu_hour=_ANCHOR)
        if result.reports["sepsis3_onset"] is not None:
            onsets[stay] = result.reports["sepsis3_onset"]
    if scores != reference_sofa:
        unequal = [key for key in scores.keys() | reference_sofa.keys() if scores.get(key) != reference_sofa.get(key)]
        raise AssertionError(f"rolling SOFA differences: {unequal[:10]}")
    if onsets != reference_onsets:
        raise AssertionError(f"Sepsis-3 onset differences: engine={onsets}, reference={reference_onsets}")
    print(f"{len(scores)} rolling SOFA rows matched all six component maxima and the total.")
    print(f"{len(fixture)} synthetic stays matched Sepsis-3 row presence and onset ({len(onsets)} rows).")


if __name__ == "__main__":
    main()
