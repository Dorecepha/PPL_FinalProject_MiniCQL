"""Property P1: Kleene three-valued logic conformance against HL7 CQL 2.0.0.

Specification: HL7 CQL 2.0.0 Reference, Appendix B (Logical Operators),
Tables 9-A (and), 9-B (not), and 9-C (or):
https://cql.hl7.org/R2/09-b-cqlreference.html#logical-operators

All 21 expected results come from the specification.
"""
import pytest

from engine.logic import logical_and, logical_not, logical_or

T, F, U = True, False, None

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
    ids=[f"{a!r}_and_{b!r}" for a, b, _ in AND_CASES],
)
def test_p1_and(a, b, expected):
    assert logical_and(a, b) is expected


@pytest.mark.parametrize(
    "a,b,expected",
    OR_CASES,
    ids=[f"{a!r}_or_{b!r}" for a, b, _ in OR_CASES],
)
def test_p1_or(a, b, expected):
    assert logical_or(a, b) is expected


@pytest.mark.parametrize(
    "a,expected",
    NOT_CASES,
    ids=[f"not_{a!r}" for a, _ in NOT_CASES],
)
def test_p1_not(a, expected):
    assert logical_not(a) is expected
