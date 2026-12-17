"""Compare two MiniCQL Boolean reports on a synthetic cohort."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from app.cohorts import Cohort, SNAPSHOT, TIMED
from engine import check, evaluate, parse
from engine.checker import CheckedProgram
from engine.evaluator import Scalar, WindowBoundError, WindowEvidence
from engine.windows import TimedValue


_RULES_DIR = Path(__file__).resolve().parents[1] / "rules" / "core"
MAX_RULE_LENGTH = 4_000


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
    anchors: Mapping[str, datetime]
    series: Mapping[str, tuple[TimedValue, ...]]
    a_windows: tuple[WindowEvidence, ...]
    b_windows: tuple[WindowEvidence, ...]

    @property
    def category(self) -> str:
        return _BUCKETS.get((self.a, self.b), "Unknown")


@dataclass(frozen=True, slots=True)
class Comparison:
    a: Rule
    b: Rule
    counts: dict[str, int]
    rows: tuple[ComparisonRow, ...]
    cohort: Cohort = SNAPSHOT


def presets(cohort: Cohort = SNAPSHOT) -> tuple[str, str]:
    if cohort is TIMED:
        windowed = (_RULES_DIR / "sirs_windowed.cql").read_text(encoding="utf-8").rstrip()
        _, _, definitions = windowed.partition("\n")
        shorter = (
            definitions.replace("+ 24 hours]", "+ 12 hours]")
            .replace("define SIRS:", "define SIRS_12h:")
            .replace("report SIRS", "report SIRS_12h")
        )
        return windowed, "// Comparison preset with 12 hours after ICU admission.\n" + shorter
    sirs, qsofa = (
        (_RULES_DIR / name).read_text(encoding="utf-8").rstrip()
        for name in ("sirs.cql", "qsofa_consensus.cql")
    )
    return sirs, qsofa


def _compile(source: str, cohort: Cohort) -> tuple[Rule, CheckedProgram | None]:
    source = source.replace("\r\n", "\n").replace("\r", "\n")
    if len(source) > MAX_RULE_LENGTH:
        notice = Notice("workbench", "error", f"Keep each rule within {MAX_RULE_LENGTH:,} characters.")
        return Rule(source, None, (notice,)), None

    try:
        ast, errors = parse(source)
        if ast is None:
            notices = tuple(Notice(d.phase, "error", d.message, d.line, d.column) for d in errors)
            return Rule(source, None, notices), None

        program, diagnostics = check(ast, cohort.schema, boolean_reports=True)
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


def compare(a_source: str, b_source: str, *, cohort: Cohort = SNAPSHOT) -> Comparison:
    a, a_program = _compile(a_source, cohort)
    b, b_program = _compile(b_source, cohort)
    if a_program is None or b_program is None:
        return Comparison(a, b, {}, (), cohort)

    runs = []
    for rule, program in ((a, a_program), (b, b_program)):
        try:
            runs.append(evaluate(program, cohort.stays, trace_windows=cohort is TIMED))
        except WindowBoundError as error:
            notice = Notice("evaluation", "error", str(error), error.location.line, error.location.column)
        except RecursionError:
            notice = Notice("workbench", "error", "This rule is too deeply nested to evaluate.")
        else:
            continue
        failed = Rule(rule.source, rule.report, (*rule.diagnostics, notice))
        return Comparison(failed, b, {}, (), cohort) if rule is a else Comparison(a, failed, {}, (), cohort)

    counts = dict.fromkeys((*_BUCKETS.values(), "Unknown"), 0)
    rows = []
    for stay, a_result, b_result in zip(cohort.stays, *runs, strict=True):
        a_flag, = a_result.reports.values()
        b_flag, = b_result.reports.values()
        row = ComparisonRow(
            stay.stay, dict(stay.values), a_flag, b_flag, a_result.sub_rules, b_result.sub_rules,
            dict(stay.anchors), {name: tuple(points) for name, points in stay.series.items()},
            a_result.windows, b_result.windows,
        )
        counts[row.category] += 1
        rows.append(row)
    return Comparison(a, b, counts, tuple(rows), cohort)
