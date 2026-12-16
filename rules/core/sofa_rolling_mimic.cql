// Hour-end series of raw SOFA components. Each label is one consecutive elapsed hour.
define respiration_24h: (max respiration within (sofa_time - 24 hours, sofa_time]) default 0
define coagulation_24h: (max coagulation within (sofa_time - 24 hours, sofa_time]) default 0
define liver_24h: (max liver within (sofa_time - 24 hours, sofa_time]) default 0
define cardiovascular_24h: (max cardiovascular within (sofa_time - 24 hours, sofa_time]) default 0
define cns_24h: (max cns within (sofa_time - 24 hours, sofa_time]) default 0
define renal_24h: (max renal within (sofa_time - 24 hours, sofa_time]) default 0
define sofa_24h: sum of (respiration_24h, coagulation_24h, liver_24h,
    cardiovascular_24h, cns_24h, renal_24h)
report sofa_24h, respiration_24h, coagulation_24h, liver_24h, cardiovascular_24h, cns_24h, renal_24h
