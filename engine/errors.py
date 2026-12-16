"""Collect lexical and syntax errors with line, column, message, and phase."""
from typing import NamedTuple

from antlr4 import CommonTokenStream, InputStream
from antlr4.error.ErrorListener import ErrorListener

from engine.generated.MiniCQLLexer import MiniCQLLexer
from engine.generated.MiniCQLParser import MiniCQLParser


class ParseError(NamedTuple):
    line: int
    column: int
    message: str
    phase: str  # "lexical" or "syntax"


class CollectingErrorListener(ErrorListener):
    """Records ANTLR errors instead of printing them to stderr."""

    def __init__(self, phase: str, errors: list[ParseError]):
        super().__init__()
        self.phase = phase
        self.errors = errors

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
        self.errors.append(ParseError(line, column, msg, self.phase))


def parse_with_parser(text: str):
    """Parse MiniCQL source and return (tree, parser, errors)."""
    errors: list[ParseError] = []

    lexer = MiniCQLLexer(InputStream(text))
    lexer.removeErrorListeners()
    lexer.addErrorListener(CollectingErrorListener("lexical", errors))

    stream = CommonTokenStream(lexer)
    parser = MiniCQLParser(stream)
    parser.removeErrorListeners()
    parser.addErrorListener(CollectingErrorListener("syntax", errors))

    tree = parser.program()
    return tree, parser, errors


def parse_text(text: str):
    """Parse MiniCQL source and return (tree, errors)."""
    tree, _, errors = parse_with_parser(text)
    return tree, errors