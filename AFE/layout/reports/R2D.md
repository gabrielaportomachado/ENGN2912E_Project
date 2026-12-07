# R2D report (2026-12-07; Claude Sonnet 5.5 / default; branch rev2)

Phase R2D (REVIEW R19): lower the ADC-main decap series resistance so that `top_supply dt_max_lsb` meets 0.5 LSB at SCLK 3 MHz. The phase prompt block was not named in the user's message; R2D was inferred as the next phase (R2C done, R2D written by the monitoring session in AFE/prompts/rev2.md).

## 1. Summary and verdict
**NOT MET. The 3 MHz supply check still FAILS (typ 0.682, ff-40 0.757 LSB, limit 0.5) and I wrote AFE/layout/BLOCKED.md as R19 step 5 / ACCEPT.md S-2 direct. No layout was changed: the R2C layout, submission files and README claim are exactly as before.**
Plain language: the model passes only if the two decap branches in parallel come to about 2 ohm of series resistance, and a west bank that stays at 12.5 ohm is tolerable only if the east bank is both big (118 pF, 74 units) and below about 3 ohm. The east bank cannot be drawn that low inside its feed corridor, and even the best plausible drawing (2.8 ohm ESTIMATE) lies less than 10 % inside an edge that is only known to lie between 3.0 and 3.8 ohm.
The sweep (step 2) is the useful result: it gives the exact pass region, shows `dres_max_lsb` rising towards its own limit as ESR falls, and shows that two bond wires per pad (the ACCEPT.md S-2 remedy) do NOT cure the failing event.
The 2 MHz check still passes (0.073 typ / 0.147 ff-40), all R2C regression items hold (nothing changed). Decision for the user: BLOCKED.md, options A (de-rate to 2 MHz) / B (a further layout phase) / C (keep the claim, record the risk).
Gate: L3a PASS; L3b FAIL on the same compare.py lines as R2C (section 5).

## 2. What was built
Nothing was drawn. Added (all small, committed):
- AFE/layout/tb/r2d/r2d_sweep.py: drives tb_top_supply.py over (Rd, Rd2, Cm, Cm2) [and key overrides like Lp / Rp], one point after the other, appends one TSV line per run.
- AFE/layout/tb/r2d/r2d_east_est.py: the R2C east-branch resistance formulas (squares x 0.09 / 0.04 ohm/sq, MOS ESR 262 ohm per 20 x 20 um unit, scaled by (L/20)^2) for candidate east banks. All ESR numbers are hand ESTIMATES.
- AFE/layout/sim/r2d/: rep3/ (step 1), rep2/ (2 MHz), sweep_3mhz_full_cases.tsv (+ sweep_3mhz_table.md), sweep_screen_alt_only.tsv (first screening, dt values NOT valid, see section 7), east_bank_estimate.txt.
- AFE/layout/BLOCKED.md.

## 3. Commands run
```
git switch rev2; git pull origin rev2 (up to date); export PATH=/foss/tools/klayout:/foss/tools/bin:/foss/tools/ngspice/bin:$PATH AFE_SCRATCH=/tmp/rev2_scratch AFE_SLOTS=2
rmdir AFE/adc/sim/.ptmp; ln -s $AFE_SCRATCH/x2ptmp AFE/adc/sim/.ptmp                       (restored to an empty directory at the end)
tb_top_supply.py --netlist AFE/layout/sim/flow/adc_ch.pex.spice --corner typ|ff-40 --model AFE/layout/sim/r2c/supply_model_r2c_<c>.json --sclk 3 --out $AFE_SCRATCH/r2d/rep3      (step 1)
r2d_sweep.py --cases alt  --sclk 3 --corners typ,ff-40 --points '...'                          (screening, 28 runs, superseded)
r2d_sweep.py --cases fs,mid,alt --sclk 3 --corners typ,ff-40 --points 'b4; one4; b6; b5; b3; b45; w4_e5; w5_e4; b35; one20; e16; r5_30; w12_e18; w12_e30; w12_e24; w12_e38; asbuilt_2bw|Lp=1e-9|Rp=1.244; w12_e34s; w12_e28s'   (19 points x 2 corners)
tb_top_supply.py ... --sclk 2 --out $AFE_SCRATCH/r2d/rep2                                      (2 MHz regression, both corners)
python3 AFE/layout/scripts/check_def_pins.py; python3 AFE/layout/top/check_top.py; python3 AFE/layout/scripts/check_submission.py
python3 AFE/layout/tb/r2d/r2d_east_est.py
```
Killed by PID on purpose: the queued points c73_47 / c6_4 / c7_4 (they sat at 2.4-2.9 ohm effective, between known results, and one4 / b6 had just shown they would fail), and one25 / one15 (not needed once w12_e* gave the east-bank edge). Not run: one25, one15.

