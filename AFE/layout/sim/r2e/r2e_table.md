# R2E r2e_table.md (written by mk_tables_r2e.py; limits = AFE/layout/accept_limits.json, unchanged)

| case | rows with a limit | with the pad | without the pad | rows worse with the pad |
|---|---|---|---|---|
| stim_pads | 21 | 18 PASS / 0 WARN / 3 FAIL | 3 FAIL | 0 |
| e2e_pads | 15 | 10 PASS / 0 WARN / 5 FAIL | 5 FAIL | 0 |
| supply_pads_2mhz | 5 | 5 PASS / 0 WARN / 0 FAIL | 0 FAIL | 0 |
| supply_pads_3mhz | 5 | 3 PASS / 0 WARN / 2 FAIL | 2 FAIL | 0 |

## stim_pads

source: AFE/layout/sim/r2e/stim_pads (with pads), AFE/layout/sim/post (without)

| check | corner | value | without pad | with pad | delta | limit | margin without | margin with | without -> with |
|---|---|---|---|---|---|---|---|---|---|
| top_stim | ff85 | rec_dev_mv | 0 | 0 | 0 | <= 5 | 5 | 5 | PASS -> PASS |
| top_stim | ff85 | out_dev_mv | 3.757 | 4.8245 | 1.0675 | <= 50 | 46.243 | 45.176 | PASS -> PASS |
| top_stim | ff85 | rec_dev_mv_leak | 0 | 0 | 0 | <= 5 | 5 | 5 | PASS -> PASS |
| top_stim | ff85 | out_dev_mv_leak | 3.7569 | 4.8247 | 1.0678 | <= 50 | 46.243 | 45.175 | PASS -> PASS |
| top_stim | ff85 | final_v | 1.653 | 1.653 | 2.8263e-06 | 1.6 .. 1.7 | 0.046964 | 0.046961 | PASS -> PASS |
| top_stim | ff85 | final_v_leak | 1.6526 | 1.6529 | 0.00024751 | 1.6 .. 1.7 | 0.04739 | 0.047142 | PASS -> PASS |
| top_stim | ff85 | t_1mv_s | 5.1865 | 5.1886 | 0.0020657 | <= 4.5 | -0.6865 | -0.68857 | FAIL -> FAIL |
| top_stim | ss-40 | rec_dev_mv | 1e-05 | 1e-05 | 0 | <= 5 | 5 | 5 | PASS -> PASS |
| top_stim | ss-40 | out_dev_mv | 1.1948 | 1.3449 | 0.15013 | <= 50 | 48.805 | 48.655 | PASS -> PASS |
| top_stim | ss-40 | rec_dev_mv_leak | 1e-05 | 1e-05 | 0 | <= 5 | 5 | 5 | PASS -> PASS |
| top_stim | ss-40 | out_dev_mv_leak | 1.1985 | 1.3283 | 0.12974 | <= 50 | 48.801 | 48.672 | PASS -> PASS |
| top_stim | ss-40 | final_v | 1.6512 | 1.6512 | -8.225e-05 | 1.6 .. 1.7 | 0.048761 | 0.048843 | PASS -> PASS |
| top_stim | ss-40 | final_v_leak | 1.651 | 1.6513 | 0.00024701 | 1.6 .. 1.7 | 0.048973 | 0.048726 | PASS -> PASS |
| top_stim | ss-40 | t_1mv_s | 4.8747 | 4.8096 | -0.06507 | <= 4.5 | -0.37471 | -0.30964 | FAIL -> FAIL |
| top_stim | typ | rec_dev_mv | 0 | 0 | 0 | <= 5 | 5 | 5 | PASS -> PASS |
| top_stim | typ | out_dev_mv | 2.9615 | 3.8635 | 0.90193 | <= 50 | 47.038 | 46.137 | PASS -> PASS |
| top_stim | typ | rec_dev_mv_leak | 0 | 1e-05 | 1e-05 | <= 5 | 5 | 5 | PASS -> PASS |
| top_stim | typ | out_dev_mv_leak | 2.9603 | 3.8655 | 0.90512 | <= 50 | 47.04 | 46.135 | PASS -> PASS |
| top_stim | typ | final_v | 1.6529 | 1.6527 | -0.00028211 | 1.6 .. 1.7 | 0.047054 | 0.047336 | PASS -> PASS |
| top_stim | typ | final_v_leak | 1.6529 | 1.6529 | -1.4127e-05 | 1.6 .. 1.7 | 0.047063 | 0.047077 | PASS -> PASS |
| top_stim | typ | t_1mv_s | 5.2278 | 5.1459 | -0.081928 | <= 4.5 | -0.72782 | -0.64589 | FAIL -> FAIL |

## e2e_pads

source: AFE/layout/sim/r2e/e2e_pads (with pads), AFE/layout/sim/post (without)

