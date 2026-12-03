# compare.py L3b: AFE/layout/sim/post against AFE/layout/baseline

| check | corner | value | baseline | post-layout | change | limit | result |
|---|---|---|---|---|---|---|---|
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
| bias_startup | typ | t90_n8_ms | 3.7147 | 3.7092 | -0.005506 | <= 4500 | PASS |
| bias_startup | typ | settled_n8 | 1 | 1 | +0 | >= 1 | PASS |
| bias_startup | typ | vcm_v | 1.6489 | 1.6491 | +0.0001579 | |change| <= 0.005 | PASS |
| bias_startup | typ | vrs_v | 1.0282 | 1.0281 | -5.554e-05 | |change| <= 0.03 | PASS |
| bias_startup | typ | i_sink_n8_ua | 169.5 | 170.41 | +0.9066 | x / baseline 0.9 .. 1.1 | PASS |
| top_e2e | ff85 | offset_lsb | -40.304 | -42.644 | -2.34 | |change| <= 15 | PASS |
| top_e2e | ff85 | inl_lo_lsb | 1.9954 | 1.9489 | -0.04645 | <= 3.1 | PASS |
| top_e2e | ff85 | amp_minus_adc_lsb | 0.077711 | 1.9397 | +1.862 | <= 0.5 | FAIL |
| top_e2e | ff85 | gain_sine_code_db | 59.853 | 59.617 | -0.2366 | 58.8 .. 61 | PASS |
| top_e2e | ff85 | unresolved | 0 | 0 | +0 | <= 0 | PASS |
| top_e2e | ff85 | inl_all_lsb | 5.1116 | 4.3396 | -0.772 |  |  |
| top_e2e | ff85 | vout_min_v | 1.2134 | 1.2204 | +0.006953 |  |  |
| top_e2e | ff85 | vout_max_v | 2.1523 | 2.1374 | -0.01485 |  |  |
| top_e2e | ff85 | kick_max_mv | 448.3 | 568.49 | +120.2 |  |  |
| top_e2e | ss-40 | offset_lsb | -21.983 | -23.692 | -1.709 | |change| <= 15 | PASS |
| top_e2e | ss-40 | inl_lo_lsb | 0.40727 | 1.0669 | +0.6596 | <= 1 | FAIL |
| top_e2e | ss-40 | amp_minus_adc_lsb | 0.054056 | 1.2714 | +1.217 | <= 0.5 | FAIL |
| top_e2e | ss-40 | gain_sine_code_db | 59.978 | 59.764 | -0.2144 | 59 .. 61 | PASS |
| top_e2e | ss-40 | unresolved | 0 | 0 | +0 | <= 0 | PASS |
| top_e2e | ss-40 | inl_all_lsb | 0.96037 | 1.2027 | +0.2423 |  |  |
| top_e2e | ss-40 | vout_min_v | 1.1501 | 1.1623 | +0.01212 |  |  |
| top_e2e | ss-40 | vout_max_v | 2.1503 | 2.1375 | -0.01277 |  |  |
| top_e2e | ss-40 | kick_max_mv | 493.29 | 581.49 | +88.2 |  |  |
| top_e2e | typ | offset_lsb | -30.266 | -32.372 | -2.106 | |change| <= 15 | PASS |
| top_e2e | typ | inl_lo_lsb | 0.78232 | 1.0508 | +0.2685 | <= 1 | FAIL |
| top_e2e | typ | amp_minus_adc_lsb | 0.069007 | 0.88234 | +0.8133 | <= 0.5 | FAIL |
| top_e2e | typ | gain_sine_code_db | 59.994 | 59.761 | -0.2325 | 59 .. 61 | PASS |
| top_e2e | typ | unresolved | 0 | 0 | +0 | <= 0 | PASS |
| top_e2e | typ | inl_all_lsb | 2.7895 | 2.3625 | -0.4271 |  |  |
| top_e2e | typ | vout_min_v | 1.1497 | 1.1631 | +0.01335 |  |  |
| top_e2e | typ | vout_max_v | 2.1513 | 2.1378 | -0.01349 |  |  |
| top_e2e | typ | kick_max_mv | 444.26 | 559.17 | +114.9 |  |  |
| top_supply | ff-40 | dt_max_lsb | 0.04 | 0.773 | +0.733 | <= 0.5 | FAIL |
| top_supply | ff-40 | dres_max_lsb | 0.559 | 0.127 | -0.432 | <= 0.8 | PASS |
| top_supply | ff-40 | dres_max_lsb | 0.559 | 0.127 | -0.432 | <= 0.5 | PASS |
| top_supply | ff-40 | failed | 0 | 0 | +0 | <= 0 | PASS |
| top_supply | ff-40 | dcode_max | 1 | 2 | +1 |  |  |
| top_supply | ff-40 | droop_dac_mv | 1.1 | 0.07 | -1.03 |  |  |
| top_supply | ff-40 | droop_main_mv | 6.8 | 13.14 | +6.34 |  |  |
| top_supply | typ | dt_max_lsb | 0.016 | 0.053 | +0.037 | <= 0.5 | PASS |
| top_supply | typ | dres_max_lsb | 0.174 | 0.104 | -0.07 | <= 0.5 | PASS |
| top_supply | typ | dres_max_lsb | 0.174 | 0.104 | -0.07 |  |  |
| top_supply | typ | failed | 0 | 0 | +0 | <= 0 | PASS |
| top_supply | typ | dcode_max | 1 | 1 | +0 |  |  |
| top_supply | typ | droop_dac_mv | 0.06 | 0.03 | -0.03 |  |  |
| top_supply | typ | droop_main_mv | 3.64 | 6.2 | +2.56 |  |  |
| top_xtalk | typ | victim_conv_lsb | 0.00049648 | 0.01204 | +0.01154 | <= 0.5 | PASS |
| top_xtalk | typ | dcode_conv | 0 | 1 | +1 |  |  |
| top_xtalk | typ | victim_peak_mv | 0.883 | 15.578 | +14.7 |  |  |
| top_xtalk | typ | kick_mv | 330 | 538 | +208 |  |  |
| top_xtalk | typ | floor_lsb | 0 | 0 | +0 |  |  |
| top_pwrup8 | ff85 | err_max_mv | 0.4723 | 18.9 | +18.43 | <= 10 | FAIL |
| top_pwrup8 | ff85 | vrs_dip_mv | 7.0923 | 67.16 | +60.07 | change <= +30 | WARN |
| top_pwrup8 | ff85 | latched_before | 4 | 4 | +0 |  |  |
| top_pwrup8 | ss-40 | err_max_mv | 1.1909 | 20.486 | +19.3 | <= 10 | FAIL |
| top_pwrup8 | ss-40 | vrs_dip_mv | 7.596 | 72.335 | +64.74 | change <= +30 | WARN |
| top_pwrup8 | ss-40 | latched_before | 4 | 3 | -1 |  |  |
| top_pwrup8 | typ | err_max_mv | 0.81196 | 31.207 | +30.4 | <= 10 | FAIL |
| top_pwrup8 | typ | vrs_dip_mv | 7.4142 | 70.892 | +63.48 | change <= +30 | WARN |
| top_pwrup8 | typ | latched_before | 4 | 4 | +0 |  |  |
| top_stim | ff85 | rec_dev_mv | 0 | 0 | +0 | <= 5 | PASS |
| top_stim | ff85 | out_dev_mv | 0.031681 | 11.807 | +11.77 | <= 50 | PASS |
| top_stim | ff85 | rec_dev_mv_leak | 0 | 0 | +0 | <= 5 | PASS |
| top_stim | ff85 | out_dev_mv_leak | 0.032987 | 11.813 | +11.78 | <= 50 | PASS |
| top_stim | ff85 | final_v | 1.6509 | 1.6557 | +0.004794 | 1.6 .. 1.7 | PASS |
| top_stim | ff85 | final_v_leak | 1.6509 | 1.6556 | +0.004648 | 1.6 .. 1.7 | PASS |
| top_stim | ff85 | t_1mv_s | 0.94941 | 5.5988 | +4.649 | <= 4.5 | FAIL |
| top_stim | ff85 | e_swing_v | 1.1383 | 1.1383 | +3.45e-05 |  |  |
| top_stim | ff85 | e_resid_mv | 1e-05 | 1e-05 | +0 |  |  |
| top_stim | ss-40 | rec_dev_mv | 1e-05 | 1e-05 | +0 | <= 5 | PASS |
| top_stim | ss-40 | out_dev_mv | 0.046056 | 8.1611 | +8.115 | <= 50 | PASS |
| top_stim | ss-40 | rec_dev_mv_leak | 1e-05 | 1e-05 | +0 | <= 5 | PASS |
| top_stim | ss-40 | out_dev_mv_leak | 0.033156 | 8.0495 | +8.016 | <= 50 | PASS |
| top_stim | ss-40 | final_v | 1.6502 | 1.653 | +0.002782 | 1.6 .. 1.7 | PASS |
| top_stim | ss-40 | final_v_leak | 1.6502 | 1.6529 | +0.002704 | 1.6 .. 1.7 | PASS |
| top_stim | ss-40 | t_1mv_s | 0.65894 | 5.5007 | +4.842 | <= 4.5 | FAIL |
| top_stim | ss-40 | e_swing_v | 0.90596 | 0.90595 | -5.61e-06 |  |  |
| top_stim | ss-40 | e_resid_mv | 1e-05 | 1e-05 | +0 |  |  |
| top_stim | typ | rec_dev_mv | 0 | 0 | +0 | <= 5 | PASS |
| top_stim | typ | out_dev_mv | 0.031703 | 11.529 | +11.5 | <= 50 | PASS |
| top_stim | typ | rec_dev_mv_leak | 0 | 0 | +0 | <= 5 | PASS |
| top_stim | typ | out_dev_mv_leak | 0.031606 | 11.529 | +11.5 | <= 50 | PASS |
| top_stim | typ | final_v | 1.6506 | 1.6562 | +0.005609 | 1.6 .. 1.7 | PASS |
| top_stim | typ | final_v_leak | 1.6506 | 1.6563 | +0.005741 | 1.6 .. 1.7 | PASS |
| top_stim | typ | t_1mv_s | 0.67285 | 5.6494 | +4.977 | <= 4.5 | FAIL |
| top_stim | typ | e_swing_v | 1.0218 | 1.0217 | -7.174e-05 |  |  |
| top_stim | typ | e_resid_mv | 1e-05 | 1e-05 | +0 |  |  |

RESULT compare L3b: FAIL  (50 PASS, 3 WARN, 12 FAIL, 0 missing)
