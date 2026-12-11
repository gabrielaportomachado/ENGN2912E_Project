# compare.py top_supply: AFE/layout/sim/r2e/supply_pads_3mhz against AFE/layout/baseline

| check | corner | value | baseline | post-layout | change | limit | result |
|---|---|---|---|---|---|---|---|
| top_supply | ff-40 | dt_max_lsb | 0.04 | 0.753 | +0.713 | <= 0.5 | FAIL |
| top_supply | ff-40 | dres_max_lsb | 0.559 | 0 | -0.559 | <= 0.8 | PASS |
| top_supply | ff-40 | dres_max_lsb | 0.559 | 0 | -0.559 | <= 0.5 | PASS |
| top_supply | ff-40 | failed | 0 | 0 | +0 | <= 0 | PASS |
| top_supply | ff-40 | dcode_max | 1 | 2 | +1 |  |  |
| top_supply | ff-40 | droop_dac_mv | 1.1 | 0.31 | -0.79 |  |  |
| top_supply | ff-40 | droop_main_mv | 6.8 | 11.03 | +4.23 |  |  |
| top_supply | typ | dt_max_lsb | 0.016 | 0.681 | +0.665 | <= 0.5 | FAIL |
| top_supply | typ | dres_max_lsb | 0.174 | 0.078 | -0.096 | <= 0.5 | PASS |
| top_supply | typ | dres_max_lsb | 0.174 | 0.078 | -0.096 |  |  |
| top_supply | typ | failed | 0 | 0 | +0 | <= 0 | PASS |
| top_supply | typ | dcode_max | 1 | 1 | +0 |  |  |
| top_supply | typ | droop_dac_mv | 0.06 | 0.02 | -0.04 |  |  |
| top_supply | typ | droop_main_mv | 3.64 | 4.62 | +0.98 |  |  |

RESULT compare top_supply: FAIL  (5 PASS, 0 WARN, 2 FAIL, 0 missing)
