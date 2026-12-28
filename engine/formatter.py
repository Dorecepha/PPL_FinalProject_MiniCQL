"""Render a parsed MiniCQL program as canonical source."""

from engine.ast import (
    Aggregate, BandScore, Binary, BooleanLiteral, Default, Expr, MissingTest, Name, Negation,
    NumberLiteral, NumericReduction, OnsetWindow, Program, ScoreBand, Threshold, TimeBound,
)


def _bound(bound: TimeBound) -> str:
    offset = bound.offset.value
    if not offset:
        return bound.anchor.text
    sign = "-" if offset < 0 else "+"
    return f"{bound.anchor.text} {sign} {offset.copy_abs():f} hours"


def _interval(lower: str, upper: str, include_start: bool, include_end: bool) -> str:
    return f"{'[' if include_start else '('}{lower}, {upper}{']' if include_end else ')'}"


def _window(window: Aggregate | OnsetWindow) -> str:
    return _interval(_bound(window.start), _bound(window.end), window.include_start, window.include_end)


def _infix(operator: str, left: Expr, right: Expr, precedence: int, minimum: int) -> str:
    text = f"{_expression(left, precedence)} {operator} {_expression(right, precedence + 1)}"
    return f"({text})" if precedence < minimum else text


def _expression(expr: Expr, minimum: int = 0) -> str:
    match expr:
        case Name():
            return expr.text
        case NumberLiteral():
            return f"{expr.value:f}" + (f" {_quote(expr.unit, chr(39))}" if expr.unit else "")
        case BooleanLiteral():
            return "true" if expr.value else "false"
        case Binary():
            precedence = {"or": 2, "and": 3}.get(expr.operator, 5)
            return _infix(expr.operator, expr.left, expr.right, precedence, minimum)
        case Negation():
            text = f"not {_expression(expr.operand, 4)}"
            return f"({text})" if minimum > 4 else text
        case Default():
            return _infix("default", expr.value, expr.fallback, 1, minimum)
        case Threshold():
            operands = ", ".join(map(_expression, expr.operands))
            return f"at least {_expression(expr.count)} of ({operands})"
        case MissingTest():
            return f"{expr.operand.text} is {'not ' if expr.negated else ''}missing"
        case Aggregate():
            return f"{expr.operator} {expr.series.text} within {_window(expr)}"
        case NumericReduction():
            return f"{expr.operator} of ({', '.join(map(_expression, expr.operands))})"
    raise TypeError(f"cannot format expression {type(expr).__name__}")


def _band(band: ScoreBand) -> str:
    lower = "-inf" if band.lower is None else f"{band.lower:f}"
    upper = "+inf" if band.upper is None else f"{band.upper:f}"
    interval = _interval(lower, upper, band.include_lower, band.include_upper)
    return f"    {interval} -> {_expression(band.points)}"


def _quote(text: str, preferred: str = '"') -> str:
    quote = preferred if preferred not in text else ("'" if preferred == '"' else '"')
    return f"{quote}{text}{quote}"


def _header(header) -> str:
    line = f"rule {_quote(header.title)}"
    if header.version is not None:
        line += f" version {_quote(header.version)}"
    if header.status is not None:
        line += f" status {header.status.text}"
    return line + "".join(f" source {_quote(source)}" for source in header.sources)


def _example(example) -> str:
    label = f" {_quote(example.label)}" if example.label is not None else ""
    bindings = ", ".join(f"{name.text} = {_expression(value)}" for name, value in example.bindings)
    expected = "unknown" if example.expected is None else _expression(example.expected)
    return f"example{label}: {bindings + ' ' if bindings else ''}expect {example.target.text} = {expected}"


def format_program(program: Program) -> str:
    """Print the AST without original comments, whitespace, or source locations."""
    lines = [_header(program.header)] if program.header is not None else []
    lines += [
        f"assume {item.name.text} = {_expression(item.value)}"
        for item in program.assumptions
    ]
    for item in program.definitions:
        expr = item.expression
        if isinstance(expr, BandScore):
            lines.append(f"score {item.name.text} from {_expression(expr.operand)}:")
            lines.extend(map(_band, expr.bands))
        else:
            lines.append(f"define {item.name.text}: {_expression(expr)}")
    for item in program.onsets:
        line = f"onset {item.name.text}: earliest time when {_expression(item.predicate)}"
        if item.window is not None:
            line += f" at {item.window.time.text} within {_window(item.window)}"
        line += f" ordered by {', '.join(key.text for key in item.order)}"
        if item.output_time.text != item.order[0].text:
            line += f" return {item.output_time.text}"
        lines.append(line)
    if program.reports:
        lines.append(f"report {', '.join(item.text for item in program.reports)}")
    lines.extend(map(_example, program.examples))
    return "\n".join(lines) + "\n"
