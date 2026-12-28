"""Serve the local MiniCQL workbench with the Python standard library."""

import argparse
from datetime import datetime
from functools import partial
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs

from app.cohorts import (
    COHORTS, ONSET, RUN_COHORTS, SNAPSHOT, TIMED, Cohort, _at, mimic_cohort, mimic_onset_cohort,
)
from app.workbench import (
    MAX_RULE_LENGTH, Comparison, ComparisonRow, Inspection, Rule, Run, RunRow, compare, inspect_rule,
    presets, run, run_preset,
)
from engine.evaluator import OnsetEvidence, ReportValue, Scalar, WindowEvidence
from engine.windows import TimedValue, _comparison_time


_ASSETS = Path(__file__).resolve().parent
_MAX_FORM_BYTES = 100_000


def _value(value: Scalar) -> str:
    if value is None:
        return "Unknown"
    if type(value) is bool:
        return "True" if value else "False"
    return str(value)


def _notices(rule: Rule, side: str) -> str:
    lines = []
    for item in rule.diagnostics:
        location = f" · line {item.line}, column {item.column}" if item.line is not None else ""
        label = f"{item.phase} {item.severity}{location}"
        lines.append(
            f'<li class="{item.severity}"><strong>{escape(label)}</strong><br>'
            f'{escape(item.message)}</li>'
        )
    return f'<ul id="{side}-diagnostics" class="notices">{"".join(lines)}</ul>' if lines else ""


def _run_errors(result: Comparison, *, inspecting: bool = False) -> str:
    links = []
    for side, rule in (("a", result.a), ("b", result.b)):
        for item in rule.diagnostics:
            if item.severity != "error":
                continue
            location = ""
            position = ""
            if item.line is not None and item.column is not None:
                location = f" · line {item.line}, column {item.column}"
                position = f' data-line="{item.line}" data-column="{item.column}"'
            links.append(
                f'<li><a href="#{side}"{position}>Rule {side.upper()} · '
                f'{escape(item.phase)} error{location}</a></li>'
            )
    if not links:
        return ""
    title = "Inspection diagnostics" if inspecting else "Comparison blocked"
    return (
        '<div class="run-errors" id="run-errors" tabindex="-1" aria-labelledby="run-error-title" role="group">'
        f'<h2 id="run-error-title">{title}</h2>'
        f'<ul>{"".join(links)}</ul></div>'
    )


def _outcome(value: Scalar) -> str:
    label = "Unknown" if value is None else "Flagged" if value else "Not flagged"
    return f'<span class="flag {_value(value).lower()}">{label}</span>'


def _input_value(name: str, value: Scalar, cohort: Cohort) -> str:
    if value is None:
        return '<span class="missing">Missing</span>'
    unit = cohort.schema[name].unit
    return escape(f"{_value(value)} {unit}" if unit else _value(value))


def _timestamp(value: datetime) -> str:
    precision = "microseconds" if value.microsecond else "seconds" if value.second else "minutes"
    text = value.isoformat(sep=" ", timespec=precision).removesuffix("+00:00")
    if value.utcoffset() is not None and not value.utcoffset():
        text += " UTC"
    return f'<time datetime="{value.isoformat()}">{text}</time>'


def _observations(name: str, points: tuple[TimedValue, ...], cohort: Cohort) -> str:
    if not points:
        return "No observations"
    items = "".join(
        f"<li>{_timestamp(time)} · {_input_value(name, value, cohort)}</li>"
        for time, value in points
    )
    return f'<ul class="observations">{items}</ul>'


