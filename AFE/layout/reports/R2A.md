# R2A report (2026-12-04; Claude Opus 5.5 / default; branch rev2) — CHECKPOINT, simulations still running

Phase R2A of revision 2 (Decision 55d and the "before" numbers for 55b / 55c): measurements only. No cell, layout, netlist, floorplan or limit was changed.
Scripts: AFE/layout/tb/r2a/ (new). Small logs: AFE/layout/sim/r2a/. Large files (.npz, .raw): $AFE_SCRATCH/r2a = /tmp/rev2_scratch/r2a (not committed).

## 1. Summary and verdict
CHECKPOINT. Items 3 and 4 and the Monte Carlo part of item 2 are done. Items 1 and 2 (extracted-netlist simulations) are still running; see section 8.
- Decap as built: ADC-main 42 units = 66.9 pF, analog VDD 32 = 51.0 pF, vdd_dac 30 = 47.8 pF. East of the core in the 1110 um frame, 549 more units (874.6 pF) fit with nothing drawn above or below them.
- 20 pF amp_ch: FITS WITH MARGIN (ESTIMATE). The 218.75 x 309.25 um cell fits the CURRENT 4-channel slot of 222 x 336.88 um. floorplan.py check: 18 PASS, 0 FAIL.
- Monte Carlo (ESTIMATE, mismatch alone, typ, 200 chips): 4.0 % of chips have |DNL| > 1 LSB and 1.5 % have a missing code.

## 2. What was built
Nothing in the design. New measurement scripts in AFE/layout/tb/r2a/:
| file | what |
|---|---|
| r2alib.py | the extracted adc_ch wrapped by lptb.adc_env for the X2 closed-loop replay; NPAR = 2; disk stop at 1.5 GB; predictor seed from L1b |
| r2astair.py | many conversions in one transient (ideal staircase source, 250 us frames, frame 0 discarded) |
| r2a_lin.py, r2a_lin_report.py | item 2: coarse + step sweep, dense windows around the 63 boundaries of bits 6-11, evaluation |
| r2a_enob.py | item 1(a): ADC alone, coherent sine from an ideal SIN source, chunked into 16-sample transients |
| r2a_chain.py | item 1(b): electrode -> TGATE -> extracted amp_ch -> extracted adc_ch, X2 S3 / top_e2e method, amplifier noise added analytically |
| r2a_mc.py | item 2 Monte Carlo: D2 mismatch model (d2lib.Dac) |
| r2a_decap.py | item 3: decap inventory and free-area fill of the 1110 x 1110 frame |
| run_r2a.sh, run_r2a2.sh | run queues (attempt 1 / 2, section 3) |

## 3. Commands run
(final list at the end of the phase)

## 4. Results
### 4.3 Decap inventory (item 3; source AFE/layout/sim/r2a/decap.log, decap.json; GDS AFE/layout/top/dbs_afe_top.gds; LVS AFE/layout/lvs/dbs_afe_top.spice)
| rail | units | pF | um2 drawn (22.16 x 22.41 um/unit) | where |
|---|---|---|---|---|
| ADC-main VDD | 42 | 66.9 | 20,857 | 38 in the west bank (block x 153.4) + 2 at the east end of each strap corridor |
| analog VDD | 32 | 51.0 | 15,891 | 16 under the Cref plates (4 per ADC, on the analog spur) + 16 in the spare regions east of the channels |
| vdd_dac | 30 | 47.8 | 14,898 | 15 per strap corridor |
| total | 104 | 165.7 | 51,646 | |

The LVS netlist has `Xu_dcm VDD VSS m=74` (117.9 pF) and `Xu_dcd vdd_dac VSS m=30` (47.8 pF). LVS cannot tell ADC-main from analog VDD (one net VDD), so the 74 is split 42 / 32 in the drawn layout. This agrees with L3a section 7 and L3b section 8 item 6.
Unit value 1.593 pF = PDK cap_nmos_03v3, 400 um2 x 3.983 fF/um2 at 3.3 V (the supply_geom.py constant).

Free area in the 1110 x 1110 um frame of E02_A.def (DIEAREA 222000 x 222000 at 200 / um), with the core kept at x = 150. A unit counts as fitting when its 22.16 x 22.41 um box, grown by 2 um, touches no drawn shape on any drawing layer and stays 2 um inside the frame. Units sit on the as-built 24 x 24 um pitch, greedy fill, best lattice offset:
| region | units | pF | um2 | to the ADC-main strap end (block x 595), bank centroid, Manhattan | strap R, Metal5 8 / 20 um (ESTIMATE, 0.04 ohm/sq) |
|---|---|---|---|---|---|
| existing east strip x 755-905 (between / east of the IPG[3] and REC[3] risers) | 181 | 288.3 | 89,886 | 285 um | 1.42 / 0.57 ohm |
| new strip x 905-1110 | 368 | 586.2 | 182,751 | 458 um | 2.29 / 0.92 ohm |
| **east of the core, x 755-1110, one fill** | **549** | **874.6** | **272,636** | 399 um | 2.00 / 0.80 ohm |
| core pockets / west fan-out strip | 119 / 123 | - | - | - | NOT counted: 34 are empty space inside cells, the rest lie between pad fan-out and ring wires |

The planned 74 ADC-main units need 32 more (51.0 pF). That is 6 % of the east capacity, or the 32 analog-VDD units re-netted where their straps allow (R2C decides).
Strap path for R2C (decap.log): east of the ADC-main strap ends (x 595), the corridor heights carry other Metal5 at x 610-615, the analog-VDD / VSS east trunks at x 731-747 and the IPG[3] / REC[3] risers at x 766.5-768.5 / 866.5-868.5 (south corridor also x 652.8-706.4). A Metal5 ADC-main strap to the east area must therefore change layer or route around the trunks.
Never put a unit under the REC[3] / IPG[3] risers: REC is the amplifier input. The fill keeps them 2 um clear.

