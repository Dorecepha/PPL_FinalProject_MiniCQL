"""Checks that the generated parser loads and parses one core program.

This proves the ANTLR tool and runtime versions match. It is skipped (not failed)
locally until you run scripts/gen_parser.sh; CI always generates first.
"""
import pytest

generated = pytest.importorskip(
    "engine.generated.MiniCQLParser",
    reason="parser not generated yet: run scripts/gen_parser.sh",
)

from antlr4 import CommonTokenStream, InputStream  # noqa: E402
from antlr4.error.ErrorListener import ErrorListener  # noqa: E402

from engine.generated.MiniCQLLexer import MiniCQLLexer  # noqa: E402
from engine.generated.MiniCQLParser import MiniCQLParser  # noqa: E402


class Collect(ErrorListener):
    def __init__(self):
        self.errors = []

    def syntaxError(self, recognizer, offending, line, column, msg, e):
        self.errors.append((line, column, msg))


def parse(text):
    errors = Collect()
    lexer = MiniCQLLexer(InputStream(text))
    lexer.removeErrorListeners()
    lexer.addErrorListener(errors)
    parser = MiniCQLParser(CommonTokenStream(lexer))
    parser.removeErrorListeners()
    parser.addErrorListener(errors)
    tree = parser.program()
    return tree, parser, errors.errors


def test_core_program_parses():
    _, _, errors = parse("define fever: temp > 38 or temp < 36\nreport fever\n")
    assert errors == []


def test_and_binds_tighter_than_or():
    tree, parser, errors = parse("define x: a and b or c")
    assert errors == []
    expr = tree.statement(0).define().expr()
    # top node is an OR whose left side is the (a and b) group
    assert expr.OR() is not None
    assert expr.expr(0).getText() == "aandb"


def test_chained_comparison_is_a_syntax_error():
    _, _, errors = parse("define x: a < b < c")
    assert errors, "a < b < c must not parse"
