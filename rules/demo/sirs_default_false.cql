define Fever: temp > 38 or temp < 36
define FastHeart: hr > 90
define FastBreath: resp > 20 or paco2 < 32
define BadWBC: wbc > 12 or wbc < 4 or bands > 10
define SIRS: at least 2 of (Fever, FastHeart, FastBreath, BadWBC)
define Screen: SIRS default false
report Screen
