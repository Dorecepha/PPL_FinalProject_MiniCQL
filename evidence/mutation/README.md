# Scalar and time-window mutation evidence

The pinned mutmut 3.9.0 run exercises `engine/logic.py` and
`engine/windows.py` against the Kleene truth tables, scalar operator tests,
and time-window tests. This covers the runtime helpers for Rules 2–6.
The mutation scope excludes the parser, checker, evaluator, and data adapters.

## Reproduce

Run from a fresh checkout on Linux, macOS, or WSL with the virtual
environment set up using the [project setup instructions](../../README.md#setup-once).

```bash
mutmut run --max-children 4
mutmut results --all true
```

The target files and selected tests are declared in `pyproject.toml`.
`mutmut show MUTANT_NAME` displays the diff for an individual mutant.
To repeat the baseline, use a separate checkout at `364b6c2` with the
current `pyproject.toml`.

## Observed result

Ubuntu 24.04 under WSL 2, Python 3.12.3, pytest 9.2.0, mutmut 3.9.0.
The baseline used the tests at `364b6c2` with the same mutation configuration.

| Run | Generated | Killed | Survived |
| --- | ---: | ---: | ---: |
| Baseline | 93 | 87 | 6 |
| With the repeated-local-hour regression | 93 | 88 | 5 |
| Integrated workbench and Sepsis-3 branches | 99 | 94 | 5 |
| With the earliest-UTC regression (18 December 2026) | 99 | 95 | 4 |

The added test uses a zero-width closed interval at the **second** instance
of a repeated wall-clock time. Only that instance is selected. The test
killed `engine.windows.x__comparison_time__mutmut_5`, which skips
normalizing offset-aware timestamps.

The integrated run used the same focused suites in WSL. The updated window
module includes the timed workbench's point selection API. All five survivors
were the same mutations as in the preceding run.

The [earliest-UTC regression](../../tests/test_windows.py) exercises a closed
window at the earliest representable UTC instant. On WSL it temporarily sets
the host timezone to EST5. The local-time substitution in
`engine.windows.x__comparison_time__mutmut_6` raises `OverflowError` there.
The production UTC conversion selects the event. In a clean WSL working
directory the 51 focused tests passed and mutmut killed that additional mutant.
The four survivors below affect diagnostic wording only.

| Remaining mutants | Change |
| --- | --- |
| `engine.logic.x_at_least__mutmut_10` through `_12` | Change the exception message for invalid threshold arguments. Tests require rejection by exception type. |
| `engine.windows.x__comparison_time__mutmut_3` | Adds text around the error for a date without a time. The expected explanatory phrase remains. |
