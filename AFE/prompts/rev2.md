# Revision 2 prompts (Decision 55, 2026-12-04, deadline 2026-12-15)

Run the phases in order (R2A, R2B, R2B2, R2C), each in a FRESH Claude Code session on this machine (OpenRouter, Sonnet 5.5, high effort), in /foss/designs/ENGN2912E_Project.
Paste the COMMON block followed by ONE phase block. Send each phase's final summary to the monitoring session before starting the next.

## COMMON (paste first, every phase)
```
Follow AFE/prompts/layout_run.md common rules, with these OVERRIDES (they win):
1. Branch: work ONLY on branch rev2 (`git switch rev2; git pull origin rev2` if it exists on origin). Commit on rev2 and push only rev2 (`git push -u origin rev2`). Never commit to, merge into or push main: main is the 2026-12-01 submission until the user merges rev2.
2. Read AFE/NOTES.md Decision 55 first: it is the brief for this revision (frame 1110 x 1110 um from E02_A.def, per-bit DAC driver sizing, decap on the ADC-main rail, two ENOB numbers). Also read AFE/layout/reports/L3b.md sections 1 and 8 (the as-built results this revision improves).
3. Scratch: `export AFE_SCRATCH=/tmp/rev2_scratch AFE_SLOTS=2; mkdir -p $AFE_SCRATCH`. /foss/designs (the Mac disk) has only a few GB free: large files (.raw, .npz, PEX netlists > 20 MB) stay in $AFE_SCRATCH; commit only small files. Check `df -h /foss/designs` before every heavy step; below 1.5 GB: stop and report. x2lib.py writes to AFE/adc/sim/.ptmp: make that git-ignored directory a symlink to $AFE_SCRATCH/x2ptmp before running x2 scripts, and restore it to an empty directory at the end.
4. Memory ~8 GB: at most 2 ngspice / magic jobs at once. One ngspice thread per job (job-local .spiceinit with `set num_threads=1`). Keep `.options abstol=1e-12`. `timeout` on every long run (90 min per simulation, 2 h per PEX).
5. Never `pkill -f` / `pgrep -f` with a pattern that matches your own shell or wait loop; wait on PIDs.
6. Numbers in reports: every value with its corner and its source log; say ESTIMATE for anything not simulated. Plain-language first section (8 lines at most).
7. Stop at the end of the phase with a short summary (per acceptance item: value, limit, PASS / FAIL), the wall-clock time and the commit hashes. Do not start the next phase.
```

## R2A: baseline measurements (analysis only, about 3 h)
```
Phase R2A (Decision 55d and the "before" numbers for 55b / 55c). Measure, change nothing in any cell, layout or limit.
1. ENOB, two numbers, from the extracted netlists (AFE/layout/sim/flow/adc_ch.pex.spice, amp_ch.pex.spice), typ / ff85 / ss-40:
   (a) ADC ALONE: coherent sine at the ADC input (ideal source), amplitude near full scale of the usable input range (state it) and at 450 mV pk (the amplifier's test amplitude); SNDR, SFDR, HD2 / HD3, ENOB raw, ENOB full-scale-referred (say how).
   (b) CHAIN electrode -> code: the X2 S3 / top_e2e sine method (450 mV pk at the ADC input), amplifier noise included (analytic, as X2 S3, or transient noise if feasible: say which).
   Use N >= 256 coherent samples where run time allows; state N.
2. ADC linearity, ADC alone, extracted netlist, typ / ff85 / ss-40: full transfer by a fine ramp or a dense DC sweep over the whole input range (at least 4 points per LSB around every bit boundary of bits 6-11; coarser elsewhere is fine if stated): INL, DNL, missing codes, the step at every bit boundary (1024, 1536, 2048, 2560, 3072 and the 512-multiples), offset, gain error. Then a Monte-Carlo DNL / INL estimate with the D2 mismatch model (A_C 0.5 %*um, >= 50 chips at typ; label it ESTIMATE): fraction of chips with |DNL| > 1 LSB and with a missing code.
3. Decap inventory from AFE/layout/top/dbs_afe_top.gds and the LVS netlist: units, pF and um2 per rail (VDD ADC-main, VDD analog, vdd_dac), and the free area in the 1110 x 1110 um frame of AFE/review/sim/organizer/E02_A.def (the core stays at x = 150 um): how many 22.16 x 22.41 um units fit where, and their distance (strap resistance) to the ADC-main rail.
4. Cin 20 pF fit check (Decision 55e, ESTIMATE, change nothing): the 20 pF amp_ch was 218.75 x 309.25 um (R6, lay=5) against the 222 x 274 um slot. Can a 20 pF amp_ch fit in the 1110 x 1110 frame without making any row taller (for example a wider, shorter re-pack of the four Cin pieces using the extra 205 um of width)? Give the smallest slot it would need, a candidate tiling checked with floorplan.py (a copy in $AFE_SCRATCH, not the committed floorplan), the margin left, and what it would cost in decap area. Verdict: FITS WITH MARGIN / TIGHT / DOES NOT FIT. Do not re-lay out the amplifier.
Report AFE/layout/reports/R2A.md (TEMPLATE.md sections), Results-log row in AFE/NOTES.md, commit, push rev2, stop.
```

