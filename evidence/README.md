# Evidence

Checks P1 to P10 from the plan: CQL truth tables, Hypothesis properties, round trip,
ANTLR ambiguity diagnostics, DuckDB differential against mimic-code, Z3 witnesses,
mutation testing and the clinician prediction check. Each check's script and its
saved output live here.

The [P1 truth-table checks](../tests/test_p1_kleene.py) run against the scalar
logic API. The [P1 evidence record](p1_kleene/README.md) records the source and
manual check.
The [Z3 refinement checks](../tests/test_refinement.py) cover the Kleene
connectives, numeric comparisons, arbitrary threshold cardinality, and
counterexamples for missingness and Boolean defaults. Run the scalar checks with
`python -m pytest tests/test_p1_kleene.py tests/test_core_logic.py tests/test_refinement.py`.

The [generated and corpus round-trip checks](../tests/test_source_roundtrip.py)
format and reparse the rules, compare their ASTs apart from locations, and
verify that generated scalar programs keep known results as unknown inputs
are filled in. The [ANTLR ambiguity suite](../tests/test_no_ambiguity.py)
checks the corpus and uses a deliberately ambiguous grammar as a positive control.

The [scalar and window mutation run](mutation/README.md) records which mutations
the focused tests kill and what the remaining changes affect.

The [Stage 1 audit disposition](stage1-audit-disposition.md) records proposed
corrections, source anchors, and the remaining P10 questions.

## P7 scope and demo results

The [synthetic SIRS differential](differential/README.md) exercises the
pinned score query on generated inputs. The [demo SIRS comparison](differential/README.md#mimic-iv-demo-22-result)
matched all four components and the total on 140 stays, with zero
unexplained default-mode mismatches.

The [demo Sepsis-3 comparison](differential/README.md#mimic-iv-demo-22-sepsis-3-result)
matched presence across all 140 ICU stays and the exact onset time of
all 62 qualifying rows.

See `decisions/0010-p7-exact-match-covers-sirs-only.md`. Stated here so the limitation sits
beside the results rather than in the decision log alone.

| Criterion | Reference | What P7 claims |
| --- | --- | --- |
| SIRS | `mimiciv_derived.sirs`, exported with its `mimic-code` commit hash | `mimic` mode matches **every** demo ICU stay and every component exactly. Unexplained mismatches must be 0 |
| qSOFA | **none** | No exact-match claim. `mimic-code` has no MIMIC-IV qSOFA script; only MIMIC-III does, and its input tables use different window conventions (HC-16, HC-17). Reported in `default` mode only |
| Sepsis-3 | `mimiciv_derived.sepsis3` | Row presence and onset time only, not per-component scores: the script emits no row for a negative stay, so false and never-evaluated are indistinguishable in its output (HC-23) |

In `default` mode, every mismatch is classified by the hidden choice that predicts it. A
mismatch no choice predicts is a bug, and the target for that count is 0. The report's
evidence table must say which criterion each number covers.
