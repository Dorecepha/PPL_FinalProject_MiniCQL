// Singer et al. 2016, Table 1. Platelets in 10^3/uL.
// The input is a supplied platelet value in the nonnegative numeric domain.
score sofa_coagulation from platelets:
    [0, 20) -> 4
    [20, 50) -> 3
    [50, 100) -> 2
    [100, 150) -> 1
    [150, +inf) -> 0
report sofa_coagulation
