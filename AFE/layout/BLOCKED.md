# BLOCKED: phase R2D (REVIEW R19), `top_supply dt_max_lsb` at SCLK 3 MHz (2026-12-07, branch rev2)

Written as ACCEPT.md S-2 (closing clause "If dt_max_lsb > 0.5: BLOCKED.md") and REVIEW R19 step 5 direct. The layout is the one of R2C (commit 50a0f5b); nothing was drawn in R2D, so nothing can have regressed. The README / info.yaml "2 MHz nominal, 3 MHz max" claim is NOT edited (R19).

## The gate line that fails (copied)
`top_supply dt_max_lsb`, SCLK 3 MHz, limit 0.5 LSB, as-built extracted ADC cell + R2C supply model:
- ff-40 (3.6 V): **0.757** (dcode_max 2), reproduced in R2D step 1: AFE/layout/sim/r2d/rep3/run_ff-40.out (R2C: AFE/layout/sim/r2c/supply_ff-40_sclk3/)
- typ: **0.682** (dcode_max 1), AFE/layout/sim/r2d/rep3/run_typ.out
- at SCLK 2 MHz the same layout PASSES (0.073 typ / 0.147 ff-40, AFE/layout/sim/r2d/rep2/ and r2c/supply_*_sclk2/)
Every ESR value below is a hand ESTIMATE (the PDK decap model has no series resistance).

## What was tried (REVIEW R19 steps 1-3)
1. Step 1, reproduce: both numbers reproduce exactly (above).
2. Step 2, model sweep (AFE/layout/tb/r2d/r2d_sweep.py; table AFE/layout/sim/r2d/sweep_3mhz_full_cases.tsv, 3 MHz, typ and ff-40, all three cases fs / mid / alt, as the acceptance test runs them). What decides pass or fail:
   - Pass needs the two ADC-main decap branches in parallel (Rd || Rd2, a rough rule) to come to **about 2 ohm of series resistance**: both banks 3 / 3.5 / 4 ohm PASS, 4.5 / 5 / 6 ohm FAIL (typ at 4.5, both corners from 5), a single 124 pF branch at 2 ohm PASSES and at 4 ohm FAILS.
   - A slow west bank (12.49 ohm, 42 units, 66.9 pF) can stay IF the east bank is both low and big: east 118 pF (74 units) at 1.8 / 2.4 / 3.0 ohm PASS, at 3.8 ohm FAILS at typ. The present 57 pF east bank FAILS at 2.8 and 3.4 ohm, so capacitance on the east side is needed as well as low ESR.
   - dres_max_lsb RISES as ESR falls (0.30 at 6 ohm, 0.42 at 4 ohm, 0.499 at 3 ohm, ff-40): below about 3 ohm per bank the residue metric reaches its own 0.5 limit.
   - The failure is one discrete decision flip of the `alt` case (ADC1 at typ, ADC3 at ff-40, dT -0.68 / -0.76 LSB, droop only 4.5 / 10.2 mV). It does not track the droop: two bond wires per pad (Lp 1 nH, Rp 1.244 ohm, the S-2 remedy) on R2C's as-built model still fail (0.677 / 0.751).
3. Step 3, layout: NOT drawn, on the numbers. The existing east bank (36 units behind a 8 um Metal5 feeder, a 50 um Metal4 bridge under the east-ring trunks and a 8 um bus) cannot reach the pass region by a cell change: with a 16x lower channel ESR (L 20 -> 5 um at constant area, four 5 x 80 um devices per unit) it is 3.4 ohm at 57 pF, and the model FAILS at 3.4 and at 2.8 ohm. A NEW east-strip bank of 74 units (the strip east of x = 870 um is empty and carries no pins) would need the pass region east <= about 3.0 ohm; with the R2C formulas (AFE/layout/tb/r2d/r2d_east_est.py) it comes to 5.1 ohm (L = 10 um cell), 3.4 ohm (L = 10 um, feeder and VSS bus twice as wide) or 2.8 ohm (L = 5 um, twice as wide) and only 2.2 ohm with a feeder three times as wide, which does not fit: the feed passes over the cut vdd_dac link (4 um neck, x 466-470), above bias_genc (8 um band) and under the east-ring trunks and the IPG[3] riser (Metal4 bridge). A wider path needs a new route through that area. 2.8 ohm is less than 10 % inside an edge that lies between 3.0 and 3.8 ohm in a hand-ESTIMATE model that is known not to be monotonic, so a layout drawn to it could not be claimed to meet the acceptance. R19 allows one re-net and one cell attempt in 6 h; the remaining budget (about 2 h at that point) did not cover a new cell, a new LVS reference group, a new feed route, DRC / LVS and the post-layout re-runs, so I did not start a drawing that I could not finish and verify.
4. Regression: none possible (GDS unchanged, sha1 as R2C). R2C's 2 MHz PASS re-confirmed in R2D.

