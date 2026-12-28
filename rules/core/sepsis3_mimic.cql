// Reference convention: supplied paired infection evidence and explicit zero baseline.
assume baseline_sofa = 0
define qualifies: suspected_infection and sofa_24h >= sum of (baseline_sofa, 2)
onset sepsis3_onset: earliest time when qualifies
    at sofa_time within [suspicion_time - 48 hours, suspicion_time + 24 hours]
    ordered by suspicion_time, antibiotic_time, culture_time, sofa_time return sofa_time
report sepsis3_onset