def _stay_inputs(row: ComparisonRow, cohort: Cohort) -> str:
    if not cohort.timed:
        inputs = "".join(
            f"<div><dt><code>{escape(name)}</code></dt><dd>{_input_value(name, value, cohort)}</dd></div>"
            for name, value in row.inputs.items()
        )
        return f"<div><strong>Snapshot inputs</strong><dl>{inputs}</dl></div>"

    inputs = []
    for name, spec in cohort.schema.items():
        if spec.kind == "time":
            anchor = row.anchors.get(name)
            value = _timestamp(anchor) if anchor is not None else '<span class="missing">Missing</span>'
        else:
            value = _observations(name, row.series.get(name, ()), cohort)
        inputs.append(f"<div><dt><code>{escape(name)}</code></dt><dd>{value}</dd></div>")
    return f'<div class="timed-inputs"><strong>Timed inputs</strong><dl>{"".join(inputs)}</dl></div>'


def _windows(windows: tuple[WindowEvidence, ...], cohort: Cohort) -> str:
    if not windows:
        return ""
    items = []
    for evidence in windows:
        expr, window = evidence.aggregate, evidence.window
        series = expr.series.text
        value = _value(evidence.value) if evidence.value is None else _input_value(series, evidence.value, cohort)
        if evidence.points is None or window.start is None or window.end is None:
            selection = "<p>Window unknown</p>"
        else:
            left = "[" if window.include_start else "("
            right = "]" if window.include_end else ")"
            selection = (
                f'<p class="window-bounds">{left}{_timestamp(window.start)}, {_timestamp(window.end)}{right}</p>'
                f"{_observations(series, evidence.points, cohort)}"
            )
        items.append(
            f'<li><strong><code>{expr.operator} {escape(series)}</code> → {value}</strong>'
            f'<span class="window-location">Line {expr.location.line}, column {expr.location.column}</span>'
            f"{selection}</li>"
        )
    return (
        '<details class="window-evidence"><summary>Window selections</summary>'
        '<p>Brackets include an endpoint. Parentheses exclude it.</p>'
        f'<ol>{"".join(items)}</ol></details>'
    )


def _criterion_counts(result: Comparison) -> str:
    groups = []
    for label, rule, get_details in (
        ("Rule A", result.a, lambda row: row.a_details),
        ("Rule B", result.b, lambda row: row.b_details),
    ):
        rows = []
        for name in rule.boolean_definitions:
            values = [get_details(row)[name] for row in result.rows]
            cells = "".join(f"<td>{values.count(value)}</td>" for value in (True, False, None))
            rows.append(f'<tr><th scope="row"><code>{escape(name)}</code></th>{cells}</tr>')
        groups.append(
            f'<table><caption>{label}</caption><thead><tr><th scope="col">Criterion</th>'
            '<th scope="col">True</th><th scope="col">False</th><th scope="col">Unknown</th>'
            f'</tr></thead><tbody>{"".join(rows)}</tbody></table>'
        )
    return f'<details class="criterion-counts"><summary>Criterion counts</summary>{"".join(groups)}</details>'


