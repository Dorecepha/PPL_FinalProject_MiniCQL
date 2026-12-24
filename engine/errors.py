"""Collect lexical and syntax errors with line, column, message, and phase.

Raw ANTLR messages are rewritten for rule authors: token names become plain
words, a likely keyword typo gets a suggestion, and an error caused by a line
that ends too early is reported at the end of that line. Only the first
syntax error is kept, because later ones usually follow from it (decision 0031).
"""
import re
from difflib import get_close_matches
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


KEYWORDS = (
    "define", "report", "score", "assume", "onset", "earliest", "time", "when", "at", "within",
    "ordered", "by", "return", "from", "and", "or", "not", "default", "is", "missing", "least",
    "of", "min", "max", "sum", "hours", "true", "false", "rule", "version", "status", "source",
    "example", "expect", "unknown",
)
_STATEMENTS = {"'define'", "'report'", "'score'", "'assume'", "'onset'", "'example'"}
_WORDS = {"<EOF>": "the end of the rule", "NUM": "a number", "ID": "a name"}


def _plain(item: str) -> str:
    return _WORDS.get(item, item)


_RELOPS = {"<", ">", "<=", ">=", "=", "!="}


def _expected(raw: str) -> str:
    items = re.findall(r"'[^']*'|[^,{}\s]+", raw)
    if _STATEMENTS <= set(items):
        return "a new statement (define, report, score, assume, onset or example)"
    if "NUM" in items and "ID" in items:
        return "a condition" if "'not'" in items else "a number or a name"
    words = [_plain(item) for item in items]
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + " or " + words[-1]


def _shown(text: str) -> str:
    return "the end of the rule" if text == "<EOF>" else f"'{text}'"


def friendly_syntax_message(msg: str, offending_text: str | None) -> str:
    """Turn an ANTLR parser message into one a rule author can act on."""
    if match := re.match(r"(?:mismatched|extraneous) input '(.*)' expecting (.+)$", msg, re.S):
        found, wanted = match.groups()
        if found in _RELOPS and _expected(wanted).startswith("a new statement"):
            return "comparisons cannot be chained; join two comparisons with 'and'"
        message = f"unexpected {_shown(found)}; expected {_expected(wanted)}"
    elif match := re.match(r"missing (.+) at '(.*)'$", msg, re.S):
        message = f"missing {_plain(match.group(1))} before {_shown(match.group(2))}"
    elif match := re.match(r"no viable alternative at input '(.*)'$", msg, re.S):
        message = f"cannot read {_shown(match.group(1).split()[-1] if match.group(1).split() else match.group(1))} here"
    else:
        message = msg
    word = offending_text or ""
    if word.isidentifier() and word not in KEYWORDS:
        suggestion = get_close_matches(word.lower(), KEYWORDS, n=1, cutoff=0.75)
        if suggestion:
            message += f"; did you mean '{suggestion[0]}'?"
    return message


class CollectingErrorListener(ErrorListener):
    """Records ANTLR errors instead of printing them to stderr."""

    def __init__(self, phase: str, errors: list[ParseError]):
        super().__init__()
        self.phase = phase
        self.errors = errors

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
        if self.phase == "lexical":
            match = re.match(r"token recognition error at: '(.*)'$", msg, re.S)
            text = match.group(1) if match else msg
            self.errors.append(ParseError(line, column, f"unexpected character {text!r}", self.phase))
            return
        if self.errors:
            return  # later errors usually cascade from the first lexical or syntax error
        message = friendly_syntax_message(msg, getattr(offendingSymbol, "text", None))
        previous = _previous_token(recognizer, offendingSymbol)
        if previous is not None and previous.line < line:
            # The real problem is that the previous line stopped early.
            lines = previous.text.split("\n")
            end_column = previous.column + len(lines[0])
            if match := re.search(r"; expected (.+)$", message):
                place = "rule" if getattr(offendingSymbol, "text", "") == "<EOF>" else "line"
                message = f"this {place} ends too early; expected {match.group(1)}"
            line, column = previous.line, end_column
        self.errors.append(ParseError(line, column, message, self.phase))


def _previous_token(recognizer, token):
    index = getattr(token, "tokenIndex", -1)
    if index is None or index <= 0:
        return None
    stream = recognizer.getInputStream()
    for position in range(index - 1, -1, -1):
        candidate = stream.get(position)
        if candidate.channel == 0:
            return candidate
    return None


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