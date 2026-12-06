# compare.py L2b: AFE/layout/sim/post against AFE/layout/baseline

| check | corner | value | baseline | post-layout | change | limit | result |
|---|---|---|---|---|---|---|---|
| amp_ac | ff85 | g_mid_db | 60.061 | 59.839 | -0.2217 | 59 .. 61 | PASS |
| amp_ac | ff85 | g_mid_db | 60.061 | 59.839 | -0.2217 | |change| <= 0.3 | PASS |
| amp_ac | ff85 | f_lo_hz | 0.22576 | 0.2223 | -0.003465 | <= 0.5 | PASS |
| amp_ac | ff85 | f_hi_hz | 997.56 | 977.89 | -19.67 | >= 300 | PASS |
| amp_ac | ff85 | idd_ua | 118.81 | 118.81 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | ff85 | vout_v | 1.651 | 1.651 | +0 | 1.6 .. 1.7 | PASS |
| amp_ac | ff85 | hf_dev_db | - | 0.88322 |  | <= 2 | PASS |
| amp_ac | ff85 | g_300_db | 59.688 | 59.439 | -0.2481 |  |  |
| amp_ac | ff85 | g_0p5_db | 59.334 | 59.135 | -0.199 |  |  |
| amp_ac | ff85 | g1_mid_db | 39.99 | 39.902 | -0.08764 |  |  |
| amp_ac | ss-40 | g_mid_db | 60.041 | 59.861 | -0.1799 | 59 .. 61 | PASS |
| amp_ac | ss-40 | g_mid_db | 60.041 | 59.861 | -0.1799 | |change| <= 0.3 | PASS |
| amp_ac | ss-40 | f_lo_hz | 0.23658 | 0.23325 | -0.003335 | <= 0.5 | PASS |
| amp_ac | ss-40 | f_hi_hz | 421.99 | 410.24 | -11.75 | >= 300 | PASS |
| amp_ac | ss-40 | idd_ua | 47.133 | 47.133 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | ss-40 | vout_v | 1.6503 | 1.6502 | -9e-05 | 1.6 .. 1.7 | PASS |
| amp_ac | ss-40 | hf_dev_db | - | 0.88897 |  | <= 2 | PASS |
| amp_ac | ss-40 | g_300_db | 58.274 | 58.007 | -0.267 |  |  |
| amp_ac | ss-40 | g_0p5_db | 59.267 | 59.109 | -0.1577 |  |  |
| amp_ac | ss-40 | g1_mid_db | 39.991 | 39.918 | -0.07224 |  |  |
| amp_ac | typ | g_mid_db | 60.056 | 59.857 | -0.1988 | 59 .. 61 | PASS |
| amp_ac | typ | g_mid_db | 60.056 | 59.857 | -0.1988 | |change| <= 0.3 | PASS |
| amp_ac | typ | f_lo_hz | 0.20199 | 0.19901 | -0.002979 | <= 0.5 | PASS |
| amp_ac | typ | f_hi_hz | 653.41 | 637.52 | -15.89 | >= 300 | PASS |
| amp_ac | typ | idd_ua | 74.43 | 74.43 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | typ | vout_v | 1.6506 | 1.6506 | +0 | 1.6 .. 1.7 | PASS |
| amp_ac | typ | hf_dev_db | - | 0.75422 |  | <= 2 | PASS |
| amp_ac | typ | g_300_db | 59.23 | 58.985 | -0.245 |  |  |
| amp_ac | typ | g_0p5_db | 59.483 | 59.302 | -0.1808 |  |  |
| amp_ac | typ | g1_mid_db | 39.991 | 39.911 | -0.07921 |  |  |
| amp_noise | ff85 | noise_d8_post_uv | - | 1.8565 |  | <= 2.2 | PASS |
| amp_noise | ff85 | noise_real_uv | 1.5798 | 1.588 | +0.008203 |  |  |
| amp_noise | ss-40 | noise_d8_post_uv | - | 1.5464 |  | <= 2 | PASS |
| amp_noise | ss-40 | noise_real_uv | 1.3218 | 1.3274 | +0.005654 |  |  |
| amp_noise | typ | noise_d8_post_uv | - | 1.6755 |  | <= 2 | PASS |
| amp_noise | typ | noise_real_uv | 1.4182 | 1.425 | +0.006759 |  |  |
| amp_noise | typ | noise_real_fn1_uv | 4.6368 | 4.6598 | +0.02301 |  |  |
| amp_loop | ff85 | pm_deg | 76.398 | 436.18 | +359.8 | >= 60 | PASS |
| amp_loop | ff85 | fu_hz | 3.857e+05 | 3.7711e+05 | -8590 |  |  |
| amp_loop | ff85 | t_100hz_db | 60.754 | 50.442 | -10.31 |  |  |
| amp_loop | ss-40 | pm_deg | 81.084 | 440.89 | +359.8 | >= 60 | PASS |
| amp_loop | ss-40 | fu_hz | 1.9939e+05 | 1.959e+05 | -3496 |  |  |
| amp_loop | ss-40 | t_100hz_db | 60.294 | 52.157 | -8.137 |  |  |
| amp_loop | typ | pm_deg | 79.169 | 438.97 | +359.8 | >= 60 | PASS |
| amp_loop | typ | fu_hz | 2.6854e+05 | 2.6309e+05 | -5445 |  |  |
| amp_loop | typ | t_100hz_db | 60.803 | 51.689 | -9.113 |  |  |
| amp_psrr | ff85 | supply_gain_50hz | 0.57856 | 0.68587 | +0.1073 | 0.32 .. 0.68 | FAIL |
| amp_psrr | ff85 | supply_gain_60hz | 0.57827 | 0.68529 | +0.107 |  |  |
| amp_psrr | ff85 | supply_gain_300hz | 0.5567 | 0.65765 | +0.101 |  |  |
| amp_psrr | ff85 | supply_gain_1khz | 0.42322 | 0.493 | +0.06978 |  |  |
| amp_psrr | ss-40 | supply_gain_50hz | 0.56578 | 0.63941 | +0.07363 | 0.32 .. 0.68 | PASS |
| amp_psrr | ss-40 | supply_gain_60hz | 0.5642 | 0.63731 | +0.07312 |  |  |
| amp_psrr | ss-40 | supply_gain_300hz | 0.47198 | 0.52659 | +0.05461 |  |  |
| amp_psrr | ss-40 | supply_gain_1khz | 0.24403 | 0.26523 | +0.02119 |  |  |
| amp_psrr | typ | supply_gain_50hz | 0.57098 | 0.65848 | +0.0875 | 0.32 .. 0.68 | PASS |
| amp_psrr | typ | supply_gain_60hz | 0.57032 | 0.65747 | +0.08715 |  |  |
| amp_psrr | typ | supply_gain_300hz | 0.52465 | 0.60105 | +0.0764 |  |  |
| amp_psrr | typ | supply_gain_1khz | 0.33416 | 0.37428 | +0.04012 |  |  |
| amp_thd | ff85 | thd_pct | 2.6275 | 0.071402 | -2.556 | <= 4.5 | PASS |
| amp_thd | ff85 | out_max_v | 2.1855 | 2.3785 | +0.193 | >= 2.13 | PASS |
| amp_thd | ff85 | out_min_v | 1.219 | 1.3983 | +0.1793 | <= 1.25 | FAIL |
| amp_thd | ff85 | gain_db | 59.895 | 59.827 | -0.06849 | 58.8 .. 61 | PASS |
| amp_thd | ff85 | hd2_dbc | -35.39 | -63.543 | -28.15 |  |  |
| amp_thd | ff85 | hd3_dbc | -37.088 | -71.977 | -34.89 |  |  |
| amp_thd | ss-40 | thd_pct | 0.04568 | 0.041993 | -0.003687 | <= 0.5 | PASS |
| amp_thd | ss-40 | out_max_v | 2.1496 | 2.3861 | +0.2364 | >= 2.13 | PASS |
| amp_thd | ss-40 | out_min_v | 1.145 | 1.4037 | +0.2587 | <= 1.19 | FAIL |
| amp_thd | ss-40 | gain_db | 60.037 | 59.843 | -0.1944 | 58.8 .. 61 | PASS |
| amp_thd | ss-40 | hd2_dbc | -91.25 | -80.023 | +11.23 |  |  |
| amp_thd | ss-40 | hd3_dbc | -66.909 | -67.814 | -0.9048 |  |  |
| amp_thd | typ | thd_pct | 0.035025 | 0.030378 | -0.004647 | <= 0.5 | PASS |
| amp_thd | typ | out_max_v | 2.1512 | 2.3885 | +0.2373 | >= 2.13 | PASS |
| amp_thd | typ | out_min_v | 1.1448 | 1.4063 | +0.2615 | <= 1.19 | FAIL |
| amp_thd | typ | gain_db | 60.052 | 59.841 | -0.211 | 58.8 .. 61 | PASS |
| amp_thd | typ | hd2_dbc | -83.063 | -80.974 | +2.089 |  |  |
| amp_thd | typ | hd3_dbc | -69.399 | -70.804 | -1.405 |  |  |
| amp_pwrup | ff85 | err_1s_mv | 0.06906 | 8.1883 | +8.119 | <= 50 | PASS |
| amp_pwrup | ff85 | vout_before_v | 1.1413 | 1.1494 | +0.008102 |  |  |
| amp_pwrup | ss-40 | err_1s_mv | 0.62438 | 6.6339 | +6.01 | <= 50 | PASS |
| amp_pwrup | ss-40 | vout_before_v | 1.8055 | 2.3487 | +0.5433 |  |  |
| amp_pwrup | typ | err_1s_mv | 0.27113 | 9.6473 | +9.376 | <= 50 | PASS |
| amp_pwrup | typ | vout_before_v | 2.6605 | 2.521 | -0.1395 |  |  |
| amp_reset | ff85 | t_fs_ms_os10m | 1.5953 | 1.7446 | +0.1493 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | ff85 | t_1mv_s_os0 | 3.1834 | 5.0658 | +1.882 | <= 6.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os1m | 1.3635 | 5.0288 | +3.665 | <= 6.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os10m | 4.6238 | 7.3149 | +2.691 | <= 9.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os100m | 8.6406 | 10.987 | +2.346 | <= 12 | PASS |
| amp_reset | ff85 | final_v_os100m | 1.6511 | 1.6511 | -5.144e-06 | 1.6 .. 1.7 | PASS |
| amp_reset | ff85 | final_v_os10m | 1.6511 | 1.6511 | +5.907e-07 | 1.6 .. 1.7 | PASS |
| amp_reset | ff85 | peak_mv_os100m | 45.729 | 484.19 | +438.5 |  |  |
| amp_reset | ff85 | rel_step_mv_os10m | 2.4778 | -117.03 | -119.5 |  |  |
| amp_reset | ff85 | drift_mv_s_os10m | -0.81922 | -2.4034 | -1.584 |  |  |
| amp_reset | ss-40 | t_fs_ms_os10m | 5.7936 | 6.0193 | +0.2257 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | ss-40 | t_1mv_s_os0 | 0.655 | 4.8244 | +4.169 | <= 6.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os1m | 0.45808 | 4.8517 | +4.394 | <= 6.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os10m | 3.5495 | 6.2592 | +2.71 | <= 9.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os100m | 8.1901 | 8.2467 | +0.05661 | <= 12 | PASS |
| amp_reset | ss-40 | final_v_os100m | 1.6503 | 1.6503 | -7.842e-06 | 1.6 .. 1.7 | PASS |
| amp_reset | ss-40 | final_v_os10m | 1.6502 | 1.6502 | +1.07e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | ss-40 | peak_mv_os100m | 659.24 | 100.37 | -558.9 |  |  |
| amp_reset | ss-40 | rel_step_mv_os10m | 0.00853 | -18.292 | -18.3 |  |  |
| amp_reset | ss-40 | drift_mv_s_os10m | -0.50506 | -2.2057 | -1.701 |  |  |
| amp_reset | typ | t_fs_ms_os10m | 2.9693 | 3.105 | +0.1356 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | typ | t_1mv_s_os0 | 1.4858 | 5.1798 | +3.694 | <= 6.75 | PASS |
| amp_reset | typ | t_1mv_s_os1m | 0.0044235 | 5.166 | +5.162 | <= 6.75 | PASS |
| amp_reset | typ | t_1mv_s_os10m | 4.6819 | 7.6135 | +2.932 | <= 9.75 | PASS |
| amp_reset | typ | t_1mv_s_os100m | 8.9015 | 12.301 | +3.399 | <= 12 | FAIL |
| amp_reset | typ | final_v_os100m | 1.6508 | 1.6508 | -3.565e-06 | 1.6 .. 1.7 | PASS |
| amp_reset | typ | final_v_os10m | 1.6507 | 1.6507 | +7.806e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | typ | peak_mv_os100m | 45.294 | 840.77 | +795.5 |  |  |
| amp_reset | typ | rel_step_mv_os10m | -5.8424 | -92.104 | -86.26 |  |  |
| amp_reset | typ | drift_mv_s_os10m | -0.77624 | -2.5734 | -1.797 |  |  |
| amp_reset_host | ff85 | t_1mv_s_os10m | 4.5926 | 6.9295 | +2.337 | <= 9.75 | PASS |
| amp_reset_host | ff85 | t_1mv_s_os100m | 9.0107 | 9.5217 | +0.5109 | <= 12 | PASS |
| amp_reset_host | ff85 | final_v_os100m | 1.6511 | 1.6511 | -4.284e-06 | 1.6 .. 1.7 | PASS |
| amp_reset_host | ss-40 | t_1mv_s_os10m | 3.7055 | 5.7685 | +2.063 | <= 9.75 | PASS |
| amp_reset_host | ss-40 | t_1mv_s_os100m | 7.4649 | 7.8586 | +0.3937 | <= 12 | PASS |
| amp_reset_host | ss-40 | final_v_os100m | 1.6503 | 1.6503 | -4.148e-06 | 1.6 .. 1.7 | PASS |
| amp_reset_host | typ | t_1mv_s_os10m | 4.785 | 6.8906 | +2.106 | <= 9.75 | PASS |
| amp_reset_host | typ | t_1mv_s_os100m | 9.1244 | 9.5331 | +0.4087 | <= 12 | PASS |
| amp_reset_host | typ | final_v_os100m | 1.6508 | 1.6508 | -3.118e-06 | 1.6 .. 1.7 | PASS |
| amp_ac_junction | ff85 | g_mid_db | 60.055 | 59.811 | -0.2445 | 59 .. 61 | PASS |
| amp_ac_junction | ff85 | f_hi_hz | 997.54 | 980.26 | -17.29 | >= 300 | PASS |
| amp_ac_junction | ff85 | vout_v | 1.6516 | 1.6511 | -0.0005 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | ff85 | f_lo_hz | 0.052896 | 0.073837 | +0.02094 | <= 0.5 | PASS |
| amp_ac_junction | ss-40 | g_mid_db | 60.036 | 59.835 | -0.2003 | 59 .. 61 | PASS |
| amp_ac_junction | ss-40 | f_hi_hz | 421.73 | 410.87 | -10.86 | >= 300 | PASS |
| amp_ac_junction | ss-40 | vout_v | 1.6459 | 1.6592 | +0.01332 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | ss-40 | f_lo_hz | nan | nan |  | nan allowed | PASS |
| amp_ac_junction | typ | g_mid_db | 60.05 | 59.829 | -0.2213 | 59 .. 61 | PASS |
| amp_ac_junction | typ | f_hi_hz | 653.24 | 638.95 | -14.29 | >= 300 | PASS |
| amp_ac_junction | typ | vout_v | 1.658 | 1.6644 | +0.00643 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | typ | f_lo_hz | nan | nan |  | nan allowed | PASS |
| amp_pwrup_junction | ff85 | err_1s_mv | 0.89116 | 37.408 | +36.52 |  |  |
| amp_pwrup_junction | ss-40 | err_1s_mv | 1.5091 | 48.474 | +46.97 |  |  |
| amp_pwrup_junction | typ | err_1s_mv | 1.0871 | 53.709 | +52.62 |  |  |
| amp_reset_host_junction | ff85 | drift_mv_s_os10m | 2.4401 | 5.595 | +3.155 | |x| <= 30 | PASS |
| amp_reset_host_junction | ff85 | final_v_os10m | 1.6745 | 1.6624 | -0.01216 |  |  |
| amp_reset_host_junction | ff85 | final_v_os100m | 1.9933 | 1.6876 | -0.3057 |  |  |
| amp_reset_host_junction | ff85 | t_1mv_s_os10m | 5.1271 | 10.671 | +5.544 |  |  |
| amp_reset_host_junction | ss-40 | drift_mv_s_os10m | 8.685 | 8.6137 | -0.07135 | |x| <= 30 | PASS |
| amp_reset_host_junction | ss-40 | final_v_os10m | 1.749 | 1.568 | -0.1809 |  |  |
| amp_reset_host_junction | ss-40 | final_v_os100m | 2.9317 | 2.9315 | -0.000239 |  |  |
| amp_reset_host_junction | ss-40 | t_1mv_s_os10m | nan | nan |  |  |  |
| amp_reset_host_junction | typ | drift_mv_s_os10m | 9.5032 | 9.3404 | -0.1628 | |x| <= 30 | PASS |
| amp_reset_host_junction | typ | final_v_os10m | 1.759 | 1.7051 | -0.0539 |  |  |
| amp_reset_host_junction | typ | final_v_os100m | 2.7387 | 2.7381 | -0.0006465 |  |  |
| amp_reset_host_junction | typ | t_1mv_s_os10m | nan | nan |  |  |  |

RESULT compare L2b: FAIL  (85 PASS, 0 WARN, 5 FAIL, 0 missing)
