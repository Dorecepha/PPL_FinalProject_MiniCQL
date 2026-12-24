# 0031. Answer a rule author's mistakes in their terms

Status: implemented for local testing (2026-12-24)

## Decision

Treat mistakes in rule text in four layers, each catching what the one
before cannot:

1. **Syntax messages in plain words.** Rewrite ANTLR messages: token names
   become "a number" or "a name", a misspelled keyword gets "did you mean
   'define'?", a chained comparison is named as such, and an error caused by
   a line that stops early is reported at the end of that line, not on the
   next one. Keep only the first lexical or syntax error, because later ones
   usually cascade from it.
2. **Name suggestions.** An undefined name suggests the closest input or
   definition ("did you mean 'temp'?").
3. **Plausible ranges.** An input may declare the closed range a real reading
   can take. The workbench cohorts use the reference SQL's own filters
   (HC-12): temperature 10 to 50 °C, heart rate 0 to 300, respiratory rate
   0 to 70, systolic pressure 0 to 400, bands 0 to 100 %, and GCS 3 to 15.
   A threshold outside the range is a warning: `temp > 100.4` is almost
   certainly Fahrenheit.
4. **Suspicious logic (Z3).** Assuming every input is known and within its
   range, warn when a Boolean definition can never be true, is always true,
   or has an `and`/`or` side that the other side already decides
   (`temp > 38 or temp > 36`).

All four are messages or warnings. No rule's results change.

## Why

The instructor asked how a doctor's misinput is handled. Errors that break a
rule were already caught, but the messages were written for programmers, and
three realistic mistakes passed silently while producing believable results:
a Fahrenheit threshold, `and` instead of `or`, and a reversed comparison.
These are the most dangerous kind, because the rule runs.

## Alternatives considered

- Reject out-of-range thresholds as errors. A study may deliberately use an
  extreme cut-off, so the author keeps the final say.
- Report every syntax error ANTLR finds. Its recovery produces follow-on
  errors that point at correct text and confuse non-programmers.
- Check vacuity by sampling stays. A cohort can miss the one case that makes
  a definition satisfiable; Z3 decides it for every plausible reading.