## 4. Results
Acceptance (R19: dt_max_lsb <= 0.5 at 3 MHz, typ AND ff-40):
| check | value | limit | PASS / FAIL | source |
|---|---|---|---|---|
| top_supply dt_max_lsb, SCLK 3 MHz, ff-40 3.6 V | 0.757 (dcode_max 2) | 0.5 | **FAIL** | sim/r2d/rep3/run_ff-40.out (= R2C 0.757) |
| top_supply dt_max_lsb, SCLK 3 MHz, typ | 0.682 (dcode_max 1) | 0.5 | **FAIL** | sim/r2d/rep3/run_typ.out (= R2C 0.682) |
Regression items of R19 step 4 (all unchanged, GDS sha1 b4d2e215... = gds/dbs_afe_top.gds):
| check | value | limit | PASS / FAIL | source |
|---|---|---|---|---|
| dt_max_lsb 2 MHz, typ / ff-40 | 0.073 / 0.147 | no worse than 0.073 / 0.147 (and <= 0.5) | PASS | sim/r2d/rep2/run_*.out |
| dres_max_lsb 3 MHz, typ / ff-40 | 0.078 / 0 | 0.5 | PASS | sim/r2d/rep3 (R19's text has the two corners the other way round: 0.000 typ / 0.078 ff-40; measured as shown) |
| dres_max_lsb 2 MHz, typ / ff-40 | 0.078 / 0 | 0.5 | PASS | sim/r2d/rep2 |
| ADC-main decap | 78 units, 124.3 pF | >= 74 units / 117.9 pF | PASS | sim/r2c/decap_r2c.json (unchanged) |
| ADC-DAC decap | 30 units, 47.8 pF | 30 units / 47.5 pF | PASS | same |
| frame 1110 x 1110 um, pins on E02_A.def | check_def_pins PASS | exact | PASS | check_def_pins.py run in R2D |
| top DRC antenna / LVS | 0 violations / match uniquely (R2C reports, GDS unchanged) | 0 / match | PASS | sim/flow/dbs_afe_top.{drc,lvs}.json |
| check_top.py, check_submission.py | OK / 21 PASS 0 FAIL | PASS | PASS | run in R2D |
### 4.1 The step-2 sweep (3 MHz, all three cases, as the acceptance test runs them; `dt_max` and `dres_max` are the worst of fs / mid / alt; ESR values are ESTIMATES; Rd = west bank 42 units, Rd2 = east bank; C-weighted effective ESR in the text)
Source: sim/r2d/sweep_3mhz_full_cases.tsv (one line per run), table sim/r2d/sweep_3mhz_table.md.
| point | Rd west / Rd2 east (ohm) | Cm / Cm2 (pF) | typ dt_max | ff-40 dt_max | ff-40 dres_max | verdict |
|---|---|---|---|---|---|---|
| (R2C as built: 12.49 / 10.20) | 12.49 / 10.20 | 66.91 / 57.35 | 0.682 | 0.757 | 0 | FAIL (step 1) |
| b3 | 3 / 3 | 66.91 / 57.35 | 0.079 | 0.147 | 0.499 | PASS (dres on its limit) |
| b35 | 3.5 / 3.5 | 66.91 / 57.35 | 0.079 | 0.146 | 0.459 | PASS |
| b4 | 4 / 4 | 66.91 / 57.35 | 0.079 | 0.147 | 0.421 | PASS |
| b45 | 4.5 / 4.5 | 66.91 / 57.35 | 0.682 | 0.147 | 0.399 | FAIL (typ) |
| b5 | 5 / 5 | 66.91 / 57.35 | 0.682 | 0.757 | 0.367 | FAIL |
| b6 | 6 / 6 | 66.91 / 57.35 | 0.682 | 0.757 | 0.310 | FAIL |
| w4_e5 / w5_e4 | 4 / 5 and 5 / 4 | 66.91 / 57.35 | 0.682 / 0.682 | 0.147 / 0.147 | 0.404 / 0.390 | FAIL (typ) |
| r5_30 | 5 / 3 | 66.91 / 57.35 | 0.079 | 0.146 | 0.399 | PASS |
| e16 | 6 / 3.4 | 66.91 / 57.35 | 0.681 | 0.756 | 0.358 | FAIL |
| one20 | one branch 2 | 124.26 | 0.079 | 0.147 | 0.423 | PASS |
| one4 | one branch 4 | 124.26 | 0.682 | 0.758 | 0.226 | FAIL |
| w12_e18 | 12.49 / 1.8 | 66.91 / 117.90 | 0.079 | 0.147 | 0.448 | PASS |
| w12_e24 | 12.49 / 2.4 | 66.91 / 117.90 | 0.079 | 0.147 | 0.398 | PASS |
| w12_e30 | 12.49 / 3.0 | 66.91 / 117.90 | 0.079 | 0.148 | 0.354 | PASS |
| w12_e38 | 12.49 / 3.8 | 66.91 / 117.90 | 0.682 | 0.148 | 0.302 | FAIL (typ) |
| w12_e28s / w12_e34s | 12.49 / 2.8 and 3.4 | 66.91 / 57.35 | 0.681 / 0.682 | 0.757 / 0.757 | 0.122 / 0.132 | FAIL |
| asbuilt_2bw (two bond wires: Lp 1 nH, Rp 1.244 ohm, R2C as-built) | 12.49 / 10.20 | 66.91 / 57.35 | 0.677 | 0.751 | 0.117 | FAIL |
Reading: (1) as a rough rule the pass region is Rd || Rd2 (the two branch resistances in parallel) of about 1.5-2.0 ohm at 124 pF split 67 / 57 pF: pass at 2.0 (b4, one20), 1.75 (b35), 1.5 (b3), 1.9 (r5_30), fail at 2.25 (b45, typ) and above; with more east capacitance the edge moves out (12.49 || 3.0 = 2.4 ohm passes with 118 pF east, 12.49 || 3.8 = 2.9 fails at typ). Below about 1.5 ohm `dres_max` reaches 0.5. (2) The slow 12.49 ohm west bank can stay only when the east bank has about 118 pF at <= 3.0 ohm; at 57 pF no ESR down to 2.8 ohm helped. (3) Fail and pass are two discrete values (dt 0.68-0.76 or 0.08-0.15): one decision of the `alt` case flips; the droop at the decision (4-10 mV) does not decide it (the two-bond-wire point fails with the smallest droop). Treat the model as a sensitivity indicator, as R2C section 8 item 2 said.
### 4.2 What the layout could reach (ESTIMATE, AFE/layout/sim/r2d/east_bank_estimate.txt; R2C formulas)
| east bank | wiring | MOS ESR | branch (ohm) |
|---|---|---|---|
| R2C as built, 36 units, 20 x 20 um cell | 2.92 | 7.28 | 10.20 |
| 36 units, L = 10 um cell (ESR / 4) | 2.92 | 1.82 | 4.74 |
| 74 units, L = 10 um, 6 columns | 4.18 | 0.89 | 5.06 |
| 74 units, L = 10 um, feeder and VSS bus 2x wide | 2.49 | 0.89 | 3.37 |
| 74 units, L = 5 um (ESR / 16), 8 columns, 2x wide | 2.59 | 0.22 | 2.81 |
| 74 units, L = 5 um, 3x wide (does not fit the corridor) | 1.92 | 0.22 | 2.15 |
Against the pass region of 4.1 (east <= 3.0 ohm at 118 pF passes, 3.8 fails at typ, 3.0-3.8 not simulated): the 74-unit rows at 3.37 lie in the untested gap, the L = 5 um row at 2.81 is inside the pass side by less than 10 %, and only the 3x row (2.15) is comfortably inside, which needs a feed path that does not exist in the present floorplan. The 36-unit rows cannot pass (57 pF east failed at 2.8 and 3.4 ohm).

## 5. Gate output
Commands: `python3 AFE/layout/scripts/gate.py L3a|L3b --gds AFE/layout/top/dbs_afe_top.gds` (run after this report was written, so that R19 is named in section 9; logs AFE/layout/sim/gate_L3a.log, gate_L3b.log; GDS unchanged).
```
GATE L3a: PASS  (0 FAIL)
  DRC dbs_afe_top: 0 violations (antenna, variant D); LVS: Circuits match uniquely; decap in the LVS top: ADC-main 110 units = 175.2 pF >= 115, ADC-DAC 30 units = 47.8 pF >= 47.5;
  compare.py --phase L3a: PASS (9 PASS, 0 WARN, 0 FAIL); floorplan.py check: 19 PASS, 0 FAIL
GATE L3b: FAIL  (1 FAIL)
  PASS  open REVIEW.md items for L3b or an earlier phase (R19) are listed as handled in section 9 of a phase report
  INFO  AFE/layout/BLOCKED.md exists (R2D); PASS  it does not block L3b (its first lines do not name it)
  WARN  scratch AFE/layout/.ptmp is not empty (the R2B3 leftover that rm refuses to delete, user to clear)
  FAIL  compare.py --phase L3b: FAIL (50 PASS, 3 WARN, 12 FAIL, 0 missing)
```
The 12 compare FAIL lines are identical in value to R2C's (AFE/layout/sim/post/compare_L3b.md): top_supply dt_max typ 0.682 and ff-40 0.757 (this phase's item, BLOCKED.md) and 10 inherited rows: top_e2e offset typ +16.2 / ff85 +22.57 LSB change and amp_minus_adc typ 0.72 / ff85 0.83 / ss-40 0.52, top_pwrup8 err_max typ 10.295 / ss-40 14.809 mV, top_stim t_1mv typ 5.23 / ff85 5.19 / ss-40 4.87 s. Not one got worse than R2C (same files, same numbers). The phase prompt counted 11 inherited rows; there are 10 (plus the 2 supply rows = 12).

