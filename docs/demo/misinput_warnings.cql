// Three mistakes that are valid MiniCQL. Run on Snapshot: each gets a warning.
// 1. Fahrenheit threshold: 100.4 is outside temperature's plausible range.
define Fever: temp > 100.4
// 2. "and" instead of "or": no temperature is both above 38 and below 36.
define Fever2: temp > 38 and temp < 36
// 3. Reversed comparison: "temp > 36" already covers "temp > 38".
define Fever3: temp > 38 or temp > 36
report Fever
