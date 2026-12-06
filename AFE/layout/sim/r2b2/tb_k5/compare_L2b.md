# compare.py L2b: AFE/layout/sim/r2b2/tb_k5 against AFE/layout/baseline

| check | corner | value | baseline | post-layout | change | limit | result |
|---|---|---|---|---|---|---|---|
| amp_ac | ff85 | g_mid_db | 60.057 | 60.052 | -0.004823 | 59 .. 61 | PASS |
| amp_ac | ff85 | g_mid_db | 60.057 | 60.052 | -0.004823 | |change| <= 0.3 | PASS |
| amp_ac | ff85 | f_lo_hz | 0.28137 | 0.28106 | -0.0003159 | <= 0.5 | PASS |
| amp_ac | ff85 | f_hi_hz | 997.67 | 998.21 | +0.5431 | >= 300 | PASS |
| amp_ac | ff85 | idd_ua | 118.81 | 118.81 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | ff85 | vout_v | 1.651 | 1.651 | +4e-05 | 1.6 .. 1.7 | PASS |
| amp_ac | ff85 | hf_dev_db | - | 0.0092688 |  | <= 2 | PASS |
| amp_ac | ff85 | g_300_db | 59.685 | 59.68 | -0.005113 |  |  |
| amp_ac | ff85 | g_0p5_db | 58.936 | 58.936 | +0.0006514 |  |  |
| amp_ac | ff85 | g1_mid_db | 39.986 | 39.986 | +0 |  |  |
| amp_ac | ss-40 | g_mid_db | 60.038 | 60.033 | -0.005338 | 59 .. 61 | PASS |
| amp_ac | ss-40 | g_mid_db | 60.038 | 60.033 | -0.005338 | |change| <= 0.3 | PASS |
| amp_ac | ss-40 | f_lo_hz | 0.2878 | 0.28761 | -0.0001892 | <= 0.5 | PASS |
| amp_ac | ss-40 | f_hi_hz | 422.1 | 422.37 | +0.2668 | >= 300 | PASS |
| amp_ac | ss-40 | idd_ua | 47.133 | 47.133 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | ss-40 | vout_v | 1.6502 | 1.6502 | +0 | 1.6 .. 1.7 | PASS |
| amp_ac | ss-40 | hf_dev_db | - | 0.0094752 |  | <= 2 | PASS |
| amp_ac | ss-40 | g_300_db | 58.271 | 58.268 | -0.0035 |  |  |
| amp_ac | ss-40 | g_0p5_db | 58.894 | 58.89 | -0.003943 |  |  |
| amp_ac | ss-40 | g1_mid_db | 39.988 | 39.988 | -2e-07 |  |  |
| amp_ac | typ | g_mid_db | 60.053 | 60.048 | -0.005485 | 59 .. 61 | PASS |
| amp_ac | typ | g_mid_db | 60.053 | 60.048 | -0.005485 | |change| <= 0.3 | PASS |
| amp_ac | typ | f_lo_hz | 0.24588 | 0.24571 | -0.000172 | <= 0.5 | PASS |
| amp_ac | typ | f_hi_hz | 653.5 | 653.93 | +0.4255 | >= 300 | PASS |
| amp_ac | typ | idd_ua | 74.43 | 74.43 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | typ | vout_v | 1.6506 | 1.6506 | +0 | 1.6 .. 1.7 | PASS |
| amp_ac | typ | hf_dev_db | - | 0.01041 |  | <= 2 | PASS |
| amp_ac | typ | g_300_db | 59.228 | 59.223 | -0.004489 |  |  |
| amp_ac | typ | g_0p5_db | 59.198 | 59.194 | -0.004381 |  |  |
| amp_ac | typ | g1_mid_db | 39.988 | 39.988 | +1.814e-07 |  |  |
| amp_noise | ff85 | noise_d8_post_uv | - | 2.1398 |  | <= 2.2 | PASS |
| amp_noise | ff85 | noise_real_uv | 1.7323 | 1.7327 | +0.0004506 |  |  |
| amp_noise | ss-40 | noise_d8_post_uv | - | 1.7321 |  | <= 2 | PASS |
| amp_noise | ss-40 | noise_real_uv | 1.3865 | 1.3865 | +5.53e-05 |  |  |
| amp_noise | typ | noise_d8_post_uv | - | 1.8904 |  | <= 2 | PASS |
| amp_noise | typ | noise_real_uv | 1.4954 | 1.4954 | +1.498e-05 |  |  |
| amp_noise | typ | noise_real_fn1_uv | 4.8792 | 4.8793 | +5.073e-05 |  |  |
| amp_loop | ff85 | pm_deg | 76.935 | 76.935 | +0.0001 | >= 60 | PASS |
| amp_loop | ff85 | fu_hz | 3.6302e+05 | 3.6302e+05 | +0 |  |  |
| amp_loop | ff85 | t_100hz_db | 58.701 | 58.701 | +0 |  |  |
| amp_loop | ss-40 | pm_deg | 81.375 | 81.375 | +0 | >= 60 | PASS |
| amp_loop | ss-40 | fu_hz | 1.8948e+05 | 1.8948e+05 | +1 |  |  |
| amp_loop | ss-40 | t_100hz_db | 58.529 | 58.529 | +0 |  |  |
| amp_loop | typ | pm_deg | 79.573 | 79.573 | +0.0001 | >= 60 | PASS |
| amp_loop | typ | fu_hz | 2.5375e+05 | 2.5375e+05 | +0 |  |  |
| amp_loop | typ | t_100hz_db | 58.878 | 58.878 | +0 |  |  |
| amp_psrr | ff85 | supply_gain_50hz | 0.57988 | 0.58059 | +0.000711 | 0.32 .. 0.68 | PASS |
| amp_psrr | ff85 | supply_gain_60hz | 0.57959 | 0.5803 | +0.000712 |  |  |
| amp_psrr | ff85 | supply_gain_300hz | 0.55796 | 0.55867 | +0.000714 |  |  |
| amp_psrr | ff85 | supply_gain_1khz | 0.42417 | 0.42479 | +0.000627 |  |  |
| amp_psrr | ss-40 | supply_gain_50hz | 0.56733 | 0.56803 | +0.000696 | 0.32 .. 0.68 | PASS |
| amp_psrr | ss-40 | supply_gain_60hz | 0.56574 | 0.56643 | +0.000696 |  |  |
| amp_psrr | ss-40 | supply_gain_300hz | 0.47326 | 0.47392 | +0.000659 |  |  |
| amp_psrr | ss-40 | supply_gain_1khz | 0.24466 | 0.24504 | +0.000376 |  |  |
| amp_psrr | typ | supply_gain_50hz | 0.57239 | 0.5731 | +0.000711 | 0.32 .. 0.68 | PASS |
| amp_psrr | typ | supply_gain_60hz | 0.57172 | 0.57243 | +0.000711 |  |  |
| amp_psrr | typ | supply_gain_300hz | 0.52594 | 0.52663 | +0.000699 |  |  |
| amp_psrr | typ | supply_gain_1khz | 0.33496 | 0.33547 | +0.000514 |  |  |
| amp_thd | ff85 | thd_pct | 2.4027 | 5.9092 | +3.506 | <= 4.5 | FAIL |
| amp_thd | ff85 | out_max_v | 2.1895 | 2.127 | -0.06255 | >= 2.13 | FAIL |
| amp_thd | ff85 | out_min_v | 1.2203 | 1.2082 | -0.01211 | <= 1.25 | PASS |
| amp_thd | ff85 | gain_db | 59.908 | 59.622 | -0.2852 | 58.8 .. 61 | PASS |
| amp_thd | ff85 | hd2_dbc | -36.248 | -27.306 | +8.941 |  |  |
| amp_thd | ff85 | hd3_dbc | -37.909 | -29.807 | +8.102 |  |  |
| amp_thd | ss-40 | thd_pct | 0.056811 | 0.01754 | -0.03927 | <= 0.5 | PASS |
| amp_thd | ss-40 | out_max_v | 2.1494 | 2.1519 | +0.002513 | >= 2.13 | PASS |
| amp_thd | ss-40 | out_min_v | 1.145 | 1.1485 | +0.003492 | <= 1.19 | PASS |
| amp_thd | ss-40 | gain_db | 60.034 | 60.03 | -0.003865 | 58.8 .. 61 | PASS |
| amp_thd | ss-40 | hd2_dbc | -90.366 | -111.02 | -20.66 |  |  |
| amp_thd | ss-40 | hd3_dbc | -64.995 | -80.253 | -15.26 |  |  |
| amp_thd | typ | thd_pct | 0.041988 | 0.014096 | -0.02789 | <= 0.5 | PASS |
| amp_thd | typ | out_max_v | 2.1511 | 2.1532 | +0.00216 | >= 2.13 | PASS |
| amp_thd | typ | out_min_v | 1.1449 | 1.1481 | +0.003146 | <= 1.19 | PASS |
| amp_thd | typ | gain_db | 60.049 | 60.045 | -0.003995 | 58.8 .. 61 | PASS |
| amp_thd | typ | hd2_dbc | -82.962 | -88.958 | -5.996 |  |  |
| amp_thd | typ | hd3_dbc | -67.746 | -81.465 | -13.72 |  |  |
| amp_pwrup | ff85 | err_1s_mv | 0.09506 | 0.0182 | -0.07686 | <= 50 | PASS |
| amp_pwrup | ff85 | vout_before_v | 1.1413 | 1.1435 | +0.002182 |  |  |
| amp_pwrup | ss-40 | err_1s_mv | 0.61939 | 0.40599 | -0.2134 | <= 50 | PASS |
| amp_pwrup | ss-40 | vout_before_v | 1.8006 | 1.8607 | +0.06011 |  |  |
| amp_pwrup | typ | err_1s_mv | 0.23517 | 0.15033 | -0.08484 | <= 50 | PASS |
| amp_pwrup | typ | vout_before_v | 2.4605 | 3.1594 | +0.6989 |  |  |
| amp_reset | ff85 | t_fs_ms_os10m | 1.6282 | 1.6213 | -0.006868 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | ff85 | t_1mv_s_os0 | 2.9885 | 2.107 | -0.8816 | <= 6.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os1m | 2.3341 | 0.0019419 | -2.332 | <= 6.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os10m | 4.3769 | 4.4319 | +0.05503 | <= 9.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os100m | 5.4605 | 7.681 | +2.22 | <= 12 | PASS |
| amp_reset | ff85 | final_v_os100m | 1.6511 | 1.6511 | -3.431e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | ff85 | final_v_os10m | 1.651 | 1.651 | +1.501e-06 | 1.6 .. 1.7 | PASS |
| amp_reset | ff85 | peak_mv_os100m | 169.46 | 35.846 | -133.6 |  |  |
| amp_reset | ff85 | rel_step_mv_os10m | 4.0326 | 3.1493 | -0.8833 |  |  |
| amp_reset | ff85 | drift_mv_s_os10m | -0.77377 | -0.7921 | -0.01833 |  |  |
| amp_reset | ss-40 | t_fs_ms_os10m | 5.7918 | 5.766 | -0.02574 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | ss-40 | t_1mv_s_os0 | 0.6545 | 0.0072725 | -0.6472 | <= 6.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os1m | 0.39849 | 0.0085381 | -0.39 | <= 6.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os10m | 2.7357 | 3.0247 | +0.289 | <= 9.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os100m | 6.8473 | 4.8397 | -2.008 | <= 12 | PASS |
| amp_reset | ss-40 | final_v_os100m | 1.6503 | 1.6503 | -1.605e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | ss-40 | final_v_os10m | 1.6502 | 1.6502 | -7.287e-06 | 1.6 .. 1.7 | PASS |
| amp_reset | ss-40 | peak_mv_os100m | 53.334 | 131.44 | +78.1 |  |  |
| amp_reset | ss-40 | rel_step_mv_os10m | 0.00206 | -0.01054 | -0.0126 |  |  |
| amp_reset | ss-40 | drift_mv_s_os10m | -0.32478 | -0.38492 | -0.06015 |  |  |
| amp_reset | typ | t_fs_ms_os10m | 3.0966 | 3.005 | -0.09156 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | typ | t_1mv_s_os0 | 1.7995 | 1.2961 | -0.5035 | <= 6.75 | PASS |
| amp_reset | typ | t_1mv_s_os1m | 1.3957 | 0.0037555 | -1.392 | <= 6.75 | PASS |
| amp_reset | typ | t_1mv_s_os10m | 3.8016 | 3.6026 | -0.199 | <= 9.75 | PASS |
| amp_reset | typ | t_1mv_s_os100m | 8.4225 | 7.6561 | -0.7665 | <= 12 | PASS |
| amp_reset | typ | final_v_os100m | 1.6507 | 1.6507 | +3.934e-06 | 1.6 .. 1.7 | PASS |
| amp_reset | typ | final_v_os10m | 1.6507 | 1.6506 | -5.687e-05 | 1.6 .. 1.7 | PASS |
| amp_reset | typ | peak_mv_os100m | 57.939 | 42.264 | -15.68 |  |  |
| amp_reset | typ | rel_step_mv_os10m | -7.8744 | -5.5935 | +2.281 |  |  |
| amp_reset | typ | drift_mv_s_os10m | -0.53498 | -0.47586 | +0.05912 |  |  |
| amp_reset_host | ff85 | t_1mv_s_os10m | 3.7084 | 3.6841 | -0.02429 | <= 9.75 | PASS |
| amp_reset_host | ff85 | t_1mv_s_os100m | 8.0417 | 8.0399 | -0.001837 | <= 12 | PASS |
| amp_reset_host | ff85 | final_v_os100m | 1.6511 | 1.6511 | +1.05e-06 | 1.6 .. 1.7 | PASS |
| amp_reset_host | ss-40 | t_1mv_s_os10m | 2.8915 | 3.0286 | +0.1371 | <= 9.75 | PASS |
| amp_reset_host | ss-40 | t_1mv_s_os100m | 6.5169 | 6.4519 | -0.06499 | <= 12 | PASS |
| amp_reset_host | ss-40 | final_v_os100m | 1.6503 | 1.6503 | -1.242e-07 | 1.6 .. 1.7 | PASS |
| amp_reset_host | typ | t_1mv_s_os10m | 3.8841 | 3.7817 | -0.1024 | <= 9.75 | PASS |
| amp_reset_host | typ | t_1mv_s_os100m | 8.0065 | 7.9861 | -0.02037 | <= 12 | PASS |
| amp_reset_host | typ | final_v_os100m | 1.6507 | 1.6507 | +9.587e-08 | 1.6 .. 1.7 | PASS |
| amp_ac_junction | ff85 | g_mid_db | 60.051 | 60.046 | -0.004848 | 59 .. 61 | PASS |
| amp_ac_junction | ff85 | f_hi_hz | 997.59 | 997.58 | -0.007492 | >= 300 | PASS |
| amp_ac_junction | ff85 | vout_v | 1.6517 | 1.6517 | -4e-05 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | ff85 | f_lo_hz | 0.070028 | 0.070028 | +2.806e-07 | <= 0.5 | PASS |
| amp_ac_junction | ss-40 | g_mid_db | 60.032 | 60.029 | -0.002951 | 59 .. 61 | PASS |
| amp_ac_junction | ss-40 | f_hi_hz | 421.73 | 421.9 | +0.1665 | >= 300 | PASS |
| amp_ac_junction | ss-40 | vout_v | 1.6367 | 1.6369 | +0.00015 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | ss-40 | f_lo_hz | nan | nan |  | nan allowed | PASS |
| amp_ac_junction | typ | g_mid_db | 60.047 | 60.042 | -0.004808 | 59 .. 61 | PASS |
| amp_ac_junction | typ | f_hi_hz | 653.27 | 653.64 | +0.3736 | >= 300 | PASS |
| amp_ac_junction | typ | vout_v | 1.6137 | 1.6133 | -0.00044 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | typ | f_lo_hz | nan | nan |  | nan allowed | PASS |
| amp_pwrup_junction | ff85 | err_1s_mv | 0.94002 | 0.93024 | -0.00978 |  |  |
| amp_pwrup_junction | ss-40 | err_1s_mv | 1.749 | 0.37213 | -1.377 |  |  |
| amp_pwrup_junction | typ | err_1s_mv | 1.0352 | 0.52105 | -0.5142 |  |  |
| amp_reset_host_junction | ff85 | drift_mv_s_os10m | 1.5242 | 1.5085 | -0.01565 | |x| <= 30 | PASS |
| amp_reset_host_junction | ff85 | final_v_os10m | 1.6683 | 1.6682 | -0.0001123 |  |  |
| amp_reset_host_junction | ff85 | final_v_os100m | 1.8643 | 1.8502 | -0.01414 |  |  |
| amp_reset_host_junction | ff85 | t_1mv_s_os10m | 9.419 | 9.4093 | -0.009675 |  |  |
| amp_reset_host_junction | ss-40 | drift_mv_s_os10m | 8.6245 | 8.6178 | -0.006625 | |x| <= 30 | PASS |
| amp_reset_host_junction | ss-40 | final_v_os10m | 1.7484 | 1.7493 | +0.0009518 |  |  |
| amp_reset_host_junction | ss-40 | final_v_os100m | 2.9317 | 2.4346 | -0.4971 |  |  |
| amp_reset_host_junction | ss-40 | t_1mv_s_os10m | nan | nan |  |  |  |
| amp_reset_host_junction | typ | drift_mv_s_os10m | 9.5386 | 9.5292 | -0.009382 | |x| <= 30 | PASS |
| amp_reset_host_junction | typ | final_v_os10m | 1.7594 | 1.7598 | +0.0004344 |  |  |
| amp_reset_host_junction | typ | final_v_os100m | 2.7385 | 2.7501 | +0.0116 |  |  |
| amp_reset_host_junction | typ | t_1mv_s_os10m | nan | nan |  |  |  |

RESULT compare L2b: FAIL  (88 PASS, 0 WARN, 2 FAIL, 0 missing)
