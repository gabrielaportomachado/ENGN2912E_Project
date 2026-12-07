# R2C report (2026-12-07; Claude Sonnet 5.5, branch rev2)

Phase R2C of revision 2 (AFE/prompts/rev2.md; Decisions 55a / 55c): organizer frame 1110 x 1110 um, ADC-main decap >= 74 units, new top, full checks, submission files. The phase prompt was not pasted in full; I took the phase to be R2C from the COMMON block and the inherited state (see section 7). Gate L2b still FAILs on amp_thd out_min_v only (recorded, not fixed). The comparator precharge (commit 86ce77a, REVIEW R18) needed the user's OK and is approved and final: it was not touched.

## 1. Summary and verdict
Plain language:
- The chip now fits the 1110 x 1110 um frame with the same pins; DRC (with antenna), LVS, the pin check and the submission check all pass.
- The ADC-main rail has 78 decap units (124.3 pF, was 42 units = 66.9 pF), above the 74-unit target.
- The supply test at 2 MHz now passes (1.73 -> 0.15 LSB at ff-40; 0.07 LSB at typ), but at 3 MHz it still FAILS: 0.757 LSB at ff-40 and 0.682 LSB at typ, limit 0.5.
- The reason is the series resistance of the decap (an ESTIMATE, the PDK model has none): the old 42-unit bank is at about 12.5 ohm, and only a bank with about 4 ohm or less everywhere passes. More capacitance alone does not.
- Chain electrode-to-code ENOB (amplifier settled, noise added) is 6.9 / 6.8 / 7.1 bit at 450 mV: noise-limited, so the better ADC does not show; without the amplifier noise it is 7.9 / 8.0 / 8.1 bit.
- ADC-alone numbers are those of R2B3 (the extracted ADC netlist is byte-identical); the ff85 INL residual and the missing code 2559 stay as accepted.
Verdict: PARTIAL. Frame, decap count, top, files: PASS. Supply acceptance at 3 MHz: FAIL (both ff-40 and typ); needs a design change that is the user's decision (section 8).

## 2. What was built
- Frame: `top_frame.py` points at E02_A.def (1110 x 1110 um; pin rectangles identical to E02_A20.def); core stays at block x = 150 um (commit eba59f8).
- Re-tile that R2B3 missed: adc_ch 126.4 + amp_ch 309.25 + the 15 um TGATE zone did not fit the 448.88 um channel slot (found by the afe_ch LVS: the amp output wire shorted to an internal DAC node). Channel slot is now 237 x 452.88 um: `floorplan.py` parameter `ring_y` = 22 (pin ring height on the S / N sides; 4 um taken from the y-ring), `tg_h` = 12; `mk_afe_ch.py` takes the ADC vin y from adc_ch.build.json (it was a hard-coded 103.25), `mk_top.py` takes the REF riser x from amp_ch.build.json (was 121.0, the 20 pF cell has 140.0) and the corridor y values from floorplan.json. floorplan.py check: 20 PASS, 0 FAIL.
- East decap bank (mk_top.py, region A, x 620 .. 715 core coordinates): 3 columns x 12 units = 36 units on the ADC-main rail, fed by an 8 um Metal5 feeder (x 445 -> 470 -> up along x 466 .. 470 -> east above bias_genc -> Metal4 bridge under the east trunks and the IPG[3] riser -> Metal5 bus), Metal4 VSS bus tied to the east-ring VSS trunk. The vdd_dac link in the north strap corridor had to be cut and bridged on Metal4 (`YLNK0 / YLNK1`) to open the pocket. Nothing under or over sensitive amplifier nodes (check_top: macro to plates 61.0 um, ADC control wire 36.0 um, strap 36.6 um).
- Decap inventory (AFE/layout/sim/r2c/decap_r2c.json, `tb/r2c/r2c_decap.py`):

| rail | before (12/1 submission) | after (R2C) |
|---|---|---|
| ADC-main VDD | 42 units, 66.9 pF, 20,857 um2 | 78 units, 124.3 pF, 38,735 um2 |
| analog VDD | 32 units, 51.0 pF, 15,891 um2 | 32 units, 51.0 pF, 15,891 um2 |
| vdd_dac | 30 units, 47.8 pF, 14,898 um2 | 30 units, 47.8 pF, 14,898 um2 |
| total | 104 units, 165.7 pF, 51,646 um2 | 140 units, 223.0 pF, 69,525 um2 |

