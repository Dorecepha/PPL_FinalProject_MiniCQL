from dataclasses import fields, is_dataclass
from pathlib import Path

import pytest
from hypothesis import given, strategies as st

from engine import Input, Stay, check, evaluate, parse


pytest.importorskip("engine.generated.MiniCQLParser")
CORE = Path(__file__).resolve().parents[1] / "rules" / "core"
BOOLEANS = ("a", "b", "c")
ATOMS = st.sampled_from((*BOOLEANS, "x >= 2", "x < 0", "true", "false"))
EXPRESSIONS = st.recursive(
    ATOMS,
    lambda child: st.one_of(
        child.map(lambda value: f"not ({value})"),
        st.tuples(child, st.sampled_from(("and", "or")), child).map(
            lambda item: f"({item[0]}) {item[1]} ({item[2]})"
        ),
        st.lists(child, min_size=2, max_size=4).map(
            lambda items: f"at least 2 of ({', '.join(items)})"
        ),
    ),
    max_leaves=12,
)


def _shape(value):
    if is_dataclass(value):
        return type(value), tuple(
            _shape(getattr(value, field.name)) for field in fields(value) if field.name != "location"
        )
    if isinstance(value, tuple):
        return tuple(map(_shape, value))
    return value


def _roundtrip(source):
    from engine.formatter import format_program

    program, diagnostics = parse(source)
    assert diagnostics == []
    formatted = format_program(program)
    reparsed, diagnostics = parse(formatted)
    assert diagnostics == []
    assert _shape(program) == _shape(reparsed)
    assert format_program(reparsed) == formatted
    return reparsed


@pytest.mark.parametrize("path", sorted(CORE.glob("*.cql")), ids=lambda path: path.stem)
def test_corpus_roundtrips(path):
    _roundtrip(path.read_text(encoding="utf-8"))


def test_long_flat_chain_roundtrips_without_extra_nesting():
    expression = " and ".join(["true"] * 75)
    _roundtrip(f"define result: {expression}\nreport result")


def test_formatter_keeps_grouping_on_the_right_of_same_precedence_operators():
    _roundtrip("define result: a and (b and c) default (a default b)\nreport result")


@given(
    expression=EXPRESSIONS,
    a=st.booleans(), b=st.booleans(), c=st.booleans(), x=st.integers(-4, 4),
    missing=st.sets(st.sampled_from((*BOOLEANS, "x"))),
)
def test_generated_programs_roundtrip_and_known_results_survive_refinement(expression, a, b, c, x, missing):
    ast = _roundtrip(f"define result: {expression}\nreport result")
    program, diagnostics = check(ast, {**dict.fromkeys(BOOLEANS, Input("bool")), "x": Input("num")})
    # Only errors matter here: a generated "a and a" earns a redundancy warning (decision 0031).
    assert [d for d in diagnostics if d.severity == "error"] == []
    known = {"a": a, "b": b, "c": c, "x": x}
    partial = {name: value for name, value in known.items() if name not in missing}
    first, refined = evaluate(program, [Stay("p", "partial", partial), Stay("p", "refined", known)])
    if first.reports["result"] is not None:
        assert first.reports == refined.reports
