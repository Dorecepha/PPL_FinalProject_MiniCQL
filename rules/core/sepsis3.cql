// Paper-style predicate over a supplied current SOFA, baseline and acute context.
// The caller supplies infection evidence and establishes whether the comparison is acute.
// This variant has no automatic zero baseline and does not infer attribution or onset.
define Infection: suspected_infection or documented_infection
define AcuteIncrease: in_acute_context and sofa >= sum of (baseline_sofa, 2)
define Sepsis3: Infection and AcuteIncrease
report Sepsis3
