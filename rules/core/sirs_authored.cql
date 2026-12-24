// SIRS with authoring features: a provenance header, units on numbers, and
// expected-outcome examples the checker runs (decision 0032).
rule "SIRS (Bone 1992)" version "1.0" status research source "Bone 1992, Chest 101:1644, Table 1"
define Fever: temp > 38 'C' or temp < 36 'C'
define FastHeart: hr > 90 '/min'
define FastBreath: resp > 20 '/min' or paco2 < 32 'mmHg'
define BadWBC: wbc > 12 'K/uL' or wbc < 4 'K/uL' or bands > 10 '%'
define SIRS: at least 2 of (Fever, FastHeart, FastBreath, BadWBC)
report SIRS
example "fever and fast heart": temp = 39 'C', hr = 105 '/min' expect SIRS = true
example "all normal": temp = 37, hr = 80, resp = 16, paco2 = 40, wbc = 8, bands = 2 expect SIRS = false
example "one criterion, rest missing": hr = 105 expect SIRS = unknown