LVS cannot tell ADC-main from analog VDD (one net VDD): the reference has `Xu_dcm m=110` (78 + 32) and `Xu_dcd m=30` (`mk_lvs_netlists.py --decap-n 110,30`).
- East branch strap resistance (ESTIMATE, squares x 0.09 ohm/sq Metal1-4, 0.04 ohm/sq Metal5): feeder 1.42 ohm, VSS bus 0.72 ohm, column trunks 0.48 + 1.08 ohm = 2.92 ohm of wiring; MOS-channel ESR 262 ohm / 36 = 7.28 ohm (ESTIMATE, hand formula of supply_geom.py); east branch 10.20 ohm; west branch 12.49 ohm unchanged.
- Files: AFE/layout/top/dbs_afe_top.gds (+ build log), AFE/layout/lvs/dbs_afe_top.spice, gds/dbs_afe_top.gds, spice/dbs_afe_top.spice, verilog/gl/afe_dig.v (from AFE/dig/final/afe_dig.pnl.v), info.yaml (pins unchanged; block size in the comments), README.md (size, measured numbers), SPEC.md (channel 452.88, decap row). The top cell was NOT renamed.
- Supply model: `x2lib.supply()` takes an optional second main-rail branch (`Cm2`, `Rd2`) and an `Rd_dac`; defaults reproduce every earlier run byte for byte. `tb_top_supply.py` got `--sclk` (was hard-coded 3 MHz). Models: AFE/layout/sim/r2c/supply_model_r2c_{typ,ff-40}.json.

## 3. Commands run
```
git pull origin rev2; export PATH=/foss/tools/klayout:/foss/tools/bin:/foss/tools/ngspice/bin:$PATH AFE_SCRATCH=/tmp/rev2_scratch AFE_SLOTS=2
python3 AFE/layout/scripts/top_frame.py ; python3 AFE/layout/scripts/floorplan.py build --set ring_y=22 tg_h=12 ; floorplan.py check --gds amp_ch=... adc_ch=... --dig-pins ...   (20 PASS)
python3 AFE/layout/tb/r2c/r2c_decap.py                      # inventory, east-branch strap resistance, --decap-n 110,30
python3 AFE/layout/scripts/mk_lvs_netlists.py --decap-n 110,30 --dig-netlist AFE/dig/final/afe_dig.pnl.v --cin 2,70.65,70.65 ; check_lvs_netlists.py  (A / B / C PASS)
bash AFE/layout/scripts/kl.sh AFE/layout/top/mk_top.py out=AFE/layout/top/dbs_afe_top.gds frame=1     (3 s)
python3 AFE/layout/scripts/flow.py drc --gds AFE/layout/top/dbs_afe_top.gds --top dbs_afe_top --antenna       (0 violations, 135 s, 680 MB)
python3 AFE/layout/scripts/flow.py lvs ... --ref-verilog AFE/dig/final/afe_dig.pnl.v                           (MATCH, 50 s; the first call without --ref-verilog gave "NO MATCH, pin matching" = my command, not the layout)
python3 AFE/layout/scripts/check_def_pins.py $PWD/AFE/layout/top/dbs_afe_top.gds ; python3 AFE/layout/top/check_top.py
flow.py pex --gds ... --top dbs_afe_top --out $AFE_SCRATCH/flow_r2c --lvsnet ...(9 s) ; flow.py pex --top bias_genc (2 s)
tb_top_supply.py --netlist AFE/layout/sim/flow/adc_ch.pex.spice --corner ff-40|typ --model AFE/layout/sim/r2c/supply_model_r2c_<c>.json --sclk 3|2
per corner typ / ff85 / ss-40 (one serial lane, see section 7): tb_bias_startup, tb_top_pwrup8, tb_top_stim, tb_top_e2e (amp_ch + adc_ch cell PEX, bias_genc PEX of this top), tb_top_xtalk typ
R2A_OUT=AFE/layout/sim/r2c/chain R2C_APK=0.45|0.24 R2C_E2E=AFE/layout/sim/r2c/top_e2e.json python3 AFE/layout/tb/r2a/r2a_chain.py <typ|ff85|ss-40> 128 3 20s
what-if sweeps of the supply model: $AFE_SCRATCH/r2c/sweep (not committed; table in section 4.2)
cp (forced) the top GDS, LVS reference, afe_dig.pnl.v to gds/ spice/ verilog/gl/ ; python3 AFE/layout/scripts/check_submission.py (21 PASS)
```
Failed or wrong on the way: the first top LVS (NO MATCH, REC[3:0] and REF merged: two hard-coded coordinates, see section 2); two post-layout lanes run in parallel DEADLOCKED on the machine-wide ngspice slots (each test wants two slots; killed by PID, rerun serially); the first lane pointed at the full-top PEX instead of the amp_ch cell PEX the L3b method uses (all steps failed in 0 s, rerun); check_def_pins read the old gds/ copy before step 5.

