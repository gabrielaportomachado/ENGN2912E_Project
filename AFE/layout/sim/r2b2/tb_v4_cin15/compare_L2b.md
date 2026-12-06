# compare.py L2b: AFE/layout/sim/r2b2/tb_v4 against AFE/layout/baseline

| check | corner | value | baseline | post-layout | change | limit | result |
|---|---|---|---|---|---|---|---|
| amp_ac | ff85 | g_mid_db | 60.061 | 60.053 | -0.007799 | 59 .. 61 | PASS |
| amp_ac | ff85 | g_mid_db | 60.061 | 60.053 | -0.007799 | |change| <= 0.3 | PASS |
| amp_ac | ff85 | f_lo_hz | 0.22576 | 0.28102 | +0.05525 | <= 0.5 | PASS |
| amp_ac | ff85 | f_hi_hz | 997.56 | 997.46 | -0.09524 | >= 300 | PASS |
| amp_ac | ff85 | idd_ua | 118.81 | 118.81 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | ff85 | vout_v | 1.651 | 1.651 | -1e-05 | 1.6 .. 1.7 | PASS |
| amp_ac | ff85 | hf_dev_db | - | 0.31187 |  | <= 2 | PASS |
| amp_ac | ff85 | g_300_db | 59.688 | 59.68 | -0.0078 |  |  |
| amp_ac | ff85 | g_0p5_db | 59.334 | 58.937 | -0.3972 |  |  |
| amp_ac | ff85 | g1_mid_db | 39.99 | 39.986 | -0.003383 |  |  |
| amp_ac | ss-40 | g_mid_db | 60.041 | 60.033 | -0.008516 | 59 .. 61 | PASS |
| amp_ac | ss-40 | g_mid_db | 60.041 | 60.033 | -0.008516 | |change| <= 0.3 | PASS |
| amp_ac | ss-40 | f_lo_hz | 0.23658 | 0.2876 | +0.05102 | <= 0.5 | PASS |
| amp_ac | ss-40 | f_hi_hz | 421.99 | 421.79 | -0.2005 | >= 300 | PASS |
| amp_ac | ss-40 | idd_ua | 47.133 | 47.133 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | ss-40 | vout_v | 1.6503 | 1.6502 | -0.00011 | 1.6 .. 1.7 | PASS |
| amp_ac | ss-40 | hf_dev_db | - | 1.2 |  | <= 2 | PASS |
| amp_ac | ss-40 | g_300_db | 58.274 | 58.264 | -0.009885 |  |  |
| amp_ac | ss-40 | g_0p5_db | 59.267 | 58.89 | -0.3768 |  |  |
| amp_ac | ss-40 | g1_mid_db | 39.991 | 39.988 | -0.00294 |  |  |
| amp_ac | typ | g_mid_db | 60.056 | 60.047 | -0.008458 | 59 .. 61 | PASS |
| amp_ac | typ | g_mid_db | 60.056 | 60.047 | -0.008458 | |change| <= 0.3 | PASS |
| amp_ac | typ | f_lo_hz | 0.20199 | 0.24571 | +0.04372 | <= 0.5 | PASS |
| amp_ac | typ | f_hi_hz | 653.41 | 653.24 | -0.1719 | >= 300 | PASS |
| amp_ac | typ | idd_ua | 74.43 | 74.43 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | typ | vout_v | 1.6506 | 1.6506 | -3e-05 | 1.6 .. 1.7 | PASS |
| amp_ac | typ | hf_dev_db | - | 0.83858 |  | <= 2 | PASS |
| amp_ac | typ | g_300_db | 59.23 | 59.222 | -0.008484 |  |  |
| amp_ac | typ | g_0p5_db | 59.483 | 59.194 | -0.2891 |  |  |
| amp_ac | typ | g1_mid_db | 39.991 | 39.988 | -0.002881 |  |  |
| amp_noise | ff85 | noise_d8_post_uv | - | 2.0256 |  | <= 2.2 | PASS |
| amp_noise | ff85 | noise_real_uv | 1.5798 | 1.7327 | +0.1529 |  |  |
| amp_noise | ss-40 | noise_d8_post_uv | - | 1.6152 |  | <= 2 | PASS |
| amp_noise | ss-40 | noise_real_uv | 1.3218 | 1.3865 | +0.0647 |  |  |
| amp_noise | typ | noise_d8_post_uv | - | 1.7582 |  | <= 2 | PASS |
| amp_noise | typ | noise_real_uv | 1.4182 | 1.4954 | +0.07712 |  |  |
| amp_noise | typ | noise_real_fn1_uv | 4.6368 | 4.8792 | +0.2424 |  |  |
| amp_loop | ff85 | pm_deg | 76.398 | 76.935 | +0.5376 | >= 60 | PASS |
| amp_loop | ff85 | fu_hz | 3.857e+05 | 3.6302e+05 | -2.269e+04 |  |  |
| amp_loop | ff85 | t_100hz_db | 60.754 | 58.701 | -2.053 |  |  |
| amp_loop | ss-40 | pm_deg | 81.084 | 81.375 | +0.2912 | >= 60 | PASS |
| amp_loop | ss-40 | fu_hz | 1.9939e+05 | 1.8948e+05 | -9912 |  |  |
| amp_loop | ss-40 | t_100hz_db | 60.294 | 58.529 | -1.764 |  |  |
| amp_loop | typ | pm_deg | 79.169 | 79.573 | +0.4037 | >= 60 | PASS |
| amp_loop | typ | fu_hz | 2.6854e+05 | 2.5374e+05 | -1.479e+04 |  |  |
| amp_loop | typ | t_100hz_db | 60.803 | 58.878 | -1.925 |  |  |
| amp_psrr | ff85 | supply_gain_50hz | 0.57856 | 0.58062 | +0.002058 | 0.32 .. 0.68 | PASS |
| amp_psrr | ff85 | supply_gain_60hz | 0.57827 | 0.58033 | +0.002058 |  |  |
| amp_psrr | ff85 | supply_gain_300hz | 0.5567 | 0.55866 | +0.001965 |  |  |
| amp_psrr | ff85 | supply_gain_1khz | 0.42322 | 0.42462 | +0.001391 |  |  |
| amp_psrr | ss-40 | supply_gain_50hz | 0.56578 | 0.56804 | +0.002256 | 0.32 .. 0.68 | PASS |
| amp_psrr | ss-40 | supply_gain_60hz | 0.5642 | 0.56644 | +0.002246 |  |  |
| amp_psrr | ss-40 | supply_gain_300hz | 0.47198 | 0.47374 | +0.001752 |  |  |
| amp_psrr | ss-40 | supply_gain_1khz | 0.24403 | 0.24483 | +0.000797 |  |  |
| amp_psrr | typ | supply_gain_50hz | 0.57098 | 0.57312 | +0.002137 | 0.32 .. 0.68 | PASS |
| amp_psrr | typ | supply_gain_60hz | 0.57032 | 0.57245 | +0.002134 |  |  |
| amp_psrr | typ | supply_gain_300hz | 0.52465 | 0.52657 | +0.001915 |  |  |
| amp_psrr | typ | supply_gain_1khz | 0.33416 | 0.33527 | +0.001111 |  |  |
| amp_thd | ff85 | thd_pct | 2.6275 | 3.517 | +0.8895 | <= 4.5 | PASS |
| amp_thd | ff85 | out_max_v | 2.1855 | 2.1384 | -0.04711 | >= 2.13 | PASS |
| amp_thd | ff85 | out_min_v | 1.219 | 1.1869 | -0.03209 | <= 1.25 | PASS |
| amp_thd | ff85 | gain_db | 59.895 | 59.824 | -0.07114 | 58.8 .. 61 | PASS |
| amp_thd | ff85 | hd2_dbc | -35.39 | -32.541 | +2.85 |  |  |
| amp_thd | ff85 | hd3_dbc | -37.088 | -34.412 | +2.676 |  |  |
| amp_thd | ss-40 | thd_pct | 0.04568 | 0.017609 | -0.02807 | <= 0.5 | PASS |
| amp_thd | ss-40 | out_max_v | 2.1496 | 2.1519 | +0.002246 | >= 2.13 | PASS |
| amp_thd | ss-40 | out_min_v | 1.145 | 1.1485 | +0.003458 | <= 1.19 | PASS |
| amp_thd | ss-40 | gain_db | 60.037 | 60.03 | -0.007036 | 58.8 .. 61 | PASS |
| amp_thd | ss-40 | hd2_dbc | -91.25 | -100.43 | -9.178 |  |  |
| amp_thd | ss-40 | hd3_dbc | -66.909 | -80.177 | -13.27 |  |  |
| amp_thd | typ | thd_pct | 0.035025 | 0.013818 | -0.02121 | <= 0.5 | PASS |
| amp_thd | typ | out_max_v | 2.1512 | 2.1532 | +0.001976 | >= 2.13 | PASS |
| amp_thd | typ | out_min_v | 1.1448 | 1.148 | +0.003192 | <= 1.19 | PASS |
| amp_thd | typ | gain_db | 60.052 | 60.045 | -0.007023 | 58.8 .. 61 | PASS |
| amp_thd | typ | hd2_dbc | -83.063 | -91.104 | -8.042 |  |  |
| amp_thd | typ | hd3_dbc | -69.399 | -81.619 | -12.22 |  |  |
| amp_pwrup | ff85 | err_1s_mv | 0.06906 | 0.05093 | -0.01813 | <= 50 | PASS |
| amp_pwrup | ff85 | vout_before_v | 1.1413 | 1.115 | -0.02627 |  |  |
| amp_pwrup | ss-40 | err_1s_mv | 0.62438 | 0.43321 | -0.1912 | <= 50 | PASS |
| amp_pwrup | ss-40 | vout_before_v | 1.8055 | 1.8616 | +0.05608 |  |  |
| amp_pwrup | typ | err_1s_mv | 0.27113 | 0.20417 | -0.06696 | <= 50 | PASS |
| amp_pwrup | typ | vout_before_v | 2.6605 | 3.1267 | +0.4662 |  |  |
| amp_reset | ff85 | t_fs_ms_os10m | 1.5953 | 1.6139 | +0.0186 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | ff85 | t_1mv_s_os0 | 3.1834 | 0.0019301 | -3.181 | <= 6.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os1m | 1.3635 | 3.3746 | +2.011 | <= 6.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os10m | 4.6238 | 3.9352 | -0.6886 | <= 9.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os100m | 8.6406 | 7.8348 | -0.8058 | <= 12 | PASS |
| amp_reset | ff85 | final_v_os100m | 1.6511 | 1.6511 | -3.349e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | ff85 | final_v_os10m | 1.6511 | 1.6512 | +0.0001444 | 1.6 .. 1.7 | PASS |
| amp_reset | ff85 | peak_mv_os100m | 45.729 | 37.235 | -8.494 |  |  |
| amp_reset | ff85 | rel_step_mv_os10m | 2.4778 | 14.091 | +11.61 |  |  |
| amp_reset | ff85 | drift_mv_s_os10m | -0.81922 | -0.94104 | -0.1218 |  |  |
| amp_reset | ss-40 | t_fs_ms_os10m | 5.7936 | 5.8322 | +0.0386 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | ss-40 | t_1mv_s_os0 | 0.655 | 0.007276 | -0.6477 | <= 6.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os1m | 0.45808 | 3.2442 | +2.786 | <= 6.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os10m | 3.5495 | 2.9159 | -0.6336 | <= 9.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os100m | 8.1901 | 6.3146 | -1.875 | <= 12 | PASS |
| amp_reset | ss-40 | final_v_os100m | 1.6503 | 1.6502 | -5.697e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | ss-40 | final_v_os10m | 1.6502 | 1.6501 | -9.834e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | ss-40 | peak_mv_os100m | 659.24 | 28.949 | -630.3 |  |  |
| amp_reset | ss-40 | rel_step_mv_os10m | 0.00853 | -0.02556 | -0.03409 |  |  |
| amp_reset | ss-40 | drift_mv_s_os10m | -0.50506 | -0.36821 | +0.1369 |  |  |
| amp_reset | typ | t_fs_ms_os10m | 2.9693 | 3.0353 | +0.06596 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | typ | t_1mv_s_os0 | 1.4858 | 0.43122 | -1.055 | <= 6.75 | PASS |
| amp_reset | typ | t_1mv_s_os1m | 0.0044235 | 0.004513 | +8.95e-05 | <= 6.75 | PASS |
| amp_reset | typ | t_1mv_s_os10m | 4.6819 | 3.5843 | -1.098 | <= 9.75 | PASS |
| amp_reset | typ | t_1mv_s_os100m | 8.9015 | 8.6177 | -0.2838 | <= 12 | PASS |
| amp_reset | typ | final_v_os100m | 1.6508 | 1.6507 | -6.824e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | typ | final_v_os10m | 1.6507 | 1.6506 | -2.25e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | typ | peak_mv_os100m | 45.294 | 86.412 | +41.12 |  |  |
| amp_reset | typ | rel_step_mv_os10m | -5.8424 | -1.4413 | +4.401 |  |  |
| amp_reset | typ | drift_mv_s_os10m | -0.77624 | -0.50257 | +0.2737 |  |  |
| amp_reset_host | ff85 | t_1mv_s_os10m | 4.5926 | 3.6933 | -0.8993 | <= 9.75 | PASS |
| amp_reset_host | ff85 | t_1mv_s_os100m | 9.0107 | 8.0441 | -0.9666 | <= 12 | PASS |
| amp_reset_host | ff85 | final_v_os100m | 1.6511 | 1.6511 | -6.978e-05 | 1.6 .. 1.7 | PASS |
| amp_reset_host | ss-40 | t_1mv_s_os10m | 3.7055 | 2.8767 | -0.8288 | <= 9.75 | PASS |
| amp_reset_host | ss-40 | t_1mv_s_os100m | 7.4649 | 6.2529 | -1.212 | <= 12 | PASS |
| amp_reset_host | ss-40 | final_v_os100m | 1.6503 | 1.6502 | -5.29e-05 | 1.6 .. 1.7 | PASS |
| amp_reset_host | typ | t_1mv_s_os10m | 4.785 | 3.7815 | -1.003 | <= 9.75 | PASS |
| amp_reset_host | typ | t_1mv_s_os100m | 9.1244 | 7.9877 | -1.137 | <= 12 | PASS |
| amp_reset_host | typ | final_v_os100m | 1.6508 | 1.6507 | -6.754e-05 | 1.6 .. 1.7 | PASS |
| amp_ac_junction | ff85 | g_mid_db | 60.055 | 60.047 | -0.008276 | 59 .. 61 | PASS |
| amp_ac_junction | ff85 | f_hi_hz | 997.54 | 996.83 | -0.7122 | >= 300 | PASS |
| amp_ac_junction | ff85 | vout_v | 1.6516 | 1.6518 | +0.00016 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | ff85 | f_lo_hz | 0.052896 | 0.069975 | +0.01708 | <= 0.5 | PASS |
| amp_ac_junction | ss-40 | g_mid_db | 60.036 | 60.029 | -0.006341 | 59 .. 61 | PASS |
| amp_ac_junction | ss-40 | f_hi_hz | 421.73 | 421.33 | -0.3989 | >= 300 | PASS |
| amp_ac_junction | ss-40 | vout_v | 1.6459 | 1.6366 | -0.00931 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | ss-40 | f_lo_hz | nan | nan |  | nan allowed | PASS |
| amp_ac_junction | typ | g_mid_db | 60.05 | 60.042 | -0.008504 | 59 .. 61 | PASS |
| amp_ac_junction | typ | f_hi_hz | 653.24 | 652.97 | -0.275 | >= 300 | PASS |
| amp_ac_junction | typ | vout_v | 1.658 | 1.6132 | -0.04484 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | typ | f_lo_hz | nan | nan |  | nan allowed | PASS |
| amp_pwrup_junction | ff85 | err_1s_mv | 0.89116 | 0.91357 | +0.02241 |  |  |
| amp_pwrup_junction | ss-40 | err_1s_mv | 1.5091 | 0.34217 | -1.167 |  |  |
| amp_pwrup_junction | typ | err_1s_mv | 1.0871 | 0.55251 | -0.5346 |  |  |
| amp_reset_host_junction | ff85 | drift_mv_s_os10m | 2.4401 | 1.5082 | -0.9319 | |x| <= 30 | PASS |
| amp_reset_host_junction | ff85 | final_v_os10m | 1.6745 | 1.6681 | -0.006382 |  |  |
| amp_reset_host_junction | ff85 | final_v_os100m | 1.9933 | 1.8501 | -0.1432 |  |  |
| amp_reset_host_junction | ff85 | t_1mv_s_os10m | 5.1271 | 9.4588 | +4.332 |  |  |
| amp_reset_host_junction | ss-40 | drift_mv_s_os10m | 8.685 | 8.6162 | -0.06886 | |x| <= 30 | PASS |
| amp_reset_host_junction | ss-40 | final_v_os10m | 1.749 | 1.7493 | +0.0003051 |  |  |
| amp_reset_host_junction | ss-40 | final_v_os100m | 2.9317 | 2.4217 | -0.51 |  |  |
| amp_reset_host_junction | ss-40 | t_1mv_s_os10m | nan | nan |  |  |  |
| amp_reset_host_junction | typ | drift_mv_s_os10m | 9.5032 | 9.5257 | +0.02254 | |x| <= 30 | PASS |
| amp_reset_host_junction | typ | final_v_os10m | 1.759 | 1.7597 | +0.0007534 |  |  |
| amp_reset_host_junction | typ | final_v_os100m | 2.7387 | 2.7502 | +0.01141 |  |  |
| amp_reset_host_junction | typ | t_1mv_s_os10m | nan | nan |  |  |  |

RESULT compare L2b: PASS  (90 PASS, 0 WARN, 0 FAIL, 0 missing)
