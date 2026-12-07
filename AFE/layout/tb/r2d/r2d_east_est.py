#!/usr/bin/env python3
"""r2d_east_est.py (REVIEW R19 step 3): ESTIMATE of the ADC-main east-branch resistance for candidate east banks, with the SAME formulas as AFE/layout/tb/r2c/r2c_decap.py
(squares x 0.09 ohm/sq Metal1-4, 0.04 ohm/sq Metal5; MOS-channel ESR = r_unit / N, r_unit = 262 ohm for the 20 x 20 um unit, scaled by (L/20)^2 for a cell of channel length L at the same area).
usage: python3 AFE/layout/tb/r2d/r2d_east_est.py"""
M14, M5 = 0.09, 0.04
def east(N, cols, L_um=20.0, feeder_scale=1.0, vssbus_scale=1.0, bus_extra_um=0.0, col_pitch=26.0):
    sq = lambda L, W, r: L / W * r
    r_feed = (sq(25.0, 8.0 * feeder_scale, M5) + sq(17.1, 4.0 * feeder_scale, M5) + sq(112.5, 8.0 * feeder_scale, M5) + sq(50.0, 8.0 * feeder_scale, M14)
              + sq(bus_extra_um, 8.0 * feeder_scale, M5))
    xc = [621.5 + col_pitch * i for i in range(cols)]
    r_vss = sq((xc[len(xc) // 2] + 12.5) - 596.0, 8.0 * vssbus_scale, M14)
    rows_side = N / (2.0 * cols)
    Ltr = 24.0 * rows_side
    r_tr = sq(Ltr, 8.0, M5) / 3.0 + sq(Ltr, 8.0, M14) / 3.0
    esr = 262.0 * (L_um / 20.0) ** 2 / N
    return dict(wiring=r_feed + r_vss + r_tr, feeder=r_feed, vss_bus=r_vss, trunks=r_tr, esr=esr, total=r_feed + r_vss + r_tr + esr)
rows = [('R2C as built: 36 u, 20 um cell', east(36, 3)),
        ('36 u, L = 10 um cell (/4)', east(36, 3, 10.0)),
        ('74 u east, L = 10 um, 6 columns', east(74, 6, 10.0, bus_extra_um=130.0, col_pitch=26.0)),
        ('74 u east, L = 10 um, 6 columns, feeder x2 wide', east(74, 6, 10.0, 2.0, 2.0, 130.0)),
        ('74 u east, L = 5 um (/16), 8 columns, feeder x2 wide', east(74, 8, 5.0, 2.0, 2.0, 190.0)),
        ('74 u east, L = 5 um, 8 columns, feeder x3 wide (optimistic floor)', east(74, 8, 5.0, 3.0, 3.0, 190.0))]
print('%-66s %7s %7s %7s %7s %7s %7s' % ('case (ESTIMATE, ohm)', 'feeder', 'vssbus', 'trunks', 'wiring', 'MOSesr', 'branch'))
for n, d in rows:
    print('%-66s %7.2f %7.2f %7.2f %7.2f %7.2f %7.2f' % (n, d['feeder'], d['vss_bus'], d['trunks'], d['wiring'], d['esr'], d['total']))
