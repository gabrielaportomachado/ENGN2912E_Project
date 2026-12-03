# L3b report (2026-12-03; Claude Opus 5.5 / default; branch l3b-postlayout)

Phase L3b, post-layout system checks of the SUBMITTED top (chip submitted 2026-12-01). VERIFICATION ONLY: the as-built layout is measured and reported; nothing here changes the tapeout, no layout or ladder fix was applied (user override B: where a ladder applies, its step is named, not done). Prompt: AFE/prompts/layout_run.md "L3b" + the user's overrides A-H + the added T_ACQ diagnostic.

## 1. Summary and verdict
Checked on the extracted layout (top + cell PEX): full-chip PEX, bias start-up, 4-channel power-up, stimulation park, end-to-end electrode->code, crosstalk, supply noise, bias-line / pad-wire coupling.
PASS: full-chip PEX (census = LVS, 9 s, no ladder P-1); bias start-up (all 3 corners); stimulation park (rec / out deviation 0 / <= 11.8 mV); crosstalk 0.012 LSB (limit 0.5); supply at typ (residue 0.104 LSB, limit 0.5); end-to-end gain 59.6-59.8 dB, offset shift <= 2.2 LSB.
FAIL: power-up error 1 s after RST_AMP 31 / 19 / 20 mV (limit 10; from amp_ch itself, as in L2b); recovery after stimulation 5.5-5.6 s (limit 4.5); end-to-end INL 1.05 / 1.07 LSB at typ / ss-40 (limit 1.0); amp->ADC difference 0.88 / 1.94 / 1.27 LSB (limit 0.5) = 0.7-1.6 uV at the electrode, NOT settling (does not shrink with 2x / 4x T_ACQ); supply at ff -40 C 3.6 V with the decap AS DRAWN: transition shift 0.77 LSB, 2-code changes (limit 0.5; with the planned 74 decap units 0.02 LSB); bias lines couple 75-82 fF to their neighbours in the east ring (> 10 fF rule).
Meaning for the real chip: it should work as designed; every FAIL is a small degradation the host rules or the bench can absorb (offsets inside the +-300 LSB rule, wait ~6 s after stimulation, ~1-2 LSB extra code error = below the 1.9 uV amplifier noise; at cold / 3.6 V occasional 1-2 LSB supply-induced code errors while all 4 ADCs convert). Bench list: section 8.
Gate: `gate.py L3b` FAIL (compare.py FAILs above; expected for a report-only run); `compare.py --phase L3b` FAIL (50 PASS, 3 WARN, 12 FAIL); every DRC / LVS / PEX check of the gate PASSES.

