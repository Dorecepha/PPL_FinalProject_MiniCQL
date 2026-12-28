# Rules

The corpus: each clinical criterion (SIRS, qSOFA, Sepsis-3) written in MiniCQL twice,
once as the paper states it and once as mimic-code computes it, each with a note on
the choices it makes. Invalid programs go in `rules/invalid/`, each labelled with
the phase that should reject it (lexical, syntax or semantic). This corpus is the
grammar's test suite.

`demo/` holds short rules for trying out features and seeing error and warning messages.

The [core SIRS rule](core/sirs.cql) evaluates all four components on a
per-stay scalar snapshot. Its [pipeline test](../tests/test_core_pipeline.py)
includes missing PaCO₂ and separate cases where PaCO₂ or bands supplies the
second positive component.

Both the [windowed SIRS rule](core/sirs_windowed.cql) and the
[reference variant](core/sirs_mimic.cql) apply the closed admission-relative
window and per-variable extrema. The first uses Kleene missingness and the
second declares the reference's component defaults. The
[synthetic DuckDB comparison](../tests/test_sirs_reference.py) checks the raw
components and the contributions to the total. The
[real-data P7 comparison](../evidence/differential/README.md#mimic-iv-demo-22-result)
records the demo results and reproduction command.

The qSOFA corpus contains [qsofa_consensus](core/qsofa_consensus.cql)
(GCS < 15) and [qsofa_seymour](core/qsofa_seymour.cql) (GCS ≤ 13).
Both rules take a supplied snapshot from the suspected-infection cohort
and use Kleene missingness. The caller supplies the cohort and snapshot
selection. See the [paired execution tests](../tests/test_qsofa_corpus.py).

The [SOFA coagulation component](core/sofa_coagulation.cql) scores a supplied
platelet value using the intervals from [Singer et al., Table 1](https://jamanetwork.com/journals/jama/fullarticle/2492881).
Its [band score tests](../tests/test_band_scores.py) cover both sides of each
cutoff, unknown inputs, and invalid tables. The rule reports the component
score for the supplied snapshot.

The [reference SOFA snapshot](core/sofa_snapshot_mimic.cql) adds all six raw
components and two sums for preselected inputs. The first propagates
unknown component scores. The second uses explicit zero defaults.
The [DuckDB snapshot check](../evidence/differential/README.md#sofa-snapshot-comparison)
checks component scores on synthetic inputs.

The [rolling SOFA rule](core/sofa_rolling_mimic.cql) computes six rolling
component maxima on supplied, consecutive hourly labels. The
[reference-style Sepsis-3 rule](core/sepsis3_mimic.cql) records its baseline
assumption and selects an ordered onset from supplied infection episodes and
ICU SOFA labels. See the
[synthetic rolling and onset comparison](../evidence/differential/README.md#rolling-sofa-and-sepsis-3-onset).

The [paper-style Sepsis-3 predicate](core/sepsis3.cql) checks a supplied
current and baseline SOFA in a caller-established acute context with
suspected or documented infection. Unknowns follow the [numbered semantics](../semantics/README.md).
The [paired cases](../tests/test_sepsis3_paper.py) cover a flat but elevated
baseline, a two-point increase, and missing baseline or context.

**Septic shock is out of scope.** Its definition requires "adequate fluid resuscitation"
(Singer 2016 Box 3, p. 805), which no structured field records, so no rule could state it
honestly.
