from datetime import datetime
from threading import Thread
from urllib.parse import urlencode
from urllib.request import urlopen

import pytest

from engine import Stay


pytest.importorskip("engine.generated.MiniCQLParser")


def test_inspects_current_source_and_keeps_syntax_errors_out_of_the_ast():
    from app.workbench import inspect_rule

    valid = inspect_rule("define points: 7\nreport points")
    assert valid.tokens.splitlines()[0] == "1:0 DEFINE 'define'"
    assert valid.tree.startswith("(program ")
    assert "NumberLiteral" in valid.ast
    assert valid.diagnostics == ()

    invalid = inspect_rule("define points 7\nreport points")
    assert invalid.tokens
    assert invalid.tree is None and invalid.ast is None
    assert [(item.phase, item.line, item.column) for item in invalid.diagnostics] == [
        ("syntax", 1, 14),
    ]


def test_http_workbench_runs_checks_inspects_edits_and_opens_a_loaded_demo():
    from app.cohorts import mimic_cohort
    from app.server import create_server

    stay = Stay(
        "p", "123", {}, anchors={"icu_admission": datetime(2026, 1, 1, 12, 34, 56)},
    )
    with create_server(0, mimic=mimic_cohort([stay])) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            with urlopen(base + "/mimic", timeout=5) as response:
                page = response.read().decode()
            assert "1 MIMIC-IV demo ICU stays" in page
            assert "2026-01-01 12:34:56" in page
            assert "12:34:56 UTC" not in page
            assert "Window selections" in page
            with urlopen(base + "/checks", timeout=5) as response:
                assert "11 of 11 cases passed" in response.read().decode()
            form = urlencode({
                "a": "define example: 5\nreport example",
                "b": "define other: true\nreport other",
                "inspect": "a",
            })
            with urlopen(base, data=form.encode(), timeout=5) as response:
                inspected = response.read().decode()
            assert "Language inspector · Rule A" in inspected
            assert 'data-inspected-rule="a"' in inspected
            assert "NumberLiteral" in inspected
            assert "Per-stay comparison" not in inspected
        finally:
            server.shutdown()
            thread.join(timeout=5)


def test_comparison_shows_declared_assumptions_and_boolean_criterion_counts():
    from app.server import render
    from app.workbench import compare

    a = "assume limit = 38\ndefine Hot: temp > limit\nreport Hot"
    b = "define B: false\nreport B"
    page = render(compare(a, b))
    assert "Declared assumptions" in page
    assert "<dt><code>limit</code></dt><dd>38</dd>" in page
    assert "Criterion counts" in page
    assert "<th scope=\"row\"><code>Hot</code></th><td>2</td><td>3</td><td>1</td>" in page
