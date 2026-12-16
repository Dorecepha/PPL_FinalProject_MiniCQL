// Reference windows and missing component conventions for the SIRS comparison.
define TempMin: min temp within [icu_admission - 6 hours, icu_admission + 24 hours]
define TempMax: max temp within [icu_admission - 6 hours, icu_admission + 24 hours]
define HeartMax: max hr within [icu_admission - 6 hours, icu_admission + 24 hours]
define RespMax: max resp within [icu_admission - 6 hours, icu_admission + 24 hours]
define PaCO2Min: min paco2 within [icu_admission - 6 hours, icu_admission + 24 hours]
define WBCMin: min wbc within [icu_admission - 6 hours, icu_admission + 24 hours]
define WBCMax: max wbc within [icu_admission - 6 hours, icu_admission + 24 hours]
define BandsMax: max bands within [icu_admission - 6 hours, icu_admission + 24 hours]
define Fever: TempMax > 38 or TempMin < 36
define FastHeart: HeartMax > 90
define RespPositive: RespMax > 20 or PaCO2Min < 32
define WBCPositive: WBCMax > 12 or WBCMin < 4 or BandsMax > 10
// A partially observed component scores false if no observed input meets its criterion.
define FastBreath: RespPositive default (RespMax is missing and PaCO2Min is missing and RespPositive)
define BadWBC: WBCPositive default (WBCMin is missing and BandsMax is missing and WBCPositive)
// A completely unobserved component contributes zero to the total.
define FeverForScore: Fever default false
define HeartForScore: FastHeart default false
define BreathForScore: FastBreath default false
define WBCForScore: BadWBC default false
define SIRS: at least 2 of (FeverForScore, HeartForScore, BreathForScore, WBCForScore)
report SIRS, Fever, FastHeart, FastBreath, BadWBC
