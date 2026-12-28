// Checker error: a gap in a band table (20 to 22 is covered by no band). Snapshot page.
// Expected: "gap between score bands". Nothing runs.
score breath_pts from resp:
    [0, 20) -> 0
    [22, +inf) -> 1
define fast: breath_pts >= 1
report fast
