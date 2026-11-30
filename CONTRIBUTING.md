# Contributing

## The one rule

**The semantics document wins any argument.** If the grammar, the AST or the evaluator
disagrees with `semantics/`, the code is wrong. Changing the semantics needs the
leader's approval (dore).

## Workflow

1. Pull the latest `main`, then branch: `<area>/<short-task>`, for example
   `lexer/core-tokens`, `parser/precedence`, `data/mimic-demo-loader`,
   `semantics/windows`, `evidence/p1-kleene`.
2. Write the check before the code: the test, golden tree or reference output comes first.
3. Keep the change small: one task per branch and pull request.
4. Run locally before pushing, with the virtual environment active:
   ```bash
   bash scripts/gen_parser.sh   # after any grammar change
   pytest                       # a clean checkout should show 4 passed
   ```
5. Open a pull request into `main` and fill in the checklist.
6. Someone who didn't write it reviews it. CI must be green before merging.
   Never push directly to `main`.

## Pull request checklist

- [ ] Branch named `<area>/<short-task>`
- [ ] Tests added or updated, written before the code they judge
- [ ] `pytest` green locally
- [ ] Decision record added in `decisions/` if the change makes a choice
- [ ] The semantics document still matches the change
- [ ] Reviewed by someone else

## Decision records

Every design choice gets one short file in `decisions/`, numbered in order
(`0002-keyword-vs-id.md`, ...), using `decisions/TEMPLATE.md`: Decision, Why,
Alternatives considered. These become report item (7).

## Grammar style (instructor's)

- One constant per lexer rule; no quoted constants in parser rules.
- Don't rely on ANTLR's tie-breaking without a decision record (keywords vs `ID`,
  `>=` vs `>`).
- The lexer and parser are separate files (`grammar/MiniCQLLexer.g4`,
  `grammar/MiniCQLParser.g4`), so the two can be edited in parallel. When you add a
  token the parser needs, land the lexer change first or in the same pull request.

## Tool versions

All versions are pinned in `requirements.txt`. The ANTLR tool version in
`scripts/gen_parser.sh` must equal `antlr4-python3-runtime`; change both together in
one pull request. `mutmut` runs on Linux, macOS or WSL, not native Windows.

## Data

Never commit downloaded datasets or database files. See `data/README.md`.
