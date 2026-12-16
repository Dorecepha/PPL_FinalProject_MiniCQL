import pytest

from engine import StayResult
from evidence.differential.check_sirs_demo import classify_default, compare_sirs


def _result(stay, *, breath=None, blood=True, flag=False):
    return StayResult(
        "p", stay, {
            "SIRS": flag, "Fever": None, "FastHeart": False, "FastBreath": breath, "BadWBC": blood,
        },
        {"FeverForScore": False, "HeartForScore": False,
         "BreathForScore": breath is True, "WBCForScore": blood},
    )


def test_differential_tracks_missing_stays_and_preserves_null_component_distinctions():
    reference = [
        ("a", 1, None, 0, None, 1),
        ("b", 1, None, 0, 0, 1),
        ("missing", 0, None, None, None, None),
    ]
    report = compare_sirs([_result("a"), _result("b"), _result("extra")], reference)
    assert report.compared == 2
    assert report.missing_stays == ("missing",)
    assert report.extra_stays == ("extra",)
    assert report.mismatched_stays == 1
    assert report.field_mismatches == {"sirs": 0, "temp_score": 0, "heart_rate_score": 0,
                                      "resp_score": 1, "wbc_score": 0}
    assert not report.matches


def test_differential_rejects_duplicate_reference_stay():
    reference = [("a", 1, None, 0, None, 1), ("a", 1, None, 0, None, 1)]
    with pytest.raises(ValueError, match="duplicate reference stay"):
        compare_sirs([_result("a")], reference)


def test_differential_detects_flag_disagreement_even_when_scores_match():
    report = compare_sirs([_result("a", flag=True)], [("a", 1, None, 0, None, 1)])
    assert report.flag_mismatches == 1
    assert report.mismatched_stays == 1
    assert not report.matches


def test_default_differences_are_explained_by_partial_components_and_missing_votes():
    default = StayResult("p", "a", {"SIRS": None}, {
        "Fever": False, "FastHeart": True, "FastBreath": None, "BadWBC": False,
        "RespMax": 18, "PaCO2Min": None,
    })
    mimic = StayResult("p", "a", {
        "SIRS": False, "Fever": False, "FastHeart": True, "FastBreath": False, "BadWBC": False,
    }, {"RespMax": 18, "PaCO2Min": None})
    report = classify_default([default], [mimic])
    assert report.different_stays == 1
    assert report.hc1_unknown_flags == 1
    assert report.hc2_partial_components == 1
    assert report.unexplained_stays == 0


@pytest.mark.parametrize("resp,paco2", [(None, None), (18, 40)])
def test_default_classification_requires_exactly_one_observed_component_input(resp, paco2):
    default = StayResult("p", "a", {"SIRS": False}, {
        "Fever": False, "FastHeart": False, "FastBreath": None, "BadWBC": False,
        "RespMax": resp, "PaCO2Min": paco2,
    })
    mimic = StayResult("p", "a", {
        "SIRS": False, "Fever": False, "FastHeart": False, "FastBreath": False, "BadWBC": False,
    }, {"RespMax": resp, "PaCO2Min": paco2})
    report = classify_default([default], [mimic])
    assert report.hc2_partial_components == 0
    assert report.unexplained_stays == 1


def test_default_classification_requires_enough_unknown_votes_to_change_the_flag():
    components = {"Fever": False, "FastHeart": False, "FastBreath": False, "BadWBC": None}
    default = StayResult("p", "a", {"SIRS": None}, components)
    mimic = StayResult("p", "a", {"SIRS": False, **components}, {})
    report = classify_default([default], [mimic])
    assert report.hc1_unknown_flags == 0
    assert report.unexplained_stays == 1


def test_default_classification_detects_changed_extrema_before_attribution():
    default = StayResult("p", "a", {"SIRS": None}, {
        "Fever": False, "FastHeart": True, "FastBreath": None, "BadWBC": False,
        "RespMax": 18, "PaCO2Min": None,
    })
    mimic = StayResult("p", "a", {
        "SIRS": False, "Fever": False, "FastHeart": True, "FastBreath": False, "BadWBC": False,
    }, {"RespMax": 18, "PaCO2Min": 40})
    report = classify_default([default], [mimic])
    assert report.hc1_unknown_flags == report.hc2_partial_components == 0
    assert report.unexplained_stays == 1


def test_default_classification_keeps_known_result_changes_unexplained():
    default = StayResult("p", "a", {"SIRS": True}, {
        "Fever": False, "FastHeart": True, "FastBreath": True, "BadWBC": False,
    })
    mimic = StayResult("p", "a", {
        "SIRS": False, "Fever": False, "FastHeart": True, "FastBreath": False, "BadWBC": False,
    }, {})
    report = classify_default([default], [mimic])
    assert report.different_stays == 1
    assert report.hc1_unknown_flags == report.hc2_partial_components == 0
    assert report.unexplained_stays == 1
