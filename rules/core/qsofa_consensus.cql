// Singer et al. 2016, p. 805. Apply to a supplied suspected-infection snapshot.
define FastBreath: resp >= 22
define LowPressure: sbp <= 100
define AlteredMentation: gcs < 15
define qsofa_consensus: at least 2 of (FastBreath, LowPressure, AlteredMentation)
report qsofa_consensus
