"""Compare two MiniCQL Boolean reports on a small synthetic snapshot cohort."""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from engine import Input, Stay, check, evaluate, parse
from engine.checker import CheckedProgram
from engine.evaluator import Scalar


_RULES_DIR = Path(__file__).resolve().parents[1] / "rules" / "core"
SCHEMA = {
    "temp": Input("num", "°C"), "hr": Input("num", "beats/min"),
    "resp": Input("num", "breaths/min"), "paco2": Input("num", "mmHg"),
    "wbc": Input("num", "10³/µL"), "bands": Input("num", "%"),
    "sbp": Input("num", "mmHg"), "gcs": Input("num"),
}
MAX_RULE_LENGTH = 4_000

_FIXTURE_VALUES = (
    (39, 105, 24, 40, 8, 2, 95, 15),
    (39, 105, 18, 40, 8, 2, 110, 15),
    (37, 85, 22, 40, 8, 2, 95, 15),
    (37, 85, 18, 40, 8, 2, 110, 15),
    (37, 85, 24, 40, None, 2, 95, 15),
    (None, None, None, None, None, None, None, None),
)
_COHORT = tuple(
    Stay(f"patient-{index:02}", f"stay-{index:02}", dict(zip(SCHEMA, values, strict=True)))
    for index, values in enumerate(_FIXTURE_VALUES, 1)
)


@dataclass(frozen=True, slots=True)
class Notice:
    phase: str
    severity: str
    message: str
    line: int | None = None
    column: int | None = None


@dataclass(frozen=True, slots=True)
class Rule:
    source: str
    report: str | None
    diagnostics: tuple[Notice, ...]


@dataclass(frozen=True, slots=True)
class ComparisonRow:
    stay: str
    inputs: Mapping[str, Scalar]
    a: Scalar
    b: Scalar
    a_details: Mapping[str, Scalar]
    b_details: Mapping[str, Scalar]

    @property
    def category(self) -> str:
        return _BUCKETS.get((self.a, self.b), "Unknown")


@dataclass(frozen=True, slots=True)
class Comparison:
    a: Rule
    b: Rule
    counts: dict[str, int]
    rows: tuple[ComparisonRow, ...]


def presets() -> tuple[str, str]:
    sirs, qsofa = (
        (_RULES_DIR / name).read_text(encoding="utf-8").rstrip()
        for name in ("sirs.cql", "qsofa_consensus.cql")
    )
    return sirs, qsofa


def _compile(source: str) -> tuple[Rule, CheckedProgram | None]:
    source = source.replace("\r\n", "\n").replace("\r", "\n")
    if len(source) > MAX_RULE_LENGTH:
        notice = Notice("workbench", "error", f"Keep each rule within {MAX_RULE_LENGTH:,} characters.")
        return Rule(source, None, (notice,)), None

    try:
        ast, errors = parse(source)
        if ast is None:
            notices = tuple(Notice(d.phase, "error", d.message, d.line, d.column) for d in errors)
            return Rule(source, None, notices), None

        program, diagnostics = check(ast, SCHEMA, boolean_reports=True)
        notices = tuple(Notice(d.phase, d.severity, d.message, d.line, d.column) for d in diagnostics)
    except RecursionError:
        notice = Notice("workbench", "error", "This rule is too deeply nested.")
        return Rule(source, None, (notice,)), None

    if program is None:
        return Rule(source, None, notices), None
    if len(program.reports) != 1:
        notice = Notice("workbench", "error", "Each rule must declare exactly one Boolean report.")
        return Rule(source, None, (*notices, notice)), None
    return Rule(source, program.reports[0].text, notices), program


_BUCKETS = {
    (True, True): "Both flag", (True, False): "Only A",
    (False, True): "Only B", (False, False): "Neither",
}


def compare(a_source: str, b_source: str) -> Comparison:
    a, a_program = _compile(a_source)
    b, b_program = _compile(b_source)
    if a_program is None or b_program is None:
        return Comparison(a, b, {}, ())

    runs = []
    for rule, program in ((a, a_program), (b, b_program)):
        try:
            runs.append(evaluate(program, _COHORT))
        except RecursionError:
            notice = Notice("workbench", "error", "This rule is too deeply nested to evaluate.")
            failed = Rule(rule.source, rule.report, (*rule.diagnostics, notice))
            return Comparison(failed, b, {}, ()) if rule is a else Comparison(a, failed, {}, ())

    counts = dict.fromkeys((*_BUCKETS.values(), "Unknown"), 0)
    rows = []
    for stay, a_result, b_result in zip(_COHORT, *runs, strict=True):
        a_flag, = a_result.reports.values()
        b_flag, = b_result.reports.values()
        row = ComparisonRow(
            stay.stay, dict(stay.values), a_flag, b_flag, a_result.sub_rules, b_result.sub_rules,
        )
        counts[row.category] += 1
        rows.append(row)
    return Comparison(a, b, counts, tuple(rows))
