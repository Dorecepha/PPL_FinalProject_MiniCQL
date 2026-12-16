import pytest

from engine import StayResult
from evidence.differential.check_sirs_demo import classify_default, compare_sirs


def _result(stay, *, breath=None, blood=True):
    return StayResult(
        "p", stay, {"Fever": None, "FastHeart": False, "FastBreath": breath, "BadWBC": blood},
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


def test_default_differences_are_explained_by_partial_components_and_missing_votes():
    default = StayResult("p", "a", {"SIRS": None}, {
        "Fever": False, "FastHeart": True, "FastBreath": None, "BadWBC": False,
    })
    mimic = StayResult("p", "a", {
        "SIRS": False, "Fever": False, "FastHeart": True, "FastBreath": False, "BadWBC": False,
    }, {})
    report = classify_default([default], [mimic])
    assert report.different_stays == 1
    assert report.hc1_unknown_flags == 1
    assert report.hc2_partial_components == 1
    assert report.unexplained_stays == 0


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
