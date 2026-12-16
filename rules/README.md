# Rules

The corpus: each clinical criterion (SIRS, qSOFA, Sepsis-3) written in MiniCQL twice,
once as the paper states it and once as mimic-code computes it, each with a note on
the hidden choices it makes. Invalid programs go in `rules/invalid/`, each labelled with
the phase that should reject it (lexical, syntax or semantic). This corpus is the
grammar's test suite.

## What is here now (stage 1)

- `cards/` — one criterion card per criterion, from the primary sources: the exact wording
  quoted, thresholds with units, what the paper leaves vague, the implementation compared
  line by line, and hand-computed test patients. `cards/TEMPLATE.md` is the shape.
- `coverage.md` — which constructs the corpus actually needs, one row per criterion
  component, every row citing a card. Constructs with no tick do not enter the language;
  components with no construct are listed as out of reach with a reason.

The hidden choices the cards find are collected in `semantics/hidden_choices.md`.

The [core SIRS rule](core/sirs.cql) evaluates all four components on a
per-stay scalar snapshot. Its [pipeline test](../tests/test_core_pipeline.py)
includes missing PaCO₂ and separate cases where PaCO₂ or bands supplies the
second positive component.

Both the [windowed SIRS rule](core/sirs_windowed.cql) and the
[reference variant](core/sirs_mimic.cql) apply the closed admission-relative
window and per-variable extrema. The first uses Kleene missingness and the
second declares the reference's component defaults. The
[synthetic DuckDB comparison](../tests/test_sirs_reference.py) checks the raw
components and the contributions to the total. The real-data P7 comparison
requires the demo mappings and pinned reference export.

qSOFA appears **twice**, as `qsofa_consensus` (GCS < 15) and `qsofa_seymour` (GCS ≤ 13),
because the two primary sources disagree and neither is "the" qSOFA — see
`decisions/0006-two-qsofa-mentation-rules.md`.

**Septic shock is out of scope.** Its definition requires "adequate fluid resuscitation"
(Singer 2016 Box 3, p. 805), which no structured field records, so no rule could state it
honestly. Recorded here and in `coverage.md` §3 so the exclusion is cited rather than
silent.

Owner: Teammate 2 (corpus and invalid programs); the cards and coverage table are dore's,
since they fix what the language has to express.
