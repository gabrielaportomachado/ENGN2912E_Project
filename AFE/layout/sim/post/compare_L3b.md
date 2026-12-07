# compare.py L3b: AFE/layout/sim/post against AFE/layout/baseline

| check | corner | value | baseline | post-layout | change | limit | result |
|---|---|---|---|---|---|---|---|
| bias_startup | typ | t90_n8_ms | 3.7147 | 3.7092 | -0.005506 | <= 4500 | PASS |
| bias_startup | typ | settled_n8 | 1 | 1 | +0 | >= 1 | PASS |
| bias_startup | typ | vcm_v | 1.6489 | 1.6491 | +0.0001579 | |change| <= 0.005 | PASS |
| bias_startup | typ | vrs_v | 1.0282 | 1.0281 | -5.554e-05 | |change| <= 0.03 | PASS |
| bias_startup | typ | i_sink_n8_ua | 169.5 | 170.41 | +0.9066 | x / baseline 0.9 .. 1.1 | PASS |
| bias_startup | ff85 | t90_n8_ms | 1.0052 | 1.0048 | -0.0004948 | <= 4500 | PASS |
| bias_startup | ff85 | settled_n8 | 1 | 1 | +0 | >= 1 | PASS |
| bias_startup | ff85 | vcm_v | 1.6486 | 1.6488 | +0.0001475 | |change| <= 0.005 | PASS |
| bias_startup | ff85 | vrs_v | 1.2221 | 1.2223 | +0.0001924 | |change| <= 0.03 | PASS |
| bias_startup | ff85 | i_sink_n8_ua | 272.94 | 272.62 | -0.3277 | x / baseline 0.9 .. 1.1 | PASS |
| bias_startup | ss-40 | t90_n8_ms | 3564.8 | 3618.5 | +53.7 | <= 4500 | PASS |
| bias_startup | ss-40 | settled_n8 | 1 | 1 | +0 | >= 1 | PASS |
| bias_startup | ss-40 | vcm_v | 1.6491 | 1.6493 | +0.0002097 | |change| <= 0.005 | PASS |
| bias_startup | ss-40 | vrs_v | 0.81435 | 0.81407 | -0.0002765 | |change| <= 0.03 | PASS |
| bias_startup | ss-40 | i_sink_n8_ua | 106.16 | 107.84 | +1.681 | x / baseline 0.9 .. 1.1 | PASS |
| top_e2e | typ | offset_lsb | -30.266 | -14.063 | +16.2 | |change| <= 15 | FAIL |
| top_e2e | typ | inl_lo_lsb | 0.78232 | 0.65142 | -0.1309 | <= 1 | PASS |
| top_e2e | typ | amp_minus_adc_lsb | 0.069007 | 0.72039 | +0.6514 | <= 0.5 | FAIL |
| top_e2e | typ | gain_sine_code_db | 59.994 | 59.796 | -0.1976 | 59 .. 61 | PASS |
| top_e2e | typ | unresolved | 0 | 0 | +0 | <= 0 | PASS |
| top_e2e | typ | inl_all_lsb | 2.7895 | 2.3031 | -0.4864 |  |  |
| top_e2e | typ | vout_min_v | 1.1497 | 1.1616 | +0.01185 |  |  |
| top_e2e | typ | vout_max_v | 2.1513 | 2.1394 | -0.01193 |  |  |
| top_e2e | typ | kick_max_mv | 444.26 | 601.86 | +157.6 |  |  |
| top_e2e | ff85 | offset_lsb | -40.304 | -17.734 | +22.57 | |change| <= 15 | FAIL |
| top_e2e | ff85 | inl_lo_lsb | 1.9954 | 1.2596 | -0.7358 | <= 3.1 | PASS |
| top_e2e | ff85 | amp_minus_adc_lsb | 0.077711 | 0.83441 | +0.7567 | <= 0.5 | FAIL |
| top_e2e | ff85 | gain_sine_code_db | 59.853 | 59.647 | -0.2059 | 58.8 .. 61 | PASS |
| top_e2e | ff85 | unresolved | 0 | 0 | +0 | <= 0 | PASS |
| top_e2e | ff85 | inl_all_lsb | 5.1116 | 4.4877 | -0.6239 |  |  |
| top_e2e | ff85 | vout_min_v | 1.2134 | 1.22 | +0.006535 |  |  |
| top_e2e | ff85 | vout_max_v | 2.1523 | 2.1389 | -0.01335 |  |  |
| top_e2e | ff85 | kick_max_mv | 448.3 | 542.52 | +94.22 |  |  |
| top_e2e | ss-40 | offset_lsb | -21.983 | -11.05 | +10.93 | |change| <= 15 | PASS |
| top_e2e | ss-40 | inl_lo_lsb | 0.40727 | 0.49014 | +0.08287 | <= 1 | PASS |
| top_e2e | ss-40 | amp_minus_adc_lsb | 0.054056 | 0.51649 | +0.4624 | <= 0.5 | FAIL |
| top_e2e | ss-40 | gain_sine_code_db | 59.978 | 59.798 | -0.1806 | 59 .. 61 | PASS |
| top_e2e | ss-40 | unresolved | 0 | 0 | +0 | <= 0 | PASS |
| top_e2e | ss-40 | inl_all_lsb | 0.96037 | 0.49014 | -0.4702 |  |  |
| top_e2e | ss-40 | vout_min_v | 1.1501 | 1.1607 | +0.0106 |  |  |
| top_e2e | ss-40 | vout_max_v | 2.1503 | 2.1391 | -0.01117 |  |  |
| top_e2e | ss-40 | kick_max_mv | 493.29 | 642.52 | +149.2 |  |  |
| top_supply | typ | dt_max_lsb | 0.016 | 0.682 | +0.666 | <= 0.5 | FAIL |
| top_supply | typ | dres_max_lsb | 0.174 | 0.078 | -0.096 | <= 0.5 | PASS |
| top_supply | typ | dres_max_lsb | 0.174 | 0.078 | -0.096 |  |  |
| top_supply | typ | failed | 0 | 0 | +0 | <= 0 | PASS |
| top_supply | typ | dcode_max | 1 | 1 | +0 |  |  |
| top_supply | typ | droop_dac_mv | 0.06 | 0.02 | -0.04 |  |  |
| top_supply | typ | droop_main_mv | 3.64 | 4.7 | +1.06 |  |  |
| top_supply | ff-40 | dt_max_lsb | 0.04 | 0.757 | +0.717 | <= 0.5 | FAIL |
| top_supply | ff-40 | dres_max_lsb | 0.559 | 0 | -0.559 | <= 0.8 | PASS |
| top_supply | ff-40 | dres_max_lsb | 0.559 | 0 | -0.559 | <= 0.5 | PASS |
| top_supply | ff-40 | failed | 0 | 0 | +0 | <= 0 | PASS |
| top_supply | ff-40 | dcode_max | 1 | 2 | +1 |  |  |
| top_supply | ff-40 | droop_dac_mv | 1.1 | 0.29 | -0.81 |  |  |
| top_supply | ff-40 | droop_main_mv | 6.8 | 10.22 | +3.42 |  |  |
| top_xtalk | typ | victim_conv_lsb | 0.00049648 | 0.0038478 | +0.003351 | <= 0.5 | PASS |
| top_xtalk | typ | dcode_conv | 0 | 0 | +0 |  |  |
| top_xtalk | typ | victim_peak_mv | 0.883 | 0.646 | -0.237 |  |  |
| top_xtalk | typ | kick_mv | 330 | 417 | +87 |  |  |
| top_xtalk | typ | floor_lsb | 0 | 0 | +0 |  |  |
| top_pwrup8 | typ | err_max_mv | 0.81196 | 10.295 | +9.483 | <= 10 | FAIL |
| top_pwrup8 | typ | vrs_dip_mv | 7.4142 | 54.492 | +47.08 | change <= +30 | WARN |
| top_pwrup8 | typ | latched_before | 4 | 4 | +0 |  |  |
| top_pwrup8 | ff85 | err_max_mv | 0.4723 | 8.7594 | +8.287 | <= 10 | PASS |
| top_pwrup8 | ff85 | vrs_dip_mv | 7.0923 | 51.045 | +43.95 | change <= +30 | WARN |
| top_pwrup8 | ff85 | latched_before | 4 | 4 | +0 |  |  |
| top_pwrup8 | ss-40 | err_max_mv | 1.1909 | 14.809 | +13.62 | <= 10 | FAIL |
| top_pwrup8 | ss-40 | vrs_dip_mv | 7.596 | 1585.1 | +1577 | change <= +30 | WARN |
| top_pwrup8 | ss-40 | latched_before | 4 | 3 | -1 |  |  |
| top_stim | typ | rec_dev_mv | 0 | 0 | +0 | <= 5 | PASS |
| top_stim | typ | out_dev_mv | 0.031703 | 2.9615 | +2.93 | <= 50 | PASS |
| top_stim | typ | rec_dev_mv_leak | 0 | 0 | +0 | <= 5 | PASS |
| top_stim | typ | out_dev_mv_leak | 0.031606 | 2.9603 | +2.929 | <= 50 | PASS |
| top_stim | typ | final_v | 1.6506 | 1.6529 | +0.002348 | 1.6 .. 1.7 | PASS |
| top_stim | typ | final_v_leak | 1.6506 | 1.6529 | +0.002352 | 1.6 .. 1.7 | PASS |
| top_stim | typ | t_1mv_s | 0.67285 | 5.2278 | +4.555 | <= 4.5 | FAIL |
| top_stim | typ | e_swing_v | 1.0218 | 1.0218 | +4.22e-05 |  |  |
| top_stim | typ | e_resid_mv | 1e-05 | 1e-05 | +0 |  |  |
| top_stim | ff85 | rec_dev_mv | 0 | 0 | +0 | <= 5 | PASS |
| top_stim | ff85 | out_dev_mv | 0.031681 | 3.757 | +3.725 | <= 50 | PASS |
| top_stim | ff85 | rec_dev_mv_leak | 0 | 0 | +0 | <= 5 | PASS |
| top_stim | ff85 | out_dev_mv_leak | 0.032987 | 3.7569 | +3.724 | <= 50 | PASS |
| top_stim | ff85 | final_v | 1.6509 | 1.653 | +0.002125 | 1.6 .. 1.7 | PASS |
| top_stim | ff85 | final_v_leak | 1.6509 | 1.6526 | +0.001682 | 1.6 .. 1.7 | PASS |
| top_stim | ff85 | t_1mv_s | 0.94941 | 5.1865 | +4.237 | <= 4.5 | FAIL |
| top_stim | ff85 | e_swing_v | 1.1383 | 1.1384 | +8.821e-05 |  |  |
| top_stim | ff85 | e_resid_mv | 1e-05 | 1e-05 | +0 |  |  |
| top_stim | ss-40 | rec_dev_mv | 1e-05 | 1e-05 | +0 | <= 5 | PASS |
| top_stim | ss-40 | out_dev_mv | 0.046056 | 1.1948 | +1.149 | <= 50 | PASS |
| top_stim | ss-40 | rec_dev_mv_leak | 1e-05 | 1e-05 | +0 | <= 5 | PASS |
| top_stim | ss-40 | out_dev_mv_leak | 0.033156 | 1.1985 | +1.165 | <= 50 | PASS |
| top_stim | ss-40 | final_v | 1.6502 | 1.6512 | +0.001054 | 1.6 .. 1.7 | PASS |
| top_stim | ss-40 | final_v_leak | 1.6502 | 1.651 | +0.0008456 | 1.6 .. 1.7 | PASS |
| top_stim | ss-40 | t_1mv_s | 0.65894 | 4.8747 | +4.216 | <= 4.5 | FAIL |
| top_stim | ss-40 | e_swing_v | 0.90596 | 0.90576 | -0.0001947 |  |  |
| top_stim | ss-40 | e_resid_mv | 1e-05 | 1e-05 | +0 |  |  |

RESULT compare L3b: FAIL  (50 PASS, 3 WARN, 12 FAIL, 0 missing)