## 4. Results
Corner / source for every row is in the last column (AFE/layout/sim/r2c/...). The full-chip PEX (10,936 devices, census equal to the LVS extraction, MIM correction applied) was run, but, as in L3b, the testbenches use the cell PEX netlists (amp_ch, adc_ch, bias_genc), so the top-level wiring parasitics are not in these numbers: ESTIMATE where noted.

| check | value | limit | PASS / FAIL | source log |
|---|---|---|---|---|
| frame 1110 x 1110, pins on E02_A.def | bbox 1110.000 x 1110.000, 37 pins PASS | = DEF | PASS | check_def_pins, check_submission.log |
| floorplan.py check | 20 PASS, 0 FAIL | 0 FAIL | PASS | sim/floorplan_check.log |
| top DRC with antenna | 0 violations | 0 | PASS | sim/flow/dbs_afe_top.drc.json |
| top LVS | Circuits match uniquely (110 + 30 decap) | match | PASS | sim/flow/dbs_afe_top.lvs.json |
| check_top | macro to plates 61.0 um, control wire 36.01 um, strap 36.62 um, bias_genc 21.03 um, 140 decap instances | >= 20 / 20 / 5 / 20 | PASS | top/check_top.json |
| ADC-main decap | 78 units = 124.3 pF (38,735 um2) | >= 74 units = 117.9 pF | PASS | sim/r2c/decap_r2c.json |
| supply ff-40 3.6 V, SCLK 3 MHz, as built | dt_max 0.757 LSB (code change 2, main droop 10.22 mV) | <= 0.5 | **FAIL** | sim/r2c/supply_ff-40_sclk3/run.out |
| supply ff-40 3.6 V, SCLK 2 MHz, as built | dt_max 0.147 LSB (droop 9.34 mV) | <= 0.5 | PASS | sim/r2c/supply_ff-40_sclk2/run.out |
| supply typ, SCLK 3 MHz, as built | dt_max 0.682 LSB (main droop 4.70 mV) | <= 0.5 | **FAIL** | sim/r2c/supply_typ_sclk3/run.out |
| supply typ, SCLK 2 MHz, as built | dt_max 0.073 LSB | <= 0.5 | PASS | sim/r2c/supply_typ_sclk2/run.out |
| bias_startup t90 (8 ch) typ / ff85 / ss-40 | 3.71 / 1.005 / 3618.5 ms (identical to L3b: the bias cell is unchanged); the other bias_startup rows were not evaluated by compare.py | <= 4500 | PASS | sim/r2c/post/bias_startup_*/run.out |
| top_pwrup8 err_max typ / ff85 / ss-40 | 10.29 / 8.76 / 14.81 mV | <= 10 | FAIL / PASS / FAIL | sim/r2c/post/top_pwrup8_*/run.out |
| top_pwrup8 vrs_dip typ / ff85 / ss-40 | 54.5 / 51.0 / 1585 mV | soft, <= 30 above the 4-ch baseline | WARN / WARN / WARN (soft limit) | same |
| top_stim out_dev typ / ff85 / ss-40 | 2.96 / 3.76 / 1.19 mV; final 1.653 / 1.653 / 1.651 V | <= 50 mV; 1.6-1.7 V | PASS | sim/r2c/post/top_stim_*/run.out |
| top_stim t_1mv typ / ff85 / ss-40 | 5.23 / 5.19 / 4.87 s | <= 4.5 | FAIL (L3b 5.65 / 5.60 / 5.50) | same |
| top_e2e offset typ / ff85 / ss-40 | -14.06 / -17.73 / -11.05 LSB (baseline -30.27 / -40.30 / -21.98; change +16.2 / +22.6 / +10.9) | change <= 15 | FAIL / FAIL / PASS: a pure code shift towards zero (same as R2B3 section 8; limit not changed) | sim/r2c/post/top_e2e_*/run.out; baseline/top_e2e.json |
| top_e2e inl_lo | 0.651 / 1.260 / 0.490 LSB | <= 1.0 / 3.1 / 1.0 | PASS (L3b 1.05 / 1.95 / 1.07) | same |
| top_e2e amp_minus_adc | 0.72 / 0.83 / 0.52 LSB | <= 0.5 | FAIL (L3b 0.88 / 1.94 / 1.27) | same |
| top_e2e gain (sine) | 59.80 / 59.65 / 59.80 dB | 59-61 / 58.8-61 | PASS | same |
| top_xtalk victim_conv typ | 0.0038 LSB = 3.1 uV (kick 417 mV) | <= 0.5 | PASS (L3b 0.012) | sim/r2c/post/top_xtalk_typ/run.out |
| submission files | check_submission 21 PASS, 0 FAIL | PASS | PASS | sim/check_submission.log |