## R2B: per-bit DAC driver sizing and adc_ch re-layout (about 6-8 h)
```
Phase R2B (Decision 55b). Start from the R2A report (its bit-boundary steps are the "before").
1. Design (schematic level, ADC alone, closed loop, the X2 testbenches AFE/adc/scripts/x2_inl_step.py and x2_adc.py with overrides in $AFE_SCRATCH): make dac_sw driver widths PER BIT (scaled with the bit weight for the MSB group bits 6-11 and the bits whose steps R2A shows, matched PMOS / NMOS on-resistance). Sweep a small set of candidates (at most 6), typ first, then ff85 and ss-40 for the best two. Acceptance: step at every bit boundary <= 0.5 LSB at all three corners, INL below 2.05 V <= 1.0 LSB, code offset reported (smaller is better, not a limit), settling at the end of the sample window no worse than before, supply: re-run the X2 S4 supply check (as-built supply model AFE/layout/sim/post/supply_model*.json) at typ and ff-40 with the new drivers and report dt_max next to L3b's 0.053 / 0.773 LSB. Pick ONE sizing; write the choice and its numbers in AFE/adc/NOTES.md "R2B findings".
2. Apply it to the source netlists the way every earlier change was applied (the dac_sw cell and its parameters, mk_lvs_netlists.py references regenerated, check_lvs_netlists.py PASS), then re-lay out adc_ch with its generator (no hand-drawn GDS). If adc_ch no longer fits its 222 x 104 um slot: first try a re-pack inside the slot; if it cannot fit, write in the report the smallest slot it needs and STOP before changing the floorplan (R2C re-tiles with the extra 205 um).
3. L1a + L1b for the new adc_ch: DRC with antenna 0, LVS match, PEX, the L1b post-layout testbenches, gates L1a and L1b. Then repeat R2A items 1(a) and 2 (ADC alone, extracted, typ / ff85 / ss-40) and put the before / after table in the report.
Report AFE/layout/reports/R2B.md, findings, Results-log row, commit, push rev2, stop.
```

