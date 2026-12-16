// Seymour et al. 2016, Table 4. Apply to a supplied suspected-infection snapshot.
define FastBreath: resp >= 22
define LowPressure: sbp <= 100
define AlteredMentation: gcs <= 13
define qsofa_seymour: at least 2 of (FastBreath, LowPressure, AlteredMentation)
report qsofa_seymour
