# compare.py top_e2e: AFE/layout/sim/r2e/e2e_pads against AFE/layout/baseline

| check | corner | value | baseline | post-layout | change | limit | result |
|---|---|---|---|---|---|---|---|
| top_e2e | ff85 | offset_lsb | -40.304 | -17.733 | +22.57 | |change| <= 15 | FAIL |
| top_e2e | ff85 | inl_lo_lsb | 1.9954 | 1.2607 | -0.7346 | <= 3.1 | PASS |
| top_e2e | ff85 | amp_minus_adc_lsb | 0.077711 | 0.83936 | +0.7616 | <= 0.5 | FAIL |
| top_e2e | ff85 | gain_sine_code_db | 59.853 | 59.649 | -0.2038 | 58.8 .. 61 | PASS |
| top_e2e | ff85 | unresolved | 0 | 0 | +0 | <= 0 | PASS |
| top_e2e | ff85 | inl_all_lsb | 5.1116 | 4.4855 | -0.6261 |  |  |
| top_e2e | ff85 | vout_min_v | 1.2134 | 1.22 | +0.006536 |  |  |
| top_e2e | ff85 | vout_max_v | 2.1523 | 2.1389 | -0.01335 |  |  |
| top_e2e | ff85 | kick_max_mv | 448.3 | 542.58 | +94.27 |  |  |
| top_e2e | ss-40 | offset_lsb | -21.983 | -11.067 | +10.92 | |change| <= 15 | PASS |
| top_e2e | ss-40 | inl_lo_lsb | 0.40727 | 0.48613 | +0.07887 | <= 1 | PASS |
| top_e2e | ss-40 | amp_minus_adc_lsb | 0.054056 | 0.50823 | +0.4542 | <= 0.5 | FAIL |
| top_e2e | ss-40 | gain_sine_code_db | 59.978 | 59.801 | -0.1777 | 59 .. 61 | PASS |
| top_e2e | ss-40 | unresolved | 0 | 0 | +0 | <= 0 | PASS |
| top_e2e | ss-40 | inl_all_lsb | 0.96037 | 0.48613 | -0.4742 |  |  |
| top_e2e | ss-40 | vout_min_v | 1.1501 | 1.1608 | +0.01061 |  |  |
| top_e2e | ss-40 | vout_max_v | 2.1503 | 2.1391 | -0.01117 |  |  |
| top_e2e | ss-40 | kick_max_mv | 493.29 | 642.35 | +149.1 |  |  |
| top_e2e | typ | offset_lsb | -30.266 | -14.066 | +16.2 | |change| <= 15 | FAIL |
| top_e2e | typ | inl_lo_lsb | 0.78232 | 0.65086 | -0.1315 | <= 1 | PASS |
| top_e2e | typ | amp_minus_adc_lsb | 0.069007 | 0.7238 | +0.6548 | <= 0.5 | FAIL |
| top_e2e | typ | gain_sine_code_db | 59.994 | 59.796 | -0.1976 | 59 .. 61 | PASS |
| top_e2e | typ | unresolved | 0 | 0 | +0 | <= 0 | PASS |
| top_e2e | typ | inl_all_lsb | 2.7895 | 2.3023 | -0.4872 |  |  |
| top_e2e | typ | vout_min_v | 1.1497 | 1.1616 | +0.01186 |  |  |
| top_e2e | typ | vout_max_v | 2.1513 | 2.1394 | -0.01193 |  |  |
| top_e2e | typ | kick_max_mv | 444.26 | 601.67 | +157.4 |  |  |

RESULT compare top_e2e: FAIL  (10 PASS, 0 WARN, 5 FAIL, 0 missing)