## R2B2: amp_ch at Cin 20 pF (Decision 55e, about 4-6 h)
```
Phase R2B2 (Decision 55e: the user chose Cin 20 pF; R2A section 4.4 shows the 20 pF amp_ch fits the 222 x 336.88 um slot). Amplifier only; do not touch adc_ch or the R2B driver change. Keep every 20 pF change in its own commits so it can be reverted as a block.
1. Parameters and references: undo the Cin part of R6 (commit 1cffa5e; read it and 343eb85 first): CF1V 150f -> 200f in AFE/amp/spice/afe_params.spice; make the *_cin20 files in AFE/layout/baseline the active baselines (keep the 15 pF ones as *_cin15); the noise limits in accept_limits.json stay as they are, but report the margin against the original 2.0 uV at every corner; regenerate the LVS references with mk_lvs_netlists.py --cin for the 20 pF pieces (70.65 um, the 20 pF layout's value; check it against ce3560d) and check_lvs_netlists.py PASS; xcheck Cin rows OK.
2. Layout: regenerate amp_ch with AFE/layout/amp/mk_amp_ch.py at cint=70.65 (the CURRENT generator, so the antenna fix c50e3b6 and later fixes stay; do not reuse the ce3560d GDS). It must fit 222 x 336.88 um (floorplan.json cells.afe_ch.sub.amp_ch); if the current packing does not fit, re-pack inside that slot. Update AFE/layout/top/mk_afe_ch.py (AMP_BOX, AMP_ORG, the amp_ch pin_y offsets) for the new cell; check the amp_out route to adc_ch (gap about 21 um instead of 57).
3. Verification: DRC variant D with antenna 0, LVS match, under_cin_clean true, floorplan.py check PASS, gate L2a PASS; PEX and the L2b post-layout testbenches at typ / ff85 / ss-40 against the 20 pF baselines, gate L2b PASS (noise, gain, f_lo, f_hi, PM, PSRR, THD, reset, power-up). Then mk_afe_ch.py and the afe_ch cell DRC / LVS.
4. FALLBACK: if any of DRC / LVS / slot fit / gate L2a / gate L2b fails after ONE fix attempt, git revert the 20 pF commits (back to 15 pF, everything as before this phase), write why in the report, and stop. Do not change a limit to make 20 pF pass.
5. Report a before / after table (15 pF as built, L3b numbers / 20 pF post-layout): input noise at 3 corners (and margin to 2.0 uV), gain, f_lo, f_hi, PM, amp_ch size, amp_out route length. Update README noise statements only if 20 pF is kept.
Report AFE/layout/reports/R2B2.md, findings, Results-log row, commit, push rev2, stop.
```

## R2C: 1110 x 1110 um frame, decap, top, full checks, submission files (about 6-8 h)
```
Phase R2C (Decisions 55a, 55c, 55d, 55e). Start from R2A (decap inventory), R2B (new adc_ch) and R2B2 (amp_ch at 20 pF, or 15 pF if it fell back).
1. Frame: point AFE/layout/scripts/top_frame.py at AFE/review/sim/organizer/E02_A.def (1110 x 1110 um, pins unchanged); keep the core at x = 150 um unless R2B asked for a re-tile (then re-tile inside the frame, floorplan.py check PASS).
2. Decap: the ADC-main rail gets at least 74 units (117.9 pF): re-net existing units where the strap allows and add units in the free east area with short, wide straps (report the strap resistance). Add more on vdd_dac / ADC-main if it helps the supply check; nothing under or over sensitive amplifier nodes. LVS references with the new counts (mk_lvs_netlists.py --decap-n ...).
3. Top: mk_top.py frame=1 with the new adc_ch and decap; DRC with antenna 0, LVS match, pins exactly on the E02_A.def rectangles (check_def_pins.py), check_top.py PASS.
4. Checks on the new top (L3b set, AFE/prompts/layout_run.md L3b block, verification only, no ladder unless the user says): full-chip PEX, supply ff-40 3.6 V as built at SCLK 2 MHz AND 3 MHz (acceptance dt_max <= 0.5 LSB at both), supply typ, top_e2e (3 corners), top_xtalk typ, top_pwrup8 and top_stim typ. Then the final ENOB (both numbers) and INL / DNL / steps (R2A method) on the new extracted netlists. Chain ENOB: start the record only after the amplifier has settled (R2A's typ chain had its largest spur in bin 1, i.e. low-frequency drift of a not-yet-settled amplifier, not distortion): settle at least 5 high-pass time constants or use the reset, and show bin 1 is not the largest spur; report the chain number both with and without amplifier noise.
5. Submission files on rev2 only: gds/dbs_afe_top.gds, spice/, verilog/gl/ from the new top, info.yaml unchanged in pins (block size in the comments), check_submission.py PASS, README numbers updated. Do NOT rename the top cell (the user decides after the TA answers).
Report AFE/layout/reports/R2C.md with a before (12/1 submission) / after table for ENOB, INL, DNL, bit-boundary steps, supply dt at 2 and 3 MHz, decap pF and um2 per rail, input noise and Cin. Findings, Results-log row, commit, push rev2, stop.
```
