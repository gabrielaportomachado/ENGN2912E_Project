# compare.py L2b: AFE/layout/sim/r2b2/tb_k4 against AFE/layout/baseline

| check | corner | value | baseline | post-layout | change | limit | result |
|---|---|---|---|---|---|---|---|
| amp_ac | ff85 | g_mid_db | 60.057 | 60.032 | -0.02558 | 59 .. 61 | PASS |
| amp_ac | ff85 | g_mid_db | 60.057 | 60.032 | -0.02558 | |change| <= 0.3 | PASS |
| amp_ac | ff85 | f_lo_hz | 0.28137 | 0.24755 | -0.03382 | <= 0.5 | PASS |
| amp_ac | ff85 | f_hi_hz | 997.67 | 992.18 | -5.495 | >= 300 | PASS |
| amp_ac | ff85 | idd_ua | 118.81 | 118.81 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | ff85 | vout_v | 1.651 | 1.6507 | -0.00025 | 1.6 .. 1.7 | PASS |
| amp_ac | ff85 | hf_dev_db | - | 0.030219 |  | <= 2 | PASS |
| amp_ac | ff85 | g_300_db | 59.685 | 59.679 | -0.005706 |  |  |
| amp_ac | ff85 | g_0p5_db | 58.936 | 59.545 | +0.6093 |  |  |
| amp_ac | ff85 | g1_mid_db | 39.986 | 39.986 | -1.864e-08 |  |  |
| amp_ac | ss-40 | g_mid_db | 60.038 | 60.031 | -0.007241 | 59 .. 61 | PASS |
| amp_ac | ss-40 | g_mid_db | 60.038 | 60.031 | -0.007241 | |change| <= 0.3 | PASS |
| amp_ac | ss-40 | f_lo_hz | 0.2878 | 0.27888 | -0.008912 | <= 0.5 | PASS |
| amp_ac | ss-40 | f_hi_hz | 422.1 | 422.54 | +0.4338 | >= 300 | PASS |
| amp_ac | ss-40 | idd_ua | 47.133 | 47.133 | -0.0001 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | ss-40 | vout_v | 1.6502 | 1.65 | -0.00025 | 1.6 .. 1.7 | PASS |
| amp_ac | ss-40 | hf_dev_db | - | 0.011788 |  | <= 2 | PASS |
| amp_ac | ss-40 | g_300_db | 58.271 | 58.267 | -0.004047 |  |  |
| amp_ac | ss-40 | g_0p5_db | 58.894 | 58.926 | +0.03189 |  |  |
| amp_ac | ss-40 | g1_mid_db | 39.988 | 39.988 | -2e-07 |  |  |
| amp_ac | typ | g_mid_db | 60.053 | 60.046 | -0.006997 | 59 .. 61 | PASS |
| amp_ac | typ | g_mid_db | 60.053 | 60.046 | -0.006997 | |change| <= 0.3 | PASS |
| amp_ac | typ | f_lo_hz | 0.24588 | 0.23807 | -0.007812 | <= 0.5 | PASS |
| amp_ac | typ | f_hi_hz | 653.5 | 654.09 | +0.5849 | >= 300 | PASS |
| amp_ac | typ | idd_ua | 74.43 | 74.43 | +0 | x / baseline 0.95 .. 1.05 | PASS |
| amp_ac | typ | vout_v | 1.6506 | 1.6504 | -0.0002 | 1.6 .. 1.7 | PASS |
| amp_ac | typ | hf_dev_db | - | 0.012259 |  | <= 2 | PASS |
| amp_ac | typ | g_300_db | 59.228 | 59.223 | -0.00507 |  |  |
| amp_ac | typ | g_0p5_db | 59.198 | 59.213 | +0.01418 |  |  |
| amp_ac | typ | g1_mid_db | 39.988 | 39.988 | +8.136e-08 |  |  |
| amp_noise | ff85 | noise_d8_post_uv | - | 2.1733 |  | <= 2.2 | PASS |
| amp_noise | ff85 | noise_real_uv | 1.7323 | 1.7599 | +0.02764 |  |  |
| amp_noise | ss-40 | noise_d8_post_uv | - | 1.7316 |  | <= 2 | PASS |
| amp_noise | ss-40 | noise_real_uv | 1.3865 | 1.3861 | -0.0003488 |  |  |
| amp_noise | typ | noise_d8_post_uv | - | 1.8897 |  | <= 2 | PASS |
| amp_noise | typ | noise_real_uv | 1.4954 | 1.4948 | -0.000555 |  |  |
| amp_noise | typ | noise_real_fn1_uv | 4.8792 | 4.8773 | -0.001905 |  |  |
| amp_loop | ff85 | pm_deg | 76.935 | 76.935 | -0.0001 | >= 60 | PASS |
| amp_loop | ff85 | fu_hz | 3.6302e+05 | 3.6302e+05 | +0 |  |  |
| amp_loop | ff85 | t_100hz_db | 58.701 | 58.701 | +0 |  |  |
| amp_loop | ss-40 | pm_deg | 81.375 | 81.375 | -0.0001 | >= 60 | PASS |
| amp_loop | ss-40 | fu_hz | 1.8948e+05 | 1.8948e+05 | +0 |  |  |
| amp_loop | ss-40 | t_100hz_db | 58.529 | 58.529 | +0 |  |  |
| amp_loop | typ | pm_deg | 79.573 | 79.573 | -0.0001 | >= 60 | PASS |
| amp_loop | typ | fu_hz | 2.5375e+05 | 2.5375e+05 | +0 |  |  |
| amp_loop | typ | t_100hz_db | 58.878 | 58.878 | +0 |  |  |
| amp_psrr | ff85 | supply_gain_50hz | 0.57988 | 0.58081 | +0.000937 | 0.32 .. 0.68 | PASS |
| amp_psrr | ff85 | supply_gain_60hz | 0.57959 | 0.58046 | +0.000878 |  |  |
| amp_psrr | ff85 | supply_gain_300hz | 0.55796 | 0.55871 | +0.00075 |  |  |
| amp_psrr | ff85 | supply_gain_1khz | 0.42417 | 0.42483 | +0.000664 |  |  |
| amp_psrr | ss-40 | supply_gain_50hz | 0.56733 | 0.56808 | +0.000749 | 0.32 .. 0.68 | PASS |
| amp_psrr | ss-40 | supply_gain_60hz | 0.56574 | 0.56647 | +0.00073 |  |  |
| amp_psrr | ss-40 | supply_gain_300hz | 0.47326 | 0.47392 | +0.000664 |  |  |
| amp_psrr | ss-40 | supply_gain_1khz | 0.24466 | 0.24505 | +0.000389 |  |  |
| amp_psrr | typ | supply_gain_50hz | 0.57239 | 0.57316 | +0.000769 | 0.32 .. 0.68 | PASS |
| amp_psrr | typ | supply_gain_60hz | 0.57172 | 0.57247 | +0.000755 |  |  |
| amp_psrr | typ | supply_gain_300hz | 0.52594 | 0.52665 | +0.000716 |  |  |
| amp_psrr | typ | supply_gain_1khz | 0.33496 | 0.33549 | +0.000534 |  |  |
| amp_thd | ff85 | thd_pct | 2.4027 | 0.18643 | -2.216 | <= 4.5 | PASS |
| amp_thd | ff85 | out_max_v | 2.1895 | 2.268 | +0.07847 | >= 2.13 | PASS |
| amp_thd | ff85 | out_min_v | 1.2203 | 1.2665 | +0.04615 | <= 1.25 | FAIL |
| amp_thd | ff85 | gain_db | 59.908 | 60.032 | +0.1246 | 58.8 .. 61 | PASS |
| amp_thd | ff85 | hd2_dbc | -36.248 | -60.054 | -23.81 |  |  |
| amp_thd | ff85 | hd3_dbc | -37.909 | -57.929 | -20.02 |  |  |
| amp_thd | ss-40 | thd_pct | 0.056811 | 0.071857 | +0.01505 | <= 0.5 | PASS |
| amp_thd | ss-40 | out_max_v | 2.1494 | 2.1525 | +0.00309 | >= 2.13 | PASS |
| amp_thd | ss-40 | out_min_v | 1.145 | 1.1492 | +0.004221 | <= 1.19 | PASS |
| amp_thd | ss-40 | gain_db | 60.034 | 60.029 | -0.004866 | 58.8 .. 61 | PASS |
| amp_thd | ss-40 | hd2_dbc | -90.366 | -63.572 | +26.79 |  |  |
| amp_thd | ss-40 | hd3_dbc | -64.995 | -79.301 | -14.31 |  |  |
| amp_thd | typ | thd_pct | 0.041988 | 0.072475 | +0.03049 | <= 0.5 | PASS |
| amp_thd | typ | out_max_v | 2.1511 | 2.1541 | +0.003016 | >= 2.13 | PASS |
| amp_thd | typ | out_min_v | 1.1449 | 1.1491 | +0.004181 | <= 1.19 | PASS |
| amp_thd | typ | gain_db | 60.049 | 60.044 | -0.005143 | 58.8 .. 61 | PASS |
| amp_thd | typ | hd2_dbc | -82.962 | -63.291 | +19.67 |  |  |
| amp_thd | typ | hd3_dbc | -67.746 | -79.8 | -12.05 |  |  |
| amp_pwrup | ff85 | err_1s_mv | 0.09506 | 63.351 | +63.26 | <= 50 | FAIL |
| amp_pwrup | ff85 | vout_before_v | 1.1413 | 1.2873 | +0.146 |  |  |
| amp_pwrup | ss-40 | err_1s_mv | 0.61939 | 70.698 | +70.08 | <= 50 | FAIL |
| amp_pwrup | ss-40 | vout_before_v | 1.8006 | 1.4741 | -0.3265 |  |  |
| amp_pwrup | typ | err_1s_mv | 0.23517 | 63.27 | +63.03 | <= 50 | FAIL |
| amp_pwrup | typ | vout_before_v | 2.4605 | 3.1594 | +0.6989 |  |  |
| amp_reset | ff85 | t_fs_ms_os10m | 1.6282 | 1.6311 | +0.002884 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | ff85 | t_1mv_s_os0 | 2.9885 | 5.6817 | +2.693 | <= 6.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os1m | 2.3341 | 5.5602 | +3.226 | <= 6.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os10m | 4.3769 | 8.0799 | +3.703 | <= 9.75 | PASS |
| amp_reset | ff85 | t_1mv_s_os100m | 5.4605 | 3.9908 | -1.47 | <= 12 | PASS |
| amp_reset | ff85 | final_v_os100m | 1.6511 | 1.6508 | -0.0002981 | 1.6 .. 1.7 | PASS |
| amp_reset | ff85 | final_v_os10m | 1.651 | 1.6507 | -0.0003413 | 1.6 .. 1.7 | PASS |
| amp_reset | ff85 | peak_mv_os100m | 169.46 | 89.211 | -80.25 |  |  |
| amp_reset | ff85 | rel_step_mv_os10m | 4.0326 | -125.74 | -129.8 |  |  |
| amp_reset | ff85 | drift_mv_s_os10m | -0.77377 | 11.452 | +12.23 |  |  |
| amp_reset | ss-40 | t_fs_ms_os10m | 5.7918 | 5.8182 | +0.02645 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | ss-40 | t_1mv_s_os0 | 0.6545 | 5.396 | +4.742 | <= 6.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os1m | 0.39849 | 5.2639 | +4.865 | <= 6.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os10m | 2.7357 | 6.0861 | +3.35 | <= 9.75 | PASS |
| amp_reset | ss-40 | t_1mv_s_os100m | 6.8473 | 3.2133 | -3.634 | <= 12 | PASS |
| amp_reset | ss-40 | final_v_os100m | 1.6503 | 1.6501 | -0.0001689 | 1.6 .. 1.7 | PASS |
| amp_reset | ss-40 | final_v_os10m | 1.6502 | 1.6446 | -0.005598 | 1.6 .. 1.7 | PASS |
| amp_reset | ss-40 | peak_mv_os100m | 53.334 | 106.77 | +53.43 |  |  |
| amp_reset | ss-40 | rel_step_mv_os10m | 0.00206 | -0.0059 | -0.00796 |  |  |
| amp_reset | ss-40 | drift_mv_s_os10m | -0.32478 | 5.5857 | +5.91 |  |  |
| amp_reset | typ | t_fs_ms_os10m | 3.0966 | 2.9228 | -0.1738 | x / baseline 0.7 .. 1.4 | PASS |
| amp_reset | typ | t_1mv_s_os0 | 1.7995 | 5.5358 | +3.736 | <= 6.75 | PASS |
| amp_reset | typ | t_1mv_s_os1m | 1.3957 | nan |  | no value | FAIL |
| amp_reset | typ | t_1mv_s_os10m | 3.8016 | 8.9662 | +5.165 | <= 9.75 | PASS |
| amp_reset | typ | t_1mv_s_os100m | 8.4225 | 9.69 | +1.268 | <= 12 | PASS |
| amp_reset | typ | final_v_os100m | 1.6507 | 1.6505 | -0.0001999 | 1.6 .. 1.7 | PASS |
| amp_reset | typ | final_v_os10m | 1.6507 | 1.6502 | -0.0004741 | 1.6 .. 1.7 | PASS |
| amp_reset | typ | peak_mv_os100m | 57.939 | 86.864 | +28.93 |  |  |
| amp_reset | typ | rel_step_mv_os10m | -7.8744 | -75.755 | -67.88 |  |  |
| amp_reset | typ | drift_mv_s_os10m | -0.53498 | 7.5477 | +8.083 |  |  |
| amp_ac_junction | ff85 | g_mid_db | 60.051 | 60.045 | -0.006554 | 59 .. 61 | PASS |
| amp_ac_junction | ff85 | f_hi_hz | 997.59 | 998.35 | +0.7594 | >= 300 | PASS |
| amp_ac_junction | ff85 | vout_v | 1.6517 | 1.6474 | -0.00429 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | ff85 | f_lo_hz | 0.070028 | 0.063971 | -0.006057 | <= 0.5 | PASS |
| amp_ac_junction | ss-40 | g_mid_db | 60.032 | 60.029 | -0.003775 | 59 .. 61 | PASS |
| amp_ac_junction | ss-40 | f_hi_hz | 421.73 | 421.93 | +0.1988 | >= 300 | PASS |
| amp_ac_junction | ss-40 | vout_v | 1.6367 | 1.6272 | -0.00953 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | ss-40 | f_lo_hz | nan | nan |  | nan allowed | PASS |
| amp_ac_junction | typ | g_mid_db | 60.047 | 60.041 | -0.005773 | 59 .. 61 | PASS |
| amp_ac_junction | typ | f_hi_hz | 653.27 | 643.57 | -9.692 | >= 300 | PASS |
| amp_ac_junction | typ | vout_v | 1.6137 | 1.577 | -0.03669 | 1.5 .. 1.8 | PASS |
| amp_ac_junction | typ | f_lo_hz | nan | nan |  | nan allowed | PASS |
| amp_pwrup_junction | ff85 | err_1s_mv | 0.94002 | 89.811 | +88.87 |  |  |
| amp_pwrup_junction | ss-40 | err_1s_mv | 1.749 | 64.83 | +63.08 |  |  |
| amp_pwrup_junction | typ | err_1s_mv | 1.0352 | 81.058 | +80.02 |  |  |

MISSING: amp_reset_host: AFE/layout/sim/r2b2/tb_k4/amp_reset_host.json does not exist (run AFE/layout/tb/tb_amp_reset.py --netlist <PEX> --corner all)
MISSING: amp_reset_host_junction: AFE/layout/sim/r2b2/tb_k4/amp_reset_host_junction.json does not exist (run AFE/layout/tb/tb_amp_reset.py --netlist <PEX> --corner all --junction)
RESULT compare L2b: FAIL  (73 PASS, 0 WARN, 5 FAIL, 2 missing)