## 6. Ladder decisions
- ACCEPT.md S-2 closing clause ("If dt_max_lsb > 0.5: BLOCKED.md") and REVIEW R19 step 5: applied. BLOCKED.md written; the S-2 pre-approved README statement "two bond wires per supply pad" was NOT written: the extra data point shows it does not cure this failure (0.677 / 0.751) and R19 forbids editing the SCLK claim.
- Inherited, recorded and left alone (not R2D's brief): gate L3b compare.py FAILs of R2C other than supply: top_e2e offset typ / ff85 and amp_minus_adc x 3, top_pwrup8 err_max typ / ss-40, top_stim t_1mv x 3 (10 rows, the prompt said 11), and the gate L2b amp_thd out_min_v FAIL of the R2B2 amplifier.

## 7. Deviations
- The phase name was not in the user's message; R2D was inferred (same as R2C was).
- R19 step 3 (layout attempt) was NOT carried out; reason in BLOCKED.md and section 4.2: no drawing within the corridor reaches the pass region with margin, and the budget left (about 2 h) did not cover a new cell + LVS-reference group + new feed route + DRC / LVS + re-runs. This is a judgement; the user can order the work as option B.
- The first screening sweep used `--cases alt` only; its dt values are not valid (the `alt` input is chosen from a predictor that learns across cases, so Vin differs by ~0.1 mV and one run flipped where the real test did not). It is kept as sim/r2d/sweep_screen_alt_only.tsv, labelled, not quoted. Only the three-case table counts.
- R19 text says dres_max is 0.000 typ / 0.078 ff-40; measured 0.078 typ / 0 ff-40 (both pass).
- R2C / R19 call the west bank 38 units; the model's west branch is 42 units (38 bank + 4 corridor-end units, 66.9 pF).

## 8. Open issues and risks
1. The 3 MHz supply acceptance stays FAIL (user decision A / B / C in BLOCKED.md). If B is chosen: needs a second decap size on the VDD net in mk_lvs_netlists.py (the LVS cannot tell ADC-main from analog units), a feed route that bypasses the 4 um neck at x 466-470 and the 8 um band above bias_genc, and the L = 5 um cell (four 5 x 80 um cap_nmos devices per unit; gate Metal1 covers the whole poly so gate resistance is negligible, S/D bars are left and right).
2. All ESR values are hand ESTIMATES; the model flips on one decision and is not monotonic; a measured ESR on silicon is the only real answer.
3. `dres_max_lsb` rises as ESR falls (0.499 at 3 ohm per bank): a layout that over-shoots the ESR target would fail that metric instead.
4. The worst real effect, if the model is right: at cold / 3.6 V one input level near code 2650 shifts by 1-2 LSB (dcode_max 1 typ, 2 ff-40) while all four ADCs convert at 3 MHz.

## 9. REVIEW.md items handled
R19 (to L3b, "lower the ADC-main decap series resistance towards 4 ohm ... SCLK 3 MHz"): steps 1 (reproduced), 2 (sweep, table in section 4.1 and sim/r2d/) and 4 (regression: unchanged) done; step 3 (layout) not carried out and step 5 applied: AFE/layout/BLOCKED.md written; the README / info.yaml claim and every limit untouched. No file named by R19 as protected was changed. No other open item.

## 10. Files changed and commit
Commit on rev2 (never main): 09ab930 (this report's own commit, hash added by a second small commit); files: AFE/layout/tb/r2d/{r2d_sweep.py, r2d_east_est.py}, AFE/layout/sim/r2d/*, AFE/layout/BLOCKED.md, AFE/layout/reports/R2D.md, AFE/NOTES.md (R2D findings + Results-log row), prompts check log if regenerated.
