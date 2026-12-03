#!/usr/bin/env python3
"""supply_geom.py (L3b step 2): the lumped supply model of tb_top_supply.py (AFE/adc/scripts/x2lib.supply) from the AS-BUILT layout dbs_afe_top.gds.

ACCEPT.md ladder P-1 rule for the supply: strap resistance = squares x 0.09 ohm/sq (Metal1-4), 0.04 ohm/sq (Metal5, 11 kA top metal).
All dimensions are those of the generators that drew the submitted GDS (AFE/layout/top/mk_top.py, AFE/layout/scripts/top_frame.py, floorplan.json),
core coordinates (block x = core x + 150 um).  rm3 is the extracted device of the top PEX (AFE/layout/sim/flow/dbs_afe_top.pex.json: 1 x rm3
r_width = 2u r_length = 222.2u) with rsh_rm3 = 0.09 ohm/sq of the PDK model (sm141064.ngspice, typical).

Writes AFE/layout/sim/post/supply_model.json (typ, qdig 17.0 pC), supply_model_ff-40.json (qdig 19.1 pC) = the AS-BUILT model (primary),
supply_model_l3b_formula*.json = the literal L3b-block formula (74 decap units on Cm, Rp 0.25 ohm, Rd = strap wiring only) for comparison,
and supply_geom.json with every line of the calculation.
usage: python3 AFE/layout/sim/post/supply_geom.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
M14, M5 = 0.09, 0.04            # ohm / sq (ACCEPT.md P-1)
RSH_RM3 = 0.09                  # PDK rsh_rm3 (typical)
CU = 1.593e-12                  # one cap_nmos_03v3 20 x 20 um unit at 3.3 V (PDK model: 400 um2 x 3.983 fF/um2)
rows = []


def sq(name, L, W, rsh, note=''):
    r = L / W * rsh
    rows.append(dict(item=name, length_um=L, width_um=W, squares=round(L / W, 2), ohm_per_sq=rsh, ohm=round(r, 3), note=note))
    return r


# ---- rm3 strap resistor (VDD-main -> vdd_dac), extracted
Rs_rm3 = sq('rm3 strap resistor (extracted device, north corridor)', 222.2, 2.0, RSH_RM3, 'top PEX: X.. VDD <vdd_dac> rm3 r_width=2u r_length=0.2222m')

# ---- pad fan-out of the organizer frame (top_frame.py: VDD Metal5 / VSS Metal4, 20 um wide; column at block x 75 .. 95)
r_vdd_fan = sq('VDD fan-out Metal5: core edge -> column (block x 150 -> 95)', 55.0, 20.0, M5) + \
    sq('VDD fan-out Metal5: column y 612.1 -> 1042.5', 430.4, 20.0, M5) + \
    sq('VDD fan-out Metal5: column -> pin edge (block x 75 -> 1)', 74.0, 20.0, M5)
r_vss_fan = sq('VSS fan-out Metal4: core edge -> column', 55.0, 20.0, M14) + \
    sq('VSS fan-out Metal4: column y 497.9 -> 442.5', 55.4, 20.0, M14) + \
    sq('VSS fan-out Metal4: column -> pin edge', 74.0, 20.0, M14)

# ---- comparator (vdd_cmp, adc stub at slot x + 127) to the core VDD pad block (x 0 .. 21, y 602 .. 622) on the 8 um VDD-main strap
sx = {0: 26.0, 1: 263.0, 2: 26.0, 3: 263.0}                 # floorplan.json placements ch0..ch3
r_trunk_s = sq('VDD-main trunk Metal5 x 3..11: pad (y 602) -> south strap (y 504.6)', 97.4, 8.0, M5)
r_vdd_ch, r_vss_ch = {}, {}
for n in range(4):
    r = sq('VDD-main strap Metal5 8 um: pad block x 21 -> ch%d comparator stub x %.0f' % (n, sx[n] + 128), sx[n] + 128 - 21.0, 8.0, M5)
    r_vdd_ch[n] = r + (r_trunk_s if n >= 2 else 0.0)
    # VSS: comparator stub (slot x + 194) -> VSS strap Metal5 5.5 um (x 22.5 .. 458.5) -> west VSS trunk (Metal4 8 um) at x 22
    r_vss_ch[n] = sq('VSS strap Metal5 5.5 um: ch%d stub x %.0f -> west tie x 22' % (n, sx[n] + 194), sx[n] + 194 - 22.0, 5.5, M5)
r_vss_trunk_n = sq('VSS trunk Metal4 x 12.5..20.5: VSS pad (y 498) -> north corridor (y 600)', 102.0, 8.0, M14)
for n in (0, 1):
    r_vss_ch[n] += r_vss_trunk_n

# ---- west decap bank (38 units along the VDD-main trunk y 44 .. 1010, gate on the Metal5 trunk, S/D + tap on the Metal4 VSS trunk);
# distributed line fed near y 500 .. 610: each half R_line / 3, the two halves in parallel
def dist(a, b):
    return 1.0 / (1.0 / (a / 3.0) + 1.0 / (b / 3.0))
r_bank_vdd = dist(sq('west bank, VDD side: trunk Metal5 8 um, upper half y 610 -> 1010', 400.0, 8.0, M5),
                  sq('west bank, VDD side: trunk Metal5 8 um, lower half y 500 -> 44', 456.0, 8.0, M5))
r_bank_vss = dist(sq('west bank, VSS side: trunk Metal4 8 um, upper half y 600 -> 1070', 470.0, 8.0, M14),
                  sq('west bank, VSS side: trunk Metal4 8 um, lower half y 500 -> 40', 460.0, 8.0, M14))
r_bank = r_bank_vdd + r_bank_vss
rd_wiring = {n: r_vdd_ch[n] + r_vss_ch[n] + r_bank for n in range(4)}
rd_wiring_mean = sum(rd_wiring.values()) / 4.0

# ---- intrinsic ESR of a 20 x 20 um MOS capacitor (the PDK model cap_nmos_03v3 is a pure capacitor: no series resistance in simulation).
# ESTIMATE (hand formula, not from a model): inversion-layer sheet resistance 1 / (mu_eff Cox (Vgs - Vt)), mu_eff 250 cm2/Vs, Cox 4.9 fF/um2 (tox ~7 nm),
# Vgs - Vt = 3.3 - 0.7 V; channel contacted on two sides: R = Rsh (L / W) / 12.
rsh_inv = 1.0 / (250e-4 * 4.9e-3 * 2.6)
r_unit = rsh_inv * (20.0 / 20.0) / 12.0
r_ch_main = r_unit / 38.0        # the 38 units of the west bank (the 4 corridor-end units are left out: conservative)
r_ch_dac = r_unit / 30.0

n_main, n_ana, n_dac = 42, 32, 30   # AS DRAWN (L3a.md section 7 item 2, AFE/layout/reports/L3a_review.md section C; mk_top.log: west bank 38, corridor VDD 4, vdd_dac 30)
Rp_bond, Lp = 0.25, 2e-9            # ACCEPT.md section 5 organizer default (ASSUMED)
asbuilt = dict(Rp=round(Rp_bond + max(r_vdd_fan, r_vss_fan), 3), Lp=Lp, Cm=n_main * CU, Cd=n_dac * CU, Rs=round(Rs_rm3, 3),
               Rd=round(rd_wiring_mean + r_ch_main, 2))
formula = dict(Rp=Rp_bond, Lp=Lp, Cm=74 * CU, Cd=30 * CU, Rs=round(Rs_rm3, 3), Rd=round(rd_wiring_mean, 2))
QD = {'typ': 17.0, 'ff-40': 19.1, 'ss125': 15.5}    # AFE/dig/reports/power_dig.log, 4-channel macro, pC per SCLK cycle
for tag, m in (('', asbuilt), ('_l3b_formula', formula)):
    for c, fn in (('typ', 'supply_model%s.json' % tag), ('ff-40', 'supply_model%s_ff-40.json' % tag)):
        d = dict(m, qdig_pC_per_cycle=QD[c], _corner=c, _source='AFE/layout/sim/post/supply_geom.py (see supply_geom.json)',
                 _kind='AS-BUILT (decap as drawn on the ADC-main strap, pad fan-out in Rp, MOS-channel ESR ESTIMATE in Rd)' if not tag else
                 'L3b-block formula (Cm = 74 units, Rp / Lp default, Rd = strap wiring only)')
        json.dump(d, open(os.path.join(HERE, fn), 'w'), indent=1)
out = dict(rows=rows, rm3_ohm=Rs_rm3, vdd_fanout_ohm=r_vdd_fan, vss_fanout_ohm=r_vss_fan, vdd_strap_ohm_per_ch=r_vdd_ch, vss_strap_ohm_per_ch=r_vss_ch,
           bank_wiring_ohm=r_bank, rd_wiring_ohm_per_ch=rd_wiring, rd_wiring_mean_ohm=rd_wiring_mean,
           mos_esr_ESTIMATE=dict(rsh_inv_ohm_sq=rsh_inv, per_unit_ohm=r_unit, west_bank_38_ohm=r_ch_main, dac_30_ohm=r_ch_dac),
           decap_units=dict(adc_main_as_drawn=n_main, analog_strap=n_ana, vdd_dac=n_dac, lvs_VDD=74),
           asbuilt=asbuilt, l3b_formula=formula, qdig_pC_per_cycle=QD)
json.dump(out, open(os.path.join(HERE, 'supply_geom.json'), 'w'), indent=1)
for r in rows:
    print('%-80s %8.1f um / %5.1f um = %6.2f sq x %.2f = %6.3f ohm' % (r['item'], r['length_um'], r['width_um'], r['squares'], r['ohm_per_sq'], r['ohm']))
print('Rd wiring per channel (VDD strap + VSS strap + bank):', {k: round(v, 2) for k, v in rd_wiring.items()}, 'mean %.2f' % rd_wiring_mean)
print('MOS ESR ESTIMATE: Rsh_inv %.0f ohm/sq, %.0f ohm per unit, west bank %.2f ohm, DAC bank %.2f ohm' % (rsh_inv, r_unit, r_ch_main, r_ch_dac))
print('AS-BUILT model:', asbuilt)
print('L3b-formula model:', formula)
