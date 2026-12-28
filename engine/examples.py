"""Run the expected-outcome examples written inside a rule.

An example sets some inputs, leaves the rest missing, and states what one
definition should give: true, false, a number or unknown. The checker runs
every example after a successful check and reports each mismatch as an error,
so a rule cannot drift from the outcomes its author wrote down (decision 0032).
"""

from engine.ast import BooleanLiteral


def _show(value) -> str:
    if value is None:
        return "unknown"
    if isinstance(value, bool):
        return "true" if value else "false"
    return f"{value:f}" if hasattr(value, "is_finite") else str(value)


def failing_examples(program) -> list[tuple[int, int, str]]:
    from engine.evaluator import Stay, evaluate

    failures = []
    for index, example in enumerate(program.examples, start=1):
        values = {name.text: value.value for name, value in example.bindings}
        result, = evaluate(program, [Stay("example", str(index), values)])
        actual = result.sub_rules.get(example.target.text)
        expected = example.expected
        wanted = None if expected is None else expected.value
        if isinstance(expected, BooleanLiteral) or expected is None:
            matches = actual is wanted
        else:
            matches = actual is not None and not isinstance(actual, bool) and actual == wanted
        if not matches:
            label = f"example {example.label!r}" if example.label else f"the example on line {example.location.line}"
            failures.append((
                example.location.line, example.location.column,
                f"{label} expects {example.target.text} = {_show(wanted)}, but the rule gives {_show(actual)}",
            ))
    return failures
