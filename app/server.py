"""Serve the local MiniCQL snapshot workbench with the Python standard library."""

import argparse
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs

from app.workbench import MAX_RULE_LENGTH, SCHEMA, Comparison, Rule, compare, presets
from engine.evaluator import Scalar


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


def _run_errors(result: Comparison) -> str:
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
    return (
        '<div class="run-errors" id="run-errors" tabindex="-1" aria-labelledby="run-error-title" role="group">'
        '<h2 id="run-error-title">Comparison blocked</h2>'
        f'<ul>{"".join(links)}</ul></div>'
    )


def _outcome(value: Scalar) -> str:
    label = "Unknown" if value is None else "Flagged" if value else "Not flagged"
    return f'<span class="flag {_value(value).lower()}">{label}</span>'


def _input_value(name: str, value: Scalar) -> str:
    if value is None:
        return '<span class="missing">Missing</span>'
    unit = SCHEMA[name].unit
    return escape(f"{_value(value)} {unit}" if unit else _value(value))


def _results(result: Comparison) -> str:
    if not result.rows:
        return '<p class="empty">Comparison unavailable. Fix the rule errors and run again.</p>'

    cards = "".join(f"<div><dt>{label}</dt><dd>{count}</dd></div>"
                    for label, count in result.counts.items())
    rows = []
    for row in result.rows:
        stay = escape(row.stay)
        inputs = "".join(
            f"<div><dt><code>{escape(name)}</code></dt><dd>{_input_value(name, value)}</dd></div>"
            for name, value in row.inputs.items()
        )
        details = []
        for side, entries in (("A", row.a_details), ("B", row.b_details)):
            terms = "".join(
                f"<div><dt><code>{escape(name)}</code></dt><dd>{_value(value)}</dd></div>"
                for name, value in entries.items()
            )
            details.append(f"<div><strong>Rule {side} criteria</strong><dl>{terms}</dl></div>")
        rows.append(
            f'<tr id="{stay}"><th scope="row"><code>{stay}</code></th>'
            f'<td>{_outcome(row.a)}</td><td>{_outcome(row.b)}</td>'
            f'<td class="category">{escape(row.category)}</td>'
            f'<td><button class="evidence-toggle" type="button" aria-expanded="true" '
            f'aria-controls="evidence-{stay}" aria-label="Hide evidence for {stay}" hidden>Hide</button></td></tr>'
            f'<tr id="evidence-{stay}" class="evidence-row">'
            f'<td colspan="5"><div class="detail-grid" role="group" aria-label="Evidence for {stay}">'
            f'<div><strong>Snapshot inputs</strong><dl>{inputs}</dl></div>'
            f'{"".join(details)}</div></td></tr>'
        )
    return (
        f'<dl class="counts">{cards}</dl>'
        '<p class="count-note">Unknown includes stays where either report is unknown.</p>'
        '<div class="table-wrap" role="region" aria-label="Per-stay comparison" tabindex="0">'
        f'<table><thead><tr><th scope="col">Stay</th>'
        f'<th scope="col">A · <code>{escape(result.a.report)}</code></th>'
        f'<th scope="col">B · <code>{escape(result.b.report)}</code></th><th scope="col">Category</th>'
        f'<th scope="col">Evidence</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    )


def render(result: Comparison, *, submitted: bool = False) -> str:
    template = Template((_ASSETS / "index.html").read_text(encoding="utf-8"))
    schema = "".join(
        f'<li><code>{name}</code>{f" · {spec.unit}" if spec.unit else ""}</li>'
        for name, spec in SCHEMA.items()
    )
    run_errors = _run_errors(result)
    return template.substitute(
        title_prefix="Error: " if run_errors else "",
        a_source=escape(result.a.source), b_source=escape(result.b.source),
        a_attrs=_editor_attributes(result.a, "a"), b_attrs=_editor_attributes(result.b, "b"),
        a_notices=_notices(result.a, "a"), b_notices=_notices(result.b, "b"),
        run_errors=run_errors, run_status="Comparison complete" if result.rows else "",
        results_focus=' tabindex="-1" data-run-target' if submitted and result.rows else "",
        results=_results(result), schema=schema, limit=MAX_RULE_LENGTH,
    )


def _editor_attributes(rule: Rule, side: str) -> str:
    if not rule.diagnostics:
        return ""
    invalid = ' aria-invalid="true"' if any(item.severity == "error" for item in rule.diagnostics) else ""
    return f' aria-describedby="{side}-diagnostics"{invalid}'


class WorkbenchHandler(BaseHTTPRequestHandler):
    def _send(self, content_type: str, content: str) -> None:
        body = content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = self.path.partition("?")[0]
        if path == "/":
            self._send("text/html", render(compare(*presets())))
        elif path == "/style.css":
            self._send("text/css", (_ASSETS / "style.css").read_text(encoding="utf-8"))
        elif path == "/workbench.js":
            self._send("text/javascript", (_ASSETS / "workbench.js").read_text(encoding="utf-8"))
        else:
            self.send_error(404)

    def do_POST(self) -> None:
        if self.path.partition("?")[0] != "/":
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
                strict_parsing=True, max_num_fields=2, errors="strict",
            )
            if set(fields) != {"a", "b"}:
                raise ValueError("expected two rules")
            a, = fields["a"]
            b, = fields["b"]
        except ValueError:
            self.send_error(400, "Supply both rule sources")
            return
        self._send("text/html", render(compare(a, b), submitted=True))


def create_server(port: int) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("127.0.0.1", port), WorkbenchHandler)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    with create_server(args.port) as server:
        print(f"MiniCQL workbench at http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            return


if __name__ == "__main__":
    main()
