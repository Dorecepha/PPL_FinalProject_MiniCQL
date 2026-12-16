# 0012. Checked core programs evaluate per-stay scalar snapshots

Status: accepted for the approved core SIRS integration.

## Decision

`parse(text)` returns a source-located AST and diagnostics. A lexical or syntax
error prevents AST construction. `check(ast, schema)` returns diagnostics and
a checked program whose definitions appear in dependency order. Errors prevent
evaluation and warnings accompany a checked program.

The scalar schema declares input names, types, and optional numeric units.
Numeric literals can be compared with named inputs in their declared units.
The scalar evaluator takes a roster of stays with per-stay values and returns
one result per supplied stay. A missing value is unknown, including on an
empty stay. Both modes evaluate the supplied program using the same core
operators. Mode-specific behavior is expressed in the chosen rule.

## Why

Separating the AST from the parse tree keeps evaluation independent of ANTLR
and lets the checker establish a reusable definition order. A scalar snapshot
exercises the ordinary language pipeline using independently checkable
values. A separate roster preserves stays that have no observations and leaves
room for the time-series loader to supply its own selections.

## Alternatives considered

- Evaluate the ANTLR tree directly. This would couple evaluation to grammar
  shapes and defer semantic errors until a program is run.
- Require the time-series loader for every evaluation. This would make core
  operator and diagnostic checks depend on event selection and dataset setup.
