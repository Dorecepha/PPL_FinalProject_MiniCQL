# 0004. `earliest` is a statement, with a required `ordered by`

Status: accepted (2026-11-30)

## Decision

Rule 9 binds a reportable time with an explicit candidate order. The
[reference onset](../rules/core/sepsis3_mimic.cql) uses

```
onset sepsis3_onset: earliest time when qualifies
    at sofa_time within [suspicion_time - 48 hours, suspicion_time + 24 hours]
    ordered by suspicion_time, antibiotic_time, culture_time, sofa_time return sofa_time
```

Keys must be available in the checked context and preserve source precision.
A true predicate and known primary time are required. Unknown secondary keys
follow known values. The default report is the primary time. A different
reported time must be the last key. No eligible candidate yields unknown.

## Why

The onset is a timestamp, so it cannot serve as a Boolean operand. An
explicit order also makes the difference between selecting and reporting
visible. The earliest qualifying suspicion can select a SOFA endpoint up to
48 hours earlier (HC-36).

## Alternatives considered

- **`earliest` as an expression returning a time**, with a third type in the language.
  Composable, but the composition is meaningless for every combination the corpus contains,
  and it complicates the checker and the AST for no demonstrated gain.
- **`earliest` as an expression returning a boolean** ("is this the earliest moment"). This
  reads naturally but hides the time, which is the thing Sepsis-3's answer actually is: both
  `sepsis3.sql`'s header and Singer 2016's Fig 1 treat the result as an onset.
- **Optional `ordered by`, with a documented default** (say, earliest timestamp, then source
  order). Less to write per rule, and it reintroduces exactly the kind of invisible
  tie-break the project criticises. A default would also be unstable across data sets,
  because it depends on row order.
- **No `earliest` at all**, evaluating every hour and letting the caller find the first true
  hour. Keeps the language smaller, but moves the tie-break out of the rule and into the
  caller, where it is no longer checkable or reportable — and the onset would lose its
  declared ordering entirely.
