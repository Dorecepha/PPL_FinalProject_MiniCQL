from datetime import datetime, timedelta

import pytest

pytest.importorskip("engine.generated.MiniCQLParser")

from engine.sepsis3 import InfectionEpisode, SofaHour, evaluate_sepsis3, score_sofa_hours


ANCHOR = datetime(2026, 1, 1, 12)
HOUR = timedelta(hours=1)


def test_rolling_sofa_maximizes_each_component_then_defaults_and_sums():
    hours = [SofaHour(ANCHOR + i * HOUR, {}) for i in range(25)]
    hours[0] = SofaHour(ANCHOR, {"platelets": 19})
    hours[1] = SofaHour(ANCHOR + HOUR, {"bilirubin": 12})

    scored = score_sofa_hours("p", "s", reversed(hours))
    assert [(scored[i].end, scored[i].total) for i in (0, 1, 23, 24)] == [
        (ANCHOR, 4), (ANCHOR + HOUR, 8), (ANCHOR + 23 * HOUR, 8), (ANCHOR + 24 * HOUR, 4),
    ]
    assert scored[24].components == {
        "respiration": 0, "coagulation": 0, "liver": 4, "cardiovascular": 0, "cns": 0, "renal": 0,
    }


@pytest.mark.parametrize("offset", [0, 2])
def test_rolling_sofa_rejects_duplicates_and_gaps_in_hour_labels(offset):
    with pytest.raises(ValueError, match="consecutive hourly"):
        score_sofa_hours("p", "s", [SofaHour(ANCHOR, {}), SofaHour(ANCHOR + offset * HOUR, {})])


def test_sepsis3_scores_pre_icu_history_but_reports_only_eligible_icu_hours():
    hours = [SofaHour(ANCHOR - HOUR, {"platelets": 19}), SofaHour(ANCHOR, {})]
    suspicion = ANCHOR + 48 * HOUR
    result = evaluate_sepsis3(
        "p", "s", hours, [InfectionEpisode(True, suspicion, suspicion, suspicion)],
        first_icu_hour=ANCHOR,
    )
    assert result.reports == {"sepsis3_onset": ANCHOR}
    assert result.assumptions == {"baseline_sofa": 0}


@pytest.mark.parametrize(
    "measurements, flag, relative_suspicion",
    [
        ({"platelets": 120}, True, 0),
        ({"platelets": 19}, False, 0),
        ({"platelets": 19}, None, 0),
        ({"platelets": 19}, True, 49),
        ({"platelets": 19}, True, -25),
    ],
)
def test_sepsis3_keeps_unqualified_stays_with_unknown_onset(measurements, flag, relative_suspicion):
    time = ANCHOR + relative_suspicion * HOUR
    result = evaluate_sepsis3(
        "p", "s", [SofaHour(ANCHOR, measurements)], [InfectionEpisode(flag, time, time, time)],
        first_icu_hour=ANCHOR,
    )
    assert result.reports == {"sepsis3_onset": None}
