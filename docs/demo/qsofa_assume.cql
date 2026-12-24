// A declared assumption. Snapshot page, Rule B = rules/core/qsofa_consensus.cql.
// Expected: warning "rule uses a declared assumption" at line 3; the value appears in each stay's evidence.
assume resp_cutoff = 22
define FastBreath: resp >= resp_cutoff
define LowPressure: sbp <= 100
define AlteredMentation: gcs < 15
define qsofa_assumed: at least 2 of (FastBreath, LowPressure, AlteredMentation)
report qsofa_assumed
