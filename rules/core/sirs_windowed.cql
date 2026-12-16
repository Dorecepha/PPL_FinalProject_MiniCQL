// ICU admission window from the pinned SIRS reference. Missing components use Kleene logic.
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
define FastBreath: RespMax > 20 or PaCO2Min < 32
define BadWBC: WBCMax > 12 or WBCMin < 4 or BandsMax > 10
define SIRS: at least 2 of (Fever, FastHeart, FastBreath, BadWBC)
report SIRS
