# MiniCQL semantics

The formal semantics of MiniCQL. The numbered rules define what the evaluator
does with a checked program, and the code and tests cite the same numbers.

## Rule 1. Values and evaluation context

Expressions have type `bool` or `num`. The Boolean domain is true (T), false (F),
and unknown (U). Numbers are finite exact decimal values or U. Unknown has the
type of its expression. Timestamp bindings and onset results live outside the
expression types.

Evaluation takes a patient, a stay, a scalar environment, and the event series
for that stay. A stay roster supplies contexts even for stays with no event rows.
An identifier resolves to a checked input or definition. In a scalar context,
an absent input is U. A series needs an explicit selection or aggregation to
become a scalar. Missing times and missing values are distinct. An event can be
known to exist even when its numeric value is unknown.

## Rule 2. Comparisons

Numeric operands of `<`, `<=`, `=`, `!=`, `>=`, and `>` must have compatible
units. A comparison with either operand U yields U. Otherwise it compares the
two numbers using the indicated relation. In particular, U equals U evaluates
to U. The checker rejects Boolean operands and chained comparisons.

## Rule 3. Boolean connectives

For the truth order F < U < T, `and` takes the minimum and `or` takes the
maximum. `not` exchanges F and T and preserves U. These are the [HL7 CQL 2.0.0
truth tables](https://cql.hl7.org/R2/09-b-cqlreference.html#logical-operators).
Precedence from tightest to loosest is comparison or atom, `not`, `and`, `or`.

## Rule 4. At least k of

For a nonempty list of n Boolean expressions, the checker requires an integer
`k` with 0 ≤ k ≤ n. Count T results as t and U results as u. If t ≥ k, the
result is T. If t + u < k, the result is F. In every other case it is U.
Repeated operands occupy distinct positions. For example, `at least 2 of`
applied to (T, U, F) yields U.

## Rule 5. Time windows and bins

A time window compares each candidate timestamp against two bounds in a common
time basis. An open lower bound requires `time > lower` and a closed one
requires `time >= lower`. An open upper bound requires `time < upper` and a
closed one requires `time <= upper`. Equal endpoints select a single instant
when both ends are closed. A statically reversed interval is a checker error.
A dynamically reversed interval or an unknown bound produces an unknown
selection. A known interval that selects zero events is an empty selection.

A binning declaration independently supplies a known origin, a positive width,
and one of the two boundary conventions `[start, end)` or `(start, end]`.
Bin endpoints are origin plus integer multiples of the width. Each exact
timestamp belongs to one bin, including at shared boundaries. A derived
aggregate series declares its timestamp label, such as the bin end. An outer
window filters those labels while each inner aggregate uses its own window.
For example, an outer selection starting 48 hours before an anchor can admit
a 24-hour aggregate whose input window reaches back 72 hours.

Date-only data cannot establish an exact sub-day position. Exact-time rules
require an exact timestamp or an explicit rule-level conversion policy.

## Rule 6. Aggregates

`min` and `max` select the least or greatest known numeric value in the
selected series. An unknown selection or a selection with no known numeric
values yields U. Each known value must use the declared series unit. Timestamps
select rows and arithmetic operates on their values.

A series can contain measurements or administration records. MiniCQL
uses U for missing measurements and requires explicit, interval-scoped evidence
of complete administration capture before record absence can produce zero.
Variable kind alone is insufficient. The schema would need the variable kind
and the relevant coverage intervals. Until this contract is approved and that
metadata exists, ordinary lookup and aggregation use U for absent inputs.

## Rule 7. Missingness and defaults

`x is missing` yields T for U and F for a known value. `x is not missing` is
its Kleene negation. `x default y` requires both operands to have the same type
and compatible units. It returns y when x is U and x otherwise. A default can
apply to a raw input before scoring, to the result of a score, or to an aggregate
result. Its position selects the evaluation order. A checker warning records
uses of missingness tests and defaults.

## Rule 8. Band scores and sums

A band score maps a known number to the points assigned to its unique interval.
Bands state each finite edge's inclusivity explicitly. The checker rejects
overlaps and gaps in the declared input domain. An unknown or out-of-domain
input yields U. Use adjacent intervals such as `[3.5, 5.0)` and `[5.0, +∞)`
when a rule declares a continuous-domain interpretation of adjacent bands.
A paper's rounding or gap-closing convention must be declared before encoding
that interpretation.

A numeric sum yields U if any operand is U and otherwise adds its operands.
A score assembled from alternatives may use the maximum of the known
applicable scores. That maximum yields U when all alternatives are U. A
subsequent `default` can replace that U for the combined score.

## Rule 9. Earliest qualifying time

`earliest` is a statement that binds a time for reporting. It evaluates a
Boolean predicate against finite candidate records. Only candidates with
predicate T and a known primary ordering time are eligible. The mandatory
`ordered by` list starts with that time. It compares candidates
lexicographically in ascending order with U after known secondary keys.
Keys must be available from the checked evaluation context and preserve the
precision declared by the source. The statement reports the primary ordering
time by default. A reference rule may explicitly name a different timestamp
from the selected candidate, in which case that timestamp must be the last
ordering key so identical keys always produce identical results. If no
candidate is eligible, the onset result is U.

## Rule 10. Assumptions, definitions, and reports

An `assume` binds a checked, typed constant and attaches its declaration to
the evaluation output. For a declared baseline B, comparing a score with
B + 2 expresses the corresponding threshold without a history lookup.
Definitions must be acyclic and names unambiguous. A report projects named
definitions and onset bindings. An omitted external result decodes to U
when only that output is available. Reference output can suppress rows in an
explicit projection while the evaluator retains its result for each stay.
Both evaluation modes use these rules. Rule declarations and reference
projection describe any differences.

## Rule 11. Information refinement

Write x ⊑ y when x = y or x = U. This information order is distinct from the
truth order in Rule 3. In a fixed scalar environment refined pointwise, every
expression built from variables, constants, comparisons, Kleene connectives,
and `at least k of` is monotone under ⊑. Comparisons with known operands
retain their result. A known Kleene result follows from inputs whose known
values persist. For Rule 4, t cannot decrease and t + u cannot increase.
Composing these facts proves the claim by structural induction.

The claim is about filling unknown scalar inputs while preserving known ones.
Adding events can change a previously known aggregate and falls outside this
claim. A missingness test gives T at U and F at a known input. Boolean
`default false` gives F at U and T at T. Neither result pair is ordered by ⊑.
Likewise, a numeric default can change one known number into another. An onset
can move earlier as more candidates become eligible.
