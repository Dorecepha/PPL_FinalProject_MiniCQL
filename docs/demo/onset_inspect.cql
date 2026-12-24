// onset reports a time, not true/false. Timed page: use Inspect, not Run.
// Inspect shows its tokens, parse tree and AST. Run gives "expected a Boolean report" at line 6.
define HeartMax: max hr within [icu_admission - 6 hours, icu_admission + 24 hours]
onset first_tachycardia: earliest time when HeartMax > 90
    ordered by icu_admission
report first_tachycardia
