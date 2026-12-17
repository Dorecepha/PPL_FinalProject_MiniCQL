# 0026. Inspect rules and load the cached demo cohort

Status: implemented for local testing

## Decision

Inspect either editor with the production lexer, parser, and AST builder. Show
tokens and their coordinates. Show the parse tree and AST when parsing succeeds.
An inspection accepts any grammatical program, including a non-Boolean report,
and uses the two submitted editor texts. The comparison still checks each rule
against the selected cohort before evaluation.

The workbench shows pass/fail checks for the built-in snapshot and timed
examples and counts the true, false, and unknown results of checked Boolean
definitions. Stay evidence includes the rule's declared assumptions.

An optional server flag exposes the verified MIMIC-IV demo cache as a timed
cohort, using the pinned SIRS input adapter. Preserve the source clock basis
and the stay roster. Keep the synthetic cohorts available without a data cache.

## Why

The inspector exposes the same language stages the workbench uses. Hand-checked
examples make it possible to confirm the expected outcomes from the browser.
The demo cohort reuses the same normalized measurements as the SIRS evidence.

## Alternatives considered

- Implement a separate parser for inspection. Its tree and diagnostics could
  drift from the comparison.
- Upload arbitrary datasets through the browser. That would require a new
  schema and data mapping contract. The cached demo already has a verified one.
