define Fever: temp > 38 or temp < 36
define FastHeart: hr > 90
define FastBreath: resp > 20
define BadWBC: wbc > 12 or wbc < 4
define SIRS: at least 2 of (Fever, FastHeart, FastBreath, BadWBC)
report SIRS
