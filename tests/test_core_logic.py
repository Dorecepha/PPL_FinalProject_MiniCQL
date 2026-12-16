"""Evaluator checks for comparisons and thresholds."""

from decimal import Decimal
from itertools import product

import pytest

from engine.logic import at_least, compare


VALUES = (True, False, None)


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