## 2. What was built
Nothing was drawn. Inputs: AFE/layout/top/dbs_afe_top.gds (sha1 5d6c96f7becd6022d6213c5b53aa32edb3cbb381 = gds/dbs_afe_top.gds, 905 x 1110 um block, core at x = 150 um, pins on Metal2 at the DEF rectangles; DRC with antenna 0 / LVS match reports of 2026-12-01 on this sha1), A = AFE/layout/sim/flow/amp_ch.pex.spice, D = adc_ch.pex.spice (L2b / L1b, unchanged cells).
Made in this phase:
| item | result | file |
|---|---|---|
| full-chip PEX (Magic, c mode, MIM correction) | 10,888 devices = LVS extraction (cap_mim 573, cap_nmos 104, rm3 1, nfet/pfet 05v0 4625 / 4635, 03v3 368 / 412, nvt 4, ppolyf_u_1k 166); 43,412 C = 34.8 pF; 9 s, 116 MB; netlist 3.1 MB kept in scratch | AFE/layout/sim/flow/dbs_afe_top.pex.{json,log}, AFE/layout/sim/post/l3b_coupling/top_pex_census.json |
| bias_genc PEX (from the top GDS) | 155 devices = LVS, MIM correction 13.5 fF on vrs | AFE/layout/sim/flow/bias_genc.pex.{spice,json,log} = B |
| hierarchical extraction with net names (for the coupling of unlabelled internal nets; the flat PEX keeps only top labels) | 4.3 MB netlist in scratch | AFE/layout/sim/post/l3b_coupling/hier_extract.{tcl,log} |
| supply model from the layout geometry (ladder P-1 rule: squares x 0.09 / 0.04 ohm/sq) | as-built: Rp 1.369 ohm, Lp 2 nH, Cm 66.9 pF (42 units as drawn), Cd 47.8 pF, Rs 10.0 ohm (rm3 extracted), Rd 12.5 ohm; L3b-block formula: Rp 0.25, Cm 117.9 pF (74 units), Rd 5.6 ohm | AFE/layout/sim/post/supply_geom.py, supply_geom.json, supply_model*.json |
| coupling analysis | bias lines, pad wires, amp_out vs digital / control / each other | AFE/layout/sim/post/l3b_coupling/*.json, coupling.py, pairs.py, digcouple.py |
| post-layout runs | bias_startup, top_pwrup8, top_stim, top_e2e (3 corners), top_xtalk (typ), top_supply (typ, ff-40) | AFE/layout/sim/post/<check>.json + logs |

## 3. Commands run
```
git pull; git switch -c l3b-postlayout; export AFE_SCRATCH=/tmp/l3b_scratch AFE_SLOTS=2
timeout -k 60 7200 python3 AFE/layout/scripts/flow.py pex --gds AFE/layout/top/dbs_afe_top.gds --top dbs_afe_top --out $AFE_SCRATCH/flow --lvsnet AFE/layout/sim/flow/dbs_afe_top.lvs.spice   (9 s)
python3 AFE/layout/scripts/flow.py pex --gds AFE/layout/top/dbs_afe_top.gds --top bias_genc                                         (2 s)
bash AFE/layout/scripts/slot.sh magic -dnull -noconsole -rcfile <gf180mcuD.magicrc> AFE/layout/sim/post/l3b_coupling/hier_extract.tcl   (hierarchical, ext2spice hierarchy off; 48 extraction feedback entries in MIM sub-cells cc2 / cf2 / ct / cin2 / cf1p: evidence run only)
python3 AFE/layout/sim/post/supply_geom.py
for c in typ ff85 ss-40: (each corner under timeout 5400)
  python3 AFE/layout/tb/tb_bias_startup.py --netlist $B --corner $c
  python3 AFE/layout/tb/tb_top_pwrup8.py --netlist $A --bias $B --corner $c
  python3 AFE/layout/tb/tb_top_stim.py --netlist $A --corner $c
  python3 AFE/layout/tb/tb_top_e2e.py --netlist $A --adc $D --corner $c
python3 AFE/layout/tb/tb_top_xtalk.py --netlist $A --adc $D --corner typ
python3 AFE/layout/tb/tb_top_pwrup8.py --netlist $A --bias schematic --corner typ --out $AFE_SCRATCH/diag_pwrup/ampPEX_biasSCH     (diagnostic)
python3 AFE/layout/tb/tb_top_pwrup8.py --netlist schematic --bias $B --corner typ --out $AFE_SCRATCH/diag_pwrup/ampSCH_biasPEX     (diagnostic)
python3 AFE/layout/tb/tb_top_supply.py --netlist $D --corner typ --model AFE/layout/sim/post/supply_model.json
python3 AFE/layout/tb/tb_top_supply.py --netlist $D --corner ff-40 --model AFE/layout/sim/post/supply_model_ff-40.json
python3 AFE/layout/tb/tb_top_supply.py --netlist $D --corner typ|ff-40 --model AFE/layout/sim/post/supply_model_l3b_formula[_ff-40].json --out AFE/layout/sim/post/supply_l3b_formula
T_ACQ diagnostic (scratch copies, committed testbench untouched): $AFE_SCRATCH/tacq/{x2_s1_tacq.py, tb_e2e_tacq.py} = x2_s1.py / tb_top_e2e.py with the frame spacing TFR from X2_TFR;
  X2_TFR=493.35e-6 (2x) and 980.05e-6 (4x) python3 $AFE_SCRATCH/tacq/tb_e2e_tacq.py --netlist $A --adc $D --corner typ|ff85 --out $AFE_SCRATCH/tacq/out_x2|x4
SCLK 2 MHz side run (follow-up): python3 $AFE_SCRATCH/sclk2/tb_supply_sclk2.py (= tb_top_supply.py with SCLK '2' instead of '3' in the x2_s4.py call; copy in sim/post/supply_sclk2/) --netlist $D --corner ff-40 --model AFE/layout/sim/post/supply_model_ff-40.json --out $AFE_SCRATCH/sclk2/out   (5 min)
python3 AFE/layout/tb/compare.py --phase L3b ; python3 AFE/layout/scripts/gate.py L3b
```
Wall-clock: 00:33 - 02:50 (2 h 17 min of the 5 h box; T_ACQ diagnostic 48 min of it). Process notes: x2lib.py has its own 3-slot limiter and writes raw files to AFE/adc/sim/.ptmp; for the run that git-ignored directory was a symlink to $AFE_SCRATCH/x2ptmp and one of its three slots was held by a placeholder process (so at most 2 ngspice ran); both restored at the end. One mistake: a PID lookup by name matched my own shell and killed it together with the waiting (not yet started) supply queue; nothing else was touched, the queue was re-launched; afterwards only saved PIDs were used.

## 4. Results
Post-layout vs limits (AFE/layout/accept_limits.json; compare.py output AFE/layout/sim/post/compare_L3b.md). Corners typ / ff85 / ss-40 unless stated.
| check | value | limit | verdict | source log |
|---|---|---|---|---|
| full-chip PEX census | 10,888 devices = LVS extraction, MIM fix applied, no unknown model | equal | PASS | AFE/layout/sim/flow/dbs_afe_top.pex.json |
| bias_startup t90 (n = 8 load) | 3.71 / 1.00 / 3618 ms | <= 4500 ms | PASS | sim/post/bias_startup_*.log |
| bias_startup vcm / vrs / i_sink vs baseline | dvcm <= 0.21 mV, dvrs <= 0.28 mV, i_sink 1.005 / 0.999 / 1.016 x | 5 mV / 30 mV / 0.9-1.1 x | PASS | same |
| top_pwrup8 err_max (1 s after common RST_AMP) | 31.2 / 18.9 / 20.5 mV | <= 10 mV | FAIL | sim/post/top_pwrup8_*.log |
| top_pwrup8 vrs_dip | 70.9 / 67.2 / 72.3 mV (baseline 7.4 / 7.1 / 7.6) | +30 mV (soft) | WARN | same |
| diagnostic: amp PEX + schematic bias / schematic amp + bias PEX (typ) | err 31.4 / 0.72 mV, vrs dip 71.0 / 7.4 mV | - | cause = amp_ch | $AFE_SCRATCH/diag_pwrup (numbers copied here) |
| top_stim rec_dev / out_dev (with leak) | 0 / <= 11.8 mV | 5 / 50 mV | PASS | sim/post/top_stim_*.log |
| top_stim final_v | 1.656 / 1.656 / 1.653 V | 1.6-1.7 V | PASS | same |
| top_stim t_1mv (recovery after stimulation) | 5.65 / 5.60 / 5.50 s | <= 4.5 s | FAIL | same |
| top_e2e offset shift | -32.4 / -42.6 / -23.7 LSB (baseline -30.3 / -40.4 / -22.0) | +-15 LSB | PASS | sim/post/top_e2e_*.log |
| top_e2e inl_lo (below 2.05 V) | 1.05 / 1.95 / 1.07 LSB | 1.0 / 3.1 / 1.0 | FAIL typ, ss-40; PASS ff85 | same |
| top_e2e amp_minus_adc | 0.88 / 1.94 / 1.27 LSB = 0.73 / 1.63 / 1.05 uV at the electrode (baseline 0.07 / 0.08 / 0.05) | <= 0.5 LSB | FAIL | same |
| top_e2e gain_sine_code | 59.76 / 59.62 / 59.76 dB | 59-61 (ff85 58.8-61) | PASS | same |
| top_e2e unresolved | 0 | 0 | PASS | same |
| top_e2e kick on amp output at resume (report) | 559 / 568 / 581 mV (pre-layout 444 / 448 / 493) | report | - | same |
| top_xtalk victim_conv (typ) | 0.012 LSB = 9.7 uV at the ADC input (victim peak 15.6 mV right after the kick, kick 538 mV, 1 victim code toggle = report) | <= 0.5 LSB | PASS | sim/post/top_xtalk_typ.log |
| top_supply as-built, typ | dres 0.104, dt 0.053 LSB, dcode 1, droop main 6.2 / DAC 0.03 mV, failed 0 | 0.5 / 0.5 LSB | PASS | sim/post/top_supply_typ.log |
| top_supply as-built, ff-40 3.6 V | dt 0.773 LSB (case fs; 0.048 mid, 0.481 alt), dres 0.127, dcode 2, droop main 13.1 / DAC 0.07 mV (pre-layout: dt 0.04, dres 0.559, droop 6.8 mV), failed 0 | dres 0.8 (soft 0.5), dt 0.5 | FAIL (dt) | sim/post/top_supply_ff-40.log |
| top_supply L3b-block formula (74 units, Rp 0.25, Rd 5.6), typ / ff-40 | typ: dres 0.069, dt 0.005, dcode 0, droop 4.4 mV; ff-40: dres 0.533, dt 0.023, dcode 1, droop main 10.5 / DAC 0.70 mV | same | PASS typ; ff-40 PASS hard 0.8, WARN soft 0.5 | sim/post/supply_l3b_formula/ |
| top_supply WHAT-IF ladder S-2 (two bond wires: Lp 1 nH, bond 0.125 ohm; rest as built), ff-40 | dt 0.767, dres 0.234 LSB, dcode 2, droop main 10.2 mV | dt 0.5 | FAIL (S-2 would not fix it) | sim/post/supply_whatif_S2/top_supply_ff-40.log |
| bias-line coupling, top-level wiring only (top minus 4 x amp_ch minus bias_genc) | vbn-vcm 79.3, vcm-vg1 79.9, vg1-vcmo 80.4, vcmo-vg2 81.3, vg2-vrs 82.0, vrs-REF 75.2 fF; every non-adjacent pair <= 3.5 fF | 10 fF (L3b step 4) | FAIL (ladder X-1 trigger) | sim/post/l3b_coupling/bias_coupling.json |
| bias lines / pad wires / amp_out to SPI pins and the macro | 0.000 fF (all 13 pad nets, 6 bias lines, 4 amp_out) | report | - | l3b_coupling/dig_coupling.json |
| bias lines to the switching control lines, top wiring | <= 1.2 fF per line (the rest, up to 12.8 fF per channel, is inside amp_ch = in the cell PEX) | report | - | l3b_coupling/ctl_coupling.json |
| pad-wire coupling, south fan-out | REC[2]-IPG[2] 18.8, REC[2]-E[2] 14.7, E[3]-IPG[2] 23.6, REC[3]-IPG[3] 14.7 fF; north channels <= 3.7 fF | report | - | l3b_coupling/pad_coupling.json |

T_ACQ diagnostic (user request; top_e2e amp_minus_adc, below 2.05 V; T_ACQ = frame spacing - 6.65 us, nominal 243.35 us at 4 kS/s):
| corner | T_ACQ | frame rate | amp_minus_adc max | T(amp->ADC) - T(ADC alone), min .. max (spread) | at the electrode |
|---|---|---|---|---|---|
| typ | 1x 243 us | 4.0 kS/s | 0.882 LSB | -0.747 .. +0.877 (1.62) | 0.73 uV |
| typ | 2x 487 us | 2.03 kS/s | 0.934 LSB | -0.598 .. +1.031 (1.63) | 0.77 uV |
| typ | 4x 973 us | 1.02 kS/s | 1.116 LSB | -0.655 .. +1.109 (1.76) | 0.92 uV |
| ff85 | 1x | 4.0 kS/s | 1.940 LSB | -2.182 .. +0.739 (2.92) | 1.63 uV |
| ff85 | 2x | 2.03 kS/s | 1.912 LSB | -2.360 .. +0.324 (2.68) | 1.61 uV |
| ff85 | 4x | 1.02 kS/s | 2.295 LSB | -2.590 .. +0.364 (2.95) | 1.93 uV |
Electrode referral: 1 LSB = 3.3 V / 4096 = 805.7 uV at the ADC input, divided by the end-to-end gain from the codes (972.9 V/V typ, 956.8 V/V ff85, 973.2 V/V ss-40): 0.828 / 0.842 / 0.828 uV per LSB.
Verdict: the error does NOT shrink with T_ACQ (typ 0.88 -> 0.93 -> 1.12 LSB, ff85 1.94 -> 1.91 -> 2.30 LSB for 1x / 2x / 4x; it even grows slightly, and the resume kick grows with the hold time, 559 -> 627 mV at typ): it is NOT settling of the amplifier into the ADC but a fixed, input-dependent charge-sharing error at the resume (the TGATE closes on the floating DAC bottoms; the kick is 25-30 % larger post-layout, and the residual it leaves is set by charge, not by time). amp_minus_adc stays FAIL against 0.5 LSB; a lower sample rate does NOT fix it, so there is no sample-rate bench rule (the error is 0.7-1.9 uV at the electrode, below the 1.9 uV rms amplifier noise of the 0.5-300 Hz band). Time: 48 min wall (box 45 min; the 4x runs shared the slots with the supply runs).

## 5. Gate output
Verdict FAIL by design of this run: the only FAIL line is compare.py (the post-layout FAILs of section 4, no ladder applied by user override B). The WARN on AFE/layout/.ptmp is an empty `info` directory from 2026-11-20, not this phase.
```
gate.py L3b  (L3b)
--- common
PASS  ACCEPT.md limits table equals AFE/layout/accept_limits.json
PASS  AFE/layout/REVIEW.md not edited by this phase
PASS  protected files (limits, ACCEPT.md, design netlists, RTL) unchanged since the last REVIEW.md commit cec9f71
INFO  no open REVIEW.md item for L3b or an earlier phase
PASS  phase report AFE/layout/reports/L3b.md with all 10 sections
PASS  "## L3b findings" section in AFE/NOTES.md
PASS  Results-log row for L3b in AFE/NOTES.md
PASS  L2a findings of AFE/layout/NOTES_L2.md are merged into AFE/NOTES.md
PASS  L2a report AFE/layout/reports/L2a.md (converted from NOTES_L2.md) with all 10 sections
WARN  scratch AFE/layout/.ptmp is not empty: delete it at the end of the phase (common rule 4)
--- dbs_afe_top layout: AFE/layout/top/dbs_afe_top.gds
--- layout still clean (the PEX is of the layout that passed DRC / LVS)
PASS  DRC report belongs to the current GDS (sha1)
PASS  DRC ran with the official deck, variant D
PASS  DRC included the antenna rules
PASS  DRC dbs_afe_top: 0 violations
PASS  LVS report belongs to the current GDS (sha1)
PASS  LVS reference AFE/layout/lvs/dbs_afe_top.spice is a generated reference of AFE/layout/lvs or the phase's own AFE/layout/<cell dir>/lvs
PASS  LVS dbs_afe_top: Circuits match uniquely.
PASS  the reference was written by mk_lvs_netlists.py (header)
--- PEX
PASS  PEX report belongs to the current GDS (sha1)
PASS  PEX ran (c mode)
PASS  PEX device census equals the LVS extraction
PASS  MIM top-plate correction applied (moved a_105694_131824# 13.5 fF, a_105694_90076# 13.5 fF, a_107516_126926# 0.3 fF, a_107516_91874# 0.3 fF)
PASS  no unknown device model in the PEX netlist 
--- post-layout limits
FAIL  compare.py --phase L3b: FAIL (50 PASS, 3 WARN, 12 FAIL, 0 missing)
      -> DO: AFE/layout/sim/post/compare_L3b.md lists every FAIL; apply the ACCEPT.md ladder entry of that check (R amplifier, Q ADC, S supply, X crosstalk)
PASS  post-layout results were simulated on extracted netlists
GATE L3b: FAIL  (1 FAIL)
```

## 6. Ladder decisions
None applied (user override B: verification only). What each ladder step would have been, one line each:
- R-6 (power-up error 10-50 mV): pre-approved degradation; the layout step would be to isolate the summing-node leakage in amp_ch (the diagnostic shows the cause is amp_ch, not bias_genc).
- R-7 (t_1mv 1.22-1.26 x the 4.5 s limit): pre-approved up to 1.5 x; no layout step (C_T / mirror leg unchanged).
- Q-6 / e2e INL (1.05 / 1.07 LSB > 1.0): narrow the INL claim to the highest input that passes 1 LSB (README wording, Decision 43c); no layout step.
- amp_minus_adc (no ladder entry names it; closest Q-5 / R-2): would be "lower the kick at the resume" (shorter / lower-capacitance amp_out wire, amp_ch closer to adc_ch); T_ACQ shows a longer acquisition does not help.
- X-1 (bias-line coupling 75-82 fF > 10 fF): a vss Metal3 line between each of the 7 east-ring bias verticals (x 598.25 .. 604.25, 1 um pitch, ~1030 um long), i.e. 2 um pitch, room exists east of the core.
- P-1: not needed (the full-chip PEX finished in 9 s, census equal).
- S-1 / S-2 (supply ff -40 C, transition shift 0.773 LSB > 0.5 with the as-built model): S-2 (two bond wires, Lp 1 nH) was SIMULATED as a what-if only: 0.767 LSB, no help (the pad inductance is not the cause). The step that would have applied is S-1: more decap on the ADC-main strap (the 32 analog-strap units and the 16 spare-region units moved / added to the ADC-main strap, L3a_review C options 1-2) and a lower decap ESR towards 3 ohm; evidence: the same ADCs with 74 units, Rp 0.25 ohm and Rd 5.6 ohm (L3b-block formula) give 0.023 LSB. No layout change made.
- Note: the x2_s4.py header prints "digital charge 1.5 pC/ADC/edge" as fixed text; the runs used X2_QDIG = 4.25 (typ) / 4.775 (ff-40) pC per ADC per edge = 17.0 / 19.1 pC per SCLK cycle (top_supply.json info).

## 7. Deviations
1. Cm of the primary (as-built) supply model = 42 units = 66.9 pF on the ADC-main strap as drawn (L3a_review section C), not the 74 units of the L3b-block formula; the formula model was run too (section 4), both reported.
2. Rp of the as-built model = 0.25 ohm bond (organizer default) + 1.12 ohm on-chip VDD fan-out of the organizer frame (Metal5 20 um, ~559 um); the lumped model has one Rp for VDD and VSS: the larger (VDD) is used for both. The strap resistance between the pad star point and the comparators (0.7-1.9 ohm VDD, 1.4-4.3 ohm VSS per channel) is not a separate element of the X2 model: it is in Rd (decap-to-comparator path). ESTIMATE.
3. Rd = wiring (mean over the 4 channels, 5.6 ohm, geometry) + MOS-channel ESR of the 38-unit west bank (6.9 ohm, ESTIMATE from a hand formula: the PDK cap_nmos_03v3 model is a pure capacitor). Rs = 10.0 ohm is the rm3 device of the PEX (r_length 222.2 um, r_width 2 um, rsh 0.09); the 3.5 ohm of the vdd_dac Metal5 strap behind it is not added.
4. qdig per corner (17.0 tt / 19.1 ff -40 pC): tb_top_supply applies the model file's qdig to every corner, so there is one model file per corner (supply_model.json typ, supply_model_ff-40.json).
5. The full-chip PEX netlist (3.1 MB) and the hierarchical extraction stay in $AFE_SCRATCH (user rule C); their census / the coupling tables are committed. Net names of internal nets come from the hierarchical extraction, totals agree with the flat PEX for the top-labelled nets.
6. Per-run timeout 90 min (user override D) instead of common rule 4's "no timeout"; no run came near it.
7. T_ACQ diagnostic in scratch copies of x2_s1.py / tb_top_e2e.py (user request), the committed testbench is unchanged.

## 8. Open issues and risks (what a bench test of the real chip should watch for)
1. Power-up: 1 s after the common RST_AMP the outputs are up to 31 mV (about 38 LSB) from mid-scale (typ), inside the +-300 LSB host rule; the shared vrs dips ~70 mV while the 4 channels reset together (pre-layout 7 mV), cause in amp_ch. Measure the mean per channel after RST_AMP and subtract it (host rule).
2. After stimulation the parked channel needs ~5.6 s to come within 1 mV (limit 4.5 s): wait >= 6 s, or send RST_AMP, before trusting recordings after a stimulation burst.
3. End-to-end: offset -32 / -43 / -24 LSB (as L1b), INL beyond the offset 1.05 LSB typ below 2.05 V, and an input-dependent extra code error of 0.9-1.9 LSB (0.7-1.6 uV at the electrode) when the ADC is driven by the amplifier, not removable by a slower sample rate. Bench: compare an ADC-only sweep (if a node is reachable) with the end-to-end sweep, expect differences up to +-2 LSB at hot corners.
4. Bias lines: 75-82 fF between adjacent east-ring bias verticals (vbn, vcm, vg1, vcmo, vg2, vrs, REF, unshielded). vrs-REF 75 fF against C_VRS 5 pF: 1.4 % of a REF disturbance reaches the pseudo-resistor gate bias of every channel. Bench: drive REF from a low-impedance, quiet source; watch for common-mode (mains) pickup appearing as slow baseline wander.
5. South fan-out wires (channels 2-3): IPG[2]-REC[2] 18.8 fF, E[3]-IPG[2] 23.6 fF, REC[3]-IPG[3] 14.7 fF. ESTIMATE: a 2.9 V stimulation step on IPG[2] puts about 3 mV on the parked REC[2] (18.8 fF against ~18 pF) for well under 1 us; with an electrode on E[3] the effect on channel 3 is < 1 uV, but with an open / high-impedance E[3] input on the bench the coupling is much larger: watch channel 3 while channel 2 stimulates.
6. Supply: at ff -40 C 3.6 V (fast silicon, cold, high supply) the as-drawn decap (42 of the planned 74 units on the ADC-main strap, the other 32 on the analog strap) plus the on-chip pad fan-out and the MOS-capacitor ESR shift a comparator transition by 0.77 LSB and change codes by up to 2 LSB while all 4 ADCs convert (typ: 0.05 LSB). The same ADCs with the planned 74 units and the default pad give 0.02 LSB. Bench: at cold / 3.6 V expect occasional 1-2 LSB code errors that depend on what the other channels convert; use the nominal 3.3 V (not 3.6 V), short supply leads and a large external decap right at the VDD / VSS pins; a second bond wire per supply pad does NOT help (S-2 what-if: 0.767 LSB). Rd and the MOS ESR are ESTIMATES: measure the code spread with 1 vs 4 channels enabled.
   Side by side, as-built model, ff -40 C 3.6 V (worst of the cases fs / mid / alt; sim/post/top_supply_ff-40.log and sim/post/supply_sclk2/):
   | SCLK | dt_max (transition shift) | dcode_max | dres_max | main-rail droop at the decisions | worst case |
   |---|---|---|---|---|---|
   | 3 MHz (design) | 0.773 LSB | 2 | 0.127 LSB | 12.5-13.1 mV | fs (near full scale, code 2622 -> 2624) |
   | 2 MHz | 1.731 LSB | 4 | 0.131 LSB | 12.6-13.9 mV | mid (MSB transition, code 2047 -> 2051 on ADC0 and ADC2) |
   A slower SCLK does NOT reduce the error: the droop is the same, only its position relative to the decision instants moves, and at 2 MHz it lands on the mid-scale major transition. Bench: at cold / 3.6 V look for missing / jumping codes around 2048 at any SCLK; the fix is supply-side (decap, short leads, 3.3 V), not the clock rate.
7. No coupling from the SPI pins or the macro to any analog pad wire, bias line or amp_out was extracted (0 fF): SPI activity should not appear directly in the analog channels; what remains is through the shared supply (item 6).
8. The REC buffer question (L3a_review F) is unchanged: REC pads are high-impedance probe points only (1 GOhm probe OK, 10 MOhm breaks reset recovery, R13).

## 9. REVIEW.md items handled
None open: REVIEW.md items R1-R17 are all closed (read 2026-12-03 after `git pull`); nothing addressed to L3b or an earlier phase is open.

## 10. Files changed and commit
Branch l3b-postlayout (never main). Only new files plus AFE/NOTES.md (L3b findings + Results-log row); no submitted / layout / cell-generator / testbench / limit file touched (gds/, spice/, verilog/, info.yaml, lvs_config.json, documents/, README.md, AFE/layout/top/*, AFE/layout/top_frame*, *.gds unchanged).
- report: AFE/layout/reports/L3b.md; AFE/NOTES.md
- PEX reports: AFE/layout/sim/flow/dbs_afe_top.pex.{json,log}, dbs_afe_top.pex_nomim.log, bias_genc.pex.{json,log,spice}, bias_genc.pex_stock.spice, bias_genc.pex_nomim.log (the 3.1 MB top netlist stays in $AFE_SCRATCH)
- results: AFE/layout/sim/post/{bias_startup,top_pwrup8,top_stim,top_e2e,top_xtalk,top_supply}*.json / *.log, compare_L3b.{json,md}, supply_geom.{py,json}, supply_model*.json, supply_l3b_formula/, supply_whatif_S2/, l3b_coupling/, l3b_tacq/; AFE/layout/sim/gate_L3b.log
- not committed (scratch, deleted at the end): full-chip PEX netlists, hierarchical extraction, x2 raw files, the 3 top_e2e .npz files, the T_ACQ by-products
Commit: c667d1e (results + report); this line added by the follow-up commit.