### 4.1 Before (12/1 submission = R2A as built / L3b) and after (R2C)
| quantity | before | after | source |
|---|---|---|---|
| ADC-alone ENOB raw, 0.45 V pk, typ / ff85 / ss-40 | 9.00 / 8.15 / 9.14 | 9.27 (N 256) / 8.44 / 9.69 (N 128) | R2A.md 4.1; R2B3.md 4.3 (netlist byte-identical, NOT re-run, sha1 of adc_ch.pex.spice e072d83...) |
| ADC-alone ENOB raw, 0.24 V pk | not run in R2A | 8.57 / 8.62 / 8.59 | R2B3.md 4.3 |
| INL below 2.05 V (dense window method), typ / ff85 / ss-40 | 1.33 / 2.44 / 1.27 LSB | 0.87 / 3.05 / 0.63 LSB; ff85 also 1.0154 LSB by the coarse L1b metric against its standing 3.1 LSB allowance (quote both) | R2A.md 4.2, R2B3.md 4.2 |
| max abs DNL in the carry windows, typ / ff85 / ss-40 | 1.00 / 1.25 / 1.00 LSB | 0.58 / 1.00 (the missing code 2559) / 1.00 (3072, above 2.05 V) | R2A.md 4.2; sim/r2b3/drv_PEXfinal_*.log (computed from the window lines) |
| local step at 64-carries, max, typ / ff85 / ss-40 | 2.00 / 2.25 / 2.06 LSB | 0.31 / 0.67 / 0.36 LSB (ff85 at 512 / 768 / 1024 / 2560) | R2B3.md 4.1 |
| T jump at 64-carries, max | 2.82 / 3.11 / 2.57 | 0.08 / 0.34 / 0.25 | same |
| missing codes in the windows | 52 / 65 / 40 | 0 / 1 (2559, 2.063 V) / 0 | same |
| code offset (end to end, top_e2e) | -32.4 / -42.6 / -23.7 LSB | -14.1 / -17.7 / -11.0 LSB | L3b top_e2e.json; sim/r2c/post |
| supply dt_max ff-40, SCLK 3 MHz | 0.773 LSB | 0.757 LSB (FAIL) | sim/post/top_supply_ff-40.log at c667d1e; sim/r2c |
| supply dt_max ff-40, SCLK 2 MHz | 1.731 LSB | 0.147 LSB | sim/post/supply_sclk2/top_supply_ff-40.log; sim/r2c |
| supply dt_max typ, SCLK 3 / 2 MHz | 0.053 / n.a. | 0.682 (FAIL) / 0.073 | R2B3.md (L3b value); sim/r2c |
| decap pF / um2 per rail | ADC-main 66.9 / 20,857; analog 51.0 / 15,891; vdd_dac 47.8 / 14,898 | 124.3 / 38,735; 51.0 / 15,891; 47.8 / 14,898 | R2A.md 4.3; decap_r2c.json |
| amplifier input noise 0.5-300 Hz (extracted amp, schematic Decision-8 figure), typ / ff85 / ss-40 | 1.902 / 2.153 / 1.742 uV | 1.675 / 1.856 / 1.546 uV | R2B2.md |
| Cin | 15 pF | 20 pF | R2B2.md (A), LVS reference --cin 2,70.65,70.65 |

