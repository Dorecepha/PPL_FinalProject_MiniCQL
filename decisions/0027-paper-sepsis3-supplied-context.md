# 0027. Use supplied context for the paper-style Sepsis-3 predicate

Status: implemented for local testing

## Decision

Compare a supplied current SOFA with a supplied baseline plus two points
within a caller-established acute context and with suspected or documented
infection. Use Kleene logic for unknown inputs. The rule binds no automatic
baseline. This applies the existing numbered semantics for inputs,
comparisons, Boolean logic, and numeric sums.

The caller supplies infection evidence, the two SOFA values, and whether
they form an acute comparison. The predicate has a Boolean report. The
existing reference rule defines a separate onset result under its declared
zero baseline and reference windows.

## Why

The criterion card leaves the acute interval unquantified and the source
data does not establish a preexisting baseline. The supplied inputs let the
corpus express the stated comparison without inventing those facts.

## Alternatives considered

- Borrow the reference window and baseline. This would inherit the
  implementation choices the two corpus variants are meant to expose.
- Infer attribution or baseline from the demo measurements. The data contract
  does not provide either inference.