### 4.4 Cin 20 pF fit check (item 4; ESTIMATE, nothing changed)
| item | value | source |
|---|---|---|
| 20 pF amp_ch | 218.75 x 309.25 um (bbox 0.75,1.75 .. 219.5,311) | commit ce3560d AFE/layout/amp/amp_ch.gds (L2a rework step 2, Cin 20 pF; the prompt's "R6, lay=5" is the 15 pF 220.25 x 284.25 cell, 343eb85) |
| its slot in the CURRENT floorplan | 222.00 x 336.88 um (afe_ch 237 x 448.88 = adc_ch 104 + amp_ch 336.88 + TGATE zone 8) | AFE/layout/floorplan.json cells.afe_ch.sub.amp_ch |
| the 222 x 274 um slot of the prompt | the 8-channel floorplan (Decision 48 / R4 re-pack 2, 222 x 274.04); since Decisions 52-54 (4 channels, 1110 um rows) the slot is 336.88 um high | NOTES.md 1072, FLOW.md 98 |
| smallest slot it needs | 219.25 x 309.75 um (+0.5 um margin rule of R7) | |
| margin | width 3.25 um (1.5 %), height 27.63 um (8.2 %) | |
| candidate tiling | the current tiling, unchanged: no row taller, no re-tile, the frame widening not needed | |
| floorplan.py check (a git worktree of HEAD in $AFE_SCRATCH/fp20, removed afterwards) | `floorplan.py check --gds amp_ch=<ce3560d GDS> adc_ch=AFE/layout/adc/adc_ch.gds`: 18 PASS, 0 FAIL, incl. "PASS 5 as-built amp_ch 218.75 x 309.25 um fits its slot 222.00 x 336.88 um" | output in section 3 |
| in-slot placement | with the amp_ch top kept at slot y 433.88 (mk_afe_ch.py AT; TGATE zone 15 um), its bottom is at 124.63 um: 20.96 um above adc_ch (103.67 um) for amp_out, instead of 57 um now | mk_afe_ch.py |
| decap cost | 0 units of the proposed east area. The 36 um band it takes inside each channel slot holds 34 of the in-cell pockets of 4.3, which are not counted as decap area anyway | decap.json |
**Verdict: FITS WITH MARGIN** (geometry only).
Caveats for the user:
- the ce3560d cell predates the amp_ch antenna fix (ladder D-5, c50e3b6), so a 20 pF cell would be regenerated with mk_amp_ch.py, not reused;
- mk_afe_ch.py hard-codes the 15 pF cell's pin offsets (AMP_BOX, pin y);
- the electrical 20 pF numbers are the *_cin20 baselines (AFE/layout/baseline), not re-simulated here.

### 4.2b Monte Carlo DNL / INL (item 2; ESTIMATE; AFE/layout/sim/r2a/mc.log, mc.json)
Model: D2 (d2lib.Dac, exact charge sharing of the split 6+6 array, every unit and the bridge independent Gaussian). A_C 0.5 %*um, drawn unit 5.085 x 5.0 um -> sigma_u 0.0992 %. 200 chips, typ, seeds 1000+s.
| case | DNLmax mean / max | INLmax mean / max | chips with |DNL| > 1 LSB | chips with a missing code (DNL <= -1) |
|---|---|---|---|---|
| (a) mismatch alone | 0.514 / 1.351 LSB | 0.387 / 0.942 LSB | 4.0 % | 1.5 % |
| (b) mismatch + the as-built nominal DNL (extracted, typ) | RUNNING | | | |
Worst carry most often: 2048 (106 of 200 chips), then 1024 (39), 3072 (15), 1536 (8).

### 4.1 / 4.2 ENOB and linearity on the extracted netlists
RUNNING (section 8).

## 5. Gate output
gate.py has no R2A phase (choices L2a, L1a, L1d, L2b, L1b, L3a, L3b, L4: `python3 AFE/layout/scripts/gate.py --help`). R2A is analysis only, so no gate line exists. Not run.

## 6. Ladder decisions
none (measurement only; no limit was applied to change anything).

## 7. Deviations
- Run time. In this container two ngspice jobs each run at half the speed of one job alone: the host gives about one core of real throughput (33-frame benchmark: 2.4 s / frame alone, 4.6 s / frame with two jobs; no cgroup CPU limit, both at 100 % CPU). The prompt's full plan would take about 10 h, so N and the sweep density are reduced at ff85 / ss-40 (typ is complete). Exact values in section 4.
- Attempt 1 was stopped after its first pass (one 257-frame transient and 64-conversion chunks: too many re-runs). Attempt 2 uses 16-conversion chunks, the sine included. Attempt 1's partial logs are in $AFE_SCRATCH/r2a/*_attempt1.log; no number from it is used.
- `timeout` wraps every task (rev2 override 4). Each ngspice job is also killed by x2lib after 5400 s (90 min).
- The 222 x 274 um slot named by item 4 is the 8-channel one; the check uses the current floorplan.json (4.4).

## 8. Open issues and risks
RUNNING at the checkpoint: linearity (typ / ff85 / ss-40), ADC-alone ENOB (0.49 V and 0.45 V pk), chain ENOB, MC (b).

## 9. REVIEW.md items handled
none (no open item: all 18 items of AFE/layout/REVIEW.md are closed).

## 10. Files changed and commit
(at the end of the phase)
