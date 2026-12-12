"""Z3 checks of the scalar information order in semantics Rule 11."""

import operator

import pytest
from z3 import Bools, If, Ints, Not, Or, Reals, Solver, sat, unsat


FALSE, UNKNOWN, TRUE = 0, 1, 2


def refines(before, after):
    return Or(before == UNKNOWN, before == after)


@pytest.mark.parametrize("operation", ["and", "or", "not"])
def test_kleene_connectives_preserve_refinement(operation):
    left, right, new_left, new_right = Ints("left right new_left new_right")
    operators = {
        "and": lambda a, b: If(a <= b, a, b),
        "or": lambda a, b: If(a >= b, a, b),
        "not": lambda a, b: TRUE - a,
    }
    evaluate = operators[operation]
    solver = Solver()
    for value in (left, right, new_left, new_right):
        solver.add(FALSE <= value, value <= TRUE)
    solver.add(refines(left, new_left), refines(right, new_right))
    solver.add(Not(refines(evaluate(left, right), evaluate(new_left, new_right))))
    assert solver.check() == unsat


@pytest.mark.parametrize(
    "relation", [operator.lt, operator.le, operator.eq, operator.ne, operator.ge, operator.gt]
)
def test_comparisons_preserve_refinement(relation):
    left, right, new_left, new_right = Reals("left right new_left new_right")
    left_known, right_known = Bools("left_known right_known")
    new_left_known, new_right_known = Bools("new_left_known new_right_known")

    solver = Solver()
    solver.add(Or(Not(left_known), new_left_known & (left == new_left)))
    solver.add(Or(Not(right_known), new_right_known & (right == new_right)))
    before = If(left_known & right_known, If(relation(left, right), TRUE, FALSE), UNKNOWN)
    after = If(
        new_left_known & new_right_known, If(relation(new_left, new_right), TRUE, FALSE), UNKNOWN
    )
    solver.add(Not(refines(before, after)))
    assert solver.check() == unsat


def test_threshold_preserves_refinement_for_arbitrary_cardinality():
    size, k, true_count, unknown_count, filled_true, filled_false = Ints(
        "size k true_count unknown_count filled_true filled_false"
    )

    def threshold(known_true, unknown):
        return If(known_true >= k, TRUE, If(known_true + unknown < k, FALSE, UNKNOWN))

    solver = Solver()
    solver.add(size >= 1, k >= 0, k <= size)
    solver.add(true_count >= 0, unknown_count >= 0, true_count + unknown_count <= size)
    solver.add(filled_true >= 0, filled_false >= 0, filled_true + filled_false <= unknown_count)
    before = threshold(true_count, unknown_count)
    after = threshold(true_count + filled_true, unknown_count - filled_true - filled_false)
    solver.add(Not(refines(before, after)))
    assert solver.check() == unsat


@pytest.mark.parametrize(
    "operation,before_result,after_result",
    [("is missing", TRUE, FALSE), ("default false", FALSE, TRUE)],
)
def test_missingness_and_default_have_refinement_counterexamples(
    operation, before_result, after_result
):
    before, after = Ints("before after")
    if operation == "is missing":
        evaluate = lambda value: If(value == UNKNOWN, TRUE, FALSE)
    else:
        evaluate = lambda value: If(value == UNKNOWN, FALSE, value)

    solver = Solver()
    solver.add(before == UNKNOWN, after == TRUE)
    solver.add(refines(before, after), Not(refines(evaluate(before), evaluate(after))))
    assert solver.check() == sat
    witness = solver.model()
    assert witness.eval(evaluate(before)).as_long() == before_result
    assert witness.eval(evaluate(after)).as_long() == after_result
