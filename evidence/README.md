# MiniCQL evidence matrix

**18 December 2026 · engine revision `7d91a50` with demo readiness tests** · The strongest end-to-end evidence
comes from the MIMIC-IV Demo 2.2 comparison. On 140 ICU stays, the MiniCQL
reference variants reproduced all SIRS components and totals, and matched
Sepsis-3 row presence and all 62 reported onset times. The two comparisons
use the same cohort. These results measure agreement with pinned SQL.

## P1–P10

**Rerun** means the check ran locally for this matrix. **Open** identifies
evidence still missing.
The original plan was unavailable. IDs marked with an asterisk are working assignments
based on the local evidence index. Confirm their numbering against the plan
before submission. P2 and P3 follow the [Stage 1 coverage notes](../rules/coverage.md)
and their [earlier version](https://github.com/Dorecepha/PPL_FinalProject_MiniCQL/blob/5adb619/rules/coverage.md).

| ID | Check and status | Observed result | Claim boundary |
| --- | --- | --- | --- |
| P1 | [CQL truth tables](p1_kleene/README.md) · Rerun | [21 cases](../tests/test_p1_kleene.py) matched the expected 9 AND, 9 OR and 3 NOT results. | Covers these three logical operators only. |
| P2 | [Information refinement](../tests/test_source_roundtrip.py) · Rerun | In generated scalar programs, filling missing inputs preserved results already known. | Hypothesis samples a restricted grammar. Rule 11 excludes missingness tests and defaults from the general guarantee. |
| P3 | [Excluded middle](#reproduce-the-checks) · Rerun | `x or not x` gave true for either known Boolean and unknown for missing `x`. | Three evaluated inputs. The SIRS vignette named P3 is unrelated. |
| P4* | [Threshold counting](../tests/test_core_logic.py) · Rerun | For every three-valued vector of length 1–4 and each valid threshold, the result matched enumeration of all Boolean completions. | Exhaustive within those sizes. P8 separately checks the abstract threshold model. |
| P5* | [Source round trip](../tests/test_source_roundtrip.py) · Rerun | All 23 corpus files and generated examples retained AST structure and stable formatting after reparsing. | Source locations are excluded from AST comparison. |
| P6* | [ANTLR ambiguity](../tests/test_no_ambiguity.py) · Rerun | No syntax errors or ambiguity reports on the 23 files. The deliberately ambiguous fixture triggered the detector. | Evidence for this finite corpus only. |
| P7 | [SQL differential](#p7-comparison-results) · Rerun | All five runners passed. See the separate denominators below. | Shared upstream inputs limit what is independently checked. No qSOFA exact-match claim. |
| P8 | [Z3 refinement](../tests/test_refinement.py) · Rerun | No counterexample in the encodings for three connectives, six comparisons or valid threshold counts of arbitrary size. Z3 found witnesses for `is missing` and `default false`. | Checks mathematical encodings. The Python evaluator, time windows and clinical criteria require separate tests. |
| P9* | [Mutation testing](mutation/README.md) · Rerun | The WSL run killed 95 of 99 mutants. All four survivors affect exception messages. | Only `engine/logic.py` and `engine/windows.py`. The earliest-UTC regression caught the local-time substitution. |
| P10 | [Clinician prediction](stage1-audit-disposition.md#p10-questions) · Open | A [separate AI agent](p10-ai-review.md) reviewed four fictional cases before seeing rule excerpts. No clinician responses were collected. | The pilot illustrates sensitivity to assumptions. Clinical agreement and clinician readability remain unmeasured. |

The full pytest run reported **302 passed** after replacing the placeholder with a demo case and adding filter and timezone regressions.
Hypothesis reported 100 passing examples for the shared P2 and P5 test.
The rows above overlap. For example, P2 and P5 share a generated test.
The [audit disposition](stage1-audit-disposition.md) records source corrections,
SQL digests and the questions awaiting human review.

## P7 comparison results

Reference revision [e3e0310](https://github.com/MIT-LCP/mimic-code/tree/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2).
See the [comparison methods](differential/README.md) and [scope decision](../decisions/0010-p7-exact-match-covers-sirs-only.md).

| Input and runner | Unit | Matched outputs |
| --- | ---: | --- |
| [Synthetic SIRS](differential/check_sirs_synthetic.py) | 1,296 stays | All four components and total. Observed variables use the admission timestamp. |
| [Synthetic SOFA](differential/check_sofa_snapshot.py) | 1,188 snapshots | All six component scores. |
| [Rolling SOFA](differential/check_sepsis3_synthetic.py) | 357 hourly rows | All six rolling component maxima and total. |
| [Synthetic Sepsis-3](differential/check_sepsis3_synthetic.py) | 7 stays | Row presence and 4 onset timestamps. |
| [Demo SIRS](differential/check_sirs_demo.py) | 140 stays | Zero differences in reference-mode components, totals or screening flags. Both implementations use the same normalized measurements. |
| [Demo Sepsis-3](differential/check_sepsis3_demo.py) | 140 stays | 62 matching onset times and 78 stays omitted by both projections. Both implementations use the same hourly inputs and paired infection episodes. |

**Why default SIRS differs.** With the same windows and measurements, 51 of
140 stays had at least one difference. There were 11 unknown screening
flags (HC-1) and 56 partially observed components left unknown (HC-2).
Those counts use different units and may overlap. The classifier left
zero stays unexplained. See the [classification method](differential/README.md#mimic-iv-demo-22-result).

**Sepsis-3 scope.** An absent onset row cannot distinguish false from
unevaluated. The demo comparison covers presence and onset time only.
The paper-style predicate accepts a supplied baseline and acute context,
so these results do not validate that separate predicate. For qSOFA, the
available MIMIC-III query uses different conventions. The [snapshot tests](../tests/test_qsofa_corpus.py)
check the two MiniCQL thresholds against hand-derived examples.

## Reproduce the checks

Follow [setup and parser generation](../README.md#build-and-test). Run from
the repository root with the local environment active and `antlr4` on PATH.
The second command executes the P3 example below.

```sh
python -m pytest -q --hypothesis-show-statistics
python -m doctest evidence/README.md
```

```pycon
>>> from engine import Input, Stay, check, evaluate, parse
>>> ast, errors = parse("define result: x or not x\nreport result")
>>> assert not errors
>>> program, errors = check(ast, {"x": Input("bool")})
>>> assert not errors
>>> stays = [Stay("p", str(i), values) for i, values in enumerate([{"x": True}, {"x": False}, {}])]
>>> [row.reports["result"] for row in evaluate(program, stays)]
[True, True, None]

```

The synthetic checks fetch pinned source queries. For the demo commands,
[populate the local cache](../data/README.md#sirs-demo-slice) for both criteria first.

```sh
python -m evidence.differential.check_sirs_synthetic
python -m evidence.differential.check_sofa_snapshot
python -m evidence.differential.check_sepsis3_synthetic
python -m evidence.differential.check_sirs_demo
python -m evidence.differential.check_sepsis3_demo
```

Use the [mutation instructions](mutation/README.md#reproduce) on Linux,
macOS or WSL. The AI pilot records the review method and examples. A
clinician response would require a separate review.
