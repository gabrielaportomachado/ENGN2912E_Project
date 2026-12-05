# R2B report (2026-12-05; Claude Opus 5.5 / default; branch rev2)

Phase R2B of revision 2 (Decisions 55b / 55f): DAC bottom-plate drivers (step 1) and DAC capacitor trims (step 2) for adc_ch.
Scripts: AFE/layout/tb/r2b/ (new). Small logs: AFE/layout/sim/r2b/. Large files (.npz, .raw, candidate netlists, the reverted K1 layout): $AFE_SCRATCH/r2b = /tmp/rev2_scratch/r2b (not committed).
Every number is SIMULATED (ngspice, nominal devices, ideal 3.3 V supply, SCLK 2 MHz, closed-loop replay of x2lib, abstol 1e-12, 1 thread) with its corner and log, unless the line says ESTIMATE (charge algebra or placement plan).

## 1. Summary and verdict (plain language)
- The capacitor trims work. Each DAC bit got slightly larger capacitor units, sized from the extracted layout. On the new extraction the jump at each 64-code carry is at most 0.09 LSB by algebra (was 2.9 LSB; target 0.2). Simulated on the extracted cell: T jump <= 0.09 LSB at typ (12 carries) and <= 0.34 LSB at ff85 (8 carries), against up to 2.8 / 3.1 LSB as built (R2A).
- The drivers do not fit. Only drivers sized per bit (K2: NMOS 1/1/1/2/4/8 um for bits 6-11, PMOS 2.9x) bring the driver part of the threshold under 0.25 LSB at all three corners (0.11 / 0.21 / 0.15 LSB).
- K2 needs about 34 um more width in the driver rows than adc_ch has: adc_ch would be about 254 x 104 um against its 222 x 104 slot (ESTIMATE from a placement plan). As the prompt asks, the phase STOPS here, before any floorplan change.
- The drivers that fit (matched PMOS 2.9 um, or 1.2 / 3.48 um) pass at typ and ss-40 but fail at ff85: threshold part 0.75 / 0.82 LSB, carry step 0.64 LSB at code 1536.
- One missing code (1024, at typ) stays with every driver, even at 32x. It is not the comparator, not the reference and not the drivers; it comes from the DAC switch / plate network (open item).
- The design netlist keeps the as-built drivers (1 / 2 um). The trims (iteration 1, commit e7edfb1) are in the layout and in AFE/adc/spice/dac_units.spice.