## Evidence files
AFE/layout/sim/r2d/{rep3, rep2, sweep_3mhz_full_cases.tsv, sweep_screen_alt_only.tsv}, AFE/layout/tb/r2d/{r2d_sweep.py, r2d_east_est.py}, AFE/layout/reports/R2D.md. `sweep_screen_alt_only.tsv` is a first screening with the `alt` case only: its dt values are NOT valid (the `alt` input depends on what the predictor learned from the other cases, so Vin differs and R2C's passing point showed 0.682); only the three-case table counts.

## The smallest decision that unblocks it (one question)
Which of these do you want for the 3 MHz claim?
- **A. De-rate to SCLK <= 2 MHz** (README / info.yaml / SPEC.md wording; 0 layout work, 0 risk; both 2 MHz runs pass with 0.073 / 0.147 LSB). You refused this on 2026-12-07; it is listed because it is the only option the model can prove today.
- **B. A further layout phase "R2E"**: a new 74-unit low-ESR bank in the east strip with an L = 5 um (or 10 um) cell, a new wide feed route, `mk_lvs_netlists.py` extended with a second decap size on the VDD net, DRC / LVS / check_top, then the 3 MHz runs. Cost about 6-8 h, outcome uncertain (best ESTIMATE 2.2-2.8 ohm against an edge of 3.0-3.8), the real ESR stays unmeasured until silicon.
- **C. Keep the claim and record it as a model-flagged risk** (bench item: at cold / 3.6 V, check for a +-1-2 LSB code error at one input level while all four ADCs convert; the model's failing event is one decision flip of 0.68-0.76 LSB, the worst code change 1 LSB typ and 2 LSB at ff-40). 0 cost; the acceptance line stays FAIL in gate L3b.
My recommendation: C if the claim is a host-side recommendation the bench can test, A if it must be defensible from simulation; B only if the schedule after L4 allows a gamble.

## What can continue meanwhile
L4 (submission report) does not depend on this: the R2C layout, submission files and gate L3a / check_submission results stand. Gate L3b stays FAIL with the supply line listed.

## RESOLUTION (2026-12-07, phase L4, REVIEW R20): closed by de-rating, not by layout
The user chose option A. The part is specified for SCLK <= 2 MHz (maximum, not only nominal). README.md lines 15 / 40 / 59 and AFE/adc/SPI_FRAME.md lines 12 / 19 / 97 (and the derived 36 kS/s figure on line 108) now say so; AFE/layout/sim/post/top_supply.json is re-pinned to the 2 MHz run of the same netlist and models (dt_max_lsb 0.073 typ / 0.147 ff-40, dres_max_lsb 0.078 / 0.000; was 0.682 / 0.757 at 3 MHz), so `compare.py --phase L3b` goes from 12 FAIL to 10. No limit was changed: ACCEPT.md and accept_limits.json are byte-identical.
This file and the 3 MHz numbers above stay on the record as OVERCLOCK CHARACTERISATION: anyone running the part above 2 MHz should expect a transition shift of about 0.68-0.76 LSB (one decision flip of the `alt` case at typ / ff-40, worst code change 1 LSB typ and 2 LSB ff-40), ESTIMATE from a model whose decap ESR is a hand estimate. The sweep tables in AFE/layout/sim/r2d/ and report R2D.md are unchanged.