### 4.2 Why the 3 MHz supply check fails (what-if sweeps of the same model, ff-40, SCLK 3 MHz; not committed, scratch $AFE_SCRATCH/r2c/sweep)
The failing trial is a discrete decision flip (the 'alt' trial), so dt jumps between about 0.15 and 0.76 LSB; it appears when the main-rail droop at the decision instant exceeds about 8.7 mV (cliff).
| main rail model (ESR values are ESTIMATES) | dt_max | droop |
|---|---|---|
| as built: west 42 u (12.49 ohm) + east 36 u (10.20 ohm) | 0.757 | 10.22 mV |
| as built, east branch ESR set to 4 / 2 ohm (west unchanged) | 0.757 / 0.756 | 8.3 mV |
| west 42 u (12.49 ohm) + east 72 u, 115 pF, at 4 ohm / 6 ohm | 0.148 / 0.758 | 7.55 / 8.30 mV |
| both banks at 3 ohm / 4 ohm (124 pF) | 0.147 / 0.147 | 8.1 / 8.3 mV |
| same two cases at typ: west 12.49 + east 72 u at 4 ohm / both banks at 4 ohm | 0.682 / 0.079 | 3.74 / 3.87 mV |
Reading: capacitance alone does not fix it; every unit on the ADC-main rail has to sit behind about 4 ohm or less (wiring plus MOS-channel ESR). With the east branch wiring alone at 2.9 ohm (72 units: 3.7 ohm) and the old west bank behind 12.5 ohm, it cannot.

### 4.3 Chain ENOB, electrode -> TGATE -> extracted amp_ch -> extracted adc_ch (N = 128, M = 3, SCLK 2 MHz; amplifier settled: 20 s pre-run with the sine on + .ic handoff, then 1 ms; amplifier noise added analytically, ESTIMATE; electrode amplitude from the new top_e2e gain)
| corner | A at the ADC input | ENOB raw without / with amp noise | FS(usable 0.5 V) without / with | SFDR (no noise) / largest spur | bin 1 (codes) | source |
|---|---|---|---|---|---|---|
| typ | 450 mV (445.2 pk measured) | 7.88 / 6.91 | 8.05 / 7.08 | 49.9 dB, bin 6 (HD2 -49.9 dBc) | -74.0 dBc | sim/r2c/chain/chain_typ_N128_settled_450mV.log |
| ff85 | 450 mV | 7.97 / 6.82 | 8.11 / 6.96 | 50.4 dB, bin 6 | -73.7 dBc | chain_ff85_N128_settled_450mV.log |
| ss-40 | 450 mV | 8.12 / 7.08 | 8.31 / 7.26 | 52.4 dB, bin 6 | -66.9 dBc | chain_ss-40_N128_settled_450mV.log |
| typ | 240 mV | 8.55 / 6.20 | 9.62 / 7.27 | 64.3 dB, bin 6 | -68.4 dBc | chain_typ_N128_settled_240mV.log |
| ff85 | 240 mV | 8.07 / 6.04 | 9.12 / 7.08 | 53.2 dB, bin 6 | -71.7 dBc | chain_ff85_N128_settled_240mV.log |
| ss-40 | 240 mV | 8.37 / 6.32 | 9.46 / 7.41 | 58.3 dB, **bin 1** | -58.3 dBc | chain_ss-40_N128_settled_240mV.log |
- Bin 1 is not the largest spur in five of six records. In the ss-40 240 mV record bin 1 IS the largest spur (-58.3 dBc; the amplifier output alone has -59.1 dBc at bin 1): the amplifier is still drifting there, so that number (8.37 / 6.32) is drift-limited and must not be quoted as a converter result.
- R2A (before, N 128, settled, with amplifier noise, 450 mV): 6.88 / 6.76 / 7.10 bit. After: 6.91 / 6.82 / 7.08. The chain is noise-limited (about 43 dB); the ADC gain of R2B3 shows only in the no-noise column and in the ADC-alone numbers.
- ADC alone N = 256 at every corner was not repeated (the extracted netlist is the one R2B3 measured; typ was N = 256, ff85 / ss-40 N = 128 there).

