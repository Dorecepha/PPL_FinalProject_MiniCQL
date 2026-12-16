"""Machine check for grammar ambiguity on the MiniCQL core corpus (Stage 4, step 5).

LIMITATION (stated honestly):
Running ANTLR's LL_EXACT_AMBIG_DETECTION over `rules/core/` only provides
empirical evidence that no program in this finite corpus has two parse trees.
It is NOT a formal proof that the grammar is unambiguous for every possible
input string (general CFG ambiguity is undecidable).
"""
import importlib
import shutil
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

import pytest

pytest.importorskip(
    "engine.generated.MiniCQLParser",
    reason="parser not generated yet: run scripts/gen_parser.sh",
)

from antlr4 import CommonTokenStream, InputStream  # noqa: E402
from antlr4.atn.PredictionMode import PredictionMode  # noqa: E402
from antlr4.error.ErrorListener import ErrorListener  # noqa: E402

from engine.generated.MiniCQLLexer import MiniCQLLexer  # noqa: E402
from engine.generated.MiniCQLParser import MiniCQLParser  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
CORE_DIR = REPO_ROOT / "rules" / "core"
FIXTURE_GRAMMAR = REPO_ROOT / "tests" / "fixtures" / "AmbiguousFixture.g4"

CORE_FILES = sorted(CORE_DIR.glob("*.cql"))


class AmbiguityRecord(NamedTuple):
    rule_index: int
    rule_name: str
    input_text: str


class AmbiguityRecorder(ErrorListener):
    """Records every reportAmbiguity callback with rule index and input text."""

    def __init__(self):
        super().__init__()
        self.ambiguities: list[AmbiguityRecord] = []

    def reportAmbiguity(
        self, recognizer, dfa, startIndex, stopIndex, exact, ambigAlts, configs
    ):
        rule_index = dfa.atnStartState.ruleIndex
        rule_name = (
            recognizer.ruleNames[rule_index]
            if 0 <= rule_index < len(recognizer.ruleNames)
            else f"rule_{rule_index}"
        )
        stream = recognizer.getTokenStream()
        tokens = stream.tokens[startIndex : stopIndex + 1]
        input_text = " ".join(t.text for t in tokens if t.text is not None)
        self.ambiguities.append(AmbiguityRecord(rule_index, rule_name, input_text))


def check_ambiguity(lexer_cls, parser_cls, start_rule: str, text: str):
    """Parse `text` in LL_EXACT_AMBIG_DETECTION mode and return (ambiguities, syntax_errors)."""
    recorder = AmbiguityRecorder()
    lexer = lexer_cls(InputStream(text))
    stream = CommonTokenStream(lexer)
    parser = parser_cls(stream)
    parser.removeErrorListeners()
    parser.addErrorListener(recorder)
    parser._interp.predictionMode = PredictionMode.LL_EXACT_AMBIG_DETECTION

    getattr(parser, start_rule)()
    return recorder.ambiguities, parser.getNumberOfSyntaxErrors()


@pytest.mark.parametrize("cql_path", CORE_FILES, ids=lambda p: p.stem)
def test_core_program_has_no_ambiguity(cql_path: Path):
    source = cql_path.read_text(encoding="utf-8")
    ambiguities, syntax_errors = check_ambiguity(
        MiniCQLLexer, MiniCQLParser, "program", source
    )
    assert syntax_errors == 0, f"Unexpected syntax errors in {cql_path.name}"
    assert ambiguities == [], (
        f"Ambiguity detected in {cql_path.name}: {ambiguities}"
    )


def test_ambiguity_check_fires_on_ambiguous_fixture(tmp_path: Path):
    """Positive control: prove our detector actually fires on a known ambiguous grammar."""
    antlr4_cmd = shutil.which("antlr4")
    assert antlr4_cmd is not None, (
        "antlr4 CLI not found on PATH; install requirements.txt (antlr4-tools)"
    )

    subprocess.run(
        [
            antlr4_cmd,
            "-v",
            "4.9.2",
            "-Dlanguage=Python3",
            "-no-listener",
            "-no-visitor",
            "-o",
            str(tmp_path),
            FIXTURE_GRAMMAR.name,
        ],
        cwd=FIXTURE_GRAMMAR.parent,
        check=True,
        capture_output=True,
        text=True,
    )

    sys.path.insert(0, str(tmp_path))
    try:
        for mod_name in ("AmbiguousFixtureLexer", "AmbiguousFixtureParser"):
            sys.modules.pop(mod_name, None)
        lexer_mod = importlib.import_module("AmbiguousFixtureLexer")
        parser_mod = importlib.import_module("AmbiguousFixtureParser")

        # Classic dangling-else: `else d` can bind to the inner `if b` or outer `if a`.
        ambiguous_input = "if a then if b then c else d"
        ambiguities, syntax_errors = check_ambiguity(
            lexer_mod.AmbiguousFixtureLexer,
            parser_mod.AmbiguousFixtureParser,
            "prog",
            ambiguous_input,
        )
    finally:
        sys.path.remove(str(tmp_path))
        for mod_name in ("AmbiguousFixtureLexer", "AmbiguousFixtureParser"):
            sys.modules.pop(mod_name, None)

    assert syntax_errors == 0, "Fixture input must be syntactically valid"
    assert ambiguities, (
        "Expected ambiguity detector to fire on dangling-else fixture, but it stayed silent"
    )
    assert any(a.rule_name == "stmt" for a in ambiguities), (
        f"Expected ambiguity in rule 'stmt', got: {ambiguities}"
    )