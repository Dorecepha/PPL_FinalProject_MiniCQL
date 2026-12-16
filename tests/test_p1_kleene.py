"""Property P1: Kleene three-valued logic conformance against HL7 CQL 2.0.0.

Specification: HL7 CQL 2.0.0 Reference, Appendix B (Logical Operators),
Tables 9-A (and), 9-B (not), and 9-C (or):
https://cql.hl7.org/09-b-cqlreference.html

All 21 cases (9 and + 9 or + 3 not) are listed explicitly from the spec,
not computed. This module skips cleanly until `engine.logic` is implemented.
"""
import pytest

pytest.importorskip(
    "engine.logic",
    reason="engine.logic not implemented yet (waiting for evaluator)",
)

from engine.logic import TV, and3, not3, or3  # noqa: E402

T, F, U = TV.T, TV.F, TV.U

# 9 cases for Kleene conjunction (HL7 CQL 2.0.0, Table 9-A)
AND_CASES = [
    (T, T, T),
    (T, F, F),
    (T, U, U),
    (F, T, F),
    (F, F, F),
    (F, U, F),
    (U, T, U),
    (U, F, F),
    (U, U, U),
]

# 9 cases for Kleene disjunction (HL7 CQL 2.0.0, Table 9-C)
OR_CASES = [
    (T, T, T),
    (T, F, T),
    (T, U, T),
    (F, T, T),
    (F, F, F),
    (F, U, U),
    (U, T, T),
    (U, F, U),
    (U, U, U),
]

# 3 cases for Kleene negation (HL7 CQL 2.0.0, Table 9-B)
NOT_CASES = [
    (T, F),
    (F, T),
    (U, U),
]


@pytest.mark.parametrize(
    "a,b,expected",
    AND_CASES,
    ids=[f"{a.name}_and_{b.name}" for a, b, _ in AND_CASES],
)
def test_p1_and3(a, b, expected):
    assert and3(a, b) == expected


@pytest.mark.parametrize(
    "a,b,expected",
    OR_CASES,
    ids=[f"{a.name}_or_{b.name}" for a, b, _ in OR_CASES],
)
def test_p1_or3(a, b, expected):
    assert or3(a, b) == expected


@pytest.mark.parametrize(
    "a,expected",
    NOT_CASES,
    ids=[f"not_{a.name}" for a, _ in NOT_CASES],
)
def test_p1_not3(a, expected):
    assert not3(a) == expected