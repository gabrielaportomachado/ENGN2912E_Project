# R2B2b report (2026-12-06; Claude Sonnet 5.5 / high; branch rev2)

Phase R2B2b: re-open Decision 55g, adopt a K5-based stage-2 DC-shift fix. Verdict: **STOPPED cleanly at step 5 (step 7 of the prompt). (B) is NOT adopted; R2B2's cell stays (218.75 x 309.25 um).**

## 1. Summary and verdict
- The brief's premise was wrong in one respect: K5's ff85 failure is a **bottom** compression (OTA-2 input device m2 enters triode), not a positive ceiling; the old fixed-gate stage hid it by pushing the mean up 25-80 mV. The levers the prompt named (bootstrap ratio, gb level) do not touch it.
- Found variant **V4 = K5 + output follower OTA2_WF 10u -> 6u**: schematic, settled, all three corners, 20 pF: gate L2b compare **90 PASS / 0 FAIL** (ff85 THD 3.53 % <= 4.5, out_max 2.1386 >= 2.13, out_min 1.1869 <= 1.25); settled DC shift at 450 mV pk **-1.6 .. +3.3 mV** in every lane (limit 30 mV).
- V4 was adopted (commit 2472c68), regenerated as amp_ch with the (B) circuit (220.50 x 309.25 um, fits 222 x 312.88; DRC D + antenna 0, LVS match, gate L2a PASS) and extracted. On the **extracted** cell the three amp_thd rows that failed gate L2b in R2B2 **now pass** (typ / ff85 / ss-40 out_min 1.1838 / 1.2048 / 1.1815 V), but two other rows fail: **amp_psrr ff85 0.698 (limit 0.68)** and **amp_reset ff85 os100m 13.8 s (limit 12)**.
- The ONE fix attempt (wider vn / vp lanes, 221.50 x 312.25 um, the most the slot allows) made it worse: PSRR ff85 0.724, typ 0.694, reset typ os100m 12.95 s. Per step 7: STOP, adoption reverted (69713cc), R2B2's cell kept. Nothing in a limit or in (A) was changed.
- For R2B3: amp_ch height stays **309.25 um** (R2B2's value, AFE/layout/amp/amp_ch.build.json bbox y 1.75..311.0). No afe_ch regeneration was needed (step 6 not reached).

## 2. What was built
- Evidence and tools (committed, df9d138): AFE/layout/tb/r2b2/r2b2b_ceiling.py (per-device Vds / Vdsat at the output peaks), candidates AFE/layout/tb/r2b2/cand/k5b/{v1,v2,v3,v4,v4d1}/ (and cand/k5 with CF1V 200f), AFE/layout/sim/r2b2/ (ceil_*, k5b_v*_cin15, settle_v4*, tb_v4, tb_v4_cin15, thd20_k5, thd20_v4, pex_b_lay3, pex_b_wide).
- Bench fix AFE/layout/tb/tb_amp_ac.py: if ngspice's DC operating point falls back to a transient op (it landed in the bias-off state for V4, junction convention, typ: vbn 0.10 V), the run is repeated once with gmin 1e-17 (log line "NOTE ..."). Nodesets from a gmin 1e-13 op, gb guesses, abstol, itl1, gminsteps did not help; gmin >= 2e-16 stays wrong. The affected rows (junction convention) already read f_lo = nan in the committed baselines (no corner above 1 mHz), so this changes no limit and no PASS / FAIL.
- Generator knobs (committed in the final commit, defaults unchanged so the committed GDS is reproduced; only 360 timestamp bytes differ): `bs=1 cms=5.0 folw=6.0 wpad=2.0` give the (B) cell (blocks_amp.py folw, mk_amp_ch.py folw / wpad).
- The adopted-then-reverted files: AFE/amp/spice/{pseudoR,stage2c,afe_chc,afe_params}.spice, the 20 pF baselines, the LVS references (identical to d010fd5 again).

## 3. Commands run
(environment: AFE_SCRATCH=/tmp/rev2_scratch AFE_SLOTS=2; at most 2 ngspice / magic jobs)
```
python3 AFE/layout/tb/r2b2/r2b2b_ceiling.py ...                 # step 1: ceil_k5_* and ceil_base_* (tag, corner ff85, 503 mV sine, 40 s and 0.5 s)
bash AFE/layout/tb/r2b2/run_tb_cand.sh <dir> "<files>"          # step 2 screening at 15 pF (k5b_v*_cin15), step 3 at 20 pF (tb_v4)
R2B2_TAG=v4 R2B2_SUBST=... [R2A_APK=0.10|0.25|0.45] python3 AFE/layout/tb/r2b2/r2b2_amp_settle.py <ck> <0.2|60|200> <design|junction> <dc|sine>   # /tmp/rev2_scratch/r2b2/v4_all.sh
python3 AFE/layout/tb/tb_amp_ac.py --corner typ --junction --out AFE/layout/sim/r2b2/tb_v4   # the op-fallback re-run
python3 AFE/layout/tb/compare.py --phase L2b --post AFE/layout/sim/r2b2/tb_v4                 # 90 PASS
bash /tmp/rev2_scratch/r2b2/base_b.sh                           # step 4: 20 pF baselines with (B) (THD --pre 20)
python3 AFE/layout/scripts/mk_lvs_netlists.py --decap-n 74,30 --dig-netlist AFE/dig/final/afe_dig.pnl.v --cin 2,70.65,70.65
python3 AFE/layout/scripts/check_lvs_netlists.py                # A PASS, B FAIL (ADC part, as in R2B / R2B2), C PASS
bash AFE/layout/scripts/kl.sh AFE/layout/amp/mk_amp_ch.py out=AFE/layout/amp gds=amp_ch.gds [bs=1 cms=5.0 folw=6.0] [wpad=2.0] [lanex=6.0 laney=11.5 lanet=5.0]
python3 AFE/layout/scripts/flow.py drc|lvs|pex ... ; check_amp.py ; floorplan.py check ; gate.py L2a
R2B2_MAIN_ONLY=1 bash AFE/layout/tb/r2b2/run_tb_pex.sh ; compare.py --phase L2b ; gate.py L2b
tb_amp_psrr.py / tb_amp_reset.py --netlist <PEX with chosen coupling capacitors deleted>   # diagnosis, scratch only (/tmp/rev2_scratch/r2b2/psrr_dbg)
git revert 2472c68 (amended message 69713cc); knobs restored by hand
```
Failures on the way: the first V4 testbench chain ran at 15 pF (candidate afe_params carried CF1V 150f; noise_real 1.495 and f_lo 0.2457 gave it away) and was re-run with CF1V 200f (the first set is kept as *_cin15); the first gate L2a after the layout failed only because DRC / LVS reports had been written to the other output directory (re-run in the default one); a first PEX census FAIL was my own ordering (LVS re-run after the PEX).

## 4. Results

### 4.1 Step 1: what limits ff85 (schematic, ff85, settled mean, 450-503 mV sine; ceil_*.log)
| item | value | source |
|---|---|---|
| K5 positive peak | out 2.1249, o2 1.9273, gb 2.7874, tail 0.8643 | sim/r2b2/ceil_k5_design_ff85_sine_503mV_40s.log |
| K5 negative peak | out 1.2083, o2 0.9405, gb 2.3337, tail 0.8644 | same |
| K5 settled shift | -13.8 mV (unchanged cell +79.2 mV) | same / ceil_base_*_40s.log |
| m2 at the negative peak, unchanged-cell run | Vds 0.0858 < Vdsat 0.1010 (margin -0.0151 V); all other devices >= +0.57 V | ceil_base_design_ff85_sine_503mV_tmax40u.log |
| m2 at the negative peak, K5 (ESTIMATE from node voltages: Vds = o2 - tail, Vdsat 0.101 assumed) | 0.0761 V, margin about -0.025 V | derived from the K5 log above |
| positive peak, all devices | m3 +0.567, m4 +1.21, mf +1.02 V margin: no positive ceiling | ceil_base_*_tmax40u.log |

Answer: the device that leaves saturation is the OTA-2 input pair device m2 (drain = o2) at the NEGATIVE peak. The follower mf is depletion native (out = o2 + |Vgs|, 0.19-0.27 V), so a narrower follower has a smaller |Vgs| and lowers out_min, which gives m2 room.

### 4.2 Step 2: variants, ff85 THD screening (15 pF, schematic, settled; sim/r2b2/k5b_v*_cin15, tb_k5)
| variant | change | thd_pct | out_max_v | out_min_v | hd2 / hd3 dBc |
|---|---|---|---|---|---|
| K5 | (start) | 5.909 | 2.1270 | 1.2082 | -27.3 / -29.8 |
| V1 | bootstrap ratio out / 3 (Cb1 66.7 f, Cb2 133.3 f) | 5.912 | 2.1271 | 1.2082 | -27.3 / -29.8 (no effect) |
| V2 | pair width OTA2_WP 0.5u | 5.049 | 2.1311 | 1.2003 | -28.8 / -31.2 |
| V3 | pair width OTA2_WP 0.25u | 6.465 | 2.1237 | 1.2123 | -26.2 / -29.1 |
| **V4** | follower OTA2_WF 6u | **3.517** | **2.1384** | **1.1869** | -32.5 / -34.4 |

4 variants used (the cap). The settled DC shift was measured on K5 (-13.8 mV) and, for the chosen V4, at 3 corners x 3 amplitudes (4.3). Out / 4 and the gb level were not tried: V1 showed the bootstrap ratio does not enter. V4 has only 8 mV of out_max margin.

### 4.3 Step 3: V4 acceptance, schematic, 20 pF (sim/r2b2/tb_v4, compare_L2b.md; settled DC shift sim/r2b2/settle_v4*_sine_*.log)
| item | typ / ff85 / ss-40 | limit | verdict |
|---|---|---|---|
| gate L2b compare | 90 PASS, 0 WARN, 0 FAIL | 0 FAIL | PASS |
| DC shift, design convention, 450 mV pk, 200 s | -0.02 / -1.6 / 0.0 mV | <= 30 mV | PASS |
| DC shift, junction convention | +2.5 mV / ~0 / not run | <= 30 mV | PASS |
| DC shift with the extracted mid-node capacitances (v4d1) | +3.3 / +2.3 / not run | <= 30 mV | PASS |
| DC shift 100 / 250 mV pk (design, 60 s) | typ +0.10 / +0.26 mV, ff85 +0.07 / +0.17 mV | <= 30 mV | PASS |
| f_lo | 0.202 / 0.226 / 0.237 Hz | 0.15-0.35 (<= 0.5 gate) | PASS |
| gain mid | 60.05 / 60.06 / 60.04 dB | 59-61 | PASS |
| noise (noise_real) | 1.418 / 1.580 / 1.322 uV | <= 2.0 / 2.0 / 2.2 | PASS |
| PM | 79.2 / 76.4 / 81.1 deg | >= 60 | PASS |
| PSRR 50 Hz | 0.572 / 0.579 / 0.566 | 0.32 .. 0.68 | PASS |
| THD | 0.0180 / 3.53 / 0.0144 % | <= 0.5 / 4.5 / 0.5 | PASS |
| out_max / out_min | 2.153 / 2.139 / 2.152 ; 1.148 / 1.187 / 1.148 | >= 2.13 ; <= 1.19 / 1.25 / 1.19 | PASS |
| power-up err at 1 s | 0.25 / 0.097 / 0.43 mV (junction 0.5-1.5 mV) | <= 50 mV | PASS |
| reset t_1mV os100m (non-host / host) | 9.6 / 8.7 / 8.8 ; 9.1 / 9.0 / 7.0 s | <= 12 s | PASS |

The one failing row of the first compare (amp_ac_junction typ vout 0.618 V, bias-off DC state) is the ngspice operating-point issue fixed in tb_amp_ac.py (section 2); the re-run gives vout 1.684 V and f_lo nan like the committed baseline.

### 4.4 Step 5: V4 on the EXTRACTED amp_ch (two layouts; sim/r2b2/pex_b_lay3, pex_b_wide)
| item | lay=3 lanes (220.50 x 309.25 um) | wide lanes (221.50 x 312.25 um) | limit |
|---|---|---|---|
| fit 222 x 312.88 um | PASS | PASS | |
| DRC variant D + antenna | 0 | 0 | 0 |
| LVS | match | match | match |
| under_cin_clean | true | true | true |
| gate L2a | PASS | PASS | |
| compare L2b | 87 PASS, 1 WARN, 2 FAIL | 86 PASS, 1 WARN, 3 FAIL | 0 FAIL |
| amp_thd typ / ff85 / ss-40 thd_pct | 0.0304 / 1.42 / 0.0272 | same | <= 0.5 / 4.5 / 0.5 |
| amp_thd out_min typ / ff85 / ss-40 | 1.1838 / 1.2048 / 1.1815 V | same | <= 1.19 / 1.25 / 1.19 |
| amp_thd out_max | 2.1573 / 2.153 / 2.1559 | same | >= 2.13 |
| amp_psrr 50 Hz typ / ff85 / ss-40 | 0.671 / **0.698 FAIL** / 0.651 | **0.694 FAIL / 0.724 FAIL** / 0.673 | 0.32 .. 0.68 |
| amp_reset os100m typ / ff85 / ss-40 | 9.34 / **13.81 FAIL** / 7.21 s | **12.95 FAIL** / 9.18 / 7.17 s | <= 12 |
| amp_reset_host os100m | 9.15 / 9.21 / 7.25 | 9.15 / 9.21 / 7.64 | <= 12 |
| amp_ac g_mid change ff85 | -0.307 dB WARN | -0.307 dB WARN | |change| <= 0.3 |
| noise / f_lo / PM / power-up | 1.43 / 1.59 / 1.33 uV; 0.198-0.232 Hz; PM metrics PASS; 5.3 / 5.4 / 3.9 mV | same | PASS |

Not done because of the stop: DC shift on the extracted cell, the PEX THD in the "as built" reference runs, mk_afe_ch.py and the afe_ch DRC / LVS (step 6).

### 4.5 Why PSRR and reset fail (diagnosis on the lay=3 PEX, scratch /tmp/rev2_scratch/r2b2/psrr_dbg; ff85)
| experiment (coupling capacitors of the PEX netlist deleted / equalised) | PSRR 50 Hz | note |
|---|---|---|
| none (extracted) | 0.698 | |
| all parasitic C deleted | 0.580 | = schematic 0.579 |
| all vdd coupling C deleted | 0.631 | 31 capacitors |
| vdd - vn (12.78 fF) and vdd - vp (11.37 fF) deleted | 0.629 | the whole vdd effect |
| vdd - vn lowered to 11.37 fF, or vdd - vp raised to 12.78 fF | 0.629 / 0.629 | **1.41 fF of vn / vp supply-coupling asymmetry = 0.069** |
| gb, mid node m, pseudo-R mid node, fs: all their couplings deleted | 0.697-0.704 | bootstrap nodes are NOT the cause |
| vdd - out, - v1, - o2, - o1 deleted | 0.698 | no effect |

The cell of R2B2 has the same 1.2 fF asymmetry but it added only 0.004 there; in V4 the schematic supply gain is lower (0.579 against 0.664, the bootstrap changes the supply path) and the asymmetry term now adds in phase. For the reset: deleting the 6.67 fF fs - gb coupling gives os100m 10.6 s, but os0 / os10m do not improve (4.87 / 7.17 s), so it is not a clean cause; the non-host reset at ff85 also shows a 1.1 V output kick in the extracted cell against 39 mV in the schematic. No single layout knob was found that cures both rows.

## 5. Gate output
Final state (R2B2's cell restored; gate.py L2a, then L2b as at the end of R2B2):
```
GATE L2a: PASS  (0 FAIL)
FAIL  compare.py --phase L2b: FAIL (87 PASS, 0 WARN, 3 FAIL, 0 missing)      # amp_thd out_min_v at typ / ff85 / ss-40, the R2B2 result
GATE L2b: FAIL  (1 FAIL)
```
V4, lay=3 lanes: `GATE L2b: FAIL` (compare 87 PASS, 1 WARN, 2 FAIL: amp_psrr ff85 0.698, amp_reset ff85 os100m 13.8 s). V4, wide lanes (/tmp/rev2_scratch/r2b2/try1.log): `GATE L2b: FAIL  (2 FAIL)` (compare 86 PASS, 1 WARN, 3 FAIL: amp_psrr ff85 0.724 and typ 0.694, amp_reset typ os100m 12.95 s).

## 6. Ladder decisions
None applied. (ACCEPT.md ladder R was not used; no limit changed.)

## 7. Deviations
- The prompt's step-1 premise (positive-peak ceiling) is not what the log shows (section 4.1); step 2 therefore used the follower width instead of the bootstrap ratio / gb level. The bootstrap ratio was still run once (V1) to show it has no effect.
- Step 2 screened at 15 pF by mistake in the first pass (candidate files carried CF1V 150f); the acceptance (step 3) and the baselines are 20 pF.
- tb_amp_ac.py got the op-fallback re-run (bench fix, section 2); no limit or baseline value of an already passing row changed.
- Steps 4-6 were carried out and then reverted (step 7), so the final tree has no (B) in AFE/amp/spice, no new baselines, no new LVS references, no afe_ch regeneration.

## 8. Open issues and risks
- **(B) is within reach but not closed**: V4 is correct in the schematic and, extracted, fixes the original L2b failure (amp_thd), but loses PSRR ff85 (needs the vn / vp supply-coupling asymmetry cut from 1.41 fF to below about 0.9 fF, ESTIMATE from 0.049 per fF) and the non-host reset os100m at ff85 (13.8 s). Candidate next steps, not tried: a balanced vdd shield / dummy coupling at the input pair routing, a layout where vn and vp see equal vdd metal, or re-tuning the bootstrap so the PSRR sign flips back.
- Wider lanes are NOT a fix for V4 (0.724); the R2B2 lesson that lanes cure PSRR does not carry over.
- Step 8 of the prompt (reconsidering the README / SPEC input limit) does not apply, because (B) was not adopted: the README / SPEC limit (<= 250 uV pk at the electrode, <= 240 mV pk at the ADC) stays as R2B2 left it. For the user's information only: the extracted V4 cell's out_max at the amp_thd amplitude is 2.153 / 2.153 / 2.156 V (typ / ff85 / ss-40) with out_min 1.184 / 1.205 / 1.182 V, i.e. the swing is available if (B) is closed later; R2C's test amplitude must not rely on it yet.
- check_lvs_netlists.py part B (ADC) is FAIL as since R2B; unchanged by this phase.
- The op-fallback in tb_amp_ac.py (gmin 1e-17) can in principle hide a real bias-off state; it fires only when ngspice itself reports "Transient op", and prints a NOTE.

## 9. REVIEW.md items handled
- Protected files changed and then reverted to the R2B2 content (net no change): AFE/amp/spice/pseudoR.spice, stage2c.spice, afe_chc.spice, afe_params.spice (commit 2472c68, reverted by 69713cc). The 20 pF baselines and AFE/layout/lvs/* were regenerated and reverted the same way. gate.py WARN lines for these do not appear in the final state.

## 10. Files changed and commit
- df9d138 R2B2b evidence: ceiling diagnosis, K5 variants V1-V4, settled DC shift, bench fix (r2b2b_ceiling.py, cand/k5, cand/k5b, sim/r2b2/*, tb_amp_ac.py).
- 2472c68 R2B2b (B) adopted (V4, baselines, LVS references): reverted in 69713cc.
- 69713cc revert: R2B2's cell and files restored.
- final commit (this report): R2B2b.md, NOTES.md findings, Results-log row, generator knobs (folw, wpad), sim/r2b2/pex_b_lay3, pex_b_wide, cand/README.md rows.
- Large files stay in scratch (/tmp/rev2_scratch: the two (B) GDS files amp_ch_B_lay3.gds / amp_ch_B_wide.gds, PEX netlists).
