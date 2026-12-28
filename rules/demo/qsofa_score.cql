// qSOFA written as points: score bands + sum of. Snapshot page, Rule B = rules/core/qsofa_consensus.cql.
// Expected: same buckets as the reference (3 Both flag, 2 Neither, 1 Unknown).
score breath_pts from resp:
    [0, 22) -> 0
    [22, +inf) -> 1
score bp_pts from sbp:
    [0, 100] -> 1
    (100, +inf) -> 0
score mind_pts from gcs:
    [3, 15) -> 1
    [15, 15] -> 0
define total: sum of (breath_pts, bp_pts, mind_pts)
define qsofa_points: total >= 2
report qsofa_points
