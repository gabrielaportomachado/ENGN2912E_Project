# compare.py L2b: AFE/layout/sim/post against AFE/layout/baseline

| check | corner | value | baseline | post-layout | change | limit | result |
|---|---|---|---|---|---|---|---|
| amp_ac | ff85 | g_mid_db | 60.056 | 59.749 | -0.3073 | 59 .. 61 | PASS |
| amp_ac | ff85 | g_mid_db | 60.056 | 59.749 | -0.3073 | |change| <= 0.3 | WARN |
| amp_ac | ff85 | f_lo_hz | 0.22568 | 0.22053 | -0.005155 | <= 0.5 | PASS |
| amp_ac | ff85 | f_hi_hz | 997.28 | 979.28 | -17.99 | >= 300 | PASS |
| amp_ac | ff85 | idd_ua | 118.81 | 118.81 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | ff85 | vout_v | 1.6509 | 1.6509 | -6e-05 | 1.6 .. 1.7 | PASS |
| amp_ac | ff85 | hf_dev_db | - | 0.87782 |  | <= 2 | PASS |
| amp_ac | ff85 | g_300_db | 59.683 | 59.358 | -0.3243 |  |  |
| amp_ac | ff85 | g_0p5_db | 59.335 | 59.072 | -0.263 |  |  |
| amp_ac | ff85 | g1_mid_db | 39.99 | 39.868 | -0.1212 |  |  |
| amp_ac | ss-40 | g_mid_db | 60.036 | 59.784 | -0.2516 | 59 .. 61 | PASS |
| amp_ac | ss-40 | g_mid_db | 60.036 | 59.784 | -0.2516 | |change| <= 0.3 | PASS |
| amp_ac | ss-40 | f_lo_hz | 0.23621 | 0.23185 | -0.004355 | <= 0.5 | PASS |
| amp_ac | ss-40 | f_hi_hz | 421.68 | 410.76 | -10.92 | >= 300 | PASS |
| amp_ac | ss-40 | idd_ua | 47.133 | 47.133 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | ss-40 | vout_v | 1.6502 | 1.6502 | +0 | 1.6 .. 1.7 | PASS |
| amp_ac | ss-40 | hf_dev_db | - | 0.85301 |  | <= 2 | PASS |
| amp_ac | ss-40 | g_300_db | 58.266 | 57.936 | -0.3296 |  |  |
| amp_ac | ss-40 | g_0p5_db | 59.264 | 59.041 | -0.2223 |  |  |
| amp_ac | ss-40 | g1_mid_db | 39.991 | 39.891 | -0.09982 |  |  |
| amp_ac | typ | g_mid_db | 60.051 | 59.773 | -0.2775 | 59 .. 61 | PASS |
| amp_ac | typ | g_mid_db | 60.051 | 59.773 | -0.2775 | |change| <= 0.3 | PASS |
| amp_ac | typ | f_lo_hz | 0.20196 | 0.19772 | -0.004233 | <= 0.5 | PASS |
| amp_ac | typ | f_hi_hz | 653.13 | 638.61 | -14.52 | >= 300 | PASS |
| amp_ac | typ | idd_ua | 74.43 | 74.43 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | typ | vout_v | 1.6505 | 1.6506 | +9e-05 | 1.6 .. 1.7 | PASS |
| amp_ac | typ | hf_dev_db | - | 0.72711 |  | <= 2 | PASS |
| amp_ac | typ | g_300_db | 59.224 | 58.911 | -0.3138 |  |  |
| amp_ac | typ | g_0p5_db | 59.478 | 59.226 | -0.2522 |  |  |
| amp_ac | typ | g1_mid_db | 39.991 | 39.881 | -0.1095 |  |  |
| amp_noise | ff85 | noise_d8_post_uv | - | 1.8559 |  | <= 2.2 | PASS |
| amp_noise | ff85 | noise_real_uv | 1.5802 | 1.5896 | +0.009436 |  |  |
| amp_noise | ss-40 | noise_d8_post_uv | - | 1.5421 |  | <= 2 | PASS |
| amp_noise | ss-40 | noise_real_uv | 1.3218 | 1.3277 | +0.005867 |  |  |
| amp_noise | typ | noise_d8_post_uv | - | 1.6729 |  | <= 2 | PASS |
| amp_noise | typ | noise_real_uv | 1.4182 | 1.4252 | +0.006984 |  |  |
| amp_noise | typ | noise_real_fn1_uv | 4.6367 | 4.6599 | +0.02321 |  |  |
| amp_loop | ff85 | pm_deg | 76.398 | 436.14 | +359.7 | >= 60 | PASS |
| amp_loop | ff85 | fu_hz | 3.857e+05 | 3.7856e+05 | -7136 |  |  |
| amp_loop | ff85 | t_100hz_db | 60.754 | 48.667 | -12.09 |  |  |
| amp_loop | ss-40 | pm_deg | 81.084 | 440.88 | +359.8 | >= 60 | PASS |
| amp_loop | ss-40 | fu_hz | 1.9939e+05 | 1.965e+05 | -2886 |  |  |
| amp_loop | ss-40 | t_100hz_db | 60.294 | 50.429 | -9.864 |  |  |
| amp_loop | typ | pm_deg | 79.17 | 438.95 | +359.8 | >= 60 | PASS |
| amp_loop | typ | fu_hz | 2.6853e+05 | 2.6402e+05 | -4507 |  |  |
| amp_loop | typ | t_100hz_db | 60.803 | 49.848 | -10.95 |  |  |
| amp_psrr | ff85 | supply_gain_50hz | 0.5793 | 0.7236 | +0.1443 | 0.32 .. 0.68 | FAIL |
| amp_psrr | ff85 | supply_gain_60hz | 0.57901 | 0.72307 | +0.1441 |  |  |
| amp_psrr | ff85 | supply_gain_300hz | 0.5574 | 0.694 | +0.1366 |  |  |
| amp_psrr | ff85 | supply_gain_1khz | 0.42367 | 0.51935 | +0.09568 |  |  |
| amp_psrr | ss-40 | supply_gain_50hz | 0.56647 | 0.67288 | +0.1064 | 0.32 .. 0.68 | PASS |
| amp_psrr | ss-40 | supply_gain_60hz | 0.56488 | 0.67073 | +0.1058 |  |  |
| amp_psrr | ss-40 | supply_gain_300hz | 0.4725 | 0.55382 | +0.08132 |  |  |
| amp_psrr | ss-40 | supply_gain_1khz | 0.24426 | 0.27765 | +0.03339 |  |  |
| amp_psrr | typ | supply_gain_50hz | 0.57172 | 0.69412 | +0.1224 | 0.32 .. 0.68 | FAIL |
| amp_psrr | typ | supply_gain_60hz | 0.57105 | 0.69312 | +0.1221 |  |  |
| amp_psrr | typ | supply_gain_300hz | 0.52529 | 0.63355 | +0.1083 |  |  |
| amp_psrr | typ | supply_gain_1khz | 0.33448 | 0.39319 | +0.05872 |  |  |
| amp_thd | ff85 | thd_pct | 3.5298 | 1.4202 | -2.11 | <= 4.5 | PASS |
| amp_thd | ff85 | out_max_v | 2.1386 | 2.153 | +0.01446 | >= 2.13 | PASS |
| amp_thd | ff85 | out_min_v | 1.1869 | 1.2048 | +0.01792 | <= 1.25 | PASS |
| amp_thd | ff85 | gain_db | 59.826 | 59.665 | -0.1615 | 58.8 .. 61 | PASS |
| amp_thd | ff85 | hd2_dbc | -32.506 | -41.274 | -8.768 |  |  |
| amp_thd | ff85 | hd3_dbc | -34.378 | -42.564 | -8.185 |  |  |
| amp_thd | ss-40 | thd_pct | 0.014368 | 0.027246 | +0.01288 | <= 0.5 | PASS |
| amp_thd | ss-40 | out_max_v | 2.1521 | 2.1559 | +0.003865 | >= 2.13 | PASS |
| amp_thd | ss-40 | out_min_v | 1.1483 | 1.1815 | +0.0332 | <= 1.19 | PASS |
| amp_thd | ss-40 | gain_db | 60.033 | 59.777 | -0.2563 | 58.8 .. 61 | PASS |
| amp_thd | ss-40 | hd2_dbc | -100.39 | -81.603 | +18.79 |  |  |
| amp_thd | ss-40 | hd3_dbc | -88.63 | -72.813 | +15.82 |  |  |
| amp_thd | typ | thd_pct | 0.017996 | 0.030438 | +0.01244 | <= 0.5 | PASS |
| amp_thd | typ | out_max_v | 2.1534 | 2.1573 | +0.003909 | >= 2.13 | PASS |
| amp_thd | typ | out_min_v | 1.1479 | 1.1838 | +0.03593 | <= 1.19 | PASS |
| amp_thd | typ | gain_db | 60.048 | 59.768 | -0.2802 | 58.8 .. 61 | PASS |
| amp_thd | typ | hd2_dbc | -91.181 | -81.033 | +10.15 |  |  |
| amp_thd | typ | hd3_dbc | -76.807 | -71.17 | +5.637 |  |  |
| amp_pwrup | ff85 | err_1s_mv | 0.09699 | 5.3768 | +5.28 | <= 50 | PASS |
| amp_pwrup | ff85 | vout_before_v | 1.115 | 1.1203 | +0.005286 |  |  |
| amp_pwrup | ss-40 | err_1s_mv | 0.43474 | 3.8414 | +3.407 | <= 50 | PASS |
| amp_pwrup | ss-40 | vout_before_v | 1.8659 | 2.6427 | +0.7768 |  |  |
| amp_pwrup | typ | err_1s_mv | 0.25 | 5.3027 | +5.053 | <= 50 | PASS |
| amp_pwrup | typ | vout_before_v | 3.1267 | 3.1267 | +1.691e-06 |  |  |
| amp_reset | ff85 | t_fs_ms_os10m | 1.5796 | 1.6818 | +0.1022 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | ff85 | t_1mv_s_os0 | 3.4512 | 4.8111 | +1.36 | <= 6.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os1m | 3.2964 | 4.681 | +1.385 | <= 6.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os10m | 4.769 | 6.8755 | +2.106 | <= 9.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os100m | 8.7034 | 9.1815 | +0.4781 | <= 12 | PASS |
| amp_reset | ff85 | final_v_os100m | 1.6511 | 1.6511 | +7.782e-06 | 1.6 .. 1.7 | PASS |
| amp_reset | ff85 | final_v_os10m | 1.6511 | 1.651 | -6.486e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | ff85 | peak_mv_os100m | 38.707 | 63.959 | +25.25 |  |  |
| amp_reset | ff85 | rel_step_mv_os10m | 12.394 | -70.482 | -82.88 |  |  |
| amp_reset | ff85 | drift_mv_s_os10m | -1.1989 | -2.0926 | -0.8937 |  |  |
| amp_reset | ss-40 | t_fs_ms_os10m | 5.771 | 6.0191 | +0.2481 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | ss-40 | t_1mv_s_os0 | 0.72294 | 3.4137 | +2.691 | <= 6.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os1m | 0.032132 | 4.3341 | +4.302 | <= 6.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os10m | 3.7842 | 5.2524 | +1.468 | <= 9.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os100m | 8.8067 | 7.1679 | -1.639 | <= 12 | PASS |
| amp_reset | ss-40 | final_v_os100m | 1.6503 | 1.6503 | -4.572e-06 | 1.6 .. 1.7 | PASS |
| amp_reset | ss-40 | final_v_os10m | 1.6502 | 1.6501 | -5.416e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | ss-40 | peak_mv_os100m | 355.36 | 31.936 | -323.4 |  |  |
| amp_reset | ss-40 | rel_step_mv_os10m | 0.02243 | -9.5852 | -9.608 |  |  |
| amp_reset | ss-40 | drift_mv_s_os10m | -0.43488 | -1.3895 | -0.9546 |  |  |
| amp_reset | typ | t_fs_ms_os10m | 3.1077 | 3.1483 | +0.04056 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | typ | t_1mv_s_os0 | 0.61781 | 4.6391 | +4.021 | <= 6.75 | PASS |
| amp_reset | typ | t_1mv_s_os1m | 0.0050727 | 4.7063 | +4.701 | <= 6.75 | PASS |
| amp_reset | typ | t_1mv_s_os10m | 4.6407 | 6.7519 | +2.111 | <= 9.75 | PASS |
| amp_reset | typ | t_1mv_s_os100m | 9.6378 | 12.948 | +3.31 | <= 12 | FAIL |
| amp_reset | typ | final_v_os100m | 1.6507 | 1.6508 | +4.328e-06 | 1.6 .. 1.7 | PASS |
| amp_reset | typ | final_v_os10m | 1.6506 | 1.6507 | +3.172e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | typ | peak_mv_os100m | 86.823 | 878.32 | +791.5 |  |  |
| amp_reset | typ | rel_step_mv_os10m | -1.2301 | -54.495 | -53.26 |  |  |
| amp_reset | typ | drift_mv_s_os10m | -0.70682 | -1.6646 | -0.9578 |  |  |
| amp_reset_host | ff85 | t_1mv_s_os10m | 4.5905 | 5.414 | +0.8234 | <= 9.75 | PASS |
| amp_reset_host | ff85 | t_1mv_s_os100m | 9.0155 | 9.2113 | +0.1958 | <= 12 | PASS |
| amp_reset_host | ff85 | final_v_os100m | 1.6511 | 1.6511 | -3.731e-06 | 1.6 .. 1.7 | PASS |
| amp_reset_host | ss-40 | t_1mv_s_os10m | 3.7688 | 4.0529 | +0.2841 | <= 9.75 | PASS |
| amp_reset_host | ss-40 | t_1mv_s_os100m | 6.972 | 7.6408 | +0.6688 | <= 12 | PASS |
| amp_reset_host | ss-40 | final_v_os100m | 1.6503 | 1.6503 | -4.291e-06 | 1.6 .. 1.7 | PASS |
| amp_reset_host | typ | t_1mv_s_os10m | 4.7041 | 4.3677 | -0.3364 | <= 9.75 | PASS |
| amp_reset_host | typ | t_1mv_s_os100m | 9.1253 | 9.1461 | +0.02081 | <= 12 | PASS |
| amp_reset_host | typ | final_v_os100m | 1.6508 | 1.6508 | -3.83e-06 | 1.6 .. 1.7 | PASS |
| amp_ac_junction | ff85 | g_mid_db | 60.051 | 59.728 | -0.323 | 59 .. 61 | PASS |
| amp_ac_junction | ff85 | f_hi_hz | 996.62 | 978.29 | -18.33 | >= 300 | PASS |
| amp_ac_junction | ff85 | vout_v | 1.6515 | 1.6511 | -0.0004 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | ff85 | f_lo_hz | 0.052844 | 0.073438 | +0.02059 | <= 0.5 | PASS |
| amp_ac_junction | ss-40 | g_mid_db | 60.032 | 59.767 | -0.2654 | 59 .. 61 | PASS |
| amp_ac_junction | ss-40 | f_hi_hz | 421.32 | 410.45 | -10.86 | >= 300 | PASS |
| amp_ac_junction | ss-40 | vout_v | 1.6458 | 1.659 | +0.01318 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | ss-40 | f_lo_hz | nan | nan |  | nan allowed | PASS |
| amp_ac_junction | typ | g_mid_db | 60.045 | 59.753 | -0.2926 | 59 .. 61 | PASS |
| amp_ac_junction | typ | f_hi_hz | 652.81 | 638.76 | -14.05 | >= 300 | PASS |
| amp_ac_junction | typ | vout_v | 1.6836 | 1.6642 | -0.01934 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | typ | f_lo_hz | nan | nan |  | nan allowed | PASS |
| amp_pwrup_junction | ff85 | err_1s_mv | 0.81368 | 17.558 | +16.74 |  |  |
| amp_pwrup_junction | ss-40 | err_1s_mv | 0.51983 | 14.44 | +13.92 |  |  |
| amp_pwrup_junction | typ | err_1s_mv | 0.65141 | 20.536 | +19.88 |  |  |
| amp_reset_host_junction | ff85 | drift_mv_s_os10m | 2.4263 | 2.5678 | +0.1414 | |x| <= 30 | PASS |
| amp_reset_host_junction | ff85 | final_v_os10m | 1.6744 | 1.6588 | -0.01562 |  |  |
| amp_reset_host_junction | ff85 | final_v_os100m | 1.9688 | 1.6843 | -0.2845 |  |  |
| amp_reset_host_junction | ff85 | t_1mv_s_os10m | 5.0953 | 10.271 | +5.176 |  |  |
| amp_reset_host_junction | ss-40 | drift_mv_s_os10m | 8.6687 | 8.4159 | -0.2528 | |x| <= 30 | PASS |
| amp_reset_host_junction | ss-40 | final_v_os10m | 1.7499 | 1.7336 | -0.01624 |  |  |
| amp_reset_host_junction | ss-40 | final_v_os100m | 2.4159 | 2.4163 | +0.0004174 |  |  |
| amp_reset_host_junction | ss-40 | t_1mv_s_os10m | nan | nan |  |  |  |
| amp_reset_host_junction | typ | drift_mv_s_os10m | 9.479 | 9.1303 | -0.3487 | |x| <= 30 | PASS |
| amp_reset_host_junction | typ | final_v_os10m | 1.7592 | 1.7358 | -0.02339 |  |  |
| amp_reset_host_junction | typ | final_v_os100m | 2.7503 | 2.7606 | +0.01026 |  |  |
| amp_reset_host_junction | typ | t_1mv_s_os10m | nan | nan |  |  |  |

RESULT compare L2b: FAIL  (86 PASS, 1 WARN, 3 FAIL, 0 missing)
