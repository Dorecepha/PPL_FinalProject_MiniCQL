"""Evaluator checks for semantics rules 2 to 4."""

from decimal import Decimal
from itertools import product

import pytest

from engine.logic import at_least, compare, logical_and, logical_not, logical_or


# P1. HL7 CQL 2.0.0 Appendix B, tables 9-A through 9-C.
VALUES = (True, False, None)
AND = (
    (True, False, None),
    (False, False, False),
    (None, False, None),
)
OR = (
    (True, True, True),
    (True, False, None),
    (True, None, None),
)


@pytest.mark.parametrize("row,column", tuple(product(range(3), repeat=2)))
def test_cql_binary_truth_tables(row, column):
    left, right = VALUES[row], VALUES[column]
    assert logical_and(left, right) is AND[row][column]
    assert logical_or(left, right) is OR[row][column]


@pytest.mark.parametrize("value,expected", tuple(zip(VALUES, (False, True, None))))
def test_cql_negation_table(value, expected):
    assert logical_not(value) is expected


@pytest.mark.parametrize(
    "relation,lower,equal,higher",
    [
        ("<", True, False, False),
        ("<=", True, True, False),
        ("=", False, True, False),
        ("!=", True, False, True),
        (">=", False, True, True),
        (">", False, False, True),
    ],
)
def test_comparison_at_decimal_boundary(relation, lower, equal, higher):
    threshold = Decimal("1.20")
    assert compare(relation, Decimal("1.19"), threshold) is lower
    assert compare(relation, Decimal("1.2"), threshold) is equal
    assert compare(relation, Decimal("1.21"), threshold) is higher
    assert compare(relation, None, threshold) is None
    assert compare(relation, threshold, None) is None
    assert compare(relation, None, None) is None


def test_threshold_matches_all_completions():
    for size in range(1, 5):
        for values in product(VALUES, repeat=size):
            choices = [(False, True) if value is None else (value,) for value in values]
            for k in range(size + 1):
                results = {sum(completed) >= k for completed in product(*choices)}
                expected = results.pop() if len(results) == 1 else None
                assert at_least(k, values) is expected


@pytest.mark.parametrize(
    "k,values",
    [(-1, (True,)), (2, (True,)), (0, ()), (1.5, (True, True)), (True, (True,))],
)
def test_threshold_rejects_invalid_cardinality(k, values):
    with pytest.raises(ValueError):
        at_least(k, values)
