import sys
from pathlib import Path
import pytest
from antlr4 import InputStream
from antlr4.error.ErrorListener import ErrorListener

ROOT = Path(__file__).resolve().parents[1]
GEN_DIR = ROOT / "engine" / "generated"
if str(GEN_DIR) not in sys.path:
    sys.path.insert(0, str(GEN_DIR))

from MiniCQLLexer import MiniCQLLexer  # noqa: E402


class CollectingErrorListener(ErrorListener):
    def __init__(self):
        super().__init__()
        self.errors = []

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
        self.errors.append((line, column, msg))


def lex_tokens(text: str):
    lexer = MiniCQLLexer(InputStream(text))
    collector = CollectingErrorListener()
    lexer.removeErrorListeners()
    lexer.addErrorListener(collector)

    tokens = []
    while True:
        tok = lexer.nextToken()
        if tok.type == -1:  # Token.EOF
            break
        tokens.append((lexer.symbolicNames[tok.type], tok.text, tok.line, tok.column))
    return tokens, collector.errors


def token_names(text: str):
    tokens, _ = lex_tokens(text)
    return [name for name, _, _, _ in tokens]


@pytest.mark.parametrize(
    "text,expected_type",
    [
        ("define", "DEFINE"),
        ("report", "REPORT"),
        ("and", "AND"),
        ("or", "OR"),
        ("not", "NOT"),
        ("at", "AT"),
        ("least", "LEAST"),
        ("at least", ["AT", "LEAST"]),
        ("of", "OF"),
        ("is", "IS"),
        ("missing", "MISSING"),
    ],
)
def test_single_keywords(text, expected_type):
    expected = [expected_type] if isinstance(expected_type, str) else expected_type
    assert token_names(text) == expected


def test_comparison_operators_compact_and_spaced():
    assert token_names("a>=1") == ["ID", "GE", "NUM"]
    assert token_names("a>1") == ["ID", "GT", "NUM"]
    assert token_names("a<=2") == ["ID", "LE", "NUM"]
    assert token_names("a<2") == ["ID", "LT", "NUM"]
    assert token_names("a > = 1") == ["ID", "GT", "EQ", "NUM"]
    assert token_names("a < = 2") == ["ID", "LT", "EQ", "NUM"]


def test_numbers_and_decimal_edge_cases():
    assert token_names("12") == ["NUM"]
    assert token_names("12.5") == ["NUM"]
    assert token_names("0.5") == ["NUM"]

    # Hành vi thực tế với "12.": "12" là NUM, còn "." không khớp rule nào nên gây lỗi lexer
    toks_trailing_dot, errs_trailing_dot = lex_tokens("12.")
    assert [(n, t) for n, t, _, _ in toks_trailing_dot] == [("NUM", "12")]
    assert len(errs_trailing_dot) >= 1

    # Hành vi thực tế với ".5": "." lỗi lexer trước, sau đó "5" là NUM
    toks_leading_dot, errs_leading_dot = lex_tokens(".5")
    assert [(n, t) for n, t, _, _ in toks_leading_dot] == [("NUM", "5")]
    assert len(errs_leading_dot) >= 1


def test_identifiers_and_keyword_prefixes():
    for ident in ["hr", "paco2", "altered_mentation", "orange", "notable", "define_x", "atleast"]:
        tokens, errors = lex_tokens(ident)
        assert errors == []
        assert [(n, t) for n, t, _, _ in tokens] == [("ID", ident)]


def test_at_least_with_extra_whitespace_and_newline():
    assert token_names("at   least") == ["AT", "LEAST"]
    assert token_names("at\nleast") == ["AT", "LEAST"]
    # "still AT LEAST" hiện tại cho ID("still"), ID("AT"), ID("LEAST") vì từ khóa viết thường
    assert token_names("still AT LEAST") == ["ID", "ID", "ID"]


def test_comments_and_whitespace_skipped():
    src = "  // comment line\n\t define   // inline comment\r\n  hr  "
    assert token_names(src) == ["DEFINE", "ID"]


def test_invalid_characters_report_line_and_column():
    _, errs_at = lex_tokens("hr @ paco2")
    assert len(errs_at) >= 1
    line_at, col_at, _ = errs_at[0]
    assert line_at == 1 and col_at == 3

    _, errs_hash = lex_tokens("define x\n#")
    assert len(errs_hash) >= 1
    line_hash, col_hash, _ = errs_hash[0]
    assert line_hash == 2 and col_hash == 0


def test_realistic_rule_line():
    assert token_names("define FastBreath: resp > 20 or paco2 < 32") == [
        "DEFINE",
        "ID",
        "COLON",
        "ID",
        "GT",
        "NUM",
        "OR",
        "ID",
        "LT",
        "NUM",
    ]