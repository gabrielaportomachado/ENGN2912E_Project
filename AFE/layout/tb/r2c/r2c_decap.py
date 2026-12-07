#!/usr/bin/env python3
"""r2c_decap.py (R2C, Decision 55c): decap inventory per rail of the Revision-2 top and the lumped supply model of the AS-DRAWN layout.

usage: python3 AFE/layout/tb/r2c/r2c_decap.py [--east-units N] [--out DIR]
Geometry constants are those of AFE/layout/top/mk_top.py (core coordinates, block x = core x + 150 um); strap resistance = squares x ohm/sq (ACCEPT.md ladder P-1:
0.09 Metal1-4, 0.04 Metal5). The MOS-channel ESR is an ESTIMATE (the PDK model cap_nmos_03v3 is a pure capacitor): 262 ohm per 20 x 20 um unit (supply_geom.py hand formula).
Writes decap_r2c.json (inventory, resistances, model) into --out (default AFE/layout/sim/r2c)."""
import json, os, argparse
M14, M5 = 0.09, 0.04
CU = 1.593e-12
UNIT_UM2 = 22.16 * 22.41
R_UNIT_ESR = 262.0
ap = argparse.ArgumentParser()
ap.add_argument('--east-units', type=int, default=36)
ap.add_argument('--east-cols', type=int, default=3)
ap.add_argument('--out', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sim', 'r2c'))
a = ap.parse_args()
N_E = a.east_units
rows = []


def sq(name, L, W, rsh):
    r = L / W * rsh
    rows.append(dict(item=name, length_um=L, width_um=W, squares=round(L / W, 2), ohm_per_sq=rsh, ohm=round(r, 3)))
    return r


# VDD side of the east bank feeder (core coordinates)
r_feed = sq('feeder Metal5 8 um: strap end x 445 -> 470', 25.0, 8.0, M5) + sq('feeder Metal5 4 um: x 466..470, y 605.4 -> 622.5', 17.1, 4.0, M5) + \
    sq('feeder Metal5 8 um: x 466 -> 578.5 above bias_genc', 112.5, 8.0, M5) + sq('bridge Metal4 8 um: x 576.5 -> 626.5 (under the east-ring trunks and the riser)', 50.0, 8.0, M14)
# VSS side: Metal4 bus 8 um from the east-ring VSS trunk (x 596) to the middle column (distributed over the columns), then the column trunks
x_cols = [621.5 + 26.0 * i for i in range(a.east_cols)]
r_vss_bus = sq('VSS bus Metal4 8 um: x 596 -> middle column', (x_cols[len(x_cols) // 2] + 12.5) - 596.0, 8.0, M14)
# column trunks: distributed line (units spread over +-L): mean path L/3 on the 8 um trunk (Metal5 VDD, Metal4 VSS)
rows_per_side = N_E // (2 * a.east_cols)
L_tr = 24.0 * rows_per_side
r_tr_vdd = sq('column trunk VDD Metal5 8 um, bus -> far unit (x 1/3: distributed)', L_tr, 8.0, M5) / 3.0
r_tr_vss = sq('column trunk VSS Metal4 8 um, bus -> far unit (x 1/3: distributed)', L_tr, 8.0, M14) / 3.0
r_east_wiring = r_feed + r_vss_bus + r_tr_vdd + r_tr_vss
r_east_mos = R_UNIT_ESR / N_E
inv = dict(adc_main_west_bank=38, adc_main_corridor_ends=4, adc_main_east_bank=N_E, analog_vdd_under_cref=16, analog_vdd_spare_regions=16, vdd_dac=30)
n_main = inv['adc_main_west_bank'] + inv['adc_main_corridor_ends'] + N_E
n_ana = inv['analog_vdd_under_cref'] + inv['analog_vdd_spare_regions']
n_vdd_lvs = n_main + n_ana
tab = {k: dict(units=v, pF=round(v * CU * 1e12, 1), um2=round(v * UNIT_UM2)) for k, v in
       dict(ADC_main=n_main, analog_VDD=n_ana, vdd_dac=inv['vdd_dac'], total=n_vdd_lvs + inv['vdd_dac']).items()}
# west branch as in supply_geom.py: wiring 5.6 + MOS ESR of 38 units 6.9 ohm = 12.5 ohm for 42 units; east branch = r_east_wiring + r_east_mos
c_w, r_w = 42 * CU, 12.49
c_e, r_e = N_E * CU, r_east_wiring + r_east_mos
# charge-weighted lumped (single RC with the same total C and the same RC-weighted time constant): Rd = (C_w r_w + C_e r_e) / (C_w + C_e)
rd_lumped = (c_w * r_w + c_e * r_e) / (c_w + c_e)
rd_pess = max(r_w, r_e)
out = dict(rows=rows, inventory=inv, per_rail=tab, lvs_decap_n=[n_vdd_lvs, 30], r_east_feeder_vdd_ohm=r_feed, r_east_vss_bus_ohm=r_vss_bus, r_east_trunks_ohm=[r_tr_vdd, r_tr_vss],
           r_east_wiring_ohm=r_east_wiring, r_east_mos_esr_ohm_ESTIMATE=r_east_mos, east_branch_ohm=r_e, west_branch_ohm=r_w, Cm_F=n_main * CU, Cd_F=30 * CU,
           Rd_lumped_ohm=round(rd_lumped, 2), Rd_pessimistic_ohm=round(rd_pess, 2))
os.makedirs(a.out, exist_ok=True)
json.dump(out, open(os.path.join(a.out, 'decap_r2c.json'), 'w'), indent=1)
for r in rows:
    print('%-92s %6.1f um / %4.1f um = %5.2f sq x %.2f = %6.3f ohm' % (r['item'], r['length_um'], r['width_um'], r['squares'], r['ohm_per_sq'], r['ohm']))
print('east branch: wiring %.2f ohm + MOS ESR %.2f ohm (ESTIMATE) = %.2f ohm; west branch %.2f ohm; lumped Rd %.2f ohm (pessimistic %.2f)' % (r_east_wiring, r_east_mos, r_e, r_w, rd_lumped, rd_pess))
for k, v in tab.items():
    print('%-11s %4d units %7.1f pF %8d um2' % (k, v['units'], v['pF'], v['um2']))
print('LVS --decap-n %d,30' % n_vdd_lvs)
