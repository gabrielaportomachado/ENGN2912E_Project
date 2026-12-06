# R2B2 (B) candidate netlists: stage-2 DC-shift fix (Decision 55g), NOT adopted

Copies of the design files of AFE/amp/spice, used through `R2B2_SUBST` (r2b2_amp_settle.py) or `AFE_AMP_SUBST` (lptb testbenches, run_tb_cand.sh). The design files were not changed.
Results and reasons: AFE/layout/reports/R2B2.md section 4.

| candidate | files | idea | result (schematic, design convention, 450 mV pk, settled) |
|---|---|---|---|
| K1 | stage2c_k1.spice | two pseudo-R pairs in series, back to back | +76.7 mV typ: no effect |
| K2 | afe_params_vtt0.5.spice (afe_params_vtt1.2.spice: other direction) | other gate offset VTT2 | +74.7 mV typ: no effect |
| K3 | stage2c_k3.spice + afe_chc_k3.spice (pin fs to stage2c) | bootstrapped gate gb = gm2 (DC, diode pair) + out / 2 (Cb1 = Cb2 = 100 fF), reset NMOS gb-gm2 | +1.1 / +4.6 / +1.7 mV; with the extracted mid-node capacitances (stage2c_k3d1) +127 mV |
| K4 | stage2c_k4.spice, final/* | K3 + Cm mid node - gb (pseudo_r_bs) | +0.8 mV, +8.9 mV with parasitics (k4d1); FAILS power-up (63-71 mV at 1 s) |
| K5 | k5/* (pu/*: power-up diagnosis, stage2c_s50d1 / s25d1: with parasitics) | K3 + Cm split mid node - vn2 / - out, Cf2 reduced to 0.2667 pF | +3.3 mV with parasitics, power-up 0.02-0.41 mV; FAILS amp_thd ff85 (5.91 % > 4.5 %, out_max 2.127 < 2.13 V); 5th candidate (cap 4) |

stage2c_d0 / stage2c_d1: the unchanged stage 2 without / with the extracted mid-node capacitances (d1 reproduces the extracted +318 mV: +313.6 mV).

## R2B2b (K5-based, schematic; AFE/layout/reports/R2B2b.md)
| candidate | files | idea | result (ff85 THD at 15 pF, settled) |
|---|---|---|---|
| k5b/v1 | cand/k5b/v1/* | K5 with the bootstrap ratio out / 3 (Cb1 66.7 f, Cb2 133.3 f) | 5.91 %: no effect |
| k5b/v2, v3 | cand/k5b/v2, v3 | K5 + OTA2_WP 0.5u / 0.25u | 5.05 % / 6.47 % |
| **k5b/v4** | cand/k5b/v4/* | K5 + output follower OTA2_WF 6u (CF1V 200f) | 3.52 %, out_max 2.1386 V, out_min 1.1869 V, DC shift <= 3.3 mV; extracted: fails amp_psrr ff85 (0.698) and amp_reset ff85 os100m (13.8 s); NOT adopted |
| k5b/v4d1 | cand/k5b/v4d1/* | v4 + the extracted mid-node capacitances of pseudo_r_bs | DC shift check only |
