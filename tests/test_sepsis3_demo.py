from datetime import datetime, timedelta

import pytest

from evidence.differential.check_sepsis3_demo import compare_onsets


TIME = datetime(2026, 1, 1, 12)


def test_compare_onsets_checks_positive_and_negative_stays():
    report = compare_onsets({"a", "b"}, [("a", TIME), ("b", None)], [("a", TIME)])
    assert report.matches
    assert report.compared_stays == 2
    assert report.reference_onsets == 1


def test_compare_onsets_distinguishes_presence_time_and_coverage_differences():
    report = compare_onsets(
        {"a", "b", "c", "d"},
        [("a", TIME + timedelta(hours=1)), ("b", None), ("c", TIME), ("extra", None)],
        [("a", TIME), ("b", TIME)],
    )
    assert not report.matches
    assert report.missing_stays == ("d",)
    assert report.extra_stays == ("extra",)
    assert report.missing_onsets == ("b",)
    assert report.extra_onsets == ("c",)
    assert report.onset_time_mismatches == ("a",)


def test_compare_onsets_rejects_duplicate_reference_rows():
    with pytest.raises(ValueError, match="duplicate reference stay"):
        compare_onsets({"a"}, [("a", TIME)], [("a", TIME), ("a", TIME)])