| check | corner | value | without pad | with pad | delta | limit | margin without | margin with | without -> with |
|---|---|---|---|---|---|---|---|---|---|
| top_e2e | ff85 | offset_lsb | -17.734 | -17.733 | 0.00087641 | |change| <= 15 | - | - | FAIL -> FAIL |
| top_e2e | ff85 | inl_lo_lsb | 1.2596 | 1.2607 | 0.0011531 | <= 3.1 | 1.8404 | 1.8393 | PASS -> PASS |
| top_e2e | ff85 | amp_minus_adc_lsb | 0.83441 | 0.83936 | 0.0049517 | <= 0.5 | -0.33441 | -0.33936 | FAIL -> FAIL |
| top_e2e | ff85 | gain_sine_code_db | 59.647 | 59.649 | 0.002024 | 58.8 .. 61 | 0.84725 | 0.84927 | PASS -> PASS |
| top_e2e | ff85 | unresolved | 0 | 0 | 0 | <= 0 | 0 | 0 | PASS -> PASS |
| top_e2e | ss-40 | offset_lsb | -11.05 | -11.067 | -0.017163 | |change| <= 15 | - | - | PASS -> PASS |
| top_e2e | ss-40 | inl_lo_lsb | 0.49014 | 0.48613 | -0.0040041 | <= 1 | 0.50986 | 0.51387 | PASS -> PASS |
| top_e2e | ss-40 | amp_minus_adc_lsb | 0.51649 | 0.50823 | -0.0082601 | <= 0.5 | -0.016488 | -0.0082278 | FAIL -> FAIL |
| top_e2e | ss-40 | gain_sine_code_db | 59.798 | 59.801 | 0.0028473 | 59 .. 61 | 0.7979 | 0.80075 | PASS -> PASS |
| top_e2e | ss-40 | unresolved | 0 | 0 | 0 | <= 0 | 0 | 0 | PASS -> PASS |
| top_e2e | typ | offset_lsb | -14.063 | -14.066 | -0.0022416 | |change| <= 15 | - | - | FAIL -> FAIL |
| top_e2e | typ | inl_lo_lsb | 0.65142 | 0.65086 | -0.00056078 | <= 1 | 0.34858 | 0.34914 | PASS -> PASS |
| top_e2e | typ | amp_minus_adc_lsb | 0.72039 | 0.7238 | 0.0034147 | <= 0.5 | -0.22039 | -0.2238 | FAIL -> FAIL |
| top_e2e | typ | gain_sine_code_db | 59.796 | 59.796 | 0 | 59 .. 61 | 0.79614 | 0.79614 | PASS -> PASS |
| top_e2e | typ | unresolved | 0 | 0 | 0 | <= 0 | 0 | 0 | PASS -> PASS |

## supply_pads_2mhz

source: AFE/layout/sim/r2e/supply_pads_2mhz (with pads), AFE/layout/sim/post (without)

| check | corner | value | without pad | with pad | delta | limit | margin without | margin with | without -> with |
|---|---|---|---|---|---|---|---|---|---|
| top_supply | ff-40 | dt_max_lsb | 0.147 | 0.146 | -0.001 | <= 0.5 | 0.353 | 0.354 | PASS -> PASS |
| top_supply | ff-40 | dres_max_lsb | 0 | 0 | 0 | <= 0.5 | 0.5 | 0.5 | PASS -> PASS |
| top_supply | ff-40 | failed | 0 | 0 | 0 | <= 0 | 0 | 0 | PASS -> PASS |
| top_supply | typ | dt_max_lsb | 0.073 | 0.07 | -0.003 | <= 0.5 | 0.427 | 0.43 | PASS -> PASS |
| top_supply | typ | failed | 0 | 0 | 0 | <= 0 | 0 | 0 | PASS -> PASS |

## supply_pads_3mhz

source: AFE/layout/sim/r2e/supply_pads_3mhz (with pads), AFE/layout/sim/r2d/rep3 (without)

| check | corner | value | without pad | with pad | delta | limit | margin without | margin with | without -> with |
|---|---|---|---|---|---|---|---|---|---|
| top_supply | ff-40 | dt_max_lsb | 0.757 | 0.753 | -0.004 | <= 0.5 | -0.257 | -0.253 | FAIL -> FAIL |
| top_supply | ff-40 | dres_max_lsb | 0 | 0 | 0 | <= 0.5 | 0.5 | 0.5 | PASS -> PASS |
| top_supply | ff-40 | failed | 0 | 0 | 0 | <= 0 | 0 | 0 | PASS -> PASS |
| top_supply | typ | dt_max_lsb | 0.682 | 0.681 | -0.001 | <= 0.5 | -0.182 | -0.181 | FAIL -> FAIL |
| top_supply | typ | failed | 0 | 0 | 0 | <= 0 | 0 | 0 | PASS -> PASS |
