# compare.py L2b: AFE/layout/sim/post against AFE/layout/baseline

| check | corner | value | baseline | post-layout | change | limit | result |
|---|---|---|---|---|---|---|---|
| amp_ac | ff85 | g_mid_db | 60.061 | 59.837 | -0.2237 | 59 .. 61 | PASS |
| amp_ac | ff85 | g_mid_db | 60.061 | 59.837 | -0.2237 | |change| <= 0.3 | PASS |
| amp_ac | ff85 | f_lo_hz | 0.22576 | 0.22232 | -0.003443 | <= 0.5 | PASS |
| amp_ac | ff85 | f_hi_hz | 997.56 | 978.32 | -19.24 | >= 300 | PASS |
| amp_ac | ff85 | idd_ua | 118.81 | 118.81 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | ff85 | vout_v | 1.651 | 1.651 | +4e-05 | 1.6 .. 1.7 | PASS |
| amp_ac | ff85 | hf_dev_db | - | 0.90582 |  | <= 2 | PASS |
| amp_ac | ff85 | g_300_db | 59.688 | 59.438 | -0.2498 |  |  |
| amp_ac | ff85 | g_0p5_db | 59.334 | 59.133 | -0.2011 |  |  |
| amp_ac | ff85 | g1_mid_db | 39.99 | 39.902 | -0.08774 |  |  |
| amp_ac | ss-40 | g_mid_db | 60.041 | 59.86 | -0.1815 | 59 .. 61 | PASS |
| amp_ac | ss-40 | g_mid_db | 60.041 | 59.86 | -0.1815 | |change| <= 0.3 | PASS |
| amp_ac | ss-40 | f_lo_hz | 0.23658 | 0.23324 | -0.003349 | <= 0.5 | PASS |
| amp_ac | ss-40 | f_hi_hz | 421.99 | 410.41 | -11.58 | >= 300 | PASS |
| amp_ac | ss-40 | idd_ua | 47.133 | 47.133 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | ss-40 | vout_v | 1.6503 | 1.6502 | -9e-05 | 1.6 .. 1.7 | PASS |
| amp_ac | ss-40 | hf_dev_db | - | 0.8744 |  | <= 2 | PASS |
| amp_ac | ss-40 | g_300_db | 58.274 | 58.006 | -0.2673 |  |  |
| amp_ac | ss-40 | g_0p5_db | 59.267 | 59.107 | -0.1592 |  |  |
| amp_ac | ss-40 | g1_mid_db | 39.991 | 39.918 | -0.07231 |  |  |
| amp_ac | typ | g_mid_db | 60.056 | 59.855 | -0.2006 | 59 .. 61 | PASS |
| amp_ac | typ | g_mid_db | 60.056 | 59.855 | -0.2006 | |change| <= 0.3 | PASS |
| amp_ac | typ | f_lo_hz | 0.20199 | 0.199 | -0.002993 | <= 0.5 | PASS |
| amp_ac | typ | f_hi_hz | 653.41 | 637.78 | -15.63 | >= 300 | PASS |
| amp_ac | typ | idd_ua | 74.43 | 74.43 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | typ | vout_v | 1.6506 | 1.6506 | +0 | 1.6 .. 1.7 | PASS |
| amp_ac | typ | hf_dev_db | - | 0.74386 |  | <= 2 | PASS |
| amp_ac | typ | g_300_db | 59.23 | 58.984 | -0.2461 |  |  |
| amp_ac | typ | g_0p5_db | 59.483 | 59.301 | -0.1825 |  |  |
| amp_ac | typ | g1_mid_db | 39.991 | 39.911 | -0.07929 |  |  |
| amp_noise | ff85 | noise_d8_post_uv | - | 1.8561 |  | <= 2.2 | PASS |
| amp_noise | ff85 | noise_real_uv | 1.5798 | 1.5877 | +0.007831 |  |  |
| amp_noise | ss-40 | noise_d8_post_uv | - | 1.5461 |  | <= 2 | PASS |
| amp_noise | ss-40 | noise_real_uv | 1.3218 | 1.3271 | +0.005349 |  |  |
| amp_noise | typ | noise_d8_post_uv | - | 1.6751 |  | <= 2 | PASS |
| amp_noise | typ | noise_real_uv | 1.4182 | 1.4246 | +0.006404 |  |  |
| amp_noise | typ | noise_real_fn1_uv | 4.6368 | 4.6585 | +0.02173 |  |  |
| amp_loop | ff85 | pm_deg | 76.398 | 436.19 | +359.8 | >= 60 | PASS |
| amp_loop | ff85 | fu_hz | 3.857e+05 | 3.7715e+05 | -8550 |  |  |
| amp_loop | ff85 | t_100hz_db | 60.754 | 49.915 | -10.84 |  |  |
| amp_loop | ss-40 | pm_deg | 81.084 | 440.9 | +359.8 | >= 60 | PASS |
| amp_loop | ss-40 | fu_hz | 1.9939e+05 | 1.9592e+05 | -3478 |  |  |
| amp_loop | ss-40 | t_100hz_db | 60.294 | 51.648 | -8.646 |  |  |
| amp_loop | typ | pm_deg | 79.169 | 438.98 | +359.8 | >= 60 | PASS |
| amp_loop | typ | fu_hz | 2.6854e+05 | 2.6312e+05 | -5419 |  |  |
| amp_loop | typ | t_100hz_db | 60.803 | 51.143 | -9.66 |  |  |
| amp_psrr | ff85 | supply_gain_50hz | 0.57856 | 0.66801 | +0.08945 | 0.32 .. 0.68 | PASS |
| amp_psrr | ff85 | supply_gain_60hz | 0.57827 | 0.66745 | +0.08918 |  |  |
| amp_psrr | ff85 | supply_gain_300hz | 0.5567 | 0.6406 | +0.0839 |  |  |
| amp_psrr | ff85 | supply_gain_1khz | 0.42322 | 0.4807 | +0.05747 |  |  |
| amp_psrr | ss-40 | supply_gain_50hz | 0.56578 | 0.62672 | +0.06094 | 0.32 .. 0.68 | PASS |
| amp_psrr | ss-40 | supply_gain_60hz | 0.5642 | 0.62467 | +0.06047 |  |  |
| amp_psrr | ss-40 | supply_gain_300hz | 0.47198 | 0.51639 | +0.0444 |  |  |
| amp_psrr | ss-40 | supply_gain_1khz | 0.24403 | 0.26058 | +0.01655 |  |  |
| amp_psrr | typ | supply_gain_50hz | 0.57098 | 0.64357 | +0.07259 | 0.32 .. 0.68 | PASS |
| amp_psrr | typ | supply_gain_60hz | 0.57032 | 0.64258 | +0.07227 |  |  |
| amp_psrr | typ | supply_gain_300hz | 0.52465 | 0.58759 | +0.06294 |  |  |
| amp_psrr | typ | supply_gain_1khz | 0.33416 | 0.36647 | +0.03231 |  |  |
| amp_thd | ff85 | thd_pct | 2.6275 | 0.071414 | -2.556 | <= 4.5 | PASS |
| amp_thd | ff85 | out_max_v | 2.1855 | 2.3783 | +0.1928 | >= 2.13 | PASS |
| amp_thd | ff85 | out_min_v | 1.219 | 1.3984 | +0.1794 | <= 1.25 | FAIL |
| amp_thd | ff85 | gain_db | 59.895 | 59.825 | -0.07051 | 58.8 .. 61 | PASS |
| amp_thd | ff85 | hd2_dbc | -35.39 | -63.541 | -28.15 |  |  |
| amp_thd | ff85 | hd3_dbc | -37.088 | -71.979 | -34.89 |  |  |
| amp_thd | ss-40 | thd_pct | 0.04568 | 0.041989 | -0.003691 | <= 0.5 | PASS |
| amp_thd | ss-40 | out_max_v | 2.1496 | 2.3859 | +0.2363 | >= 2.13 | PASS |
| amp_thd | ss-40 | out_min_v | 1.145 | 1.4037 | +0.2587 | <= 1.19 | FAIL |
| amp_thd | ss-40 | gain_db | 60.037 | 59.841 | -0.1961 | 58.8 .. 61 | PASS |
| amp_thd | ss-40 | hd2_dbc | -91.25 | -80.031 | +11.22 |  |  |
| amp_thd | ss-40 | hd3_dbc | -66.909 | -67.814 | -0.9051 |  |  |
| amp_thd | typ | thd_pct | 0.035025 | 0.030377 | -0.004648 | <= 0.5 | PASS |
| amp_thd | typ | out_max_v | 2.1512 | 2.3883 | +0.2371 | >= 2.13 | PASS |
| amp_thd | typ | out_min_v | 1.1448 | 1.4063 | +0.2615 | <= 1.19 | FAIL |
| amp_thd | typ | gain_db | 60.052 | 59.84 | -0.2128 | 58.8 .. 61 | PASS |
| amp_thd | typ | hd2_dbc | -83.063 | -80.977 | +2.086 |  |  |
| amp_thd | typ | hd3_dbc | -69.399 | -70.804 | -1.405 |  |  |
| amp_pwrup | ff85 | err_1s_mv | 0.06906 | 8.2372 | +8.168 | <= 50 | PASS |
| amp_pwrup | ff85 | vout_before_v | 1.1413 | 1.1489 | +0.007608 |  |  |
| amp_pwrup | ss-40 | err_1s_mv | 0.62438 | 6.6349 | +6.01 | <= 50 | PASS |
| amp_pwrup | ss-40 | vout_before_v | 1.8055 | 2.5105 | +0.705 |  |  |
| amp_pwrup | typ | err_1s_mv | 0.27113 | 9.6511 | +9.38 | <= 50 | PASS |
| amp_pwrup | typ | vout_before_v | 2.6605 | 2.7284 | +0.06793 |  |  |
| amp_reset | ff85 | t_fs_ms_os10m | 1.5953 | 1.6669 | +0.0716 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | ff85 | t_1mv_s_os0 | 3.1834 | 5.2336 | +2.05 | <= 6.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os1m | 1.3635 | 5.2257 | +3.862 | <= 6.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os10m | 4.6238 | 7.8099 | +3.186 | <= 9.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os100m | 8.6406 | 9.1586 | +0.518 | <= 12 | PASS |
| amp_reset | ff85 | final_v_os100m | 1.6511 | 1.6511 | -5.18e-06 | 1.6 .. 1.7 | PASS |
| amp_reset | ff85 | final_v_os10m | 1.6511 | 1.6511 | +2.978e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | ff85 | peak_mv_os100m | 45.729 | 402.03 | +356.3 |  |  |
| amp_reset | ff85 | rel_step_mv_os10m | 2.4778 | -84.637 | -87.12 |  |  |
| amp_reset | ff85 | drift_mv_s_os10m | -0.81922 | -4.228 | -3.409 |  |  |
| amp_reset | ss-40 | t_fs_ms_os10m | 5.7936 | 6.0184 | +0.2248 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | ss-40 | t_1mv_s_os0 | 0.655 | 4.8568 | +4.202 | <= 6.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os1m | 0.45808 | 4.8753 | +4.417 | <= 6.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os10m | 3.5495 | 6.2509 | +2.701 | <= 9.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os100m | 8.1901 | 7.1733 | -1.017 | <= 12 | PASS |
| amp_reset | ss-40 | final_v_os100m | 1.6503 | 1.6503 | -7.833e-06 | 1.6 .. 1.7 | PASS |
| amp_reset | ss-40 | final_v_os10m | 1.6502 | 1.6502 | +1.33e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | ss-40 | peak_mv_os100m | 659.24 | 34.844 | -624.4 |  |  |
| amp_reset | ss-40 | rel_step_mv_os10m | 0.00853 | -14.571 | -14.58 |  |  |
| amp_reset | ss-40 | drift_mv_s_os10m | -0.50506 | -2.2116 | -1.707 |  |  |
| amp_reset | typ | t_fs_ms_os10m | 2.9693 | 3.0259 | +0.05652 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | typ | t_1mv_s_os0 | 1.4858 | 5.1862 | +3.7 | <= 6.75 | PASS |
| amp_reset | typ | t_1mv_s_os1m | 0.0044235 | 5.1699 | +5.165 | <= 6.75 | PASS |
| amp_reset | typ | t_1mv_s_os10m | 4.6819 | 7.6016 | +2.92 | <= 9.75 | PASS |
| amp_reset | typ | t_1mv_s_os100m | 8.9015 | 9.7535 | +0.8519 | <= 12 | PASS |
| amp_reset | typ | final_v_os100m | 1.6508 | 1.6508 | -3.579e-06 | 1.6 .. 1.7 | PASS |
| amp_reset | typ | final_v_os10m | 1.6507 | 1.6507 | +7.753e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | typ | peak_mv_os100m | 45.294 | 105.94 | +60.64 |  |  |
| amp_reset | typ | rel_step_mv_os10m | -5.8424 | -89.16 | -83.32 |  |  |
| amp_reset | typ | drift_mv_s_os10m | -0.77624 | -2.5205 | -1.744 |  |  |
| amp_reset_host | ff85 | t_1mv_s_os10m | 4.5926 | 6.9304 | +2.338 | <= 9.75 | PASS |
| amp_reset_host | ff85 | t_1mv_s_os100m | 9.0107 | 9.523 | +0.5123 | <= 12 | PASS |
| amp_reset_host | ff85 | final_v_os100m | 1.6511 | 1.6511 | -4.285e-06 | 1.6 .. 1.7 | PASS |
| amp_reset_host | ss-40 | t_1mv_s_os10m | 3.7055 | 5.7744 | +2.069 | <= 9.75 | PASS |
| amp_reset_host | ss-40 | t_1mv_s_os100m | 7.4649 | 7.7812 | +0.3163 | <= 12 | PASS |
| amp_reset_host | ss-40 | final_v_os100m | 1.6503 | 1.6503 | -4.142e-06 | 1.6 .. 1.7 | PASS |
| amp_reset_host | typ | t_1mv_s_os10m | 4.785 | 6.8931 | +2.108 | <= 9.75 | PASS |
| amp_reset_host | typ | t_1mv_s_os100m | 9.1244 | 9.5323 | +0.408 | <= 12 | PASS |
| amp_reset_host | typ | final_v_os100m | 1.6508 | 1.6508 | -3.124e-06 | 1.6 .. 1.7 | PASS |
| amp_ac_junction | ff85 | g_mid_db | 60.055 | 59.809 | -0.2465 | 59 .. 61 | PASS |
| amp_ac_junction | ff85 | f_hi_hz | 997.54 | 980.69 | -16.85 | >= 300 | PASS |
| amp_ac_junction | ff85 | vout_v | 1.6516 | 1.6511 | -0.0005 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | ff85 | f_lo_hz | 0.052896 | 0.073841 | +0.02094 | <= 0.5 | PASS |
| amp_ac_junction | ss-40 | g_mid_db | 60.036 | 59.834 | -0.2019 | 59 .. 61 | PASS |
| amp_ac_junction | ss-40 | f_hi_hz | 421.73 | 411.02 | -10.71 | >= 300 | PASS |
| amp_ac_junction | ss-40 | vout_v | 1.6459 | 1.6592 | +0.01332 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | ss-40 | f_lo_hz | nan | nan |  | nan allowed | PASS |
| amp_ac_junction | typ | g_mid_db | 60.05 | 59.827 | -0.2231 | 59 .. 61 | PASS |
| amp_ac_junction | typ | f_hi_hz | 653.24 | 639.21 | -14.04 | >= 300 | PASS |
| amp_ac_junction | typ | vout_v | 1.658 | 1.6644 | +0.00643 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | typ | f_lo_hz | nan | nan |  | nan allowed | PASS |
| amp_pwrup_junction | ff85 | err_1s_mv | 0.89116 | 37.34 | +36.45 |  |  |
| amp_pwrup_junction | ss-40 | err_1s_mv | 1.5091 | 48.599 | +47.09 |  |  |
| amp_pwrup_junction | typ | err_1s_mv | 1.0871 | 53.689 | +52.6 |  |  |
| amp_reset_host_junction | ff85 | drift_mv_s_os10m | 2.4401 | 5.5957 | +3.156 | |x| <= 30 | PASS |
| amp_reset_host_junction | ff85 | final_v_os10m | 1.6745 | 1.6624 | -0.01216 |  |  |
| amp_reset_host_junction | ff85 | final_v_os100m | 1.9933 | 1.6876 | -0.3057 |  |  |
| amp_reset_host_junction | ff85 | t_1mv_s_os10m | 5.1271 | 10.67 | +5.543 |  |  |
| amp_reset_host_junction | ss-40 | drift_mv_s_os10m | 8.685 | 8.5253 | -0.1598 | |x| <= 30 | PASS |
| amp_reset_host_junction | ss-40 | final_v_os10m | 1.749 | 1.7005 | -0.04846 |  |  |
| amp_reset_host_junction | ss-40 | final_v_os100m | 2.9317 | 2.9316 | -0.000142 |  |  |
| amp_reset_host_junction | ss-40 | t_1mv_s_os10m | nan | nan |  |  |  |
| amp_reset_host_junction | typ | drift_mv_s_os10m | 9.5032 | 9.3383 | -0.1649 | |x| <= 30 | PASS |
| amp_reset_host_junction | typ | final_v_os10m | 1.759 | 1.7051 | -0.05388 |  |  |
| amp_reset_host_junction | typ | final_v_os100m | 2.7387 | 2.7381 | -0.0006465 |  |  |
| amp_reset_host_junction | typ | t_1mv_s_os10m | nan | nan |  |  |  |

RESULT compare L2b: FAIL  (87 PASS, 0 WARN, 3 FAIL, 0 missing)
