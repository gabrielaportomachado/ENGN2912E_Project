# compare.py L2b: AFE/layout/sim/post against AFE/layout/baseline

| check | corner | value | baseline | post-layout | change | limit | result |
|---|---|---|---|---|---|---|---|
| amp_ac | ff85 | g_mid_db | 60.056 | 59.75 | -0.3067 | 59 .. 61 | PASS |
| amp_ac | ff85 | g_mid_db | 60.056 | 59.75 | -0.3067 | |change| <= 0.3 | WARN |
| amp_ac | ff85 | f_lo_hz | 0.22568 | 0.22053 | -0.005151 | <= 0.5 | PASS |
| amp_ac | ff85 | f_hi_hz | 997.28 | 979.45 | -17.82 | >= 300 | PASS |
| amp_ac | ff85 | idd_ua | 118.81 | 118.81 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | ff85 | vout_v | 1.6509 | 1.6509 | -6e-05 | 1.6 .. 1.7 | PASS |
| amp_ac | ff85 | hf_dev_db | - | 0.87206 |  | <= 2 | PASS |
| amp_ac | ff85 | g_300_db | 59.683 | 59.359 | -0.3236 |  |  |
| amp_ac | ff85 | g_0p5_db | 59.335 | 59.072 | -0.2624 |  |  |
| amp_ac | ff85 | g1_mid_db | 39.99 | 39.868 | -0.1213 |  |  |
| amp_ac | ss-40 | g_mid_db | 60.036 | 59.784 | -0.2511 | 59 .. 61 | PASS |
| amp_ac | ss-40 | g_mid_db | 60.036 | 59.784 | -0.2511 | |change| <= 0.3 | PASS |
| amp_ac | ss-40 | f_lo_hz | 0.23621 | 0.23186 | -0.00435 | <= 0.5 | PASS |
| amp_ac | ss-40 | f_hi_hz | 421.68 | 410.83 | -10.86 | >= 300 | PASS |
| amp_ac | ss-40 | idd_ua | 47.133 | 47.133 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | ss-40 | vout_v | 1.6502 | 1.6502 | +0 | 1.6 .. 1.7 | PASS |
| amp_ac | ss-40 | hf_dev_db | - | 0.85459 |  | <= 2 | PASS |
| amp_ac | ss-40 | g_300_db | 58.266 | 57.937 | -0.3287 |  |  |
| amp_ac | ss-40 | g_0p5_db | 59.264 | 59.042 | -0.2219 |  |  |
| amp_ac | ss-40 | g1_mid_db | 39.991 | 39.891 | -0.09987 |  |  |
| amp_ac | typ | g_mid_db | 60.051 | 59.774 | -0.277 | 59 .. 61 | PASS |
| amp_ac | typ | g_mid_db | 60.051 | 59.774 | -0.277 | |change| <= 0.3 | PASS |
| amp_ac | typ | f_lo_hz | 0.20196 | 0.19773 | -0.004228 | <= 0.5 | PASS |
| amp_ac | typ | f_hi_hz | 653.13 | 638.73 | -14.4 | >= 300 | PASS |
| amp_ac | typ | idd_ua | 74.43 | 74.43 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | typ | vout_v | 1.6505 | 1.6506 | +9e-05 | 1.6 .. 1.7 | PASS |
| amp_ac | typ | hf_dev_db | - | 0.72731 |  | <= 2 | PASS |
| amp_ac | typ | g_300_db | 59.224 | 58.911 | -0.3129 |  |  |
| amp_ac | typ | g_0p5_db | 59.478 | 59.226 | -0.2517 |  |  |
| amp_ac | typ | g1_mid_db | 39.991 | 39.881 | -0.1096 |  |  |
| amp_noise | ff85 | noise_d8_post_uv | - | 1.856 |  | <= 2.2 | PASS |
| amp_noise | ff85 | noise_real_uv | 1.5802 | 1.5897 | +0.009542 |  |  |
| amp_noise | ss-40 | noise_d8_post_uv | - | 1.5422 |  | <= 2 | PASS |
| amp_noise | ss-40 | noise_real_uv | 1.3218 | 1.3278 | +0.005955 |  |  |
| amp_noise | typ | noise_d8_post_uv | - | 1.673 |  | <= 2 | PASS |
| amp_noise | typ | noise_real_uv | 1.4182 | 1.4253 | +0.007097 |  |  |
| amp_noise | typ | noise_real_fn1_uv | 4.6367 | 4.6603 | +0.02359 |  |  |
| amp_loop | ff85 | pm_deg | 76.398 | 436.15 | +359.7 | >= 60 | PASS |
| amp_loop | ff85 | fu_hz | 3.857e+05 | 3.7852e+05 | -7174 |  |  |
| amp_loop | ff85 | t_100hz_db | 60.754 | 48.792 | -11.96 |  |  |
| amp_loop | ss-40 | pm_deg | 81.084 | 440.89 | +359.8 | >= 60 | PASS |
| amp_loop | ss-40 | fu_hz | 1.9939e+05 | 1.9649e+05 | -2898 |  |  |
| amp_loop | ss-40 | t_100hz_db | 60.294 | 50.553 | -9.741 |  |  |
| amp_loop | typ | pm_deg | 79.17 | 438.95 | +359.8 | >= 60 | PASS |
| amp_loop | typ | fu_hz | 2.6853e+05 | 2.64e+05 | -4529 |  |  |
| amp_loop | typ | t_100hz_db | 60.803 | 49.978 | -10.82 |  |  |
| amp_psrr | ff85 | supply_gain_50hz | 0.5793 | 0.69769 | +0.1184 | 0.32 .. 0.68 | FAIL |
| amp_psrr | ff85 | supply_gain_60hz | 0.57901 | 0.69718 | +0.1182 |  |  |
| amp_psrr | ff85 | supply_gain_300hz | 0.5574 | 0.66922 | +0.1118 |  |  |
| amp_psrr | ff85 | supply_gain_1khz | 0.42367 | 0.50138 | +0.07771 |  |  |
| amp_psrr | ss-40 | supply_gain_50hz | 0.56647 | 0.65143 | +0.08496 | 0.32 .. 0.68 | PASS |
| amp_psrr | ss-40 | supply_gain_60hz | 0.56488 | 0.64936 | +0.08447 |  |  |
| amp_psrr | ss-40 | supply_gain_300hz | 0.4725 | 0.53647 | +0.06397 |  |  |
| amp_psrr | ss-40 | supply_gain_1khz | 0.24426 | 0.26969 | +0.02543 |  |  |
| amp_psrr | typ | supply_gain_50hz | 0.57172 | 0.67062 | +0.09889 | 0.32 .. 0.68 | PASS |
| amp_psrr | typ | supply_gain_60hz | 0.57105 | 0.66965 | +0.0986 |  |  |
| amp_psrr | typ | supply_gain_300hz | 0.52529 | 0.61227 | +0.08698 |  |  |
| amp_psrr | typ | supply_gain_1khz | 0.33448 | 0.38077 | +0.04629 |  |  |
| amp_thd | ff85 | thd_pct | 3.5298 | 1.4216 | -2.108 | <= 4.5 | PASS |
| amp_thd | ff85 | out_max_v | 2.1386 | 2.153 | +0.01449 | >= 2.13 | PASS |
| amp_thd | ff85 | out_min_v | 1.1869 | 1.2048 | +0.01791 | <= 1.25 | PASS |
| amp_thd | ff85 | gain_db | 59.826 | 59.665 | -0.161 | 58.8 .. 61 | PASS |
| amp_thd | ff85 | hd2_dbc | -32.506 | -41.265 | -8.758 |  |  |
| amp_thd | ff85 | hd3_dbc | -34.378 | -42.555 | -8.176 |  |  |
| amp_thd | ss-40 | thd_pct | 0.014368 | 0.027247 | +0.01288 | <= 0.5 | PASS |
| amp_thd | ss-40 | out_max_v | 2.1521 | 2.1559 | +0.003893 | >= 2.13 | PASS |
| amp_thd | ss-40 | out_min_v | 1.1483 | 1.1815 | +0.03317 | <= 1.19 | PASS |
| amp_thd | ss-40 | gain_db | 60.033 | 59.777 | -0.2558 | 58.8 .. 61 | PASS |
| amp_thd | ss-40 | hd2_dbc | -100.39 | -81.602 | +18.79 |  |  |
| amp_thd | ss-40 | hd3_dbc | -88.63 | -72.813 | +15.82 |  |  |
| amp_thd | typ | thd_pct | 0.017996 | 0.030439 | +0.01244 | <= 0.5 | PASS |
| amp_thd | typ | out_max_v | 2.1534 | 2.1573 | +0.00394 | >= 2.13 | PASS |
| amp_thd | typ | out_min_v | 1.1479 | 1.1838 | +0.0359 | <= 1.19 | PASS |
| amp_thd | typ | gain_db | 60.048 | 59.769 | -0.2797 | 58.8 .. 61 | PASS |
| amp_thd | typ | hd2_dbc | -91.181 | -81.033 | +10.15 |  |  |
| amp_thd | typ | hd3_dbc | -76.807 | -71.17 | +5.637 |  |  |
| amp_pwrup | ff85 | err_1s_mv | 0.09699 | 5.3788 | +5.282 | <= 50 | PASS |
| amp_pwrup | ff85 | vout_before_v | 1.115 | 1.1203 | +0.005244 |  |  |
| amp_pwrup | ss-40 | err_1s_mv | 0.43474 | 3.8518 | +3.417 | <= 50 | PASS |
| amp_pwrup | ss-40 | vout_before_v | 1.8659 | 2.528 | +0.6621 |  |  |
| amp_pwrup | typ | err_1s_mv | 0.25 | 5.3034 | +5.053 | <= 50 | PASS |
| amp_pwrup | typ | vout_before_v | 3.1267 | 3.1267 | -1.86e-06 |  |  |
| amp_reset | ff85 | t_fs_ms_os10m | 1.5796 | 1.6305 | +0.05089 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | ff85 | t_1mv_s_os0 | 3.4512 | 4.627 | +1.176 | <= 6.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os1m | 3.2964 | 4.943 | +1.647 | <= 6.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os10m | 4.769 | 6.3154 | +1.546 | <= 9.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os100m | 8.7034 | 13.813 | +5.11 | <= 12 | FAIL |
| amp_reset | ff85 | final_v_os100m | 1.6511 | 1.6511 | +7.714e-06 | 1.6 .. 1.7 | PASS |
| amp_reset | ff85 | final_v_os10m | 1.6511 | 1.651 | -8.116e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | ff85 | peak_mv_os100m | 38.707 | 1098.1 | +1059 |  |  |
| amp_reset | ff85 | rel_step_mv_os10m | 12.394 | -85.001 | -97.4 |  |  |
| amp_reset | ff85 | drift_mv_s_os10m | -1.1989 | -1.0447 | +0.1541 |  |  |
| amp_reset | ss-40 | t_fs_ms_os10m | 5.771 | 5.9301 | +0.1591 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | ss-40 | t_1mv_s_os0 | 0.72294 | 3.1145 | +2.392 | <= 6.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os1m | 0.032132 | 4.3273 | +4.295 | <= 6.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os10m | 3.7842 | 5.5747 | +1.79 | <= 9.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os100m | 8.8067 | 7.2101 | -1.597 | <= 12 | PASS |
| amp_reset | ss-40 | final_v_os100m | 1.6503 | 1.6503 | -4.559e-06 | 1.6 .. 1.7 | PASS |
| amp_reset | ss-40 | final_v_os10m | 1.6502 | 1.6499 | -0.0002323 | 1.6 .. 1.7 | PASS |
| amp_reset | ss-40 | peak_mv_os100m | 355.36 | 46.516 | -308.8 |  |  |
| amp_reset | ss-40 | rel_step_mv_os10m | 0.02243 | 0.02394 | +0.00151 |  |  |
| amp_reset | ss-40 | drift_mv_s_os10m | -0.43488 | -1.4857 | -1.051 |  |  |
| amp_reset | typ | t_fs_ms_os10m | 3.1077 | 3.0083 | -0.09948 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | typ | t_1mv_s_os0 | 0.61781 | 4.6363 | +4.019 | <= 6.75 | PASS |
| amp_reset | typ | t_1mv_s_os1m | 0.0050727 | 4.4204 | +4.415 | <= 6.75 | PASS |
| amp_reset | typ | t_1mv_s_os10m | 4.6407 | 6.5194 | +1.879 | <= 9.75 | PASS |
| amp_reset | typ | t_1mv_s_os100m | 9.6378 | 9.3433 | -0.2946 | <= 12 | PASS |
| amp_reset | typ | final_v_os100m | 1.6507 | 1.6508 | +4.993e-06 | 1.6 .. 1.7 | PASS |
| amp_reset | typ | final_v_os10m | 1.6506 | 1.6507 | +2.516e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | typ | peak_mv_os100m | 86.823 | 57.42 | -29.4 |  |  |
| amp_reset | typ | rel_step_mv_os10m | -1.2301 | -40.848 | -39.62 |  |  |
| amp_reset | typ | drift_mv_s_os10m | -0.70682 | -1.4226 | -0.7158 |  |  |
| amp_reset_host | ff85 | t_1mv_s_os10m | 4.5905 | 5.4147 | +0.8242 | <= 9.75 | PASS |
| amp_reset_host | ff85 | t_1mv_s_os100m | 9.0155 | 9.2109 | +0.1954 | <= 12 | PASS |
| amp_reset_host | ff85 | final_v_os100m | 1.6511 | 1.6511 | -3.922e-06 | 1.6 .. 1.7 | PASS |
| amp_reset_host | ss-40 | t_1mv_s_os10m | 3.7688 | 3.9628 | +0.1941 | <= 9.75 | PASS |
| amp_reset_host | ss-40 | t_1mv_s_os100m | 6.972 | 7.2495 | +0.2775 | <= 12 | PASS |
| amp_reset_host | ss-40 | final_v_os100m | 1.6503 | 1.6503 | -4.288e-06 | 1.6 .. 1.7 | PASS |
| amp_reset_host | typ | t_1mv_s_os10m | 4.7041 | 4.293 | -0.4111 | <= 9.75 | PASS |
| amp_reset_host | typ | t_1mv_s_os100m | 9.1253 | 9.1472 | +0.02189 | <= 12 | PASS |
| amp_reset_host | typ | final_v_os100m | 1.6508 | 1.6508 | -3.793e-06 | 1.6 .. 1.7 | PASS |
| amp_ac_junction | ff85 | g_mid_db | 60.051 | 59.728 | -0.3224 | 59 .. 61 | PASS |
| amp_ac_junction | ff85 | f_hi_hz | 996.62 | 978.48 | -18.14 | >= 300 | PASS |
| amp_ac_junction | ff85 | vout_v | 1.6515 | 1.6511 | -0.0004 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | ff85 | f_lo_hz | 0.052844 | 0.073439 | +0.02059 | <= 0.5 | PASS |
| amp_ac_junction | ss-40 | g_mid_db | 60.032 | 59.767 | -0.2649 | 59 .. 61 | PASS |
| amp_ac_junction | ss-40 | f_hi_hz | 421.32 | 410.52 | -10.79 | >= 300 | PASS |
| amp_ac_junction | ss-40 | vout_v | 1.6458 | 1.659 | +0.01318 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | ss-40 | f_lo_hz | nan | nan |  | nan allowed | PASS |
| amp_ac_junction | typ | g_mid_db | 60.045 | 59.753 | -0.2921 | 59 .. 61 | PASS |
| amp_ac_junction | typ | f_hi_hz | 652.81 | 638.88 | -13.93 | >= 300 | PASS |
| amp_ac_junction | typ | vout_v | 1.6836 | 1.6642 | -0.01934 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | typ | f_lo_hz | nan | nan |  | nan allowed | PASS |
| amp_pwrup_junction | ff85 | err_1s_mv | 0.81368 | 17.558 | +16.74 |  |  |
| amp_pwrup_junction | ss-40 | err_1s_mv | 0.51983 | 14.5 | +13.98 |  |  |
| amp_pwrup_junction | typ | err_1s_mv | 0.65141 | 20.588 | +19.94 |  |  |
| amp_reset_host_junction | ff85 | drift_mv_s_os10m | 2.4263 | 2.567 | +0.1407 | |x| <= 30 | PASS |
| amp_reset_host_junction | ff85 | final_v_os10m | 1.6744 | 1.6588 | -0.01562 |  |  |
| amp_reset_host_junction | ff85 | final_v_os100m | 1.9688 | 1.6843 | -0.2845 |  |  |
| amp_reset_host_junction | ff85 | t_1mv_s_os10m | 5.0953 | 10.272 | +5.176 |  |  |
| amp_reset_host_junction | ss-40 | drift_mv_s_os10m | 8.6687 | 8.3716 | -0.2971 | |x| <= 30 | PASS |
| amp_reset_host_junction | ss-40 | final_v_os10m | 1.7499 | 1.7329 | -0.017 |  |  |
| amp_reset_host_junction | ss-40 | final_v_os100m | 2.4159 | 2.4352 | +0.01926 |  |  |
| amp_reset_host_junction | ss-40 | t_1mv_s_os10m | nan | nan |  |  |  |
| amp_reset_host_junction | typ | drift_mv_s_os10m | 9.479 | 9.1321 | -0.3469 | |x| <= 30 | PASS |
| amp_reset_host_junction | typ | final_v_os10m | 1.7592 | 1.7353 | -0.02396 |  |  |
| amp_reset_host_junction | typ | final_v_os100m | 2.7503 | 2.7607 | +0.01041 |  |  |
| amp_reset_host_junction | typ | t_1mv_s_os10m | nan | nan |  |  |  |

RESULT compare L2b: FAIL  (87 PASS, 1 WARN, 2 FAIL, 0 missing)
