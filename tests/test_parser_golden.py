"""Golden parse tree tests for rules/core/ and syntax error tests for rules/invalid/syntax/."""
import difflib
from pathlib import Path

import pytest

pytest.importorskip(
    "engine.generated.MiniCQLParser",
    reason="parser not generated yet: run scripts/gen_parser.sh",
)

from engine.errors import parse_text, parse_with_parser  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
CORE_DIR = REPO_ROOT / "rules" / "core"
GOLDEN_DIR = REPO_ROOT / "tests" / "golden"
INVALID_SYNTAX_DIR = REPO_ROOT / "rules" / "invalid" / "syntax"

CORE_FILES = sorted(CORE_DIR.glob("*.cql"))

# Each invalid file puts an explanatory comment on line 1 and the faulty rule on line 2.
# For unclosed_paren.cql, the newline is skipped by WS, so the missing ')' is detected
# at <EOF> on line 3.
EXPECTED_INVALID_LINES = {
    "at_least_empty_list.cql": 2,
    "at_least_missing_k.cql": 2,
    "chained_comparison.cql": 2,
    "define_missing_colon.cql": 2,
    "double_relop.cql": 2,
    "unclosed_paren.cql": 2,
}


def test_every_core_file_has_golden_tree():
    core_stems = {p.stem for p in CORE_FILES}
    golden_stems = {p.stem for p in GOLDEN_DIR.glob("*.tree")}
    assert core_stems, "rules/core/ must contain at least one .cql program"
    assert core_stems == golden_stems, (
        f"Mismatch between rules/core/ and tests/golden/: "
        f"missing golden={core_stems - golden_stems}, extra golden={golden_stems - core_stems}"
    )


@pytest.mark.parametrize("cql_path", CORE_FILES, ids=lambda p: p.stem)
def test_golden_parse_tree(cql_path: Path):
    source = cql_path.read_text(encoding="utf-8")
    tree, parser, errors = parse_with_parser(source)
    assert errors == [], f"Expected no parse errors in {cql_path.name}, got: {errors}"

    actual = tree.toStringTree(recog=parser).strip()
    golden_path = GOLDEN_DIR / f"{cql_path.stem}.tree"
    expected = golden_path.read_text(encoding="utf-8").strip()

    if actual != expected:
        diff = "\n".join(
            difflib.unified_diff(
                expected.splitlines(),
                actual.splitlines(),
                fromfile=f"expected ({golden_path.name})",
                tofile=f"actual ({cql_path.name})",
                lineterm="",
            )
        )
        pytest.fail(f"Parse tree mismatch for {cql_path.name}:\n{diff}")


def test_all_invalid_syntax_files_are_listed():
    actual_files = {p.name for p in INVALID_SYNTAX_DIR.glob("*.cql")}
    assert actual_files == set(EXPECTED_INVALID_LINES), (
        f"Mismatch in rules/invalid/syntax/: actual={actual_files}, expected={set(EXPECTED_INVALID_LINES)}"
    )


@pytest.mark.parametrize(
    "filename,expected_line",
    sorted(EXPECTED_INVALID_LINES.items()),
    ids=lambda x: x if isinstance(x, str) else f"line{x}",
)
def test_invalid_syntax_fails_in_syntax_phase(filename: str, expected_line: int):
    cql_path = INVALID_SYNTAX_DIR / filename
    _, errors = parse_text(cql_path.read_text(encoding="utf-8"))

    syntax_errors = [e for e in errors if e.phase == "syntax"]
    lexical_errors = [e for e in errors if e.phase == "lexical"]

    assert not lexical_errors, f"Expected syntax-only errors in {filename}, got lexical: {lexical_errors}"
    assert syntax_errors, f"Expected at least one syntax error in {filename}, got none"
    assert any(e.line == expected_line for e in syntax_errors), (
        f"Expected a syntax error on line {expected_line} in {filename}, got: {syntax_errors}"
    )
