"""Compare two MiniCQL Boolean reports on a shared cohort, or run one rule on a cohort."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from pprint import pformat

from app.cohorts import ONSET, Cohort, SNAPSHOT, TIMED
from engine import check, evaluate, parse
from engine.ast import Name
from engine.checker import CheckedProgram
from engine.evaluator import OnsetEvidence, ReportValue, Scalar, WindowBoundError, WindowEvidence
from engine.errors import parse_with_parser
from engine.parser import build_ast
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
    assumptions: tuple[tuple[str, Scalar], ...] = ()
    boolean_definitions: tuple[str, ...] = ()
    report_kinds: tuple[tuple[str, str], ...] = ()
    header: str = ""  # "SIRS · version 1 · research · Bone 1992", from the rule header


@dataclass(frozen=True, slots=True)
class Inspection:
    tokens: str
    tree: str | None = None
    ast: str | None = None
    diagnostics: tuple[Notice, ...] = ()
    dependencies: str | None = None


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
    if cohort.timed:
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


def inspect_rule(source: str) -> Inspection:
    """Expose parser artifacts for the submitted rule without evaluating it."""
    source = source.replace("\r\n", "\n").replace("\r", "\n")
    if len(source) > MAX_RULE_LENGTH:
        return Inspection("", diagnostics=(_length_error(),))
    try:
        tree, parser, diagnostics = parse_with_parser(source)
        tokens = "\n".join(
            f"{token.line}:{token.column} {parser.symbolicNames[token.type]} {token.text!r}"
            for token in parser.getTokenStream().tokens if token.type > 0
        )
        if diagnostics:
            notices = tuple(Notice(d.phase, "error", d.message, d.line, d.column) for d in diagnostics)
            return Inspection(tokens, diagnostics=notices)
        ast = build_ast(tree)
        return Inspection(
            tokens, tree.toStringTree(recog=parser), pformat(ast, width=100), dependencies=_dependencies(ast),
        )
    except RecursionError:
        return Inspection("", diagnostics=(Notice("workbench", "error", "This rule is too deeply nested."),))


def _names_in(node) -> list[str]:
    """Every name an AST node refers to, in source order."""
    if isinstance(node, Name):
        return [node.text]
    if isinstance(node, (tuple, list)):
        return [name for item in node for name in _names_in(item)]
    if hasattr(node, "__dataclass_fields__"):
        skip = {"location", "name"}
        return [name for field in node.__dataclass_fields__ if field not in skip
                for name in _names_in(getattr(node, field))]
    return []


def _dependencies(ast) -> str:
    """List what each definition uses and what uses it, so no dependency stays hidden."""
    statements = [(item.name.text, item.expression) for item in ast.definitions]
    statements += [(item.name.text, (item.predicate, item.order, item.window)) for item in ast.onsets]
    defined = {name for name, _ in statements} | {item.name.text for item in ast.assumptions}
    uses = {name: list(dict.fromkeys(_names_in(body))) for name, body in statements}
    used_by: dict[str, list[str]] = {}
    for name, names in uses.items():
        for used in names:
            used_by.setdefault(used, []).append(name)
    reported = {item.text for item in ast.reports}
    lines = []
    for name, names in uses.items():
        inputs = [item for item in names if item not in defined]
        rules = [item for item in names if item in defined]
        parts = []
        if rules:
            parts.append("uses " + ", ".join(rules))
        if inputs:
            parts.append("reads " + ", ".join(inputs))
        users = used_by.get(name, [])
        parts.append("used by " + ", ".join(users) if users else ("reported" if name in reported else "used by nothing"))
        lines.append(f"{name}: " + " · ".join(parts))
    return "\n".join(lines)


def _length_error() -> Notice:
    return Notice("workbench", "error", f"Keep each rule within {MAX_RULE_LENGTH:,} characters.")


def _compile(
    source: str, cohort: Cohort, *, single_boolean: bool = True,
) -> tuple[Rule, CheckedProgram | None]:
    source = source.replace("\r\n", "\n").replace("\r", "\n")
    if len(source) > MAX_RULE_LENGTH:
        return Rule(source, None, (_length_error(),)), None

    try:
        ast, errors = parse(source)
        if ast is None:
            notices = tuple(Notice(d.phase, "error", d.message, d.line, d.column) for d in errors)
            return Rule(source, None, notices), None

        program, diagnostics = check(ast, cohort.schema, boolean_reports=single_boolean)
        notices = tuple(Notice(d.phase, d.severity, d.message, d.line, d.column) for d in diagnostics)
    except RecursionError:
        notice = Notice("workbench", "error", "This rule is too deeply nested.")
        return Rule(source, None, (notice,)), None

    if program is None:
        return Rule(source, None, notices), None
    if single_boolean and len(program.reports) != 1:
        notice = Notice("workbench", "error", "Each rule must declare exactly one Boolean report.")
        return Rule(source, None, (*notices, notice)), None
    if not program.reports:
        notice = Notice("workbench", "error", "Add a report statement naming what the rule outputs.")
        return Rule(source, None, (*notices, notice)), None
    assumptions = tuple((item.name.text, item.value.value) for item in program.assumptions)
    onsets = {onset.name.text for onset in program.onsets}
    kinds = tuple(
        (name.text, "time" if name.text in onsets else
         "bool" if name.text in program.boolean_definitions else "num")
        for name in program.reports
    )
    return Rule(
        source, program.reports[0].text, notices, assumptions, program.boolean_definitions, kinds,
        header=_header_text(program.header),
    ), program


def _header_text(header) -> str:
    if header is None:
        return ""
    parts = [header.title]
    if header.version is not None:
        parts.append(f"version {header.version}")
    if header.status is not None:
        parts.append(header.status.text)
    if header.sources:
        parts.append("source: " + "; ".join(header.sources))
    return " · ".join(parts)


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
            runs.append(evaluate(program, cohort.stays, trace_windows=cohort.timed))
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


RUN_PRESETS = {
    SNAPSHOT.path: "sirs.cql", TIMED.path: "sirs_windowed.cql", "/mimic": "sirs_windowed.cql",
    ONSET.path: "sepsis3_mimic.cql", "/mimic-onset": "sepsis3_mimic.cql",
}


def run_preset(cohort: Cohort) -> str:
    return (_RULES_DIR / RUN_PRESETS[cohort.path]).read_text(encoding="utf-8").rstrip()


@dataclass(frozen=True, slots=True)
class RunRow:
    stay: str
    inputs: Mapping[str, Scalar]
    reports: Mapping[str, ReportValue]
    details: Mapping[str, Scalar]
    anchors: Mapping[str, datetime]
    series: Mapping[str, tuple[TimedValue, ...]]
    windows: tuple[WindowEvidence, ...]
    onsets: tuple[OnsetEvidence, ...]

    def category(self, kind: str) -> str:
        """Group a stay by its first report, as the stay filter shows it."""
        value = next(iter(self.reports.values()))
        if value is None:
            return "Unknown"
        if kind == "bool":
            return "Flagged" if value else "Not flagged"
        return "Onset found" if kind == "time" else "Known"


@dataclass(frozen=True, slots=True)
class Run:
    rule: Rule
    rows: tuple[RunRow, ...]
    cohort: Cohort = SNAPSHOT

    @property
    def counts(self) -> dict[str, int]:
        if not self.rows:
            return {}
        _, kind = self.rule.report_kinds[0]
        labels = {"bool": ("Flagged", "Not flagged"), "time": ("Onset found",), "num": ("Known",)}[kind]
        counts = dict.fromkeys((*labels, "Unknown"), 0)
        for row in self.rows:
            counts[row.category(kind)] += 1
        return counts


def run(source: str, *, cohort: Cohort = SNAPSHOT) -> Run:
    """Evaluate one rule with any number of Boolean, numeric or onset reports."""
    rule, program = _compile(source, cohort, single_boolean=False)
    if program is None:
        return Run(rule, (), cohort)
    try:
        results = evaluate(program, cohort.stays, trace_windows=cohort.timed, trace_onsets=cohort.onset)
    except WindowBoundError as error:
        notice = Notice("evaluation", "error", str(error), error.location.line, error.location.column)
        return Run(Rule(rule.source, rule.report, (*rule.diagnostics, notice)), (), cohort)
    except RecursionError:
        notice = Notice("workbench", "error", "This rule is too deeply nested to evaluate.")
        return Run(Rule(rule.source, rule.report, (*rule.diagnostics, notice)), (), cohort)
    rows = tuple(
        RunRow(
            stay.stay, dict(stay.values), result.reports, result.sub_rules, dict(stay.anchors),
            {name: tuple(points) for name, points in stay.series.items()}, result.windows, result.onsets,
        )
        for stay, result in zip(cohort.stays, results, strict=True)
    )
    return Run(rule, rows, cohort)