## 2. What was built
- Step 1, drivers (schematic, AFE/adc design cells, the UNTRIMMED DAC of R2A, ADC alone): r2b_drv.py writes a copy of dac_sw.spice with a parameterised dac_drv (wn, wp per instance) and runs the R2A window method.
  Stage 0: 4 conversions (code offset). Stage a: 12 inputs at 1 LSB around each boundary. Stage b: 24 inputs at 0.25 LSB around the stage-a transition.
  Boundaries 64, 128, 256, 512, 1024, 1536, 2048, 2560, 3072, 3584. Evaluation: r2a_extra.analyse (R2A definitions) plus the predictor's per-bit threshold gw (x2lib.Cal).
  Six candidates (the prompt's maximum), all with PMOS = 2.9 x NMOS (Rp / Rn of the PDK devices at L 0.28, |Vgs| 3.3 V: 2.91 typ, 2.72 ff85, 3.11 ss-40; sim/r2b/ron.log):
  K0 = as built, 1 / 2 um everywhere (reference); K1 = 1 / 2.9 um everywhere; K2 = bits 6-11 NMOS 1, 1, 1, 2, 4, 8 um; K3 = 1, 1, 2, 4, 8, 16; K4 = 1, 2, 4, 8, 16, 32 (LSB bits and the dummy 1 / 2.9 um in K1-K4);
  K5 = 1.2 / 3.48 um everywhere (the largest matched single-tile size that fits adc_ch).
- Step 2, trims (layout): dac_lib.py takes per-unit MIM sizes (UW) while keeping the R2A placement. A larger unit grows towards a same-net neighbour. Length growth is allowed only for single-unit runs (bit 7, bridge) into the row-3 / row-4 channel.
  Untrimmed, the output is identical to the R2A GDS (strmxor). r2b_bridge.py solves the trims on the extracted capacitance network of T and M (bit 6 = reference; unknowns bits 7-11 and the bridge), then quantises them per unit on the 5 nm grid.
  r2b_widths.py writes the proposal to AFE/layout/adc/dac_widths.json (drawing) and AFE/adc/spice/dac_units.spice (design / LVS reference), so the two stay in step.
  Iteration 1 sizes: bit 7 2 units 5 x 5.055 um (length); bit 8 5.065 um; bit 9 5.065 / 5.07; bit 10 5.065 (11 units) / 5.07 (5); bit 11 5.06 (4) / 5.065 (28); bridge 5.02 um (was 5.085). Bit 6 and bits 0-5 stay 5 x 5 um.
- mk_adc_ch.py: reads the driver widths from AFE/adc/spice/dac_sw.spice (DSW_WN / DSW_WP and per-instance wn / wp), splits a wide driver into parallel tiles (tilemax=), and has test overrides drvw= / drvfile=.
  With the design netlist as built, the GDS is identical to commit e7edfb1 (strmxor: no differences).
- check_lvs_netlists.py part B re-simulates the current design netlists instead of the stale X2 baseline (the trims changed dac_units.spice).
- Diagnostics: r2b_cmpmem.py (comparator alone, two-trial memory test), R2B_REF in r2astair.py (ideal reference), R2A_OUT / R2A_BIG / R2A_BLIST in the r2a scripts (redirected outputs, boundary subset).

## 3. Commands run
```
export AFE_SCRATCH=/tmp/rev2_scratch AFE_SLOTS=2     # AFE/adc/sim/.ptmp -> $AFE_SCRATCH/x2ptmp during the phase; one x2 slot held by a placeholder so that at most 2 ngspice jobs ran (x2lib NPAR is 3)
python3 AFE/layout/tb/r2b/r2b_bridge.py <adc_ch.pex.spice> [widths.json] --tag <t> --out <proposal.json>     # bridge_it0_asbuilt, bridge_trim_it1, bridge_k1_it1, bridge_k1_it2
python3 AFE/layout/tb/r2b/r2b_widths.py <proposal.json>
python3 AFE/layout/scripts/mk_lvs_netlists.py --decap-n 74,30 --cin 2,61.15,61.15 --dig-netlist AFE/dig/final/afe_dig.pnl.v
bash AFE/layout/scripts/kl.sh AFE/layout/adc/mk_adc_ch.py out=AFE/layout/adc/adc_ch.gds [plan=1 stage=1 drvw=WN,WP | drvfile=F tilemax=WN,WP]
python3 AFE/layout/scripts/flow.py drc --gds AFE/layout/adc/adc_ch.gds --top adc_ch --antenna
python3 AFE/layout/scripts/flow.py lvs --gds AFE/layout/adc/adc_ch.gds --top adc_ch --ref AFE/layout/lvs/adc_ch.spice --refcell adc_ch
python3 AFE/layout/scripts/flow.py pex --gds AFE/layout/adc/adc_ch.gds --top adc_ch --mode c --cthresh 0.01 --lvsnet AFE/layout/sim/flow/adc_ch.lvs.spice
timeout 5400 python3 AFE/layout/scripts/check_lvs_netlists.py
timeout 7200 python3 AFE/layout/tb/r2b/r2b_drv.py <K0..K5> <typ|ff85|ss-40> [B,B,...]
R2B_REF=ideal R2B_TAG=_refideal python3 AFE/layout/tb/r2b/r2b_drv.py K2 typ 1024,3072
python3 AFE/layout/tb/r2b/r2b_cmpmem.py typ
R2B_PEX=<adc_ch.pex.spice of e7edfb1> python3 AFE/layout/tb/r2b/r2b_drv.py PEXtrim1 <typ|ff85> <B,...>
python3 AFE/layout/scripts/gate.py L1a
```

## 4. Results
### 4.0 Acceptance (per item of the R2B prompt; detail in 4.1-4.5)
| acceptance item (R2B prompt) | value | limit | verdict |
|---|---|---|---|
| step 1: driver part of the threshold (max \|gw\| bits 6-11, schematic, R2A window method) | chosen K2: 0.11 typ / 0.21 ff85 / 0.15 ss-40 LSB; best that fits (K1): 0.23 / 0.75 / 0.19 | 0.25 LSB | K2 PASS; fitting drivers FAIL at ff85 |
| step 2: capacitor trims, carry step bits 6-11 (algebra on the new PEX) | 0.086 LSB max (as built 2.883) | 0.2 LSB | PASS (ESTIMATE) |
| local step / T jump <= 0.5 LSB at every 64-carry, typ (63) and ff85 / ss-40 subset, final extracted cell | not measured: no final cell (STOP). Trim-only cell (as-built drivers): T jump max 0.09 typ (12 carries) / 0.34 ff85 (8 carries): PASS for the static part. Local step max 0.93 typ / 1.20 ff85 and 5 / 5 missing codes (1024, 1536, 2048 and neighbours): the as-built driver part (gw b11 -2.38 / -2.51 LSB) | 0.5 LSB | NOT REACHED |
| no missing codes in the windows, any corner | schematic, best fitting driver K1: 4 / 3 / 3 (typ / ff85 / ss-40); K2: 1 / 0 / 0 | 0 | FAIL |
| INL below 2.05 V | not measured (no final cell) | 1.0 LSB | NOT REACHED |
| code offset | schematic, untrimmed DAC: K0 -29.8, K1 -27.1 / -35.8 / -19.8, K2 -10.3 / -13.3 / -8.3 LSB (typ / ff85 / ss-40) | reported | reported |
| settling no worse | drivers unchanged in the layout: L3b values stand | no worse | unchanged (not re-run) |
| S4 supply dt_max (as-built model, typ / ff-40) | not re-run: no driver change reached the layout; L3b 0.053 / 0.773 LSB stand | reported | NOT RUN |
| adc_ch fits its slot | trimmed cell 219.50 x 103.67 um (slot 222 x 104): fits. With the chosen K2 drivers about 254 x 104 um (ESTIMATE) | slot | K2 DOES NOT FIT -> STOP |

### 4.1 Step 1: driver candidates (schematic, untrimmed DAC; source AFE/layout/sim/r2b/drv_<cand>_<ck>.log / .json)
"local step" and "missing" use the R2A definitions (r2a_extra.analyse) at the 8-9 boundaries whose windows hold transitions on both sides. 3072 / 3584 are above 2.05 V, where the code-dependent top-of-range error moves the transition outside the stage-a guess (R2A 4.2).
gw = the predictor's per-bit comparator threshold shift (logistic fit of all decisions within 8 LSB).
| cand | NMOS bits 6..11 [um] (PMOS 2.9x) | typ: max local step / missing / max \|gw b6-11\| / offset [LSB] | ff85 | ss-40 | fits adc_ch |
|---|---|---|---|---|---|
| K0 (as built) | 1 everywhere, PMOS 2 | 1.17 / 6 / **2.55** / -29.77 | - | - | yes (as built) |
| K1 | 1 everywhere | 0.10 / 4 (1024, 1025, 1536, 2048) / 0.23 / -27.12 | **0.64** / 3 / **0.75** / -35.82 | 0.08 / 3 / 0.19 / -19.77 | yes: 219.50 x 103.67, 49/49 routed, DRC 0 (layout built and reverted, 4.4) |
| K2 | 1, 1, 1, 2, 4, 8 | 0.14 / 1 (1024) / 0.11 / -10.32 | 0.17 / 0 / 0.21 / -13.32 | 0.10 / 0 / 0.15 / -8.32 | no: about +34 um width (4.3) |
| K3 | 1, 1, 2, 4, 8, 16 | 0.20 / 1 (1024) / 0.15 / -8.32 | - | - | no (wider than K2) |
| K4 | 1, 2, 4, 8, 16, 32 | 0.04 / 1 (1024) / 0.11 / -7.32 | - | - | no (wider than K3) |
| K5 | 1.2 everywhere, PMOS 3.48 | 0.10 / 3 (1024, 1025, 1536) / **0.26** / -24.12 | **0.64** / 3 / **0.82** / -31.82 | - | yes: 219.50 x 103.67, 49/49 routed, DRC 0 with antenna (scratch build) |
Corners: the prompt asks for ff85 / ss-40 of the best two. These are K2 (best at typ among the per-bit sizes) and K1 (the typ pick among the fitting ones, which then failed at ff85). K5 ff85 was added to check whether the largest fitting size helps: it does not.
- PICK: K2, the smallest candidate that meets the threshold limit (0.25 LSB) at all three corners. It does not fit (4.3), so it is NOT applied: AFE/adc/spice/dac_sw.spice keeps 1 / 2 um.
- Why matched-only drivers fail at ff85: the ff85 corner uses the fastest digital timing (DAC edge -> comparator clock 21.0 ns, against 39.6 ns at typ and 56.6 ns at ss-40; x2lib TIM). With the same Ron for every bit, the MSB (32 units) has 32 times the time constant of bit 6.
  The per-bit threshold then grows with the bit weight (K1 ff85 gw b11..b6 +0.75 +0.44 +0.31 +0.18 +0.07 +0.05). This is X2 proposal P2's finding, confirmed: drivers must scale with the bit weight.
- The residual missing code at 1024 (typ; DNL(1023) +1.6 to +2.0) is the same in K2, K3 and K4 (bit-10 trial after the bit-11 reject: threshold -2.2 / -2.2 / -2.1 LSB from the late trials; /tmp/rev2_scratch/r2b/obs_fit.py on the .npz).
  It is smaller at the other corners (K2: -1.0 LSB ff85, -1.5 LSB ss-40, no missing code there). Located by exclusion:
  (a) comparator alone (r2b_cmpmem.py, sim/r2b/cmpmem_typ.log; plate and Cref floating as in the cell): the trial-2 threshold after a +0.82 V / 0 / -0.82 V first trial is the same within the 0.25 LSB grid;
  (b) ideal reference instead of vhalf + Cref (sim/r2b/drv_K2_typ_refideal.log): still missing 1024, DNL(1023) +1.72;
  (c) the PDK MIM model is linear (its voltage coefficients are commented out in sm141064_mim.ngspice; leakage time constant about 1000 s).
  What is left is the DAC switch / floating-plate network (dac_sw reset switches, sampling TGs, bottom-plate junctions) after the large trial-1 excursion of the plate (T about 2.47 V at code 1024). Open item (section 8).

### 4.2 Step 2: capacitor trims (algebra ESTIMATE on the extracted network; source sim/r2b/bridge_*.log)
| extraction | carry step by the bit that turns on, bits 6 / 7 / 8 / 9 / 10 / 11 [LSB] | max | max \|DNL\| (LSB carries incl.) / \|INL\| |
|---|---|---|---|
| as built (R2A, 690a95f; bridge_it0_asbuilt.log) | +0.719 / +2.034 / +2.567 / +2.883 / +2.505 / +1.620 (R2A simulated T jump +0.65 / +1.93 / +2.47 / +2.82 / +2.50 / +1.52) | 2.883 | 2.88 / 2.42 |
| trim iteration 1 (e7edfb1; bridge_trim_it1.log) | -0.019 / -0.039 / +0.083 / +0.050 / +0.086 / +0.027 | **0.086** | 0.48 / 0.47 |
| K1 driver layout + iteration-1 trims (reverted; bridge_k1_it1.log) | -0.135 / -0.118 / -0.123 / -0.015 / +0.389 / -0.386 | 0.389 | 0.39 / 0.69 |
| K1 driver layout + iteration-2 trims (reverted; bridge_k1_it2.log) | -0.021 / -0.004 / -0.009 / -0.076 / -0.023 / -0.095 | 0.095 | 0.38 / 0.38 |
The remaining |DNL| 0.4-0.5 LSB is in the LSB array: the bit-3 bottom-plate net couples 0.37 fF directly to T (+4.6 % on bit 3). Banning the LSB nets from the MSB half (mk_adc_ch lsbban=) left one LSB net unroutable in every routing order tried, so it was not used.
Simulated check of iteration 1 on the extracted cell (as-built drivers, so the code-based local step still contains the driver threshold part of K0; the T jump is the weight measure):
Source: AFE/layout/sim/r2b/drv_PEXtrim1_typ.log, drv_PEXtrim1_ff85.log (extracted adc_ch of e7edfb1, R2A window method). R2A as built, extracted, typ (R2A 4.2c): T jump +0.65 (64), +1.94 (128), +2.78 (512), +2.50 (1024), +2.81 (1536), +1.52 (2048), +2.80 (2560).
| B | typ: T jump / local step / missing | ff85: T jump / local step / missing |
|---|---|---|
| 64 | -0.05 / -0.17 / none | +0.01 / +0.23 / none |
| 128 | -0.07 / -0.21 / none | +0.14 / +0.20 / none |
| 192 | -0.05 / +0.04 / none | - |
| 256 | +0.05 / -0.02 / none | +0.32 / -0.13 / none |
| 320 | -0.05 / +0.21 / none | - |
| 384 | -0.07 / -0.07 / none | - |
| 448 | -0.09 / +0.21 / none | - |
| 512 | +0.01 / **-0.86** / none (DNL(511) +0.75) | +0.32 / -0.27 / none |
| 1024 | +0.07 / **-0.89** / 1024, 1025 | +0.32 / -0.06 / 1024 |
| 1536 | +0.05 / **-0.93** / 1536 | +0.34 / -0.21 / 1536, 1537 |
| 2048 | +0.01 / **+0.81** / 2048, 2049 | +0.17 / **+1.20** / 2048, 2049 |
| 2560 | +0.03 / **-0.92** / none | +0.29 / **-0.66** / none |
| per-bit threshold gw b11 / b10 / b9 | -2.38 / -1.80 / -0.88 LSB (R2A schematic -2.35 / -1.97 / -0.91) | -2.51 / -2.02 / -1.09 LSB |
| code offset | -31.27 LSB | -41.77 LSB |
Reading: the T jump, the static weight error that the trims address, is gone at typ (<= 0.09 LSB) and below 0.5 LSB at ff85 (<= 0.34). The ff85 residue is probably the MIM corner: it scales the MIM units but not the wiring parasitics the trims compensate (ESTIMATE).
The code-based local steps and missing codes at the 512-multiples and 2048 are now those of the SCHEMATIC with the as-built drivers (R2A 4.2c: -1.14 / -0.95 / -1.05 / +1.16 / -1.07 LSB at 512 / 1024 / 1536 / 2048 / 2560). They are the driver part that step 1 fixes with K2.

### 4.3 Size the chosen drivers need (ESTIMATE: placement plan of mk_adc_ch.py plan=1 stage=1 drvfile=K2 tilemax=1,2.9; no routing)
Each K2 driver is split into parallel tiles of the present heights (NMOS 1 um, PMOS 2.9 um). Row ends: row_a x 135.5 um (as built 102.5), row_b2 x 145.3 um (112.3). The comparator block starts at x 111.0 and spans 106 um (to 217.0).
So the driver zone needs about +34 um. With the comparator shifted right, adc_ch is about 254 x 104 um, against the 222 x 104 slot and 219.5 um now. With 2 um NMOS tiles row_a fits (114.5), but row_b2 still ends at 145.3 and the DAC rises 2 um (top 103.8, cell 104.4 um: over the slot height).
K3 / K4 need more. Re-packing the drivers (multi-finger, Metal2 drains) or moving the comparator / Cref column is a floorplan change, so it was not started (the prompt's STOP).

### 4.4 The K1 layout experiment (built, verified, reverted)
Before K1 failed at ff85 it was applied to the design and the layout: DSW_WP 2.9u, adc_ch rebuilt (219.50 x 103.67, 49/49 routed, keep-out as built), DRC 0 with antenna, LVS match.
The 1 um rise of the DAC and the re-routing moved bits 10 / 11 by +0.389 / -0.386 LSB (algebra). A second trim iteration brought the steps back to 0.095 LSB (DRC 0, LVS match).
Finding: any driver re-layout needs one more trim iteration. When K1 failed at ff85, the design netlist, dac_units.spice, the GDS and the LVS reference were restored to e7edfb1. The K1 state is kept in /tmp/rev2_scratch/r2b/k1_it2_state/.

### 4.5 LVS netlist check (check_lvs_netlists.py, trimmed design; AFE/layout/lvs/check_lvs_netlists.log)
A PASS, C PASS. B FAIL: spread 3.08 LSB, from ONE input (1.264 V, code 1537, 1 LSB from the 1536 boundary). There, the design netlist's own T is +1.3 LSB off its other 11 inputs; that is the bit-9 threshold shift of the as-built drivers (K0: -2.8 LSB after a bit-11 reject / bit-10 keep).
The other 11 inputs agree to +0.78 +- 0.05 LSB (LVS netlists carry no diffusion parameters, as in L1a). Before R2B the check read a stale baseline (untrimmed DAC) and passed with the inputs 2 LSB from the boundary.

## 5. Gate output
`python3 AFE/layout/scripts/gate.py L1a` on the trimmed adc_ch (e7edfb1 GDS): DRC 0 (current sha1), LVS match, Cref keep-out PASS, floorplan.py check 17 PASS / 0 FAIL.
One FAIL: "protected files ... CHANGED AFE/adc/spice/dac_units.spice". That is the trim of Decision 55f (named in section 9). GATE L1a: FAIL (1 FAIL), only this item.
L1b gate and the L1b testbenches: not run, because step 3 (drivers in the layout) was not reached.

## 6. Ladder decisions
none. No limit was changed.

## 7. Deviations
- STOP at step 1 / 3 as the acceptance requires ("adc_ch fits its slot, or the report gives the size it needs and STOPS before the floorplan changes"). Steps 3 and 4 (final cell, ENOB, INL, S4, L1b benches) were not done. The trim-only cell was checked by simulation instead (4.2).
- x2lib.py hard-codes NPAR = 3 machine-wide slots and ignores AFE_SLOTS. A placeholder process (/tmp/rev2_scratch/slothold.sh) held the third slot from about 14:55, so at most 2 x2 ngspice jobs ran. Before that, three jobs had run together for a short time.
  flow.py LVS / PEX were started only when an x2 slot was free.
- A bug of mine in r2astair.py (a comment swallowed "+ lines", so the gate sources were dropped) made the first K5 typ run and the first ideal-reference run produce only 0 / 4095 codes. Both were discarded, the bug fixed, both re-run.
  The K0-K4 and K2 corner runs had imported the file before the edit and are not affected.
- Candidate 6 (K5) was chosen after the layout limits were known (the largest matched single-tile size that fits), not ahead of time.
- The trims were solved on the as-built drivers. With K2 (if the floorplan grows) the bottom-plate routing changes and one more trim iteration is needed (4.4).

## 8. Open issues and risks
- Drivers: K2 (or larger) needs about 34 um more adc_ch width (4.3). Options for the user: widen the adc_ch slot by about 34 um (floorplan change in the 1110 x 1110 frame of Decision 55a; R2A 4.3 plans the area east of the core for decap, so the space has to come from somewhere), or re-pack the driver rows (multi-finger devices).
  Then: one more trim iteration, final DRC / LVS / PEX, L1b benches, gates, step 4. Until then the extracted ADC keeps the driver threshold part of K0 (2.5 LSB at b11, R2A 4.2c).
- Missing code 1024 at typ with every driver (4.1). Not the comparator, not the reference, not the drivers. A targeted test: save v(t), v(m) and the bottom plates of bits 10 / 11 around trial 2 for codes 1020-1028, and look for a slow tail (junction or switch conduction).
- check_lvs_netlists part B FAILs by its spread limit at one input next to a boundary (4.5). It should pass once the driver threshold part is fixed; otherwise the check needs inputs away from the boundaries (that is a test change for the user to decide, not a limit change).
- The LSB array keeps |DNL| up to 0.48 LSB (algebra) from the bit-3 net's coupling to T; the routing ban did not route.

## 9. REVIEW.md items handled / protected files
No REVIEW.md item (all closed). Protected files changed by this phase, both under Decision 55f (rev2 R2B prompt):
- AFE/adc/spice/dac_units.spice: the per-unit c_width / c_length of the trims (commit e7edfb1). This schematic is no longer binary on its own; the extracted cell is.
- AFE/adc/spice/dac_sw.spice: NOT changed (the K1 change was reverted, 4.4).

## 10. Files changed and commits
Branch rev2. Commits: e7edfb1 (trims, iteration 1: dac_units.spice, dac_lib.py, mk_adc_ch.py, dac_widths.json, adc_ch.gds, dac_sites.log, lvs/*, sim/flow/adc_ch.*, check_lvs_netlists.py, r2b_bridge.py, r2b_widths.py, bridge logs),
the R2B report commit (hash in the git log after e7edfb1) (drivers, diagnostics, this report: r2b_drv.py, r2b_cmpmem.py, mk_adc_ch.py (driver widths from dac_sw.spice, tiles; GDS unchanged), r2alib.py, r2astair.py, r2a_lin.py, r2a_lin_report.py, sim/r2b/*, AFE/adc/NOTES.md "R2B findings", AFE/NOTES.md "R2B findings" + Results-log row, this report).
Not committed: $AFE_SCRATCH/r2b (npz, candidate netlists, plan builds, the K1 state). AFE/adc/sim/.ptmp is an empty directory again; AFE/layout/.ptmp emptied.
Wall-clock: 2026-12-05 14:01 -> 16:50 CET, about 2 h 50 min.
