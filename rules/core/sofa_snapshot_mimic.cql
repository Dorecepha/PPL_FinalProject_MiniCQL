// Pinned MIMIC-IV SOFA query, scorecalc stage. Inputs are preselected scalar values.
// See decision 0017 for band interpretations and the snapshot's scope.
score respiration_supported from pf_supported:
    [0, 100) -> 4
    [100, 200) -> 3
    [200, 300) -> 2
    [300, 400) -> 1
    [400, +inf) -> 0
score respiration_unsupported from pf_unsupported:
    [0, 300) -> 2
    [300, 400) -> 1
    [400, +inf) -> 0
define sofa_respiration: max of (respiration_supported, respiration_unsupported)

score sofa_coagulation from platelets:
    [0, 20) -> 4
    [20, 50) -> 3
    [50, 100) -> 2
    [100, 150) -> 1
    [150, +inf) -> 0
score sofa_liver from bilirubin:
    [0, 1.2) -> 0
    [1.2, 2.0) -> 1
    [2.0, 6.0) -> 2
    [6.0, 12.0) -> 3
    [12.0, +inf) -> 4

score cardiovascular_map from map_min:
    [0, 70) -> 1
    [70, +inf) -> 0
score cardiovascular_dopamine from dopamine:
    [0, 0] -> 0
    (0, 5] -> 2
    (5, 15] -> 3
    (15, +inf) -> 4
score cardiovascular_dobutamine from dobutamine:
    [0, 0] -> 0
    (0, +inf) -> 2
score cardiovascular_epinephrine from epinephrine:
    [0, 0.1] -> 3
    (0.1, +inf) -> 4
score cardiovascular_norepinephrine from norepinephrine:
    [0, 0.1] -> 3
    (0.1, +inf) -> 4
define sofa_cardiovascular: max of (cardiovascular_map, cardiovascular_dopamine,
    cardiovascular_dobutamine, cardiovascular_epinephrine, cardiovascular_norepinephrine)

score sofa_cns from gcs:
    [3, 6) -> 4
    [6, 10) -> 3
    [10, 13) -> 2
    [13, 15) -> 1
    [15, 15] -> 0

score renal_creatinine from creatinine:
    [0, 1.2) -> 0
    [1.2, 2.0) -> 1
    [2.0, 3.5) -> 2
    [3.5, 5.0) -> 3
    [5.0, +inf) -> 4
score renal_urine from urine_output:
    [0, 200) -> 4
    [200, 500) -> 3
    [500, +inf) -> 0
define sofa_renal: max of (renal_creatinine, renal_urine)

define sofa_snapshot: sum of (sofa_respiration, sofa_coagulation, sofa_liver,
    sofa_cardiovascular, sofa_cns, sofa_renal)
define sofa_snapshot_defaulted: sum of (sofa_respiration default 0,
    sofa_coagulation default 0, sofa_liver default 0, sofa_cardiovascular default 0,
    sofa_cns default 0, sofa_renal default 0)
report sofa_respiration, sofa_coagulation, sofa_liver, sofa_cardiovascular, sofa_cns,
    sofa_renal, sofa_snapshot, sofa_snapshot_defaulted