def _results(result: Comparison) -> str:
    if not result.rows:
        return '<p class="empty">Comparison unavailable. Fix the rule errors and run again.</p>'

    cards = "".join(f"<div><dt>{label}</dt><dd>{count}</dd></div>"
                    for label, count in result.counts.items())
    options = "".join(
        f'<option value="{escape(label)}">{escape(label)} ({count})</option>'
        for label, count in result.counts.items() if count
    )
    rows = []
    for row in result.rows:
        stay = escape(row.stay)
        details = []
        for side, rule, entries, windows in (
            ("A", result.a, row.a_details, row.a_windows),
            ("B", result.b, row.b_details, row.b_windows),
        ):
            terms = "".join(
                f"<div><dt><code>{escape(name)}</code></dt><dd>{escape(_value(value))}</dd></div>"
                for name, value in entries.items()
            )
            assumptions = ""
            if rule.assumptions:
                names = "".join(
                    f"<div><dt><code>{escape(name)}</code></dt><dd>{escape(_value(value))}</dd></div>"
                    for name, value in rule.assumptions
                )
                assumptions = f"<strong>Declared assumptions</strong><dl>{names}</dl>"
            details.append(
                f"<div><strong>Rule {side} criteria</strong><dl>{terms}</dl>"
                f"{assumptions}{_windows(windows, result.cohort)}</div>"
            )
        rows.append(
            f'<tr id="{stay}"><th scope="row"><code>{stay}</code></th>'
            f'<td>{_outcome(row.a)}</td><td>{_outcome(row.b)}</td>'
            f'<td class="category">{escape(row.category)}</td>'
            f'<td><button class="evidence-toggle" type="button" aria-expanded="true" '
            f'aria-controls="evidence-{stay}" aria-label="Hide evidence for {stay}" hidden>Hide</button></td></tr>'
            f'<tr id="evidence-{stay}" class="evidence-row">'
            f'<td colspan="5"><div class="detail-grid" role="group" aria-label="Evidence for {stay}">'
            f'{_stay_inputs(row, result.cohort)}'
            f'{"".join(details)}</div></td></tr>'
        )
    return (
        f'<dl class="counts">{cards}</dl>'
        '<p class="count-note">Unknown includes stays where either report is unknown.</p>'
        f'{_criterion_counts(result)}'
        '<div id="stay-filter" hidden><label for="category-filter">Show stays</label>'
        '<select id="category-filter" aria-controls="stay-results">'
        f'<option value="">All stays ({len(result.rows)})</option>{options}</select>'
        '<span role="status"></span></div>'
        '<div class="table-wrap" role="region" aria-label="Per-stay comparison" tabindex="0">'
        f'<table id="stay-results"><thead><tr><th scope="col">Stay</th>'
        f'<th scope="col">A · <code>{escape(result.a.report)}</code></th>'
        f'<th scope="col">B · <code>{escape(result.b.report)}</code></th><th scope="col">Category</th>'
        f'<th scope="col">Evidence</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    )


def _inspection_output(inspection: Inspection) -> str:
    sections = (
        ("Tokens", inspection.tokens), ("Parse tree", inspection.tree), ("AST", inspection.ast),
        ("Dependencies", inspection.dependencies),
    )
    return "".join(
        f'<details class="inspection" open><summary>{title}</summary>'
        f'<pre>{escape(content)}</pre></details>'
        for title, content in sections if content is not None and content
    )


def render(
    result: Comparison, *, submitted: bool = False, cohorts=COHORTS,
    inspection: tuple[str, Inspection] | None = None,
) -> str:
    template = Template((_ASSETS / "index.html").read_text(encoding="utf-8"))
    input_kind = {"time": " · timestamp", "series": " · timed series"}
    schema = "".join(
        f'<li><code>{escape(name)}</code>'
        f'{input_kind.get(spec.kind, "")}'
        f'{f" · {escape(spec.unit)}" if spec.unit else ""}</li>'
        for name, spec in result.cohort.schema.items()
    )
    run_errors = _run_errors(result, inspecting=inspection is not None)
    if inspection is None:
        title = "Comparison results"
        output = _results(result)
    else:
        side, artifacts = inspection
        title = f"Language inspector · Rule {side.upper()}"
        output = _inspection_output(artifacts)
    return template.substitute(
        title_prefix="Error: " if run_errors else "",
        a_source=escape(result.a.source), b_source=escape(result.b.source),
        a_attrs=_editor_attributes(result.a, "a"), b_attrs=_editor_attributes(result.b, "b"),
        a_notices=_notices(result.a, "a"), b_notices=_notices(result.b, "b"),
        run_errors=run_errors, run_status="Comparison complete" if result.rows else "",
        results_focus=' tabindex="-1" data-run-target' if submitted and not run_errors else "",
        inspection_attrs=f' data-inspected-rule="{side}"' if inspection is not None else "",
        results=output, results_title=title, schema=schema, limit=MAX_RULE_LENGTH,
        cohort_path=result.cohort.path, cohort_description=escape(result.cohort.description),
        mode_links=_mode_links("compare"),
        cohort_links="".join(
            f'<a href="{cohort.path}"{" aria-current=page" if cohort is result.cohort else ""}>{cohort.name}</a>'
            for cohort in cohorts.values()
        ),
    )


def _mode_links(current: str) -> str:
    return "".join(
        f'<a href="{path}"{" aria-current=page" if mode == current else ""}>{label}</a>'
        for mode, path, label in (("compare", "/", "Compare two rules"), ("run", "/run", "Run one rule"))
    )


def run_path(cohort: Cohort) -> str:
    return "/run" + ("" if cohort.path == "/" else cohort.path)


def _report_value(value: ReportValue, kind: str) -> str:
    if kind == "bool" or value is None:
        return _outcome(value) if kind == "bool" else '<span class="flag unknown">Unknown</span>'
    if kind == "time":
        return _timestamp(value)
    return escape(_value(value))


_MAX_CANDIDATE_ROWS = 40
_SHOWN_QUALIFIED = 10


def _candidates(evidence: OnsetEvidence) -> str:
    onset = evidence.onset
    keys = [key.text for key in onset.order]
    if onset.window is not None and onset.window.time.text not in keys:
        keys.append(onset.window.time.text)
    indexed = list(enumerate(evidence.candidates))
    qualified = [(index, item) for index, item in indexed if item.eligible]
    note = f"{len(indexed)} candidates checked · {len(qualified)} qualified"
    if len(indexed) > _MAX_CANDIDATE_ROWS:
        # Show the winner first, then the next qualified candidates in the rule's own order.
        qualified.sort(key=lambda pair: pair[1].order)
        indexed = qualified[:_SHOWN_QUALIFIED]
        note += f" · showing the first {len(indexed)} qualified, in the rule's order"
    if not indexed:
        return f'<p class="candidate-note">{note}.</p>'
    value_names = list(indexed[0][1].values) + list(indexed[0][1].sub_rules)
    head = "".join(f'<th scope="col"><code>{escape(name)}</code></th>' for name in (*keys, *value_names))
    rows = []
    for index, item in indexed:
        times = "".join(
            f"<td>{_timestamp(item.anchors[key]) if item.anchors.get(key) is not None else _report_value(None, 'time')}</td>"
            for key in keys
        )
        values = {**item.values, **item.sub_rules}
        cells = "".join(f"<td>{escape(_value(values[name]))}</td>" for name in value_names)
        status = "Selected" if index == evidence.selected else "Qualified" if item.eligible else (
            "Outside window" if item.predicate is True else "Condition " + _value(item.predicate).lower()
        )
        marker = ' class="selected"' if index == evidence.selected else ""
        rows.append(f"<tr{marker}>{times}{cells}<td>{escape(status)}</td></tr>")
    return (
        f'<details class="onset-evidence" open><summary>Candidates for <code>{escape(onset.name.text)}</code></summary>'
        f'<p class="candidate-note">{note}.</p>'
        f'<div class="table-wrap"><table><thead><tr>{head}<th scope="col">Result</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div></details>'
    )


def _report_summary(result: Run) -> str:
    rows = []
    for name, kind in result.rule.report_kinds:
        values = [row.reports[name] for row in result.rows]
        unknown = values.count(None)
        if kind == "bool":
            detail = f"{values.count(True)} flagged · {values.count(False)} not flagged"
        elif kind == "time":
            detail = f"{len(values) - unknown} onsets found"
        else:
            known = [value for value in values if value is not None]
            span = f" · range {_value(min(known))} to {_value(max(known))}" if known else ""
            detail = f"{len(known)} known{span}"
        label = {"bool": "true/false", "time": "time", "num": "number"}[kind]
        rows.append(
            f'<tr><th scope="row"><code>{escape(name)}</code></th><td>{label}</td>'
            f"<td>{escape(detail)}</td><td>{unknown}</td></tr>"
        )
    return (
        '<details class="criterion-counts" open><summary>Report summary</summary><table>'
        '<thead><tr><th scope="col">Report</th><th scope="col">Kind</th><th scope="col">Known results</th>'
        f'<th scope="col">Unknown</th></tr></thead><tbody>{"".join(rows)}</tbody></table></details>'
    )


def _run_results(result: Run) -> str:
    if not result.rows:
        return '<p class="empty">Run unavailable. Fix the rule errors and run again.</p>'
    cards = "".join(f"<div><dt>{label}</dt><dd>{count}</dd></div>" for label, count in result.counts.items())
    options = "".join(
        f'<option value="{escape(label)}">{escape(label)} ({count})</option>'
        for label, count in result.counts.items() if count
    )
    first, first_kind = result.rule.report_kinds[0]
    heads = "".join(f'<th scope="col"><code>{escape(name)}</code></th>' for name, _ in result.rule.report_kinds)
    columns = len(result.rule.report_kinds) + 2
    rows = []
    for row in result.rows:
        stay = escape(row.stay)
        cells = []
        for position, (name, kind) in enumerate(result.rule.report_kinds):
            category = f' class="category" data-category="{escape(row.category(first_kind))}"' if position == 0 else ""
            cells.append(f"<td{category}>{_report_value(row.reports[name], kind)}</td>")
        assumptions = ""
        if result.rule.assumptions:
            names = "".join(
                f"<div><dt><code>{escape(name)}</code></dt><dd>{escape(_value(value))}</dd></div>"
                for name, value in result.rule.assumptions
            )
            assumptions = f"<strong>Declared assumptions</strong><dl>{names}</dl>"
        if result.cohort.onset:
            evidence = (
                f'<div class="onset-detail">{assumptions}'
                f'{"".join(_candidates(item) for item in row.onsets)}</div>'
            )
        else:
            terms = "".join(
                f"<div><dt><code>{escape(name)}</code></dt><dd>{escape(_value(value))}</dd></div>"
                for name, value in row.details.items()
            )
            evidence = (
                f"{_stay_inputs(row, result.cohort)}"
                f"<div><strong>Evaluated definitions</strong><dl>{terms}</dl>{assumptions}"
                f"{_windows(row.windows, result.cohort)}</div>"
            )
        rows.append(
            f'<tr id="{stay}"><th scope="row"><code>{stay}</code></th>{"".join(cells)}'
            f'<td><button class="evidence-toggle" type="button" aria-expanded="true" '
            f'aria-controls="evidence-{stay}" aria-label="Hide evidence for {stay}" hidden>Hide</button></td></tr>'
            f'<tr id="evidence-{stay}" class="evidence-row">'
            f'<td colspan="{columns}"><div class="detail-grid" role="group" aria-label="Evidence for {stay}">'
            f"{evidence}</div></td></tr>"
        )
    note = (
        "Each candidate pairs one SOFA check with one infection episode. A candidate qualifies when the "
        "condition is true and its time falls in the window. The first qualified candidate in "
        "<code>ordered by</code> order is reported."
        if result.cohort.onset else
        f"Counts group stays by the first report, <code>{escape(first)}</code>."
    )
    return (
        f'<dl class="counts">{cards}</dl><p class="count-note">{note}</p>'
        f"{_report_summary(result)}"
        '<div id="stay-filter" hidden><label for="category-filter">Show stays</label>'
        '<select id="category-filter" aria-controls="stay-results">'
        f'<option value="">All stays ({len(result.rows)})</option>{options}</select>'
        '<span role="status"></span></div>'
        '<div class="table-wrap" role="region" aria-label="Per-stay results" tabindex="0">'
        f'<table id="stay-results"><thead><tr><th scope="col">Stay</th>{heads}'
        f'<th scope="col">Evidence</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    )


_MODE_NOTES = {
    "/onset": "Edit the rule and run it again: change <code>assume baseline_sofa = 0</code> to 1, "
              "or the window's <code>- 48 hours</code> to <code>- 24 hours</code>, and watch the onsets move.",
    "/mimic-onset": "Sepsis-3 onsets for the MIMIC-IV demo. The preset reproduces the 62 reference onsets.",
}


def render_run(
    result: Run, *, submitted: bool = False, cohorts=RUN_COHORTS,
    inspection: Inspection | None = None,
) -> str:
    template = Template((_ASSETS / "run.html").read_text(encoding="utf-8"))
    input_kind = {"time": " · timestamp", "series": " · timed series", "bool": " · true/false"}
    schema = "".join(
        f'<li><code>{escape(name)}</code>'
        f'{input_kind.get(spec.kind, "")}'
        f'{f" · {escape(spec.unit)}" if spec.unit else ""}</li>'
        for name, spec in result.cohort.schema.items()
    )
    links = []
    for item in result.rule.diagnostics:
        if item.severity != "error":
            continue
        location = position = ""
        if item.line is not None and item.column is not None:
            location = f" · line {item.line}, column {item.column}"
            position = f' data-line="{item.line}" data-column="{item.column}"'
        links.append(f'<li><a href="#rule"{position}>Rule · {escape(item.phase)} error{location}</a></li>')
    run_errors = "" if not links else (
        '<div class="run-errors" id="run-errors" tabindex="-1" aria-labelledby="run-error-title" role="group">'
        f'<h2 id="run-error-title">{"Inspection diagnostics" if inspection is not None else "Run blocked"}</h2>'
        f'<ul>{"".join(links)}</ul></div>'
    )
    if inspection is None:
        title, output = "Run results", _run_results(result)
    else:
        title, output = "Language inspector · Rule", _inspection_output(inspection)
    path = run_path(result.cohort)
    return template.substitute(
        title_prefix="Error: " if run_errors else "",
        rule_source=escape(result.rule.source), rule_attrs=_editor_attributes(result.rule, "rule"),
        rule_notices=_notices(result.rule, "rule"), run_errors=run_errors,
        run_status="Run complete" if result.rows else "",
        results_focus=' tabindex="-1" data-run-target' if submitted and not run_errors else "",
        inspection_attrs=' data-inspected-rule="rule"' if inspection is not None else "",
        results=output, results_title=title, schema=schema, limit=MAX_RULE_LENGTH,
        run_path=path, cohort_description=escape(result.cohort.description),
        mode_note=(
            f'<strong class="rule-header">{escape(result.rule.header)}</strong><br>' if result.rule.header else ""
        ) + _MODE_NOTES.get(result.cohort.path, "Any report works here: true/false, a number or an onset time."),
        mode_links=_mode_links("run"),
        cohort_links="".join(
            f'<a href="{run_path(cohort)}"{" aria-current=page" if cohort is result.cohort else ""}>{cohort.name}</a>'
            for cohort in cohorts.values()
        ),
    )


def _checks_page() -> str:
    cases = (
        (SNAPSHOT, ((True, True), (True, False), (False, True), (False, False), (None, True), (None, None))),
        (TIMED, ((True, False), (True, True), (False, False), (None, None), (None, None))),
    )
    passed = 0
    total = 0
    rows = []
    for cohort, expected in cases:
        actual = {row.stay: (row.a, row.b) for row in compare(*presets(cohort), cohort=cohort).rows}
        for stay, wanted in zip(cohort.stays, expected, strict=True):
            observed = actual.get(stay.stay)
            matches = observed == wanted
            passed += matches
            total += 1
            expected_text = " / ".join(map(_value, wanted))
            actual_text = " / ".join(map(_value, observed)) if observed is not None else "Unavailable"
            rows.append(
                f'<tr><th scope="row">{stay.stay}</th><td>{cohort.name}</td><td>{expected_text}</td>'
                f'<td>{actual_text}</td><td>{"Pass" if matches else "Fail"}</td></tr>'
            )
    # Run-mode onsets for the synthetic Sepsis-3 cohort, hand-checked in decision 0030.
    onsets = {row.stay: row.reports["sepsis3_onset"] for row in run(run_preset(ONSET), cohort=ONSET).rows}
    expected_onsets = (_at(0, 12), _at(1, 8), None, _at(0, 15), None)
    for stay, wanted in zip(ONSET.stays, expected_onsets, strict=True):
        observed = onsets.get(stay.stay, "missing")
        matches = observed == wanted
        passed += matches
        total += 1
        show = lambda value: "Unavailable" if value == "missing" else "Unknown" if value is None else (
            value.isoformat(sep=" ", timespec="minutes").removesuffix("+00:00") + " UTC")
        rows.append(
            f'<tr><th scope="row">{stay.stay}</th><td>{ONSET.name} · Run</td><td>{show(wanted)}</td>'
            f'<td>{show(observed)}</td><td>{"Pass" if matches else "Fail"}</td></tr>'
        )
    template = Template((_ASSETS / "checks.html").read_text(encoding="utf-8"))
    return template.substitute(summary=f"{passed} of {total} cases passed", rows="".join(rows))

def _editor_attributes(rule: Rule, side: str) -> str:
    if not rule.diagnostics:
        return ""
    invalid = ' aria-invalid="true"' if any(item.severity == "error" for item in rule.diagnostics) else ""
    return f' aria-describedby="{side}-diagnostics"{invalid}'


class WorkbenchHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, cohorts, run_cohorts=RUN_COHORTS):
        self.cohorts = cohorts
        self.run_cohorts = run_cohorts
        super().__init__(*args)

    def _send(self, content_type: str, content: str) -> None:
        body = content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _run_cohort(self, path: str) -> Cohort | None:
        if path in ("/run", "/run/"):
            return self.run_cohorts.get("/")
        if path.startswith("/run/"):
            return self.run_cohorts.get(path.removeprefix("/run"))
        return None

    def do_GET(self) -> None:
        path = self.path.partition("?")[0]
        cohort = self.cohorts.get(path)
        run_cohort = self._run_cohort(path)
        if cohort is not None:
            self._send("text/html", render(compare(*presets(cohort), cohort=cohort), cohorts=self.cohorts))
        elif run_cohort is not None:
            self._send("text/html", render_run(
                run(run_preset(run_cohort), cohort=run_cohort), cohorts=self.run_cohorts,
            ))
        elif path == "/checks":
            self._send("text/html", _checks_page())
        elif path == "/style.css":
            self._send("text/css", (_ASSETS / "style.css").read_text(encoding="utf-8"))
        elif path == "/workbench.js":
            self._send("text/javascript", (_ASSETS / "workbench.js").read_text(encoding="utf-8"))
        else:
            self.send_error(404)

    def _form(self, names: set[str]) -> dict[str, str] | None:
        if self.headers.get_content_type() != "application/x-www-form-urlencoded":
            self.send_error(415)
            return None
        try:
            length = int(self.headers.get("Content-Length", ""))
            if not 0 < length <= _MAX_FORM_BYTES:
                self.send_error(413)
                return None
            fields = parse_qs(
                self.rfile.read(length).decode("utf-8"), keep_blank_values=True,
                strict_parsing=True, max_num_fields=len(names) + 1, errors="strict",
            )
            side, = fields.pop("inspect", [None])
            if set(fields) != names:
                raise ValueError("unexpected fields")
            form = {name: value for name, (value,) in fields.items()}
        except ValueError:
            self.send_error(400, "Supply the rule sources")
            return None
        return {**form, "inspect": side}

    def do_POST(self) -> None:
        path = self.path.partition("?")[0]
        run_cohort = self._run_cohort(path)
        if run_cohort is not None:
            form = self._form({"rule"})
            if form is None:
                return
            if form["inspect"] not in (None, "rule"):
                self.send_error(400, "Supply the rule sources")
                return
            if form["inspect"] is None:
                page = render_run(run(form["rule"], cohort=run_cohort), submitted=True, cohorts=self.run_cohorts)
            else:
                artifacts = inspect_rule(form["rule"])
                page = render_run(
                    Run(Rule(form["rule"], None, artifacts.diagnostics), (), run_cohort),
                    submitted=True, cohorts=self.run_cohorts, inspection=artifacts,
                )
            self._send("text/html", page)
            return
        cohort = self.cohorts.get(path)
        if cohort is None:
            self.send_error(404)
            return
        form = self._form({"a", "b"})
        if form is None:
            return
        side, a, b = form["inspect"], form["a"], form["b"]
        if side not in (None, "a", "b"):
            self.send_error(400, "Supply both rule sources")
            return
        inspection = None
        if side is None:
            result = compare(a, b, cohort=cohort)
        else:
            artifacts = inspect_rule(a if side == "a" else b)
            result = Comparison(
                Rule(a, None, artifacts.diagnostics if side == "a" else ()),
                Rule(b, None, artifacts.diagnostics if side == "b" else ()),
                {}, (), cohort,
            )
            inspection = (side, artifacts)
        self._send("text/html", render(
            result, submitted=True, cohorts=self.cohorts, inspection=inspection,
        ))


def create_server(
    port: int, *, mimic: Cohort | None = None, mimic_onset: Cohort | None = None,
) -> ThreadingHTTPServer:
    cohorts = COHORTS if mimic is None else {**COHORTS, mimic.path: mimic}
    run_cohorts = dict(RUN_COHORTS)
    for extra in (mimic, mimic_onset):
        if extra is not None:
            run_cohorts[extra.path] = extra
    return ThreadingHTTPServer(
        ("127.0.0.1", port), partial(WorkbenchHandler, cohorts=cohorts, run_cohorts=run_cohorts),
    )


def _load_mimic(demo_root: Path, concept_root: Path) -> Cohort:
    import duckdb

    from data.mimic_sirs import build_reference, load_raw_tables, read_sirs_stays, verify_demo_files

    verify_demo_files(demo_root)
    with duckdb.connect(":memory:") as connection:
        load_raw_tables(connection, demo_root)
        build_reference(connection, concept_root)
        return mimic_cohort(read_sirs_stays(connection))


def _load_mimic_onset(demo_root: Path, concept_root: Path) -> Cohort:
    """Build Sepsis-3 candidates from the cached demo exactly as the evidence run does."""
    import duckdb

    from data.mimic_sepsis3 import prepare_reference, read_demo_stays
    from engine import Stay
    from engine.sepsis3 import sepsis3_candidates

    with duckdb.connect(":memory:") as connection:
        prepare_reference(connection, demo_root, concept_root)
        cases = read_demo_stays(connection, concept_root)
    return mimic_onset_cohort(
        Stay(case.patient, case.stay, {}, candidates=sepsis3_candidates(
            case.patient, case.stay, case.hours, case.episodes, first_icu_hour=case.first_icu_hour,
        ))
        for case in cases
    )


def main() -> None:
    from data.mimic_sirs import MIMIC_CODE_REVISION

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--mimic-demo", action="store_true", help="load the cached MIMIC-IV demo cohorts")
    parser.add_argument("--demo-root", type=Path, default=Path("data/raw/mimic-iv-demo-2.2"))
    parser.add_argument("--concept-root", type=Path, default=Path("data/raw/mimic-code") / MIMIC_CODE_REVISION)
    args = parser.parse_args()
    mimic = mimic_onset = None
    if args.mimic_demo:
        try:
            mimic = _load_mimic(args.demo_root, args.concept_root)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        try:
            mimic_onset = _load_mimic_onset(args.demo_root, args.concept_root)
        except (OSError, ValueError) as error:
            print(f"MIMIC-IV Sepsis-3 cohort unavailable: {error}", flush=True)
    with create_server(args.port, mimic=mimic, mimic_onset=mimic_onset) as server:
        print(f"MiniCQL workbench at http://127.0.0.1:{server.server_port}", flush=True)
        print(f"Run one rule at http://127.0.0.1:{server.server_port}/run", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            return


if __name__ == "__main__":
    main()
