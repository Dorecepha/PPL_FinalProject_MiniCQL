// Checker error: units. Snapshot page.
// Expected: "max requires compatible units" (beats/min vs breaths/min). Nothing runs.
define worst: max of (hr, resp)
define high: worst > 90
report high
