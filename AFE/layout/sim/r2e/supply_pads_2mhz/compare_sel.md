# compare.py top_supply: AFE/layout/sim/r2e/supply_pads_2mhz against AFE/layout/baseline

| check | corner | value | baseline | post-layout | change | limit | result |
|---|---|---|---|---|---|---|---|
| top_supply | ff-40 | dt_max_lsb | 0.04 | 0.146 | +0.106 | <= 0.5 | PASS |
| top_supply | ff-40 | dres_max_lsb | 0.559 | 0 | -0.559 | <= 0.8 | PASS |
| top_supply | ff-40 | dres_max_lsb | 0.559 | 0 | -0.559 | <= 0.5 | PASS |
| top_supply | ff-40 | failed | 0 | 0 | +0 | <= 0 | PASS |
| top_supply | ff-40 | dcode_max | 1 | 1 | +0 |  |  |
| top_supply | ff-40 | droop_dac_mv | 1.1 | 0.3 | -0.8 |  |  |
| top_supply | ff-40 | droop_main_mv | 6.8 | 9.14 | +2.34 |  |  |
| top_supply | typ | dt_max_lsb | 0.016 | 0.07 | +0.054 | <= 0.5 | PASS |
| top_supply | typ | dres_max_lsb | 0.174 | 0.078 | -0.096 | <= 0.5 | PASS |
| top_supply | typ | dres_max_lsb | 0.174 | 0.078 | -0.096 |  |  |
| top_supply | typ | failed | 0 | 0 | +0 | <= 0 | PASS |
| top_supply | typ | dcode_max | 1 | 1 | +0 |  |  |
| top_supply | typ | droop_dac_mv | 0.06 | 0.02 | -0.04 |  |  |
| top_supply | typ | droop_main_mv | 3.64 | 4.63 | +0.99 |  |  |

RESULT compare top_supply: PASS  (7 PASS, 0 WARN, 0 FAIL, 0 missing)
