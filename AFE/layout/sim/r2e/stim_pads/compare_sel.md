# compare.py top_stim: AFE/layout/sim/r2e/stim_pads against AFE/layout/baseline

| check | corner | value | baseline | post-layout | change | limit | result |
|---|---|---|---|---|---|---|---|
| top_stim | ff85 | rec_dev_mv | 0 | 0 | +0 | <= 5 | PASS |
| top_stim | ff85 | out_dev_mv | 0.031681 | 4.8245 | +4.793 | <= 50 | PASS |
| top_stim | ff85 | rec_dev_mv_leak | 0 | 0 | +0 | <= 5 | PASS |
| top_stim | ff85 | out_dev_mv_leak | 0.032987 | 4.8247 | +4.792 | <= 50 | PASS |
| top_stim | ff85 | final_v | 1.6509 | 1.653 | +0.002128 | 1.6 .. 1.7 | PASS |
| top_stim | ff85 | final_v_leak | 1.6509 | 1.6529 | +0.001929 | 1.6 .. 1.7 | PASS |
| top_stim | ff85 | t_1mv_s | 0.94941 | 5.1886 | +4.239 | <= 4.5 | FAIL |
| top_stim | ff85 | e_swing_v | 1.1383 | 1.1382 | -9.766e-05 |  |  |
| top_stim | ff85 | e_resid_mv | 1e-05 | 0.00013 | +0.00012 |  |  |
| top_stim | ss-40 | rec_dev_mv | 1e-05 | 1e-05 | +0 | <= 5 | PASS |
| top_stim | ss-40 | out_dev_mv | 0.046056 | 1.3449 | +1.299 | <= 50 | PASS |
| top_stim | ss-40 | rec_dev_mv_leak | 1e-05 | 1e-05 | +0 | <= 5 | PASS |
| top_stim | ss-40 | out_dev_mv_leak | 0.033156 | 1.3283 | +1.295 | <= 50 | PASS |
| top_stim | ss-40 | final_v | 1.6502 | 1.6512 | +0.0009718 | 1.6 .. 1.7 | PASS |
| top_stim | ss-40 | final_v_leak | 1.6502 | 1.6513 | +0.001093 | 1.6 .. 1.7 | PASS |
| top_stim | ss-40 | t_1mv_s | 0.65894 | 4.8096 | +4.151 | <= 4.5 | FAIL |
| top_stim | ss-40 | e_swing_v | 0.90596 | 0.90597 | +1.195e-05 |  |  |
| top_stim | ss-40 | e_resid_mv | 1e-05 | 9e-05 | +8e-05 |  |  |
| top_stim | typ | rec_dev_mv | 0 | 0 | +0 | <= 5 | PASS |
| top_stim | typ | out_dev_mv | 0.031703 | 3.8635 | +3.832 | <= 50 | PASS |
| top_stim | typ | rec_dev_mv_leak | 0 | 1e-05 | +1e-05 | <= 5 | PASS |
| top_stim | typ | out_dev_mv_leak | 0.031606 | 3.8655 | +3.834 | <= 50 | PASS |
| top_stim | typ | final_v | 1.6506 | 1.6527 | +0.002066 | 1.6 .. 1.7 | PASS |
| top_stim | typ | final_v_leak | 1.6506 | 1.6529 | +0.002338 | 1.6 .. 1.7 | PASS |
| top_stim | typ | t_1mv_s | 0.67285 | 5.1459 | +4.473 | <= 4.5 | FAIL |
| top_stim | typ | e_swing_v | 1.0218 | 1.0217 | -0.0001385 |  |  |
| top_stim | typ | e_resid_mv | 1e-05 | 0.00017626 | +0.0001663 |  |  |

RESULT compare top_stim: FAIL  (18 PASS, 0 WARN, 3 FAIL, 0 missing)
