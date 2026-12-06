# compare.py L2b: AFE/layout/sim/r2b2/tb_v4 against AFE/layout/baseline

| check | corner | value | baseline | post-layout | change | limit | result |
|---|---|---|---|---|---|---|---|
| amp_ac | ff85 | g_mid_db | 60.061 | 60.056 | -0.004123 | 59 .. 61 | PASS |
| amp_ac | ff85 | g_mid_db | 60.061 | 60.056 | -0.004123 | |change| <= 0.3 | PASS |
| amp_ac | ff85 | f_lo_hz | 0.22576 | 0.22568 | -8.24e-05 | <= 0.5 | PASS |
| amp_ac | ff85 | f_hi_hz | 997.56 | 997.28 | -0.2831 | >= 300 | PASS |
| amp_ac | ff85 | idd_ua | 118.81 | 118.81 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | ff85 | vout_v | 1.651 | 1.6509 | -2e-05 | 1.6 .. 1.7 | PASS |
| amp_ac | ff85 | hf_dev_db | - | 0.823 |  | <= 2 | PASS |
| amp_ac | ff85 | g_300_db | 59.688 | 59.683 | -0.004967 |  |  |
| amp_ac | ff85 | g_0p5_db | 59.334 | 59.335 | +0.0006257 |  |  |
| amp_ac | ff85 | g1_mid_db | 39.99 | 39.99 | +0 |  |  |
| amp_ac | ss-40 | g_mid_db | 60.041 | 60.036 | -0.005576 | 59 .. 61 | PASS |
| amp_ac | ss-40 | g_mid_db | 60.041 | 60.036 | -0.005576 | |change| <= 0.3 | PASS |
| amp_ac | ss-40 | f_lo_hz | 0.23658 | 0.23621 | -0.0003761 | <= 0.5 | PASS |
| amp_ac | ss-40 | f_hi_hz | 421.99 | 421.68 | -0.3103 | >= 300 | PASS |
| amp_ac | ss-40 | idd_ua | 47.133 | 47.133 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | ss-40 | vout_v | 1.6503 | 1.6502 | -0.00011 | 1.6 .. 1.7 | PASS |
| amp_ac | ss-40 | hf_dev_db | - | 1.632 |  | <= 2 | PASS |
| amp_ac | ss-40 | g_300_db | 58.274 | 58.266 | -0.007709 |  |  |
| amp_ac | ss-40 | g_0p5_db | 59.267 | 59.264 | -0.00315 |  |  |
| amp_ac | ss-40 | g1_mid_db | 39.991 | 39.991 | +0 |  |  |
| amp_ac | typ | g_mid_db | 60.056 | 60.051 | -0.005334 | 59 .. 61 | PASS |
| amp_ac | typ | g_mid_db | 60.056 | 60.051 | -0.005334 | |change| <= 0.3 | PASS |
| amp_ac | typ | f_lo_hz | 0.20199 | 0.20196 | -3.579e-05 | <= 0.5 | PASS |
| amp_ac | typ | f_hi_hz | 653.41 | 653.13 | -0.2799 | >= 300 | PASS |
| amp_ac | typ | idd_ua | 74.43 | 74.43 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | typ | vout_v | 1.6506 | 1.6505 | -0.00013 | 1.6 .. 1.7 | PASS |
| amp_ac | typ | hf_dev_db | - | 1.3091 |  | <= 2 | PASS |
| amp_ac | typ | g_300_db | 59.23 | 59.224 | -0.005962 |  |  |
| amp_ac | typ | g_0p5_db | 59.483 | 59.478 | -0.004886 |  |  |
| amp_ac | typ | g1_mid_db | 39.991 | 39.991 | +2e-07 |  |  |
| amp_noise | ff85 | noise_d8_post_uv | - | 1.8474 |  | <= 2.2 | PASS |
| amp_noise | ff85 | noise_real_uv | 1.5798 | 1.5802 | +0.0003684 |  |  |
| amp_noise | ss-40 | noise_d8_post_uv | - | 1.5398 |  | <= 2 | PASS |
| amp_noise | ss-40 | noise_real_uv | 1.3218 | 1.3218 | +6.509e-06 |  |  |
| amp_noise | typ | noise_d8_post_uv | - | 1.6675 |  | <= 2 | PASS |
| amp_noise | typ | noise_real_uv | 1.4182 | 1.4182 | -1.918e-05 |  |  |
| amp_noise | typ | noise_real_fn1_uv | 4.6368 | 4.6367 | -3.312e-05 |  |  |
| amp_loop | ff85 | pm_deg | 76.398 | 76.398 | +0.0005 | >= 60 | PASS |
| amp_loop | ff85 | fu_hz | 3.857e+05 | 3.857e+05 | -4 |  |  |
| amp_loop | ff85 | t_100hz_db | 60.754 | 60.754 | +0 |  |  |
| amp_loop | ss-40 | pm_deg | 81.084 | 81.084 | +0.0005 | >= 60 | PASS |
| amp_loop | ss-40 | fu_hz | 1.9939e+05 | 1.9939e+05 | -4 |  |  |
| amp_loop | ss-40 | t_100hz_db | 60.294 | 60.294 | +0 |  |  |
| amp_loop | typ | pm_deg | 79.169 | 79.17 | +0.0004 | >= 60 | PASS |
| amp_loop | typ | fu_hz | 2.6854e+05 | 2.6853e+05 | -4 |  |  |
| amp_loop | typ | t_100hz_db | 60.803 | 60.803 | +0 |  |  |
| amp_psrr | ff85 | supply_gain_50hz | 0.57856 | 0.5793 | +0.000744 | 0.32 .. 0.68 | PASS |
| amp_psrr | ff85 | supply_gain_60hz | 0.57827 | 0.57901 | +0.000745 |  |  |
| amp_psrr | ff85 | supply_gain_300hz | 0.5567 | 0.5574 | +0.000703 |  |  |
| amp_psrr | ff85 | supply_gain_1khz | 0.42322 | 0.42367 | +0.000443 |  |  |
| amp_psrr | ss-40 | supply_gain_50hz | 0.56578 | 0.56647 | +0.000691 | 0.32 .. 0.68 | PASS |
| amp_psrr | ss-40 | supply_gain_60hz | 0.5642 | 0.56488 | +0.000687 |  |  |
| amp_psrr | ss-40 | supply_gain_300hz | 0.47198 | 0.4725 | +0.000511 |  |  |
| amp_psrr | ss-40 | supply_gain_1khz | 0.24403 | 0.24426 | +0.000227 |  |  |
| amp_psrr | typ | supply_gain_50hz | 0.57098 | 0.57172 | +0.000736 | 0.32 .. 0.68 | PASS |
| amp_psrr | typ | supply_gain_60hz | 0.57032 | 0.57105 | +0.000734 |  |  |
| amp_psrr | typ | supply_gain_300hz | 0.52465 | 0.52529 | +0.000633 |  |  |
| amp_psrr | typ | supply_gain_1khz | 0.33416 | 0.33448 | +0.000313 |  |  |
| amp_thd | ff85 | thd_pct | 2.6275 | 3.5298 | +0.9024 | <= 4.5 | PASS |
| amp_thd | ff85 | out_max_v | 2.1855 | 2.1386 | -0.04698 | >= 2.13 | PASS |
| amp_thd | ff85 | out_min_v | 1.219 | 1.1869 | -0.03215 | <= 1.25 | PASS |
| amp_thd | ff85 | gain_db | 59.895 | 59.826 | -0.06867 | 58.8 .. 61 | PASS |
| amp_thd | ff85 | hd2_dbc | -35.39 | -32.506 | +2.884 |  |  |
| amp_thd | ff85 | hd3_dbc | -37.088 | -34.378 | +2.71 |  |  |
| amp_thd | ss-40 | thd_pct | 0.04568 | 0.014368 | -0.03131 | <= 0.5 | PASS |
| amp_thd | ss-40 | out_max_v | 2.1496 | 2.1521 | +0.002417 | >= 2.13 | PASS |
| amp_thd | ss-40 | out_min_v | 1.145 | 1.1483 | +0.003288 | <= 1.19 | PASS |
| amp_thd | ss-40 | gain_db | 60.037 | 60.033 | -0.004142 | 58.8 .. 61 | PASS |
| amp_thd | ss-40 | hd2_dbc | -91.25 | -100.39 | -9.144 |  |  |
| amp_thd | ss-40 | hd3_dbc | -66.909 | -88.63 | -21.72 |  |  |
| amp_thd | typ | thd_pct | 0.035025 | 0.017996 | -0.01703 | <= 0.5 | PASS |
| amp_thd | typ | out_max_v | 2.1512 | 2.1534 | +0.002151 | >= 2.13 | PASS |
| amp_thd | typ | out_min_v | 1.1448 | 1.1479 | +0.003019 | <= 1.19 | PASS |
| amp_thd | typ | gain_db | 60.052 | 60.048 | -0.004073 | 58.8 .. 61 | PASS |
| amp_thd | typ | hd2_dbc | -83.063 | -91.181 | -8.119 |  |  |
| amp_thd | typ | hd3_dbc | -69.399 | -76.807 | -7.409 |  |  |
| amp_pwrup | ff85 | err_1s_mv | 0.06906 | 0.09699 | +0.02793 | <= 50 | PASS |
| amp_pwrup | ff85 | vout_before_v | 1.1413 | 1.115 | -0.02628 |  |  |
| amp_pwrup | ss-40 | err_1s_mv | 0.62438 | 0.43474 | -0.1896 | <= 50 | PASS |
| amp_pwrup | ss-40 | vout_before_v | 1.8055 | 1.8659 | +0.06037 |  |  |
| amp_pwrup | typ | err_1s_mv | 0.27113 | 0.25 | -0.02113 | <= 50 | PASS |
| amp_pwrup | typ | vout_before_v | 2.6605 | 3.1267 | +0.4662 |  |  |
| amp_reset | ff85 | t_fs_ms_os10m | 1.5953 | 1.5796 | -0.01566 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | ff85 | t_1mv_s_os0 | 3.1834 | 3.4512 | +0.2678 | <= 6.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os1m | 1.3635 | 3.2964 | +1.933 | <= 6.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os10m | 4.6238 | 4.769 | +0.1452 | <= 9.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os100m | 8.6406 | 8.7034 | +0.06279 | <= 12 | PASS |
| amp_reset | ff85 | final_v_os100m | 1.6511 | 1.6511 | -4.163e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | ff85 | final_v_os10m | 1.6511 | 1.6511 | +1.472e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | ff85 | peak_mv_os100m | 45.729 | 38.707 | -7.022 |  |  |
| amp_reset | ff85 | rel_step_mv_os10m | 2.4778 | 12.394 | +9.916 |  |  |
| amp_reset | ff85 | drift_mv_s_os10m | -0.81922 | -1.1989 | -0.3796 |  |  |
| amp_reset | ss-40 | t_fs_ms_os10m | 5.7936 | 5.771 | -0.02259 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | ss-40 | t_1mv_s_os0 | 0.655 | 0.72294 | +0.06794 | <= 6.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os1m | 0.45808 | 0.032132 | -0.4259 | <= 6.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os10m | 3.5495 | 3.7842 | +0.2347 | <= 9.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os100m | 8.1901 | 8.8067 | +0.6166 | <= 12 | PASS |
| amp_reset | ss-40 | final_v_os100m | 1.6503 | 1.6503 | -3.331e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | ss-40 | final_v_os10m | 1.6502 | 1.6502 | -3.14e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | ss-40 | peak_mv_os100m | 659.24 | 355.36 | -303.9 |  |  |
| amp_reset | ss-40 | rel_step_mv_os10m | 0.00853 | 0.02243 | +0.0139 |  |  |
| amp_reset | ss-40 | drift_mv_s_os10m | -0.50506 | -0.43488 | +0.07019 |  |  |
| amp_reset | typ | t_fs_ms_os10m | 2.9693 | 3.1077 | +0.1384 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | typ | t_1mv_s_os0 | 1.4858 | 0.61781 | -0.868 | <= 6.75 | PASS |
| amp_reset | typ | t_1mv_s_os1m | 0.0044235 | 0.0050727 | +0.0006493 | <= 6.75 | PASS |
| amp_reset | typ | t_1mv_s_os10m | 4.6819 | 4.6407 | -0.04114 | <= 9.75 | PASS |
| amp_reset | typ | t_1mv_s_os100m | 8.9015 | 9.6378 | +0.7363 | <= 12 | PASS |
| amp_reset | typ | final_v_os100m | 1.6508 | 1.6507 | -3.694e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | typ | final_v_os10m | 1.6507 | 1.6506 | -2.039e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | typ | peak_mv_os100m | 45.294 | 86.823 | +41.53 |  |  |
| amp_reset | typ | rel_step_mv_os10m | -5.8424 | -1.2301 | +4.612 |  |  |
| amp_reset | typ | drift_mv_s_os10m | -0.77624 | -0.70682 | +0.06941 |  |  |
| amp_reset_host | ff85 | t_1mv_s_os10m | 4.5926 | 4.5905 | -0.002036 | <= 9.75 | PASS |
| amp_reset_host | ff85 | t_1mv_s_os100m | 9.0107 | 9.0155 | +0.004814 | <= 12 | PASS |
| amp_reset_host | ff85 | final_v_os100m | 1.6511 | 1.6511 | -2.914e-05 | 1.6 .. 1.7 | PASS |
| amp_reset_host | ss-40 | t_1mv_s_os10m | 3.7055 | 3.7688 | +0.06326 | <= 9.75 | PASS |
| amp_reset_host | ss-40 | t_1mv_s_os100m | 7.4649 | 6.972 | -0.4929 | <= 12 | PASS |
| amp_reset_host | ss-40 | final_v_os100m | 1.6503 | 1.6503 | -2.989e-05 | 1.6 .. 1.7 | PASS |
| amp_reset_host | typ | t_1mv_s_os10m | 4.785 | 4.7041 | -0.08094 | <= 9.75 | PASS |
| amp_reset_host | typ | t_1mv_s_os100m | 9.1244 | 9.1253 | +0.0009441 | <= 12 | PASS |
| amp_reset_host | typ | final_v_os100m | 1.6508 | 1.6508 | -2.841e-05 | 1.6 .. 1.7 | PASS |
| amp_ac_junction | ff85 | g_mid_db | 60.055 | 60.051 | -0.004444 | 59 .. 61 | PASS |
| amp_ac_junction | ff85 | f_hi_hz | 997.54 | 996.62 | -0.9219 | >= 300 | PASS |
| amp_ac_junction | ff85 | vout_v | 1.6516 | 1.6515 | -0.00013 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | ff85 | f_lo_hz | 0.052896 | 0.052844 | -5.165e-05 | <= 0.5 | PASS |
| amp_ac_junction | ss-40 | g_mid_db | 60.036 | 60.032 | -0.00319 | 59 .. 61 | PASS |
| amp_ac_junction | ss-40 | f_hi_hz | 421.73 | 421.32 | -0.41 | >= 300 | PASS |
| amp_ac_junction | ss-40 | vout_v | 1.6459 | 1.6458 | -9e-05 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | ss-40 | f_lo_hz | nan | nan |  | nan allowed | PASS |
| amp_ac_junction | typ | g_mid_db | 60.05 | 60.045 | -0.004997 | 59 .. 61 | PASS |
| amp_ac_junction | typ | f_hi_hz | 653.24 | 652.81 | -0.4367 | >= 300 | PASS |
| amp_ac_junction | typ | vout_v | 1.658 | 1.6836 | +0.02558 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | typ | f_lo_hz | nan | nan |  | nan allowed | PASS |
| amp_pwrup_junction | ff85 | err_1s_mv | 0.89116 | 0.81368 | -0.07748 |  |  |
| amp_pwrup_junction | ss-40 | err_1s_mv | 1.5091 | 0.51983 | -0.9893 |  |  |
| amp_pwrup_junction | typ | err_1s_mv | 1.0871 | 0.65141 | -0.4357 |  |  |
| amp_reset_host_junction | ff85 | drift_mv_s_os10m | 2.4401 | 2.4263 | -0.01373 | |x| <= 30 | PASS |
| amp_reset_host_junction | ff85 | final_v_os10m | 1.6745 | 1.6744 | -0.0001124 |  |  |
| amp_reset_host_junction | ff85 | final_v_os100m | 1.9933 | 1.9688 | -0.0245 |  |  |
| amp_reset_host_junction | ff85 | t_1mv_s_os10m | 5.1271 | 5.0953 | -0.03181 |  |  |
| amp_reset_host_junction | ss-40 | drift_mv_s_os10m | 8.685 | 8.6687 | -0.01636 | |x| <= 30 | PASS |
| amp_reset_host_junction | ss-40 | final_v_os10m | 1.749 | 1.7499 | +0.0008906 |  |  |
| amp_reset_host_junction | ss-40 | final_v_os100m | 2.9317 | 2.4159 | -0.5158 |  |  |
| amp_reset_host_junction | ss-40 | t_1mv_s_os10m | nan | nan |  |  |  |
| amp_reset_host_junction | typ | drift_mv_s_os10m | 9.5032 | 9.479 | -0.02419 | |x| <= 30 | PASS |
| amp_reset_host_junction | typ | final_v_os10m | 1.759 | 1.7592 | +0.0002427 |  |  |
| amp_reset_host_junction | typ | final_v_os100m | 2.7387 | 2.7503 | +0.01159 |  |  |
| amp_reset_host_junction | typ | t_1mv_s_os10m | nan | nan |  |  |  |

RESULT compare L2b: PASS  (90 PASS, 0 WARN, 0 FAIL, 0 missing)
