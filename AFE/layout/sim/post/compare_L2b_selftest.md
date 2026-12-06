# compare.py L2b: baseline (selftest) against AFE/layout/baseline

| check | corner | value | baseline | post-layout | change | limit | result |
|---|---|---|---|---|---|---|---|
| amp_ac | ff85 | g_mid_db | 60.056 | 60.056 | +0 | 59 .. 61 | PASS |
| amp_ac | ff85 | g_mid_db | 60.056 | 60.056 | +0 | |change| <= 0.3 | PASS |
| amp_ac | ff85 | f_lo_hz | 0.22568 | 0.22568 | +0 | <= 0.5 | PASS |
| amp_ac | ff85 | f_hi_hz | 997.28 | 997.28 | +0 | >= 300 | PASS |
| amp_ac | ff85 | idd_ua | 118.81 | 118.81 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | ff85 | vout_v | 1.6509 | 1.6509 | +0 | 1.6 .. 1.7 | PASS |
| amp_ac | ff85 | hf_dev_db | - | 0 |  | <= 2 | PASS |
| amp_ac | ff85 | g_300_db | 59.683 | 59.683 | +0 |  |  |
| amp_ac | ff85 | g_0p5_db | 59.335 | 59.335 | +0 |  |  |
| amp_ac | ff85 | g1_mid_db | 39.99 | 39.99 | +0 |  |  |
| amp_ac | ss-40 | g_mid_db | 60.036 | 60.036 | +0 | 59 .. 61 | PASS |
| amp_ac | ss-40 | g_mid_db | 60.036 | 60.036 | +0 | |change| <= 0.3 | PASS |
| amp_ac | ss-40 | f_lo_hz | 0.23621 | 0.23621 | +0 | <= 0.5 | PASS |
| amp_ac | ss-40 | f_hi_hz | 421.68 | 421.68 | +0 | >= 300 | PASS |
| amp_ac | ss-40 | idd_ua | 47.133 | 47.133 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | ss-40 | vout_v | 1.6502 | 1.6502 | +0 | 1.6 .. 1.7 | PASS |
| amp_ac | ss-40 | hf_dev_db | - | 0 |  | <= 2 | PASS |
| amp_ac | ss-40 | g_300_db | 58.266 | 58.266 | +0 |  |  |
| amp_ac | ss-40 | g_0p5_db | 59.264 | 59.264 | +0 |  |  |
| amp_ac | ss-40 | g1_mid_db | 39.991 | 39.991 | +0 |  |  |
| amp_ac | typ | g_mid_db | 60.051 | 60.051 | +0 | 59 .. 61 | PASS |
| amp_ac | typ | g_mid_db | 60.051 | 60.051 | +0 | |change| <= 0.3 | PASS |
| amp_ac | typ | f_lo_hz | 0.20196 | 0.20196 | +0 | <= 0.5 | PASS |
| amp_ac | typ | f_hi_hz | 653.13 | 653.13 | +0 | >= 300 | PASS |
| amp_ac | typ | idd_ua | 74.43 | 74.43 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | typ | vout_v | 1.6505 | 1.6505 | +0 | 1.6 .. 1.7 | PASS |
| amp_ac | typ | hf_dev_db | - | 0 |  | <= 2 | PASS |
| amp_ac | typ | g_300_db | 59.224 | 59.224 | +0 |  |  |
| amp_ac | typ | g_0p5_db | 59.478 | 59.478 | +0 |  |  |
| amp_ac | typ | g1_mid_db | 39.991 | 39.991 | +0 |  |  |
| amp_noise | ff85 | noise_d8_post_uv | - | 1.8449 |  | <= 2.2 | PASS |
| amp_noise | ff85 | noise_real_uv | 1.5802 | 1.5802 | +0 |  |  |
| amp_noise | ss-40 | noise_d8_post_uv | - | 1.5353 |  | <= 2 | PASS |
| amp_noise | ss-40 | noise_real_uv | 1.3218 | 1.3218 | +0 |  |  |
| amp_noise | typ | noise_d8_post_uv | - | 1.6647 |  | <= 2 | PASS |
| amp_noise | typ | noise_real_uv | 1.4182 | 1.4182 | +0 |  |  |
| amp_noise | typ | noise_real_fn1_uv | 4.6367 | 4.6367 | +0 |  |  |
| amp_loop | ff85 | pm_deg | 76.398 | 76.398 | +0 | >= 60 | PASS |
| amp_loop | ff85 | fu_hz | 3.857e+05 | 3.857e+05 | +0 |  |  |
| amp_loop | ff85 | t_100hz_db | 60.754 | 60.754 | +0 |  |  |
| amp_loop | ss-40 | pm_deg | 81.084 | 81.084 | +0 | >= 60 | PASS |
| amp_loop | ss-40 | fu_hz | 1.9939e+05 | 1.9939e+05 | +0 |  |  |
| amp_loop | ss-40 | t_100hz_db | 60.294 | 60.294 | +0 |  |  |
| amp_loop | typ | pm_deg | 79.17 | 79.17 | +0 | >= 60 | PASS |
| amp_loop | typ | fu_hz | 2.6853e+05 | 2.6853e+05 | +0 |  |  |
| amp_loop | typ | t_100hz_db | 60.803 | 60.803 | +0 |  |  |
| amp_psrr | ff85 | supply_gain_50hz | 0.5793 | 0.5793 | +0 | 0.32 .. 0.68 | PASS |
| amp_psrr | ff85 | supply_gain_60hz | 0.57901 | 0.57901 | +0 |  |  |
| amp_psrr | ff85 | supply_gain_300hz | 0.5574 | 0.5574 | +0 |  |  |
| amp_psrr | ff85 | supply_gain_1khz | 0.42367 | 0.42367 | +0 |  |  |
| amp_psrr | ss-40 | supply_gain_50hz | 0.56647 | 0.56647 | +0 | 0.32 .. 0.68 | PASS |
| amp_psrr | ss-40 | supply_gain_60hz | 0.56488 | 0.56488 | +0 |  |  |
| amp_psrr | ss-40 | supply_gain_300hz | 0.4725 | 0.4725 | +0 |  |  |
| amp_psrr | ss-40 | supply_gain_1khz | 0.24426 | 0.24426 | +0 |  |  |
| amp_psrr | typ | supply_gain_50hz | 0.57172 | 0.57172 | +0 | 0.32 .. 0.68 | PASS |
| amp_psrr | typ | supply_gain_60hz | 0.57105 | 0.57105 | +0 |  |  |
| amp_psrr | typ | supply_gain_300hz | 0.52529 | 0.52529 | +0 |  |  |
| amp_psrr | typ | supply_gain_1khz | 0.33448 | 0.33448 | +0 |  |  |
| amp_thd | ff85 | thd_pct | 3.5298 | 3.5298 | +0 | <= 4.5 | PASS |
| amp_thd | ff85 | out_max_v | 2.1386 | 2.1386 | +0 | >= 2.13 | PASS |
| amp_thd | ff85 | out_min_v | 1.1869 | 1.1869 | +0 | <= 1.25 | PASS |
| amp_thd | ff85 | gain_db | 59.826 | 59.826 | +0 | 58.8 .. 61 | PASS |
| amp_thd | ff85 | hd2_dbc | -32.506 | -32.506 | +0 |  |  |
| amp_thd | ff85 | hd3_dbc | -34.378 | -34.378 | +0 |  |  |
| amp_thd | ss-40 | thd_pct | 0.014368 | 0.014368 | +0 | <= 0.5 | PASS |
| amp_thd | ss-40 | out_max_v | 2.1521 | 2.1521 | +0 | >= 2.13 | PASS |
| amp_thd | ss-40 | out_min_v | 1.1483 | 1.1483 | +0 | <= 1.19 | PASS |
| amp_thd | ss-40 | gain_db | 60.033 | 60.033 | +0 | 58.8 .. 61 | PASS |
| amp_thd | ss-40 | hd2_dbc | -100.39 | -100.39 | +0 |  |  |
| amp_thd | ss-40 | hd3_dbc | -88.63 | -88.63 | +0 |  |  |
| amp_thd | typ | thd_pct | 0.017996 | 0.017996 | +0 | <= 0.5 | PASS |
| amp_thd | typ | out_max_v | 2.1534 | 2.1534 | +0 | >= 2.13 | PASS |
| amp_thd | typ | out_min_v | 1.1479 | 1.1479 | +0 | <= 1.19 | PASS |
| amp_thd | typ | gain_db | 60.048 | 60.048 | +0 | 58.8 .. 61 | PASS |
| amp_thd | typ | hd2_dbc | -91.181 | -91.181 | +0 |  |  |
| amp_thd | typ | hd3_dbc | -76.807 | -76.807 | +0 |  |  |
| amp_pwrup | ff85 | err_1s_mv | 0.09699 | 0.09699 | +0 | <= 50 | PASS |
| amp_pwrup | ff85 | vout_before_v | 1.115 | 1.115 | +0 |  |  |
| amp_pwrup | ss-40 | err_1s_mv | 0.43474 | 0.43474 | +0 | <= 50 | PASS |
| amp_pwrup | ss-40 | vout_before_v | 1.8659 | 1.8659 | +0 |  |  |
| amp_pwrup | typ | err_1s_mv | 0.25 | 0.25 | +0 | <= 50 | PASS |
| amp_pwrup | typ | vout_before_v | 3.1267 | 3.1267 | +0 |  |  |
| amp_reset | ff85 | t_fs_ms_os10m | 1.5796 | 1.5796 | +0 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | ff85 | t_1mv_s_os0 | 3.4512 | 3.4512 | +0 | <= 6.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os1m | 3.2964 | 3.2964 | +0 | <= 6.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os10m | 4.769 | 4.769 | +0 | <= 9.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os100m | 8.7034 | 8.7034 | +0 | <= 12 | PASS |
| amp_reset | ff85 | final_v_os100m | 1.6511 | 1.6511 | +0 | 1.6 .. 1.7 | PASS |
| amp_reset | ff85 | final_v_os10m | 1.6511 | 1.6511 | +0 | 1.6 .. 1.7 | PASS |
| amp_reset | ff85 | peak_mv_os100m | 38.707 | 38.707 | +0 |  |  |
| amp_reset | ff85 | rel_step_mv_os10m | 12.394 | 12.394 | +0 |  |  |
| amp_reset | ff85 | drift_mv_s_os10m | -1.1989 | -1.1989 | +0 |  |  |
| amp_reset | ss-40 | t_fs_ms_os10m | 5.771 | 5.771 | +0 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | ss-40 | t_1mv_s_os0 | 0.72294 | 0.72294 | +0 | <= 6.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os1m | 0.032132 | 0.032132 | +0 | <= 6.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os10m | 3.7842 | 3.7842 | +0 | <= 9.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os100m | 8.8067 | 8.8067 | +0 | <= 12 | PASS |
| amp_reset | ss-40 | final_v_os100m | 1.6503 | 1.6503 | +0 | 1.6 .. 1.7 | PASS |
| amp_reset | ss-40 | final_v_os10m | 1.6502 | 1.6502 | +0 | 1.6 .. 1.7 | PASS |
| amp_reset | ss-40 | peak_mv_os100m | 355.36 | 355.36 | +0 |  |  |
| amp_reset | ss-40 | rel_step_mv_os10m | 0.02243 | 0.02243 | +0 |  |  |
| amp_reset | ss-40 | drift_mv_s_os10m | -0.43488 | -0.43488 | +0 |  |  |
| amp_reset | typ | t_fs_ms_os10m | 3.1077 | 3.1077 | +0 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | typ | t_1mv_s_os0 | 0.61781 | 0.61781 | +0 | <= 6.75 | PASS |
| amp_reset | typ | t_1mv_s_os1m | 0.0050727 | 0.0050727 | +0 | <= 6.75 | PASS |
| amp_reset | typ | t_1mv_s_os10m | 4.6407 | 4.6407 | +0 | <= 9.75 | PASS |
| amp_reset | typ | t_1mv_s_os100m | 9.6378 | 9.6378 | +0 | <= 12 | PASS |
| amp_reset | typ | final_v_os100m | 1.6507 | 1.6507 | +0 | 1.6 .. 1.7 | PASS |
| amp_reset | typ | final_v_os10m | 1.6506 | 1.6506 | +0 | 1.6 .. 1.7 | PASS |
| amp_reset | typ | peak_mv_os100m | 86.823 | 86.823 | +0 |  |  |
| amp_reset | typ | rel_step_mv_os10m | -1.2301 | -1.2301 | +0 |  |  |
| amp_reset | typ | drift_mv_s_os10m | -0.70682 | -0.70682 | +0 |  |  |
| amp_reset_host | ff85 | t_1mv_s_os10m | 4.5905 | 4.5905 | +0 | <= 9.75 | PASS |
| amp_reset_host | ff85 | t_1mv_s_os100m | 9.0155 | 9.0155 | +0 | <= 12 | PASS |
| amp_reset_host | ff85 | final_v_os100m | 1.6511 | 1.6511 | +0 | 1.6 .. 1.7 | PASS |
| amp_reset_host | ss-40 | t_1mv_s_os10m | 3.7688 | 3.7688 | +0 | <= 9.75 | PASS |
| amp_reset_host | ss-40 | t_1mv_s_os100m | 6.972 | 6.972 | +0 | <= 12 | PASS |
| amp_reset_host | ss-40 | final_v_os100m | 1.6503 | 1.6503 | +0 | 1.6 .. 1.7 | PASS |
| amp_reset_host | typ | t_1mv_s_os10m | 4.7041 | 4.7041 | +0 | <= 9.75 | PASS |
| amp_reset_host | typ | t_1mv_s_os100m | 9.1253 | 9.1253 | +0 | <= 12 | PASS |
| amp_reset_host | typ | final_v_os100m | 1.6508 | 1.6508 | +0 | 1.6 .. 1.7 | PASS |
| amp_ac_junction | ff85 | g_mid_db | 60.051 | 60.051 | +0 | 59 .. 61 | PASS |
| amp_ac_junction | ff85 | f_hi_hz | 996.62 | 996.62 | +0 | >= 300 | PASS |
| amp_ac_junction | ff85 | vout_v | 1.6515 | 1.6515 | +0 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | ff85 | f_lo_hz | 0.052844 | 0.052844 | +0 | <= 0.5 | PASS |
| amp_ac_junction | ss-40 | g_mid_db | 60.032 | 60.032 | +0 | 59 .. 61 | PASS |
| amp_ac_junction | ss-40 | f_hi_hz | 421.32 | 421.32 | +0 | >= 300 | PASS |
| amp_ac_junction | ss-40 | vout_v | 1.6458 | 1.6458 | +0 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | ss-40 | f_lo_hz | nan | nan |  | nan allowed | PASS |
| amp_ac_junction | typ | g_mid_db | 60.045 | 60.045 | +0 | 59 .. 61 | PASS |
| amp_ac_junction | typ | f_hi_hz | 652.81 | 652.81 | +0 | >= 300 | PASS |
| amp_ac_junction | typ | vout_v | 1.6836 | 1.6836 | +0 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | typ | f_lo_hz | nan | nan |  | nan allowed | PASS |
| amp_pwrup_junction | ff85 | err_1s_mv | 0.81368 | 0.81368 | +0 |  |  |
| amp_pwrup_junction | ss-40 | err_1s_mv | 0.51983 | 0.51983 | +0 |  |  |
| amp_pwrup_junction | typ | err_1s_mv | 0.65141 | 0.65141 | +0 |  |  |
| amp_reset_host_junction | ff85 | drift_mv_s_os10m | 2.4263 | 2.4263 | +0 | |x| <= 30 | PASS |
| amp_reset_host_junction | ff85 | final_v_os10m | 1.6744 | 1.6744 | +0 |  |  |
| amp_reset_host_junction | ff85 | final_v_os100m | 1.9688 | 1.9688 | +0 |  |  |
| amp_reset_host_junction | ff85 | t_1mv_s_os10m | 5.0953 | 5.0953 | +0 |  |  |
| amp_reset_host_junction | ss-40 | drift_mv_s_os10m | 8.6687 | 8.6687 | +0 | |x| <= 30 | PASS |
| amp_reset_host_junction | ss-40 | final_v_os10m | 1.7499 | 1.7499 | +0 |  |  |
| amp_reset_host_junction | ss-40 | final_v_os100m | 2.4159 | 2.4159 | +0 |  |  |
| amp_reset_host_junction | ss-40 | t_1mv_s_os10m | nan | nan |  |  |  |
| amp_reset_host_junction | typ | drift_mv_s_os10m | 9.479 | 9.479 | +0 | |x| <= 30 | PASS |
| amp_reset_host_junction | typ | final_v_os10m | 1.7592 | 1.7592 | +0 |  |  |
| amp_reset_host_junction | typ | final_v_os100m | 2.7503 | 2.7503 | +0 |  |  |
| amp_reset_host_junction | typ | t_1mv_s_os10m | nan | nan |  |  |  |

RESULT compare L2b: PASS  (90 PASS, 0 WARN, 0 FAIL, 0 missing)
