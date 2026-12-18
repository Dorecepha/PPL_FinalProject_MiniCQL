"""Serve the local MiniCQL workbench with the Python standard library."""

import argparse
from datetime import datetime
from functools import partial
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs

from app.cohorts import COHORTS, SNAPSHOT, TIMED, Cohort, mimic_cohort
from app.workbench import (
    MAX_RULE_LENGTH, Comparison, ComparisonRow, Inspection, Rule, compare, inspect_rule, presets,
)
from engine.evaluator import Scalar, WindowEvidence
from engine.windows import TimedValue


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
    sections = (("Tokens", inspection.tokens), ("Parse tree", inspection.tree), ("AST", inspection.ast))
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
        cohort_links="".join(
            f'<a href="{cohort.path}"{" aria-current=page" if cohort is result.cohort else ""}>{cohort.name}</a>'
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
    template = Template((_ASSETS / "checks.html").read_text(encoding="utf-8"))
    return template.substitute(summary=f"{passed} of {total} cases passed", rows="".join(rows))

def _editor_attributes(rule: Rule, side: str) -> str:
    if not rule.diagnostics:
        return ""
    invalid = ' aria-invalid="true"' if any(item.severity == "error" for item in rule.diagnostics) else ""
    return f' aria-describedby="{side}-diagnostics"{invalid}'


class WorkbenchHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, cohorts):
        self.cohorts = cohorts
        super().__init__(*args)

    def _send(self, content_type: str, content: str) -> None:
        body = content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = self.path.partition("?")[0]
        cohort = self.cohorts.get(path)
        if cohort is not None:
            self._send("text/html", render(compare(*presets(cohort), cohort=cohort), cohorts=self.cohorts))
        elif path == "/checks":
            self._send("text/html", _checks_page())
        elif path == "/style.css":
            self._send("text/css", (_ASSETS / "style.css").read_text(encoding="utf-8"))
        elif path == "/workbench.js":
            self._send("text/javascript", (_ASSETS / "workbench.js").read_text(encoding="utf-8"))
        else:
            self.send_error(404)

    def do_POST(self) -> None:
        cohort = self.cohorts.get(self.path.partition("?")[0])
        if cohort is None:
            self.send_error(404)
            return
        if self.headers.get_content_type() != "application/x-www-form-urlencoded":
            self.send_error(415)
            return
        try:
            length = int(self.headers.get("Content-Length", ""))
            if not 0 < length <= _MAX_FORM_BYTES:
                self.send_error(413)
                return
            fields = parse_qs(
                self.rfile.read(length).decode("utf-8"), keep_blank_values=True,
                strict_parsing=True, max_num_fields=3, errors="strict",
            )
            side, = fields.pop("inspect", [None])
            if side not in (None, "a", "b"):
                raise ValueError("unknown inspection side")
            if set(fields) != {"a", "b"}:
                raise ValueError("expected two rules")
            a, = fields["a"]
            b, = fields["b"]
        except ValueError:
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


def create_server(port: int, *, mimic: Cohort | None = None) -> ThreadingHTTPServer:
    cohorts = COHORTS if mimic is None else {**COHORTS, mimic.path: mimic}
    return ThreadingHTTPServer(("127.0.0.1", port), partial(WorkbenchHandler, cohorts=cohorts))


def _load_mimic(demo_root: Path, concept_root: Path) -> Cohort:
    import duckdb

    from data.mimic_sirs import build_reference, load_raw_tables, read_sirs_stays, verify_demo_files

    verify_demo_files(demo_root)
    with duckdb.connect(":memory:") as connection:
        load_raw_tables(connection, demo_root)
        build_reference(connection, concept_root)
        return mimic_cohort(read_sirs_stays(connection))


def main() -> None:
    from data.mimic_sirs import MIMIC_CODE_REVISION

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--mimic-demo", action="store_true", help="load the cached MIMIC-IV demo cohort")
    parser.add_argument("--demo-root", type=Path, default=Path("data/raw/mimic-iv-demo-2.2"))
    parser.add_argument("--concept-root", type=Path, default=Path("data/raw/mimic-code") / MIMIC_CODE_REVISION)
    args = parser.parse_args()
    try:
        mimic = _load_mimic(args.demo_root, args.concept_root) if args.mimic_demo else None
    except (OSError, ValueError) as error:
        parser.error(str(error))
    with create_server(args.port, mimic=mimic) as server:
        print(f"MiniCQL workbench at http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            return


if __name__ == "__main__":
    main()
