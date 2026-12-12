"""Scalar MiniCQL operators for checked operands."""

import operator
from collections.abc import Sequence
from decimal import Decimal


# A typed operand's unknown value is represented by None.
Truth = bool | None
Number = Decimal | int | None

_COMPARISONS = {
    "<": operator.lt,
    "<=": operator.le,
    "=": operator.eq,
    "!=": operator.ne,
    ">=": operator.ge,
    ">": operator.gt,
}


def compare(relation: str, left: Number, right: Number) -> Truth:
    """Rule 2. Compare checked numbers with compatible units."""
    operation = _COMPARISONS[relation]
    if left is None or right is None:
        return None
    return operation(left, right)


def logical_and(left: Truth, right: Truth) -> Truth:
    """Rule 3. Strong Kleene conjunction."""
    if left is False or right is False:
        return False
    if left is None or right is None:
        return None
    return True


def logical_or(left: Truth, right: Truth) -> Truth:
    """Rule 3. Strong Kleene disjunction."""
    if left is True or right is True:
        return True
    if left is None or right is None:
        return None
    return False


def logical_not(value: Truth) -> Truth:
    """Rule 3. Strong Kleene negation."""
    return None if value is None else not value


def at_least(k: int, values: Sequence[Truth]) -> Truth:
    """Rule 4. Evaluate an inclusive threshold over Boolean operands."""
    if type(k) is not int or not values or not 0 <= k <= len(values):
        raise ValueError(
            "threshold requires a nonempty list and an integer k between 0 and its length"
        )

    true_count = values.count(True)
    unknown_count = values.count(None)
    if true_count >= k:
        return True
    if true_count + unknown_count < k:
        return False
    return None
