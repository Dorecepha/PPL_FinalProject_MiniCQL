# Core SIRS Implementation Plan

**Goal** — Run a scalar SIRS rule from source text to checked per-stay results.

**Architecture** — Build the AST on the PR #5 error collector. The checker
resolves symbols, checks types, and orders definitions. The evaluator consumes
the checked program and calls the existing scalar operators.

**Stack** — Python 3.10+, ANTLR 4.9.2, pytest.

**Spec** — [Numbered semantics](../../../semantics/semantics.md) and the
synthetic SIRS acceptance case in the integration test.

**Repository rules** — [AGENTS.md](../../../AGENTS.md).

- [x] Add a public-pipeline test for the SIRS stay and its malformed variant.
  Add coverage for missing and cyclic names, invalid thresholds, type errors,
  and the missingness warning. Run the new tests and observe them fail.
- [x] Bring in the shared parser error collector. Implement `parse(text)`
  in `engine/parser.py` using a source-located AST in `engine/ast.py`.
- [x] Implement `check(ast, schema)` in `engine/checker.py`. Return a checked
  program with dependency-ordered definitions and source-located diagnostics.
- [x] Implement `evaluate(program, stays, mode)` in `engine/evaluator.py`
  for scalar snapshots. Re-export the public pipeline from `engine/__init__.py`.
- [x] Regenerate the parser and run the focused tests and full suite.
- [x] Integrate the teammate parser, lexer, ambiguity, and P1 checks on a topic
  branch. Run P1 against the implemented scalar API and preserve the generated
  lexer prerequisite for lexer tests.
- [x] Exercise the checked-in SIRS corpus rule through the public pipeline.
  Cover an unknown result and cases where PaCO₂ or bands determines the result.