## 5. Gate output
Commands: `python3 AFE/layout/scripts/gate.py L3a|L3b|L4 --gds AFE/layout/top/dbs_afe_top.gds` (reports of this phase in AFE/layout/sim/flow; the 12/1 L3b results in AFE/layout/sim/post were replaced by the R2C results of section 4, backup of the old files in $AFE_SCRATCH/r2c/sim_post_backup, the 12/1 values stay in git on main).
```
GATE L3a: PASS  (0 FAIL)
  DRC dbs_afe_top: 0 violations (antenna, variant D); LVS: Circuits match uniquely; decap in the LVS top: ADC-main (VDD) 110 units = 175.2 pF >= 115, ADC-DAC 30 units = 47.8 pF >= 47.5;
  compare.py --phase L3a: PASS (9 PASS, 0 WARN, 0 FAIL); floorplan.py check: 19 PASS, 0 FAIL
GATE L3b: FAIL  (1 FAIL)
  PEX of the current GDS: census equals the LVS extraction, MIM correction applied, no unknown model: PASS
  FAIL  compare.py --phase L3b: FAIL (50 PASS, 3 WARN, 12 FAIL, 0 missing)   (the 12 FAIL lines are section 4: top_e2e offset typ / ff85 and amp_minus_adc x 3, top_supply dt_max typ and ff-40 at 3 MHz, top_pwrup8 err_max typ and ss-40, top_stim t_1mv x 3; the 3 WARN are the vrs_dip lines)
GATE L4: FAIL  (3 FAIL)
  check_submission.py: PASS (21 PASS, 0 PENDING, 0 FAIL); the 3 FAIL lines are the missing L4 report AFE/layout/reports/L4.md, "## L4 findings" and the L4 Results-log row (L4 is not a phase of R2C)
```
Same count of FAIL as the 12/1 L3b run (12), different set. Gone: top_e2e inl_lo (typ, ss-40) and top_pwrup8 err_max at ff85. New: top_e2e offset typ / ff85 (the pure code shift of R2B3, improvement) and top_supply typ at 3 MHz (0.682). Still failing and better: top_e2e amp_minus_adc x 3 (0.88 / 1.94 / 1.27 -> 0.72 / 0.83 / 0.52), top_pwrup8 err_max typ / ss-40 (31.2 / 20.5 -> 10.3 / 14.8 mV), top_stim t_1mv x 3 (5.65 / 5.60 / 5.50 -> 5.23 / 5.19 / 4.87 s); top_supply ff-40 at 3 MHz 0.773 (L3b; 0.701 after R2B3) -> 0.757. WARN: AFE/layout/.ptmp (an empty `info` directory of 2026-12-05) is older than this phase.

## 6. Ladder decisions
None. No ACCEPT.md ladder entry was applied; no limit was changed.

## 7. Deviations
- The phase block of rev2.md was not pasted; R2C was inferred from the COMMON block and the inherited state. If the intended phase differs, the commits eba59f8 .. here are still on branch rev2 only.
- **R2B3's "channel total 448.88 fixed" was wrong.** adc_ch 126.4 + amp_ch 309.25 + the 15 um TGATE zone needs more than 448.88 um. The slot is 452.88 um (4 um from the y-ring: ring_y 22, north corridor 1076 .. 1088, south 22 .. 34; pin tracks unaffected). SPEC.md and floorplan.json now say 452.88; the floorplan, amp_ch and adc_ch cells are unchanged.
- The supply acceptance (dt_max <= 0.5 at 2 AND 3 MHz) is not met at 3 MHz. I did not re-draw the west bank or the pocket feeder to push it through: the passing cases need every unit behind about 4 ohm, which is a floorplan change (section 8), and the MOS ESR is only an ESTIMATE.
- The L3b-set tests ran serially in one lane (two parallel lanes deadlock on the slots, section 3) and use the cell PEX netlists as in L3b; the full-top PEX is produced and census-checked but not simulated.
- ADC-alone ENOB / INL / DNL / steps were not re-simulated: the extracted adc_ch (and amp_ch) netlists are unchanged since R2B3 (git: last change 86ce77a / 5123596), so the R2B3 numbers are the R2C numbers; only the chain runs and the L3b-set were new work.
- README: size lines and the ADC numbers of test 5 updated; the README / SPEC wording about the code offset ("code 2018" in test 2, SPEC offset text) is left to the user (R2B3 open item), my proposed value is about code 2034 at typ.
- afe_ch cell alone (not the top) shows 3 antenna flags (ANT.16 x3); the top with antenna is 0. Not investigated.

