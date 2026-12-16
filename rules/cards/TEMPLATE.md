# Criterion card: <NAME> (<component, or "whole criterion">)

<!--
Copy this file to rules/cards/<name>.md (for example sirs.md, qsofa.md, sepsis3.md).
One card per criterion. Fill it from the PRIMARY source, read in full: never from a
review, Wikipedia, or the comments in a SQL script. Those already contain someone's
interpretation, and comparing interpretations is what this project is about.

Rules for filling it in:
- Quote exactly, with page and column (or section), inside "quotes". Paraphrase goes
  in the Notes column, never in a quote.
- If the paper does not say something, write "not stated". Never fill a gap with
  what seems reasonable; gaps are findings.
- Every implementation claim cites file and line, e.g. sirs.sql:72.
- Done when a teammate who has not read the paper can rebuild the coverage table
  rows for this criterion from this card alone.
-->

Status: draft | reviewed by <name> (date)

## 1. Source

| Field | Value |
| --- | --- |
| Citation | Authors, title, journal, year;volume(issue):pages. DOI |
| How obtained | e.g. university library PDF, open access |
| Where the definition is | page, column, table or figure number |
| What kind of statement | consensus definition / derived and validated score / recommendation |

## 2. Exact wording

> "Paste the defining sentence(s) here exactly, including the lead-in
> (e.g. 'manifested by two or more of the following conditions')."
> (p. X, col. Y)

Other sentences that change how the definition applies (conditions, exceptions,
"acute change from baseline", "in the absence of other causes", intended population):

> "..." (p. X)

## 3. Components

One row per atomic condition. Keep the paper's own units; add SI or MIMIC units in
Notes if they differ.

| # | Variable (paper's term) | Operator | Threshold | Unit as printed | Quote (p.) | Notes (units in MIMIC, alternatives such as "or PaCO2 ...") |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | | | | | | |
| C2 | | | | | | |

## 4. How components combine

- Rule as stated: e.g. "at least 2 of C1..C4", "C1 and (C2 or C3)", "score >= 2"
- Strict or non-strict at each boundary (> vs >=), as printed:
- Components that are themselves disjunctions over several variables
  (e.g. "RR > 20 or PaCO2 < 32"):

## 5. Time frame

| Question | What the paper says (quote or "not stated") |
| --- | --- |
| Over what window are values taken? | |
| Which value in that window (any, worst, latest, first)? | |
| Anchored to what event (admission, infection, onset)? | |
| Must the components hold at the same time? | |
| Is a change from baseline required? Whose baseline? | |

## 6. Population and preconditions

- Who the criterion is for (adults, ICU, suspected infection, ...):
- Preconditions stated in the paper (e.g. "suspected infection"):
- Exclusions stated (e.g. "in the absence of other known causes"):

## 7. Left vague or not observable

Each item here is either a hidden choice (an implementation must decide it) or out of
reach (no data can decide it). Say which.

| # | What is vague | Quote (p.) | Hidden choice or out of reach? | Why |
| --- | --- | --- | --- | --- |
| V1 | | | | |

## 8. Implementations compared

One subsection per script (e.g. mimic-code `mimic-iv/concepts/score/sirs.sql`, and the
derived tables it reads). Record what the code decides that section 7 or the paper
leaves open, or where it departs from the paper.

### <script name> (commit or date read)

| Question | What the code does | File:line |
| --- | --- | --- |
| Window (start, end, anchor) | | |
| Which value (min, max, latest) per variable | | |
| Data source per variable (table, itemid, specimen type) | | |
| Unit conversions, plausibility filters | | |
| Missing variable inside a component | | |
| Missing component in the combination | | |
| Join keys that could pull data from another stay | | |
| Ties and ordering | | |

New rows for `semantics/hidden_choices.md` (number them there, list the numbers here):

- HC-?: one line, with file:line

## 9. Hand-made test patients

3 to 5 tiny patients with the result THE PAPER implies (not the script). At least one
with a missing value, and at least one where the paper and the script disagree.

| Patient | Values (variable = value @ time) | Paper result (T/F/unknown) | Script result | Why they differ (HC-?) |
| --- | --- | --- | --- | --- |
| P1 | | | | |

## 10. Constructs needed (feeds the coverage table)

Tick what this criterion needs. Leave a construct unticked unless a quote or a
file:line above demands it.

| Construct | Needed? | Because (card section or file:line) |
| --- | --- | --- |
| comparison | | |
| and / or / not | | |
| at least k of | | |
| aggregate over a window (max, min, latest, earliest value) | | |
| window anchored to an event | | |
| point score (value bands to points) | | |
| sum of scores | | |
| earliest time when | | |
| default / is missing | | |
| declared assumption (e.g. baseline = 0) | | |

## 11. Open questions and decisions forced

- Question for the team or the instructor:
- Decision this card forces (link `decisions/NNNN-...md` once written):
