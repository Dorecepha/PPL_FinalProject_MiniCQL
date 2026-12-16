# 0004. `earliest` is a statement, with a required `ordered by`

Status: accepted (2026-11-30)

## Decision

`earliest` is a **statement**, not an expression, and it must carry an explicit tie-break
order. It binds a name to a *time*, which no other construct in MiniCQL produces.

Provisional syntax; the rule is fixed in `semantics/semantics.md` (stage 3):

```
onset sepsis3_onset: earliest time when sepsis3
  ordered by suspected_infection_time, antibiotic_time, culture_time, sofa_end_time
```

The checker rejects `earliest` anywhere an expression is expected, so it cannot appear
inside `and`, `or`, `not`, a comparison or `at least k of`. `ordered by` is mandatory, not
optional.

## Why

The expression language has exactly two types, `bool` and `num` (stage 5's checker). A time
is neither. Making `earliest` an expression would add a third type to every rule in the
language in order to serve one construct used by one criterion, and would raise questions
with no answer in the corpus — what does `earliest ... and temp > 38` mean?

A statement form keeps the type discipline, keeps the checker simple, and makes the one
place a time appears obvious to a reader.

`ordered by` is required because **`earliest` is not well defined without it.** `sepsis3.sql`
needs a four-key order (`suspected_infection_time, antibiotic_time, culture_time, endtime` —
`semantics/hidden_choices.md` HC-7), and two of those keys can be imputed values: a
date-only culture is timed at midnight (HC-27). An implicit tie-break would silently pick
one of several defensible onsets and hide the fact that a choice was made. Making the order
mandatory means a rule that computes an onset has to say how it breaks ties, which is the
same discipline decision 0001 applies everywhere else.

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