## 8. Open issues and risks
1. **Supply at 3 MHz FAILs in the model, ff-40 (0.757) and typ (0.682); 2 MHz PASSes.** Options for the user, all ESTIMATE-based: (a) state SCLK <= 2 MHz in the README and SPEC instead of 3 MHz (a host rule; both 2 MHz runs pass; the user decides, I did not change the 3 MHz statement); (b) put every ADC-main unit behind about 4 ohm or less: re-net the 38-unit west bank onto a short, wide feeder, or use decap cells with a shorter channel length (more, narrower fingers; ESR falls with L squared; needs an LVS reference change in mk_lvs_netlists.py and a new DRC / LVS cycle), plus the east bank; (c) measure the real ESR on the first silicon. Adding east units alone cannot work: at typ the 72-unit east bank behind the old west bank is as bad (0.682).
2. The adding of capacitance is not monotonic in this model (typ went from 0.007 to 0.682 when the east branch was added): the second RC branch rings against the pad inductance. Treat the model as a sensitivity indicator, not as a prediction; the user's call whether 3 MHz needs more than option (a).
3. Power-up (top_pwrup8) at ss-40: err_max 14.8 mV and vrs_dip 1585 mV (L3b 20.5 mV / 72 mV). A diagnostic run of the pre-R2B2 amplifier PEX (git e241753) with the new bias_genc reproduces the L3b numbers exactly (20.49 mV, 72.33 mV, log in $AFE_SCRATCH/r2c/diag), so the change comes from the R2B2 amplifier (Cin 20 pF), not from the R2C layout. err_max at typ (10.29 mV) and ss-40 FAIL the 10 mV limit, ff85 passes; top_stim t_1mv (5.2 s, limit 4.5) and top_e2e amp_minus_adc (0.5-0.8 LSB, limit 0.5) FAIL as in L3b (both improved). Not fixed (not R2C scope; amp_thd out_min_v of L2b also stays).
4. Precharge and INL (R2B3.md section 8): the extracted top_e2e `inl_lo` is 0.65 / 1.26 / 0.49 LSB (L3b 1.05 / 1.95 / 1.07), so on the extracted path the INL got better, not worse. The schematic `inl_lo_lsb` of the comparator baselines (typ 0.12 -> 0.85, ss-40 0.16 -> 1.44, ss125 0.13 -> 1.45, ff-40 0.28 -> 1.22, ff85 1.57 -> 1.35) was not re-measured and stays labelled as the R2B3 figures.
5. ff85 INL below 2.05 V: 3.05 LSB (dense window method) against the Decision 55b/f target of 1.0, and 1.0154 LSB by the coarse L1b metric against the standing 3.1 LSB allowance. Quote both, never one alone. Local step 0.57-0.67 LSB at 512 / 768 / 1024 / 2560 and the missing code 2559 (2.063 V) are the accepted ff85 residuals.
6. Chain ENOB: the chain is limited by the amplifier noise (about 43 dB); the ss-40 240 mV record is drift-limited (bin 1 largest spur). The ADC-alone ENOB at N = 256 for ff85 / ss-40 was not repeated.
7. Memory note for the user: the comparator change (commit 86ce77a) needed their OK and is approved (REVIEW R18); R2C did not touch it.
8. No gate was edited; gate.py L3a / L3b / L4 verdicts are in section 5.

## 9. REVIEW.md items handled
R18 (comparator precharge, approved): not touched; the R2B3 section 8 items for R2C are handled above (code offset statement: values reported and README / SPEC wording left to the user; INL label: item 4 of section 8). No other open item.

## 10. Files changed and commit
- Commits on rev2 (not pushed to main): eba59f8 (frame), 5c1e9e0 (re-tile, east bank, checkpoint), 99202cd (final top, DRC / LVS / pins, supply model keys), 88fc91a (submission files, SPEC, info.yaml, post-layout runs), and the final commit of this report (hash added in the closing message).
- Scripts: AFE/layout/scripts/{top_frame.py, check_def_pins.py, floorplan.py}, AFE/layout/top/{mk_top.py, mk_afe_ch.py, check_top.py}, AFE/layout/tb/{tb_top_supply.py, r2c/r2c_decap.py, r2a/r2a_chain.py}, AFE/adc/scripts/{x2lib.py, x2_s4.py}.
- Results: AFE/layout/sim/r2c/{decap_r2c.json, supply_model_r2c_*.json, supply_*_sclk*/, post/, chain/, top_e2e.json}, AFE/layout/sim/flow/dbs_afe_top.*.
- Submission: gds/dbs_afe_top.gds, spice/dbs_afe_top.spice, verilog/gl/afe_dig.v, info.yaml, README.md.
