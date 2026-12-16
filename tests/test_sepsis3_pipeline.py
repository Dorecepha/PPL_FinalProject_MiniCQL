from datetime import datetime, timedelta

import pytest

pytest.importorskip("engine.generated.MiniCQLParser")

from engine.sepsis3 import SofaHour, score_sofa_hours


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
