# 0032. Units, examples, provenance and dependencies for rule authors

Status: implemented for local testing (2026-12-24)

## Decision

Apply the design audit's recommendations for rule authors:

1. **Units on numbers.** A number in a comparison may carry a quoted unit:
   `temp > 38 'C'`, `hr > 90 '/min'`. The checker accepts the input's own
   unit or a listed alias (UCUM spellings such as `'Cel'` included, see
   `engine/units.py`). Every unit has a plain-keyboard spelling (`'C'`,
   `'bpm'`, `'K/uL'`), and the hints use it, so no one needs the degree sign
   or µ. An unknown unit lists the spellings the input accepts. A wrong unit is an error with a hint:
   `100.4 'F'` gives "100.4 °F is 38.0 °C, so write 38.0 'C'". Units are
   checked, never converted. Bare numbers stay legal without a warning, so
   existing rules are unchanged.
2. **Examples.** `example "label": temp = 39, hr = 105 expect SIRS = true`.
   Inputs left out are missing, so `expect ... = unknown` is testable. The
   checker runs every example after a successful check, and each mismatch is
   an error. Examples may set only true/false and number inputs.
3. **Rule header.** An optional first line,
   `rule "SIRS" version "1.0" status research source "Bone 1992"`, with
   status draft, research or validated. The Run page shows it above the
   results.
4. **Dependencies.** The inspector lists what each definition reads and uses,
   and what uses it, including definitions nothing uses.

New reserved words: `rule`, `version`, `status`, `source`, `example`,
`expect`, `unknown`. One test named a definition `example` and was renamed.
`rules/core/sirs_authored.cql` uses every feature and gives the same results
as `sirs.cql`.

## Why

The audit compared MiniCQL with CQL (quantities with UCUM units), Arden
Syntax (maintenance and library slots in every module), Bonnie (testing
logic against a test-patient deck) and the Cognitive Dimensions framework
(hidden dependencies). Units remove the cause of unit typos instead of
catching their symptoms with plausible ranges. Examples let a clinician
state intended outcomes in the rule itself. The header keeps a rule's
source with the rule when the file is shared.

## Alternatives considered

- Convert units automatically. Silent conversion would hide the author's
  mistake, which is the opposite of the project's aim.
- Warn on every bare number. All 23 existing rule files would warn, burying
  the warnings that matter.
- Put examples in a separate test file. Keeping them in the rule means they
  travel with it, as Arden keeps its library slots with the logic.
- Contextual keywords, so `example` stays a legal name. It would change every
  golden parse tree for one name.
