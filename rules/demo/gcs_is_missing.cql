// A missingness test. Snapshot page, any Rule B.
// Expected: warning "missingness tests can change known results as data is filled in".
// stay-06 (no data) is True: the only known answer on an empty stay, and it flips to False once GCS arrives.
define NoGCS: gcs is missing
report NoGCS
