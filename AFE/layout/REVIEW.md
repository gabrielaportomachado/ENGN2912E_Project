# REVIEW.md: feedback to the layout phases

Written ONLY by the user / the monitoring session. A phase never edits this file. Every phase starts with `git pull`, reads this file and applies every open item addressed to it or to
an earlier phase BEFORE its own work (a fix to a finished phase is redone and that phase's gate re-run first), then lists the items it handled in section 9 of its report
AFE/layout/reports/<phase>.md. `gate.py` fails while an open item for the phase (or an earlier one) is not listed in a report's section 9.
ACCEPT.md is IN FORCE (user, 2026-11-20) and is reviewed after the fact: changes to it, to the limits or to a protected file arrive here as items.

Item format (one per heading; the target is a phase, several phases separated by commas, or `all`):

    ### R1 (2026-11-21) to L2b: <short title>
    Status: open
    <what to do, why, evidence>

The monitoring session sets `Status: closed` once it has seen the item handled.

## Items

### R1 (2026-11-20) to all: 8-channel closure plan (Decision 48), order of work
Status: closed (monitoring 2026-11-21: superseded by Decision 52 (4 channels, 605 x 1110 um); its order of work R2 .. R7 is done and the N = 8 checkpoint rule no longer applies)
The as-built cells do not fit 8 channels in the 1000 x 1000 um outline (L1a report section 8: amp_ch 218.75 x 309.25, adc_ch 265.85 x 126.25 against the 235 x 375 um channel slot). The user keeps N = 8 (Decision 48). Do the items in this order, one phase session each, gate + report + push after each: R2 (floorplan) -> R3 (afe_dig re-harden) -> R4 (Cin 15 pF, then amp_ch rework) -> R5 (adc_ch re-pack) -> then L2b and L1b on the NEW cells -> L3a. Do not run L2b / L1b / L3a on the current cells (wasted PEX). CHECKPOINT (deadline now 2026-11-30, Decision 49): a cell that misses its budget by more than 3 % in either dimension gets ONE more re-pack attempt in a fresh session; if it still misses after that, or R4's simulations fail a Decision 1 target, write AFE/layout/BLOCKED.md with the as-built sizes / numbers and stop that line (the user decides between more rework and N = 4, ladder A-6); the other items may continue.

### R2 (2026-11-20) to L3a: tightened floorplan for 8 channels
Status: closed (monitoring 2026-11-20: handled, merged in c18ea08, floorplan.py check 16 PASS)
Run `python3 AFE/layout/scripts/floorplan.py build --set ring=26 bias_corr=12 strap_corr=25 dig_h=80 ch_pitch=237 adc_h=104` (checked by the monitoring session: channel slot 237 x 397 um, amp_ch <= 222 x 285, adc_ch <= 222 x 104, afe_dig 820 x 80 at 51 % utilisation, bias_genc <= 108 x 110; `floorplan.py check` gives 15 PASS and ONE FAIL: 3e, pins DOUT_IN / VDD touch on the west edge). Fix 3e by changing only the west pin parameters (pin_pitch_w / pin_y0_w or the pin order inside the organizer template rules) until `floorplan.py check` is all PASS; update SPEC.md to the new numbers; commit floorplan.json + SPEC.md. The amp / adc split of the 389 um (amp_h + adc_h) may be moved by up to 10 um between the two cells (`adc_h`) once R4 / R5 know their real heights; the outline stays 1000 x 1000 um.

### R3 (2026-11-20) to L1d: re-harden afe_dig at 820 x 80 um
Status: closed (monitoring 2026-11-21: handled on branch worktree-r3-dig; 80 um does not route, afe_dig 819.84 x 101.92 um, gate L1d PASS; the height conflict goes to R7)
Re-run the frozen L1d recipe with the macro height 80 um (die 820 x 80, pins per the new floorplan.json from R2). All L1d checks again: STA at 5 corners, tap-delay limits (a) >= 21.0 ns, (b)/(c) >= 20.0 ns, max-slew / max-cap 0, KLayout DRC variant D 0, run_tb_audit.sh gls (only the 4 known assertions), LVS, regenerate the LVS top with --dig-netlist. If the routing fails at 80 um, try 85 / 90 um and report; each 10 um above 80 must come out of adc_h or amp_h (tell R5 / R4 in the report). Merge branch worktree-l1d-dig into main first if it is not merged.

### R4 (2026-11-20) to L2a (then L2b): Cin 20 pF -> 15 pF, then amp_ch to <= 222 x 285 um
Status: closed (monitoring 2026-11-21: step 1 on worktree-r4-amp-cin15, finished by R6)
Decision 48 (circuit change approved by the user): in AFE/amp/spice/afe_params.spice set `.param CF1V=150f` (was 200f); CIN_RATIO stays 100, so Cin1 = Cin2 = 15 pF and the stage-1 gain stays 100 (60 dB channel). Nothing else in the circuit changes. Step 1, simulate BEFORE any layout (schematic, typ 27 / ff 85 / ss -40, common rule 8, the golden testbenches AFE/layout/tb/tb_amp_*.py with --netlist schematic): gain (60 +- 1 dB; if the parasitic absorbed by CF1V moves it by more than 0.3 dB, trim CF1V in 5 fF steps and say so), f_lo <= 0.5 Hz, f_hi >= 300 Hz, noise <= 2 uV (0.5-300 Hz), PM, THD, PSRR, reset recovery with the one-shot, power-up with RST_AMP 100 ms, and AFE/adc/scripts/x2_s1.py typ (amp -> ADC). Write the new numbers next to the 20 pF baselines; then REPLACE the amp baselines in AFE/layout/baseline/ with the 15 pF ones (keep the old files as *_cin20.json) so that compare.py / gate.py use them. Update the noise / f_lo statements in AFE/adc/README.md and info.yaml / README.md if they quote them. If any Decision 1 target fails: stop, BLOCKED.md (checkpoint of R1). Step 2: regenerate the LVS reference with `mk_lvs_netlists.py --cin 2,W,L` for two pieces of 7.5 pF each on the 5 nm grid (W = L chosen for capacitance, as F1 did; state it), re-run check_lvs_netlists.py. Step 3: re-run the amp_ch generator with the smaller Cin block and the full cell width 222 um (ladder A-3), target <= 222 x 285 um, DRC 0, LVS match; keep all L2a rules (summing nodes on the top plates, nothing under the plates, identical minimum-area pseudo-R devices, ABBA pair with dummies). Report the block table vs the old one.

### R5 (2026-11-20) to L1a: adc_ch re-pack to <= 222 x 104 um
Status: closed (monitoring 2026-11-20: handled on branch worktree-r5-adc-repack 46a9ada, adc_ch 219.50 x 103.67 um, DRC 0, LVS match)
Re-pack adc_ch (no circuit change) to the budget of the new floorplan (R2; 222 x 104 um, or the adc_h that R2 / R3 / R4 report). The DAC array (about 8.5k um2) and Cref (about 3.6-3.8k um2) are at their estimate; the overshoot is in the driver rows (3,567 um2 vs F1 391), the comparator (4,791 vs 877) and vhalf (2,813 vs 1,415), plus packing: use the L1a report's own proposals (multi-finger driver rows, the column below Cref, vhalf pitch 2.2 um instead of 3 um, cell width = 222 um) and keep the comparator symmetric. DRC 0, LVS match against AFE/layout/lvs/adc_ch.spice, all L1a keep-outs. Report the block table vs the L1a one.

### R6 (2026-11-20) to L2a (R4), then L2b: Cin 15 pF adopted, ff 85 C noise allowance 2.2 uV (Decision 50)
Status: closed (monitoring 2026-11-21: handled on branch worktree-r6-amp-cin15; amp_ch 220.25 x 284.25 um at Cin 15 pF, gate L2a PASS against the R2 budget 285 um)
Unblocks R4 (BLOCKED.md of branch worktree-r4-amp-cin15). The user accepts Cin = 15 pF with the hot-corner noise miss. Do, on top of main (merge worktree-r5-adc-repack into main first if it is not merged):
1. Merge branch worktree-r4-amp-cin15; set `.param CF1V=150f` in AFE/amp/spice/afe_params.spice; move the 20 pF amp baselines to AFE/layout/baseline/*_cin20.json and copy AFE/layout/baseline_cin15/* into AFE/layout/baseline/ (fix the `log` paths inside); remove AFE/layout/BLOCKED.md (its content goes into report L2a.md section 6).
2. Limits (ACCEPT.md and accept_limits.json together, the gate checks they agree): amplifier noise (noise_d8, 0.5-300 Hz) <= 2.0 uV at typ 27 C and ss -40 C as before; at ff 85 C <= 2.2 uV, for the schematic AND post-layout (L2b), replacing the 2.05 uV R-3 allowance for that corner. Every other limit unchanged.
3. Continue R4 at its step 2 (LVS reference with `mk_lvs_netlists.py --cin 2,61.15,61.15` or the exact grid value R4 computed, check_lvs_netlists.py) and step 3 (amp_ch re-layout, target <= 222 x 285 um; first lever the shorter Cf1 strip R4 named). The adc_ch of R5 uses all 104 um, so amp_h must stay <= 285 um unless R3 frees height.
4. Update the noise statements (AFE/adc/README.md, README.md, info.yaml if quoted): Cin 15 pF, 1.89 / 2.14 / 1.73 uV (typ / ff 85 / ss -40, Decision-8 figure), the ff 85 C miss accepted by Decision 50.
List R6 and R4 in report L2a.md section 9; run `python3 AFE/layout/scripts/gate.py L2a` until PASS; commit and push.

### R7 (2026-11-21) to L3a: close the 8-channel floorplan with the as-built cells
Status: closed (user 2026-11-21: overtaken; no action for L3a. After R6b (amp_ch 220.75 x 273.25 um) the as-built cells fit: on main c02aa48 `floorplan.py check --gds amp_ch=... adc_ch=... --dig-pins ...` 20 PASS, 0 FAIL with afe_dig 819.84 x 101.92 um; levers (a)-(d) not used; the >= 0.5 um margin rule is waived for the as-built cells: adc_ch 0.33 um, amp_ch 0.79 um of height margin)
Problem: the as-built cells do not fit together. afe_dig 819.84 x 101.92 um (R3: nothing below 98 um routes, GRT-0116), amp_ch 220.25 x 284.25 um (R6, built against the R2 budget 285), adc_ch 219.50 x 103.67 um (R5, budget 104, no slack). With dig_h 101.92 the channel slot loses ~11 um per row (R3 set amp_h <= 274.04): about 10.2 um per row (~22 um in total) is missing. Do NOT re-lay out amp_ch, adc_ch or afe_dig unless every floorplan lever below fails.
First: merge worktree-r3-dig and worktree-r6-amp-cin15 into main (both regenerated AFE/layout/lvs/: the second merge re-runs `mk_lvs_netlists.py` with BOTH the --dig-netlist of R3 and the --cin of R6 plus --decap-n, then check_lvs_netlists.py PASS). Expect `floorplan.py check --gds amp_ch=... adc_ch=... afe_dig=...` to FAIL on height until this item is done.
Levers, in this order, pre-approved (ACCEPT.md A-2 / A-4 / A-5 and Decision 46c), until `floorplan.py check --gds` with all three as-built cells is ALL PASS with >= 0.5 um margin in every slot:
(a) DECAP UNDER THE Cin PLATES (Decision 46c, LP test cell lp_cin_decap): move decap units out of the strap corridors into the area under the Cin pieces of each amp_ch (kept free of devices and Metal1-3 by L2a / R6; check that it still is), over a continuous vss Metal3 shield between the decap and the Cin bottom plates (the driven rec / ref / v1 side, Decision 46a). The decap there belongs to the strap that L3a can reach without crossing a 20 um keep-out; the totals of Decision 44d (>= 0.125 nF ADC-main, >= 0.1 nF ADC-DAC, 4c of floorplan.py check) must still hold, and the DAC-strap share must stay within ~150 um of its adc_ch; shrink strap_corr by what the decap row no longer needs (keep the straps, the control wires and their spacing). Prove on a test cell that Magic extracts one amp_ch Cin block + shield + decap with the right devices (flow.py lvs) before using it.
(b) Corridor trims: bias_corr 12 -> 10, strap_corr further if (a) leaves room; ring stays 26 (pins, west decap bank).
(c) WIDER, FLATTER MACRO: relocate bias_genc (108 x 110) out of the middle band (e.g. into the space freed by (a) at the east end of a strap corridor, or the east ring lane if the bias trunk allows) and re-harden afe_dig wider (up to the 948 um core width) and lower with the frozen recipe (`mk_dig_cfg.py --w/--h`); all L1d checks again, gate L1d PASS.
(d) Only if (a)-(c) fail: 10 um of height may move to amp_ch with an amp_ch re-pack, or write BLOCKED.md with the as-built numbers and the best floorplan found (R1 checkpoint; the user decides vs N = 4).
Record the final floorplan in floorplan.json / SPEC.md (floorplan.py build only), say which levers were used and their cost in report sections 6 / 7 (AFE/layout/reports/R7.md), and what L3a / L3b must verify (decap coupling into the Cin bottom plates: L3b supply / crosstalk runs; strap IR drop). Commit and push.

### R10 (2026-11-21) to L3a: host offset rule +-300 LSB (Decision 51, user-approved, missing from the applied R8)
Status: closed (monitoring 2026-11-21: applied by R16, see AFE/layout/reports/R16.md section 9; merged into main)
The as-built amp_ch has an offset of up to 181 / 96 / 182 mV (~226 LSB) after power-up in the junction-area convention (L2b amp_pwrup_junction), which the current host rule (+-200 LSB, else repeat RST_AMP) would answer by resetting forever. Change the HOST RULES everywhere they are stated (README.md steps 4 and 6, AFE/adc/README.md, ACCEPT.md section 2, info.yaml / test plan / export answers if quoted): after RST_AMP the host checks every channel; a channel within +-300 LSB of mid-scale (codes 1748-2348, about +-242 mV) is accepted and its mean is subtracted in software; outside +-300 LSB, or drifting by more than 20 LSB/s, repeat RST_AMP (at most 3 times, then flag the channel); the same check runs during recording. Documentation only, no limit or circuit change. List R10 in the L3a report section 9.

(An earlier R6 with extra adc_ch levers was withdrawn unused on 2026-11-20 - R5 fit without it - and its number reused for the Cin 15 pF item above; see git history 1a1c17a.)

## Team review (2026-11-21): L2b and L1b post-layout results - ACCEPTED by the user / team, now items R8 and R9
Drafted by the monitoring session; the user and the team accepted it on 2026-11-21. The old limits are kept in AFE/layout/accept_limits_pre_R8R9.json and in the tables below.
Both phases are DRC 0 / LVS match / PEX clean and both cells WORK after layout; each misses a few limits by small margins and wrote BLOCKED.md on its branch
(worktree-l2b 12f8be4, worktree-l1b-adc-post c636acf; not merged). Full evidence: AFE/layout/BLOCKED.md, AFE/layout/reports/{L2b,L1b}.md and AFE/layout/sim/post/compare_{L2b,L1b}.md on those branches.
Proposal: accept the as-built cells, loosen the limits below, and move on to L3a (another re-layout would cost a full phase cycle each, and both cells fit their slots with < 1 um to spare).

### R8 (2026-11-21) to L2b: accept the as-built amp_ch post-layout numbers, L2b option C
Status: closed (monitoring 2026-11-21: applied, Decision 51; compare L2b PASS, gate L2b PASS; old limits AFE/layout/accept_limits_pre_R8R9.json)
Passes: gain 59.82 / 59.84 / 59.84 dB (typ / ff 85 / ss -40), f_lo 0.24-0.28 Hz, f_hi 408-973 Hz, noise_d8 1.902 / 2.153 / 1.742 uV (limits 2.0 / 2.2 / 2.0), PM >= 76.9 deg, THD 0.04 / 0.94 / 0.05 %.
| check | post-layout | current limit | proposed |
|---|---|---|---|
| amp_pwrup err_1s_mv | 30.3 / 18.2 / 19.8 mV | <= 10 | <= 50 (ladder R-6, already pre-approved) |
| amp_reset t_1mv (os0 / os1m / os10m), amp_reset_host os10m | 1.22-1.32 x the limit | 4.5 / 4.5 / 6.5 s | x 1.5 (ladder R-7, already pre-approved) |
| amp_thd out_min_v (typ, ss -40) | 1.1803 / 1.1783 V | <= 1.17 | <= 1.19 (cause: the 0.2 dB gain loss compresses the swing) |
| amp_psrr supply_gain_50hz (typ, ff 85) | 0.636 / 0.665 | 0.38 .. 0.62 | 0.32 .. 0.68 (cause: 1-4 fF unequal vdd / vss coupling of vn / vp; ESTIMATE: board-ripple requirement still met) |
| amp_pwrup_junction err_1s_mv | 181 / 96 / 182 mV | <= 50 | not gating: junction convention = risk view of ACCEPT.md section 2; covered by host rule 6 (repeat RST_AMP when a channel leaves mid-scale +-200 LSB) and first-silicon test 4 |
Keep L2b's kit fixes (flow.py pex 1 TOhm bleeders on capacitor-only nodes; lptb.py Cin probe anchors 61.15 um).

### R9 (2026-11-21) to L1b: accept the as-built adc_ch post-layout numbers, L1b option 1
Status: closed (monitoring 2026-11-21: applied, Decision 51; compare L1b PASS, gate L1b PASS; old limits AFE/layout/accept_limits_pre_R8R9.json)
Everything passes except linearity at three corners (cause: uneven coupling of the b6 / b7 / b8 exits to the DAC top plate; L1b already trimmed b11, 7 -> 5 FAIL).
| check | post-layout | current limit | proposed |
|---|---|---|---|
| adc_codes inl_lo_lsb ff -40 / ss 125 | 1.096 / 1.053 LSB | <= 1 | <= 1.2 |
| adc_codes inl_lo_lsb ff 85 | 3.079 LSB | <= 2.5 | <= 3.1 |
| adc_codes inl_code_lo_lsb ff 85 | 2.970 LSB | <= 2 | <= 3.0 |
| adc_steps step_2048_lsb ff 85 | 2.295 LSB | <= 2.0 | <= 2.5 (ladder Q-2, already pre-approved) |
README / Decision 43c claim becomes INL <= 1.1 LSB (typ 0.95) below 2.0 V, ff 85 C noted separately. For consistency the same ff 85 C INL limit applies to top_e2e inl_lo_lsb (L3b): 2.5 -> 3.1.

#### Correction to R7 (L3a): the cells now fit - DONE: R7 closed by the user 2026-11-21 (margin rule waived for the as-built cells)
R7 was written before the merges of R3 / R6 / R6b. On main 6a969a0: amp_ch 220.75 x 273.25 in 222 x 274.04, adc_ch 219.50 x 103.67 in 222 x 104, afe_dig 819.84 x 101.92;
`floorplan.py check --gds amp_ch=... adc_ch=... --dig-pins ...` 20 PASS, 0 FAIL. Levers (a)-(d) are not needed. Only open point: R7's ">= 0.5 um margin in every slot" (adc_ch has 0.33 um height):
proposed: accept 0.3 um, or use lever (b) bias_corr 12 -> 10 to give adc_h the room. (The paused 98 um macro attempt, worktree r3-dig98, uncommitted, would free 3.92 um but is not needed.)

#### How R8 / R9 are applied
One session: merge worktree-l2b and worktree-l1b-adc-post into main, apply R8 / R9 to AFE/layout/accept_limits.json and ACCEPT.md together, remove BLOCKED.md (content into the reports, section 6), restate the claims in README.md / AFE/adc/README.md, re-run `gate.py L2b` and `gate.py L1b` to PASS, commit, push. Then L3a.

### R11 (2026-11-21) to L3a: Decision 52 step 1, 4-channel top netlist, 16 pads, LVS references
Status: closed (monitoring 2026-11-21: done at the user's request; report AFE/layout/reports/R11.md; floorplan check 16 PASS, top sim PASS, check_lvs_netlists A / B / C PASS)
Decision 52: AFE/top/dbs_afe_top.v (protected) to 4 channels with the 8-channel logic and cmp_q[7:4] tied low, AFE/top/tb_top.v, info.yaml (16 pads), mk_lvs_netlists.py channel count from the top, AFE/layout/lvs/ regenerated (provisional macro black box until the macro is re-hardened). The 8-channel state is tag checkpoint-n8-final.

### R12 (2026-11-21) to L3a: Decision 53, REC[3:0] pads back (20 pads)
Status: closed (monitoring 2026-11-21: done at the user's request; report AFE/layout/reports/R12.md; floorplan check 18 PASS, top sim PASS, check_lvs_netlists A / B / C PASS, amp_ch LVS still matches)
AFE/top/dbs_afe_top.v (protected): REC[3:0] ports, afe_ch.rec a port; tb_top.v reads REC from the ports; info.yaml 20 pads; floorplan.py rec_pads (REC pin per channel at x 118 um of the slot); AFE/layout/lvs/ regenerated. OPEN for before L3a: the pad-loading simulation of the amplifier input (Decision 53 risk).

### R13 (2026-11-21) to L3a: REC pad loading on the amplifier input (Decision 53 risk), simulation only
Status: closed (monitoring 2026-11-21: done and merged; report AFE/layout/reports/R13.md; REC open pad harmless, 10 MOhm probe fails; board rule PROPOSED in README, the REC buffer question is deferred until a first L3a layout)
Decision 53 puts an analog pad on each channel's rec node (record TGATE OUT = amp_ch.rec = the amplifier input). Quantify what the pad does to the amplifier BEFORE L3a. Simulation only: no layout, cell, design-netlist (AFE/amp/spice, AFE/adc/spice) or limit (accept_limits.json / ACCEPT.md) change.
1. Pad model: the analog pad of the PDK IO library (the asig cell in /foss/pdks/gf180mcuD/libs.ref/gf180mcu_fd_io/spice/gf180mcu_fd_io.spice; state the cell name and what it contains: ESD devices, resistors), plus bond wire 2 nH + 0.25 ohm, package / board 2 pF and an OPEN external end (the board rule will be 'high-impedance probe only'); a second case with a 10 pF / 10 MOhm scope probe. If the PDK cell cannot be simulated, use its ESD diodes as PDK diode devices with the cell's sizes and say so. Pad supplies = the chip VDD / VSS.
2. Runs, typ 27 / ff 85 / ss -40 (common rule 8), on BOTH the schematic and the post-layout amp_ch (AFE/layout/sim/flow/amp_ch.pex.spice, the L2b netlist; flow.py pex is already done), with the pad model on rec and, for comparison, without it: the golden amplifier testbenches AFE/layout/tb/tb_amp_{ac,noise,psrr,thd,loop,pwrup,reset}.py and the junction-convention runs (--junction) of ac / pwrup / reset. Add the pad model through a NEW option of AFE/layout/tb/lptb.py (e.g. --rec-load <spice file>, default none = unchanged behaviour, so every existing baseline and gate stays byte-identical); outputs under AFE/layout/sim/recpad/ (not AFE/layout/baseline, not AFE/layout/sim/post).
3. Also: (a) the REC park while the record switch is open (stimulation mode), with the pad leakage at ff 85: does the park still hold rec, and how fast does the channel recover after the switch closes; (b) the record path E -> TGATE -> rec with the pad capacitance: bandwidth and the 0.5-300 Hz noise added by the TGATE Ron x pad; (c) the pad leakage current at each corner and its DC effect on rec.
4. Judge every number against the CURRENT limits (Decision 51 / accept_limits.json, compare.py-style table with the delta caused by the pad). If something fails, evaluate (what-if, simulation only) a series resistor between rec and the pad (e.g. 10 / 100 kOhm poly) and report what it fixes and costs; do not decide, do not write BLOCKED.md for this.
Report AFE/layout/reports/R13.md (the 10 sections), '## R13 findings' + a Results-log row in AFE/NOTES.md. Commit only AFE/layout/tb/lptb.py, AFE/layout/sim/recpad/, AFE/layout/reports/R13.md and AFE/NOTES.md; push.

### R14 (2026-11-21) to L3a: Decision 54, real 4-channel digital RTL + the new 80-SCLK SPI frame, macro re-hardened
Status: closed (monitoring 2026-11-21: done and merged; report AFE/layout/reports/R14.md; gate L1d PASS; macro 424.48 x 86.24 um confirmed by the user)
Read Decisions 52, 53 and 54 of AFE/NOTES.md first: Decision 54 defines the frame bit by bit (normative); implement exactly that. This item changes protected files (AFE/adc/rtl, AFE/top/dbs_afe_top.v, AFE/dig/afe_dig.v): name each in section 9 of the report.
Do NOT touch the analog cells (AFE/layout/amp, AFE/layout/adc), the R13 files (AFE/layout/tb/lptb.py, AFE/layout/sim/recpad) or the limits. A parallel session (R13) edits AFE/NOTES.md: `git pull --rebase` before every push and keep both sets of text.
1. RTL: adc_clkgen with a parameter N (default 8: the legacy adc8_top must compile and tb_adc8 must still PASS unchanged); new AFE/adc/rtl/adc_top.v #(parameter N = 4) implementing the Decision 54 frame (frame counter to 16 * (N + 1), config word with WR, status word with the sync pattern and a DOUT bit 15 valid at edge 1, commit at edge 17 only if WR = 1, channel words {ID[1:0], 2'b00, code}, edges beyond the frame ignored, CS rising / RSTN behaviour as before); dbs_ctrl #(.N(N)) is used as is. Remove the AUDIT-era assumptions of 8 channels (EN width, 3-bit ID) wherever they are in the new files.
2. RTL verification: (a) a new self-checking AFE/adc/tb/tb_adc_top.v (frame bit by bit, WR = 0 and WR = 1, the sync pattern, IDs, a frame with fewer than 17 edges, extra edges, CS rising mid-frame, RSTN, DOUT preload, DOUT changes only on SCLK falling edges, DOUT_OE = ~CS, several codes and the 4 staggered conversions) PASS; (b) conversion-phase equivalence: with the same cmp_q responses, the legacy adc8_top and adc_top N = 4 give identical rst_sw, tg_on, dac_gp, dac_gn, dac_gdn, cmp_clk for channels 0-3 over edges 1..16 of the frame (the per-channel SAR logic must not change); (c) AFE/top/tb_top.v and AFE/top/dbs_afe_top.v for the new frame (80 edges, WR, status word, 4 channels, no cmp_q[7:4] tie), `bash AFE/top/run_top_sim.sh` RESULT PASS.
3. Macro: AFE/dig/afe_dig.v = dbs_ctrl #(.N(4)) + adc_top #(.N(4)) + the one clock buffer + the switch output pairs + the 15 pad-control tie cells exactly as the current file has them (read it first), all per-channel vectors N wide; update AFE/dig/mk_top_dig.py, tb_padctl.v and run_top_sim.sh dig; `bash AFE/top/run_top_sim.sh dig` -> EQUIV PASS. Re-harden with the frozen recipe (bash AFE/dig/run_dig.sh final, mk_dig_cfg.py): width 425 um (the strap-corridor decap row needs about 408 um, floorplan check 4d), the SMALLEST height that routes cleanly (try 150, 120, 100 ... one step at a time; no CTS, ladder C-1); all L1d checks again (STA at 5 corners, tap limits (a) >= 21.0 ns, (b) / (c) >= 20.0 ns, 0 slew / cap, KLayout DRC variant D 0, antenna structure check, LVS). Port the gate-level audit testbench AFE/review/tb/tb_audit.v (and run_tb_audit.sh) to the new frame keeping the intent of every item; the accepted failures must stay explainable: if an accepted assertion (X1.contention, X5.word0, X5.after33d, T11.crowbar) is renamed or disappears with the new frame, update DIG_ALLOWED in AFE/layout/scripts/gate.py minimally and say so in report section 7; a NEW failing assertion is fixed, not allowed. Freeze into AFE/dig/final/ (gds, pnl.v, lef, pins.json).
4. Floorplan: `python3 AFE/layout/scripts/floorplan.py build --set dig_h=<the height of step 3>` (the freed height goes to the channel slots, amp_ch / adc_ch budgets only grow; keep every other parameter), `floorplan.py check --gds amp_ch=AFE/layout/amp/amp_ch.gds adc_ch=AFE/layout/adc/adc_ch.gds --dig-pins AFE/dig/final/afe_dig_pins.json` all PASS; update the numbers of SPEC.md section 1. LVS: `python3 AFE/layout/scripts/mk_lvs_netlists.py --decap-n 74,30 --cin 2,61.15,61.15 --dig-netlist AFE/dig/final/afe_dig.pnl.v` (macro vectors are now N wide: change the R11 special case of mk_lvs_netlists.py so that vectors that are already n_ch wide are accepted, keep the 8-wide case working), then `python3 AFE/layout/scripts/check_lvs_netlists.py` A / B / C PASS.
5. Host documents: write AFE/adc/SPI_FRAME.md = the normative host interface (frame table bit by bit, timing diagram, power-up and reset sequence, a worked example of the 10 bytes in and out for one frame, the host rules that follow: 80 SCLK, mode 0 and <= 3 MHz, CS from a hardware timer, check the sync pattern and the IDs, WR usage); update the frame / host-rule lines of README.md and AFE/adc/README.md (160 SCLK, word 1 read-back, EN[7:0] -> the new frame). Do not edit the +-300 LSB host offset rule text of REVIEW R10 (another session does that).
6. Gates: `python3 AFE/layout/scripts/gate.py L1d` PASS; gates L2a, L1a, L2b, L1b still PASS (cells unchanged). Report AFE/layout/reports/R14.md with the 10 sections (section 9 lists R14 and each protected file changed), a "## R14 findings" section and a Results-log row in AFE/NOTES.md (macro die, utilisation, STA table, tap limits, power per SCLK cycle, the frame verification, the audit result). Commit only the files this item names, `git pull --rebase`, push.
Open question for the report (do not decide): which host-visible rule in README.md / ACCEPT.md section 2 / info.yaml mentions the 160-SCLK frame or EN[7:4] (list the lines).

### R15 (2026-11-21) to L3a: loose ends after R13 / R14: ADC timing re-run with the 4-channel macro, ACCEPT.md and TAPEOUT.md to the 80-SCLK frame
Status: closed (monitoring 2026-11-21: done at the user's request; report AFE/layout/reports/R15.md; compare L1b PASS 69, gate L1b PASS; ACCEPT.md limits table equals accept_limits.json)
(1) macro height 86.24 um confirmed by the user (R14 report section 7 item 1); (2) tb_adc_timing.py re-run on the extracted adc_ch with R14's AFE/dig/reports/sta_taps.json (old results kept in AFE/layout/sim/post/adc_timing_8ch_macro/); (3) AFE/layout/ACCEPT.md (protected: the L1d `trial` column, the X5.after17d assertion name, the die slot, ladder A-6) and AFE/TAPEOUT.md (SPI frame statements) restated for Decision 54; no limit value of accept_limits.json changed. The REC pad question (R13) is deferred until a first L3a layout exists (user).

### R16 (2026-11-21) to L3a: Decisions 52-54 step 3: kit, L3b testbenches, prompts and documents to 4 channels / 20 pads / 605 x 1110 um / 80-SCLK frame (includes REVIEW R10)
Status: closed (monitoring 2026-11-21: done and merged; report AFE/layout/reports/R16.md; gates L2a / L1a / L1d / L2b / L1b PASS, check_prompts PASS, compare L3b selftest 64 PASS / 1 WARN / 0 FAIL)
Read Decisions 51-54 of AFE/NOTES.md, AFE/adc/SPI_FRAME.md, AFE/layout/floorplan.json (n_ch = 4, rec_pads = true, outline 605 x 1110) and AFE/layout/reports/{R11,R12,R14,R15}.md first. The cells (amp_ch, adc_ch), the macro, the RTL, the top netlist, info.yaml, the floorplan and every limit VALUE of accept_limits.json are DONE and stay as they are: do not touch AFE/layout/amp, AFE/layout/adc, AFE/dig, AFE/adc/rtl, AFE/top, floorplan.json or the limit values. Where an old number cannot be re-derived, keep it, label it "N = 8 value, not re-derived" or ESTIMATE; never invent a number. Protected files changed here (name each in report section 9): AFE/layout/ACCEPT.md, and AFE/layout/scripts/gate.py is a kit file (say what changed).
A. Kit scripts. (1) gate.py: the L3a decap check uses the targets of floorplan.json params (decap_min_main_pF = 115, decap_min_dac_pF = 47.5) instead of the constants 115 / 95 (code and docstring); (2) check_submission.py: the pad count comes from floorplan.json (3 x n_ch + 8 = 20 with rec_pads, 2 x n_ch + 8 without), the outline text checks use 605 x 1110, no more "24 pads (Decision 45)"; (3) check_prompts.py and RUNBOOK.md follow the prompt changes of C; `python3 AFE/layout/scripts/check_submission.py --pre` runs with the 20-pad info.yaml (state which checks still FAIL only because L4 files do not exist yet) and check_prompts.py PASS.
B. L3b testbenches (AFE/layout/tb/tb_top_supply.py, tb_top_xtalk.py, tb_top_pwrup8.py, tb_top_stim.py, tb_top_e2e.py, plus the 8-channel constants of lptb.py and compare.py): make the channel count a parameter that defaults to 4 (netlist, the channel-ID checks of the 80-SCLK frame of SPI_FRAME.md with words 1-4, the supply model with the 4 ADCs and the macro charge of AFE/dig/reports/power_dig.log (17.0 pC per SCLK cycle tt), decap 117.9 / 47.8 pF as in AFE/layout/lvs/dbs_afe_top.spice, the REC pins as ports); keep the file names. Re-run the SCHEMATIC baselines of these tests at the corners the existing baselines have (AFE/layout/baseline/top_*.json), save the 4-channel results as the new baselines and keep the 8-channel files as top_*_n8.json (like the Cin 20 pF files), fix the `log` paths, run the kit self-test (AFE/layout/tb/tb_selftest.sh) and compare.py --phase L3b --selftest. Do NOT change any limit value of accept_limits.json: if a limit fails with 4 channels, report the numbers in section 8 and continue (the user decides). The L3b ladder text of ACCEPT.md that mentions 8 channels is restated in C.
C. Prompts and documents: AFE/prompts/layout_run.md (L3a / L3b / L4 prompts and common rules: 4 channels, 20 pads incl. REC[3:0], outline 605 x 1110, the bias_genc region of floorplan.json (the prompt's older 100 x 142 um loses to it), the afe_dig macro 424.48 x 86.24 um, the 80-SCLK frame, host-interface file; keep the phase structure), AFE/layout/RUNBOOK.md, AFE/layout/SPEC.md sections 2-6 (pins 37 port bits = 20 pads, REC pins, channel counts, the supply / decap numbers of floorplan.json, keep-outs, drawn sizes: the numbers must agree with floorplan.json, which wins), AFE/TAPEOUT.md CURRENT STATE (pad table: 20 pads with REC[3:0] and REC = amplifier input, outline 605 x 1110 um, area from floorplan.json, power: re-derive from AFE/review/sim/f1_power_total.log per-channel numbers and AFE/dig/reports/power_dig.log or label ESTIMATE, decap, remove the N = 8 NOTE I added on 2026-11-21 once everything above it is current), AFE/layout/ACCEPT.md (section 5 organizer defaults: 20 pads, 605 x 1110 um; ladder A-7 N = 2 text; L3b rows that name 8 channels; no limit value), README.md (title, table, block diagram, pins, host rules, test plan, board needs), AFE/adc/README.md (frame table, channel counts), documents/export_control_answers.md (channel / pad counts). Add the REC board rule as PROPOSED, not decided: "REC open, or a probe of >= 1 GOhm DC, <= 10 pF; no 10 MOhm scope probe, no AC-coupled probe, no DC source" (R13 report section 8); the REC buffer question is deferred by the user until a first L3a layout exists.
D. REVIEW R10 (host offset rule, to L3a, open): apply it exactly as written there everywhere the host rules are stated (README.md, AFE/adc/README.md, ACCEPT.md section 2, test plan, export answers), adapted to the 4-channel / WR frame (RST_AMP is a config bit written with WR = 1). List R10 in section 9.
E. Gates: gate.py L2a, L1a, L1d, L2b, L1b still PASS; compare.py --check-accept equal; check_prompts.py PASS. Report AFE/layout/reports/R16.md (10 sections; section 9 lists R16, R10 and each protected file), "## R16 findings" and a Results-log row in AFE/NOTES.md, commit only the files this item names, `git pull --rebase`, push. Checkpoint commit and push about every hour. Open question for the report (do not decide): every statement you could not update because its number needs a new simulation or a decision.

### R17 (2026-11-21) to L3a: floorplan.py description of afe_dig (left over from R16)
Status: closed (monitoring 2026-11-21: done at the user's request; floorplan.json regenerated with `floorplan.py build`, only cells.afe_dig.what changed; floorplan check 20 PASS, 0 FAIL)
The generated text said the macro was the 8-channel logic with channels 4-7 tied off (Decision 52c); since Decision 54 it is the real 4-channel logic. No parameter changed.

### R18 (2026-12-07) to L1b: APPROVED, the comparator reset precharge of R2B3 step 4 (missing code 1024), and the adc_codes baselines that follow from it
Status: closed (monitoring 2026-12-07: done by the monitoring session itself, commit 693a0ce, because the R2B3 session had already stopped when this item was written; steps 1-6 all applied, compare L1b 69 PASS / 0 FAIL, gates L1a and L1b PASS, no limit value changed. One new open item came out of step 1 and is recorded in R2B3.md section 8 for R2C: the precharge widens the SCHEMATIC inl_lo_lsb at four corners of five while improving ff85.)
The user approved commit 86ce77a on 2026-12-07 (rev2, phase R2B3). It changes two protected design netlists and that is authorised here; it is the fix for the missing code at 1024 that R2B
left open and that R2B3 step 4 was told to find. Keep it. Protected files changed, to be named in section 9 of AFE/layout/reports/R2B3.md together with this item id:
AFE/adc/spice/comparator.spice (Xmps1 / Xmps2: two pfet_03v3, gate clk, source vdd_cmp, drain s1 / s2, W = CMP_WPS, L = CMP_LS) and AFE/adc/spice/comparator_params.spice (.param CMP_WPS=1u).
The consequential files are NOT protected and need no item: AFE/layout/adc/cmp_lib.py, AFE/layout/lvs/adc_ch.spice, AFE/layout/lvs/dbs_afe_top.spice, the adc_ch GDS and its flow logs.
Why it is approved (evidence in AFE/layout/sim/r2b3/): the latch source nodes s1 / s2 floated during reset and were recharged only through Mn1 / Mn2, so after a one-sided discharge the next
trial started at s1 2.69 V / s2 2.86 V and its threshold moved -2.2 LSB (drv_SCH_typ_base vs drv_SCH_typ_cmpideal / _nojunc / _pre1: ideal comparator no missing code, junctions out still
missing, precharge none). The two devices have the same gate net and polarity as the existing Xmp1 / Xmp2 that precharge o1 / o2, so they are off during evaluate and add no offset or noise
to the decision; cmp_lib.py places one per side symmetrically. Collateral benefit, extracted: code offset typ -30.2 -> -14.2 LSB, ff85 -40.1 -> -17.9, ff-40 -36.1 -> -16.3 (a reset-dependent
latch imbalance is exactly what produces a systematic code offset, so this corroborates the diagnosis).
Do this, in this order:
1. Regenerate the SCHEMATIC adc_codes baselines (AFE/layout/baseline/adc_codes.json and adc_codes_{typ,ff85,ff-40,ss-40,ss125}.log) with the fixed comparator. This is required, not
   cosmetic: compare.py L1b currently measures an extracted cell that HAS the precharge against a schematic baseline that does NOT, which is what makes the three `code_offset_lsb` rows fail
   the `|change| <= 15` guard (+16 / +19.8 / +22.2 at typ / ff-40 / ff85, AFE/layout/sim/post/compare_L1b.md). That guard exists to catch unintended drift, and this drift is intended and
   approved, so the baseline is re-pinned to the fixed comparator and the guard protects the design from here on. Quote the OLD and the NEW baseline value of every row that moves in report
   section 4, and say in section 6 that the baseline change is allowed by this item (gate.py prints a WARN for it). Re-pin ONLY adc_codes; leave every other baseline alone.
2. Do NOT change any limit value of AFE/layout/accept_limits.json or ACCEPT.md, including the `|change| <= 15` guard itself. If a row still fails after step 1, report the numbers and stop.
3. State the missing code at 2559 (ff85) as a TRADE, not as a pre-existing condition. The A/B is clean and both runs cover boundary 2560 in the schematic with the same code offset -13.32 LSB:
   before the precharge AFE/layout/sim/r2b/drv_K2_ff85.log has `missing none | DNL 2559:-0.75`, after it AFE/layout/sim/r2b3/drv_SCH_ff85_fix.log has `missing [2559] | DNL 2559:-1.00`.
   So the code was already 0.25 LSB from missing and the fix tipped it over; the local step is -0.03 either way, so it is not a DAC-weight error and the trim did not cause it. The trade the
   user accepted is: missing code at 1024 at typ (the nominal corner) cleared, missing code at 2559 at ff85 introduced, at about 2.06 V, above the 2.05 V where INL is already documented as
   degrading (R2A). Report it in section 8 as an open item for the final README / SPEC numbers.
4. The ff85 local-step residual (0.60 at 512, 0.57 at 768, 0.67 at 1024, 0.60 at 2560, against <= 0.5) is accepted as the residual under R2B3's own acceptance fallback. Correct the reason in
   the report: a 3rd trim iteration IS within the cap of 3 that R2B3 step 3 sets, so the brief does not forbid it; what forbids it is the data. Every ff85 local step is positive (+0.08 to
   +0.67, drv_PEXfinal_ff85_s.log) and every ss-40 local step is negative (-0.13 to -0.36, drv_PEXfinal_ss-40_s.log), ff85 needs at least 0.17 LSB of improvement and ss-40 has only 0.14 LSB
   of margin, so no single physical trim setting puts both corners under 0.5 and typ-centred is optimal. Say that, with both numbers.
5. Fix the row left behind by step 1 of the phase: AFE/layout/SPEC.md "Tiling of the slot" still reads `| adc_ch | 8 .. 230 | 0 .. 104 |` while the amp_ch row below it was updated to
   `128 .. 440.88`; it must read `0 .. 128`. While there, the amp_ch row's "as built 220.75 x 273.25 um" is the 15 pF cell and has been stale since R2B2: the 20 pF cell is 218.75 x 309.25 um.
6. Write AFE/layout/reports/R2B3.md (all 10 sections, section 9 naming R18 and both comparator files) BEFORE re-running the gates: gate.py reads section 9 of the reports to clear an open item,
   so running it first gives a spurious FAIL. Then gate.py L1a and L1b. Note that AFE/layout/sim/gate_L1b.log in the tree is from 16:39 on 2026-12-06 and predates the 20:55 compare, so it is
   stale and understates the failures; re-run it and keep the new log.
This item resets the protected-file baseline that gate.py compares against (it is the last commit to touch REVIEW.md), so the R2B2 change to AFE/amp/spice/afe_params.spice stops being
reported as well. That change was approved and reported in R2B2; no action.

### R19 (2026-12-07) to L3b: APPROVED, lower the ADC-main decap series resistance towards 4 ohm to meet top_supply dt_max_lsb at SCLK 3 MHz
Status: closed (monitoring 2026-12-07: R2D ran it in 4 h 12 min, commits 09ab930 / 1135566, report AFE/layout/reports/R2D.md. Steps 1, 2 and 4 done; step 3 (layout) deliberately NOT carried out
and step 5 applied - AFE/layout/BLOCKED.md written, no layout change, no limit and no spec claim touched. The target is not reachable as specified, and R2D's sweep is what establishes it: the two
banks in parallel must reach about 2 ohm, the best plausibly drawable east bank is about 2.8 ohm, and `dres_max_lsb` rises as ESR falls and already hits 0.499 against its own 0.5 limit at 3 ohm
per bank - so the window where dt_max passes is about where dres_max starts failing. ACCEPT.md S-2's own remedy, two bond wires per supply pad, does not cure it either (0.677 typ / 0.751 ff-40).
Superseded by R20: the user chose to de-rate the SCLK claim instead.)
The user chose this on 2026-12-07, after R2C (report AFE/layout/reports/R2C.md sections 4.2 and 8 item 1) ended PARTIAL with `top_supply dt_max_lsb` 0.757 at ff-40 and 0.682 at typ against
the 0.5 limit at SCLK 3 MHz. Why this needs an item at all: ACCEPT.md ladder S-1 fix 2 describes exactly this remedy ("series resistance of the decap banks towards 3 ohm ... D4: 3 ohm is the
best value"), but S-1 is triggered by `dres_max_lsb`, and that metric PASSES comfortably (0.000 typ, 0.078 ff-40, AFE/layout/sim/r2c/supply_*_sclk3/top_supply.json). The metric that fails is
`dt_max_lsb`, for which ACCEPT.md has no ladder entry; its only appearance is the closing clause of S-2, "If dt_max_lsb > 0.5: BLOCKED.md". So the work below is authorised by the user here,
not by the ladder, and the ladder's terminal action still applies if it does not succeed (step 5).
The alternative of de-rating the part to SCLK <= 2 MHz was put to the user on 2026-12-07 and NOT chosen. Do not edit the README / info.yaml "2 MHz nominal, 3 MHz max" claim, and do not change
`dt_max_lsb` or the requirement that it hold at 2 AND 3 MHz.
Do this, in this order:
1. Reproduce R2C's two 3 MHz runs first and confirm 0.757 / 0.682 before changing anything (tb_top_supply.py --sclk 3, the models AFE/layout/sim/r2c/supply_model_r2c_{typ,ff-40}.json). If the
   numbers do not reproduce, stop and report: everything below rests on them.
2. Drive the model before you draw anything. R2C section 8 item 2 records that this model is NOT monotonic in capacitance: typ went from 0.007 to 0.682 LSB when the east branch was added,
   because the second RC branch rings against the pad inductance. So do not assume lower R is monotonically better either. Sweep (Rd, Rd2, Cm, Cm2) over the range the layout could plausibly
   reach, at typ AND ff-40, at 2 AND 3 MHz, and commit the table. Pick the target from that table, and say in the report which cell of it you are aiming at and what it predicts.
3. Then the layout, its own commit: re-net the 38-unit west ADC-main bank onto a short, wide feeder, and / or replace the decap cells with shorter-channel ones (the MOS channel ESR falls with
   L squared), east bank included, aiming at about 4 ohm or less per unit. A cell change needs the LVS reference in step (mk_lvs_netlists.py --decap-n, check_lvs_netlists.py) and a fresh
   DRC / LVS cycle. Report the per-branch strap resistance as R2C did, and keep saying ESTIMATE: the PDK decap model has no series resistance, so every ESR number here is a hand formula.
4. Nothing R2C achieved may regress. All of these must still hold, with the log: ADC-main decap >= 74 units / 117.9 pF and ADC-DAC 30 units / 47.5 pF; `dt_max_lsb` at 2 MHz no worse than
   0.073 typ / 0.147 ff-40; `dres_max_lsb` still passing; frame 1110 x 1110 um with the pins exactly on E02_A.def (check_def_pins.py); top DRC with antenna 0 violations; LVS match uniquely;
   check_top.py and check_submission.py PASS; no decap under or over sensitive amplifier nodes (check_top clearances). Re-emit the submission files if the top GDS changes.
5. If `dt_max_lsb` is still above 0.5 at 3 MHz when the budget runs out: do NOT de-rate the SCLK claim, do NOT change a limit, and do NOT keep iterating. Write AFE/layout/BLOCKED.md as the
   closing clause of ACCEPT.md S-2 directs - the metric, both corners, the limit, what was tried with its numbers, the sweep table of step 2, and the ESTIMATE caveat on the ESR - keep the
   best-measured layout if it beats R2C at every corner (otherwise revert to R2C's), and stop. The de-rating decision is then the user's, with the data in hand.
6. Budget: 6 h. One re-net attempt and at most one cell-geometry attempt. This is the last open acceptance item that a layout change can reach before the 2026-12-15 deadline; L4 (the
   submission report) still has to follow, so do not spend the margin here.

### R20 (2026-12-07) to L4: APPROVED, de-rate the SPI clock claim to SCLK <= 2 MHz, and re-pin the gating top_supply result to the 2 MHz run
Status: closed (monitoring 2026-12-07: applied by L4, commits 91a2353 / fcb9015 / 981faa2 / 12bac5c, report AFE/layout/reports/L4.md. All five steps done and verified here: the six claim sites now
read 2 MHz maximum with "de-rated from 3 MHz, REVIEW R20" as provenance; sim/post/top_supply.json re-pinned to the 2 MHz run, so compare L3b went 52 PASS / 3 WARN / 10 FAIL from 50 / 3 / 12 and
only the two supply rows moved; ACCEPT.md and accept_limits.json byte-identical across the whole revision; BLOCKED.md gained a resolution paragraph with nothing deleted; gate L4 PASS and
check_submission 21 PASS / 0 PENDING / 0 FAIL. Two scope calls by L4, both correct and endorsed here: it also fixed the DERIVED "36 kS/s at 3 MHz" figure on SPI_FRAME.md line 108, which would
otherwise contradict the new maximum in the same file, and it corrected documents/export_control_answers.md, which still said dbs_afe_top, 3 MHz and 0.905 x 1.110 mm - three separately stale facts
in a document a human is about to sign. The .docx itself is untouched; python-docx is not installed and the signer copies the answers in.)
The user chose this on 2026-12-07 after R2D (AFE/layout/BLOCKED.md, report R2D.md) showed the 3 MHz target is not reachable: see R19's closing status for the three reasons. This item replaces
the refusal of 2026-12-07 morning, which was made before the bond-wire result and the dres_max collision were known. What the de-rate costs, and why it is honest rather than convenient: SCLK is
the conversion clock (AFE/adc/SPI_FRAME.md: ADC i does trial t at edge t + i, all four complete at edge 16), a frame is 80 SCLK = 40 us at 2 MHz, and the sample rate is one frame per 250 us =
4 kS/s per channel (SPI_FRAME.md rule 8). So at 2 MHz the frame occupies 16 % of the sample period and the documented minimum of 0.64 MHz still fits; the 3 MHz claim buys no specified
functionality. The part is being de-rated to what is demonstrated, not relieved of a requirement.
Do this, in this order:
1. Change every 3 MHz claim to 2 MHz, and no others. The six sites are: README.md line 15 ("2 MHz nominal, 3 MHz max"), line 40 ("serial clock, 2 MHz nominal, <= 3 MHz"), line 59 ("SPI mode 0,
   <= 3 MHz"); AFE/adc/SPI_FRAME.md line 12 ("2 MHz nominal, 3 MHz maximum, 0.64 MHz minimum"), line 19 ("40 us at 2 MHz, 26.7 us at 3 MHz"), line 97 ("SCLK <= 3 MHz"). Keep the 0.64 MHz
   minimum and the 40 us figure. info.yaml and AFE/layout/SPEC.md carry no 3 MHz claim: do not invent one. Say in each place that 2 MHz is the maximum, not just the nominal.
2. Re-pin the result file that compare.py gates on: AFE/layout/sim/post/top_supply.json currently holds the 3 MHz run (dt_max_lsb 0.682 typ / 0.757 ff-40). Replace it with the 2 MHz run of the
   SAME netlist and models, AFE/layout/sim/r2c/supply_{typ,ff-40}_sclk2/ (dt_max_lsb 0.073 typ / 0.147 ff-40, dres_max_lsb 0.078 / 0.000). This is allowed because the operating condition changed,
   not because the number is nicer: 2 MHz is now the specified maximum, so the 2 MHz run is the acceptance run. Quote the old and the new value of both corners in report section 4, and name this
   item in section 6 as well as section 9. gate L3b should go from 12 FAIL to 10.
3. Do NOT change any limit. AFE/layout/ACCEPT.md and AFE/layout/accept_limits.json must stay byte-identical: neither conditions top_supply on SCLK at all (the "2 and 3 MHz" wording was the R2C
   prompt's, not the acceptance file's), so this de-rate needs no edit to either, and an edit to either is a gate failure. Leave ACCEPT.md's 3 MHz STA rows (lines 156, 157) alone: they are
   reported digital timing margins, they pass with 128-137 ns of slack, and they are headroom characterisation now rather than a requirement.
4. Do NOT delete AFE/layout/BLOCKED.md and do NOT delete the 3 MHz evidence. Add a resolution paragraph to BLOCKED.md: the item is closed by de-rating under this REVIEW item, the 3 MHz numbers
   stay on the record as overclock characterisation, and anyone running the part above 2 MHz should expect a transition shift of about 0.68-0.76 LSB. The sweep tables in AFE/layout/sim/r2d/ and
   report R2D.md stay as they are.
5. Then the L4 submission package as AFE/prompts/layout_run.md "L4: submission package" directs, with check_submission.py and gates L3a / L3b / L4. L3b will still FAIL on the 10 inherited rows
   (top_e2e offset typ / ff85 and amp_minus_adc x 3, top_pwrup8 err_max typ / ss-40, top_stim t_1mv x 3) and L2b on amp_thd: those are R2C's documented open items, not L4's to fix. Report the
   count and show that no row got worse.
6. Already done for you by the monitoring session on 2026-12-07, do not redo or re-open: README.md line 68 (test 2) said "every channel near code 2018 (= 2048 + code offset -30 typ)", the
   pre-revision-2 offset; it now reads code 2034 from the post-layout code offset -14.2 LSB at typ (2030 at ff 85 C to 2037 at ss -40 C, AFE/layout/sim/post/adc_codes.json), which closes the open
   item R2C left in its section 7. Also AFE/layout/scripts/rename_top.sh, which was never committed and still asserted the top bbox is 905 x 1110, now asserts 1110 x 1110 and is committed; it is
   the tool to use IF and WHEN the organizer assigns a top-cell name. The cell is still `dbs_afe_top`, which is also ACCEPT.md section 5's default, and the organizer has not answered (AFE/NOTES.md
   Decision 44k / 55): do NOT rename it on your own judgment, and do not infer a name from the DEF file name.

### R21 (2026-12-07) to L4: APPROVED BY THE USER, rename the submitted top cell dbs_afe_top -> E02_A; the organizer has NOT confirmed this name
Status: closed as work, OPEN AS A RISK (monitoring 2026-12-07: the rename itself is done and verified, and L4 re-verified rather than redid it - GDS one top cell E02_A, TOP_SOURCE, the SPICE subckt,
check_submission 21 PASS, GDS sha1 319dc16e unchanged. The RISK does not close here and must not be marked done by any phase: the organizer has still not confirmed the name, so it stays on the
"needs a human" list of L4.md section 8 item 3 alongside the export-control signature and the repository push. If the organizer answers with a different name, or with dbs_afe_top, re-run
AFE/layout/scripts/rename_top.sh - but note it is idempotent only FROM dbs_afe_top, so revert the rename first, then rename again, then re-run DRC, LVS and check_submission.)
The user directed this on 2026-12-07 and confirmed it after being told the name is an inference. Record of the risk, because whoever integrates the block needs it: ACCEPT.md section 5 gives the
default top-cell name as `dbs_afe_top`, and the organizer's answer on the macro name is still open (AFE/NOTES.md Decision 44k, and the L4 "needs a human" list). `E02_A` is inferred from our pin
DEF file name AFE/review/sim/organizer/E02_A.def and from the organizer template's own example names A44_A / A02_A. It is NOT an answer from the organizer. If the organizer assigns a different
name, re-run the rename with it; if the organizer expects `dbs_afe_top`, revert. The tool is AFE/layout/scripts/rename_top.sh (REPO NEWNAME), which renames the GDS cell and file, the SPICE subckt
and file, lvs_config.json TOP_SOURCE, README.md and info.yaml together, and then re-runs full-chip DRC and LVS; it is idempotent only from `dbs_afe_top`, so revert first before renaming again.
Done by the monitoring session on 2026-12-07, verified, nothing left for a phase to do:
1. rename_top.sh ran: gds/E02_A.gds (sha1 319dc16e11b786de70a5bab01e874547f7aa203b), spice/E02_A.spice (.subckt E02_A), lvs_config.json TOP_SOURCE = E02_A, README.md title and the top-cell / GDS
   row, info.yaml line 4. The layout itself is byte-for-byte the same geometry: only the top cell NAME changed.
2. Re-verified on the renamed files, not inherited: full-chip DRC with antenna 0 violations (117 s), LVS "Circuits match uniquely" with no pin mismatch (53 s), logs AFE/layout/sim/flow/E02_A.*.
3. The old names that remain are deliberate provenance, not leftovers: README "renamed from dbs_afe_top", the spice header line, README's pointer to AFE/layout/lvs/dbs_afe_top.spice (the internal
   file keeps its name), and info.yaml's pointer to AFE/top/dbs_afe_top.v (the RTL module name, which is NOT renamed and is a protected file).
4. AFE/layout/scripts/check_submission.py line 109 asserted `TOP_SOURCE == 'dbs_afe_top'` literally, so it FAILED on any rename at all - including a correct organizer-assigned one - while its own
   message told you to rename. That was a latent bug: it would have fired the first time the organizer answered. It now passes if the name is the default OR is recorded in this file, which keeps
   the real property (no SILENT rename) and is strictly stronger than the old literal, because TOP_SOURCE is separately bound to the GDS top cell and to the SPICE subckt and its ports. No limit and
   no acceptance value was touched; AFE/layout/accept_limits.json and ACCEPT.md are byte-identical.
5. For L4: keep "the organizer has not confirmed the top-cell name E02_A" on the report's list of items that need a human, next to the export-control signature and the repository push.

### R22 (2026-12-07) to L4: APPROVED, align the internal documents to the SCLK <= 2 MHz de-rate (and the decap figures in TAPEOUT.md)
Status: closed (monitoring 2026-12-07, at the user's instruction, documentation only, no simulation and no limit touched)
R20 step 1 deliberately named only the six claim sites in the SUBMISSION package and said "no others", to keep phase L4 scoped. That left three internal documents stating 3 MHz as the
SPECIFICATION, which contradicts the package a reviewer reads next to them. The user asked for them to be aligned after L4 closed. Changed, each with "de-rated from 3 MHz, REVIEW R20" as provenance
so the history stays legible: AFE/TAPEOUT.md line 22 (the SCLK pad row) and line 33 (the supply bullet's SCLK sentence, which cited Decision 40c); AFE/adc/README.md line 31 (the summary line),
line 105 (the pin table), line 40 (the derived back-to-back rate: about 24 kS/s at 2 MHz, 6x the 4 kS/s the host asks for; the old 36 kS/s at 3 MHz no longer applies) and line 86 (the DAC settling
budget, now < T/2 = 250 ns at 2 MHz, with a note that it is still verified against the stricter 167 ns of the old 3 MHz spec, so the row did not become easier to pass).
TAPEOUT.md line 33 also carried decap figures that R2C superseded and that happened to sit in the same sentence: it said ADC-main 74 units / 117.9 pF (that was the TARGET) and 165.7 pF in total,
and called them an ESTIMATE pending L3b. It now says what was built and measured - analog 32 units / 51.0 pF, ADC-main 78 units / 124.3 pF, ADC-DAC 30 units / 47.8 pF, 140 units / 223.0 pF in total
- against the 2026-12-01 submission's 104 units / 165.7 pF, with AFE/layout/sim/r2c/decap_r2c.json as the source.
NOT changed, because they are correct as history and changing them would falsify a record: the run-record reference `python3 scripts/d4_supply.py 3` -> sim/d4_supply_3MHz.log in AFE/adc/README.md
line 57, the 3 MHz entries in the AFE/adc/NOTES.md history, the 3 MHz STA rows of ACCEPT.md lines 156-157 (reported digital timing margins that pass with 128-137 ns of slack, and ACCEPT.md is
protected), and the **SUPERSEDED** block at AFE/TAPEOUT.md line 196.

### R23 (2026-12-10) to R2E: APPROVED, post-layout simulation with the PDK pad cells on every pad type, and a bounded flat full-chip post-PEX run
Status: closed (monitoring 2026-12-11: R2E ran it in about 22 h 25 min, commits 0745186 / dc34c8c / bd4dfc6, report AFE/layout/reports/R2E.md. Steps 1-5 and 7 done, step 6 attempted with a
partial result, which this item allowed in advance. Verified here, not taken on trust: accept_limits.json sha1 e6ce5508 and ACCEPT.md sha1 6482528a are byte-identical to bd356bb (empty git diff);
REVIEW.md untouched by the phase; gds/E02_A.gds, AFE/layout/top/, AFE/amp/spice, AFE/adc/spice and AFE/rtl identical between main and rev2; `gate.py L3b` re-run independently reproduces
52 PASS / 3 WARN / 10 FAIL, the same 10 inherited rows, no row worse; `check_identity.py` (12 benches) and `check_identity_r23.py` (17 checks) both reproduce IDENTICAL, so the default-off pad
hooks in lptb.py / x2lib.py / tb_top_stim.py leave every pinned bench unchanged (pad_stim_patch and pad_models return unchanged when --pads is absent; X2_PADS defaults to empty); the numbers in
the report match AFE/layout/sim/r2e/r2e_table.json row for row; and the two non-verbatim pad devices (dvdd / dvss X2, X17, rewritten because ngspice bins on total width) preserve total width,
m x nf and the per-finger geometry, so the rewrite is electrically equivalent as claimed. TWO DOCUMENTATION CORRECTIONS. (a) The census figure in THIS ITEM's own text above - "10,888 devices,
43,412 C" - is wrong; AFE/layout/sim/flow/dbs_afe_top.pex.json itself says 10,936 devices, 43,185 C cards, 37 ports, 36,231.3 fF, and R2E's re-extraction of gds/E02_A.gds gives the same. The
10,888 came from a superseded 905 x 1110 um layout (AFE/NOTES.md L3a input line, GDS sha1 5d6c96f7). R2E was right to flag it; the figure has been corrected in the report draft and the slides,
which both carried 10,888. (b) R2E.md section 5 says "95 rows" for the L3b compare; the file has 97 (65 with a limit, 32 info). Neither affects a result. NOT CLOSED BY THIS PHASE, and deliberately
not re-opened before the deadline: the complete 80-edge frame through the flat netlist and the flat netlist with the whole pad ring. At the measured 0.5-0.7 ns of simulated time per second of wall
time these need 18-24 h per corner, so they are recorded as a stated bound of the verification in R2E.md section 8 and in the report's Results and Conclusion, not as further work.)
The TA asked: "have you run the post-PEX simulation from the pads?" The honest answer today is "partly", and the gap is worth closing before submission. What exists (checked 2026-12-10, not
recalled): the flat full-chip PEX netlist WAS extracted and its device census equals LVS (10,888 devices, 43,412 C, AFE/layout/sim/flow/dbs_afe_top.pex.json, census_equal_lvs true; the netlist
itself is /tmp/rev2_scratch/flow_r2c/dbs_afe_top.pex.spice, 54,162 lines, `.subckt dbs_afe_top` with 37 ports) but it was NEVER SIMULATED - every post-layout system result comes from the extracted
CELLS (amp_ch.pex.spice, adc_ch.pex.spice, bias_genc.pex.spice) stitched into the top benches, with the top's own parasitics entering as measured numbers (supply strap R/L/C, coupling C).
Pad cells are in the loop in exactly two places: the amplifier input node `rec`, where R13 ran the whole 87-row limit set through the real PDK gf180mcu_fd_io__asig_5p0 with its ESD diodes plus a
2 nH / 0.25 ohm bond wire and 2 pF of board (87/87 PASS with the pad open, 2.9 pF and <= 1.9 pA added); and the supply, where tb_top_supply.py models each VDD / VSS pad as an abstract Rp + Lp +
1 pF with **Lp = 2 nH ASSUMED**, not the PDK cell. Absent entirely: the pad cell in series with the E[x] electrode inputs, with IPG[x] and with REF in the end-to-end and stimulation benches, and
any model at all of the five digital pads - `gf180mcu_fd_io__asig_5p0` is the only IO subckt appearing in any simulation file in the repository.
All of the cells needed exist as simulable subckts in the PDK IO library (gf180mcu_fd_io.spice): asig_5p0, in_s, in_c, bi_t, dvdd, dvss - which covers every io_type info.yaml declares
(analog, input_schmitt, input_cmos, bidirectional, power, ground). So there is no modelling obstacle, only work.
WHAT THIS PHASE IS NOT. Verification only. Nothing in the tapeout changes: no layout, no cell, no design netlist (AFE/amp/spice, AFE/adc/spice), no RTL, no floorplan, and **no limit** -
AFE/layout/accept_limits.json and ACCEPT.md stay byte-identical, as they have for the whole revision. The pads are the ORGANIZER's cells instantiated by the frame; info.yaml declares only an
io_type per pad. A pad finding is therefore information for the bench, the board rules and the organizer, NEVER a design change - that is exactly how R13's scope-probe finding was handled
(it became a board rule, not a buffer). If something fails with a pad in series, the phase records it as a finding and a bench rule and STOPS; it does not attempt a fix.
THE DE-RATE STANDS. Step 4 re-runs the supply check with the real dvdd / dvss cells, which bring their own ESD clamp diode and a 36 x 15 x 15 um MOS decap that the abstract model omits, so the
numbers may IMPROVE. If SCLK 3 MHz now meets dt_max_lsb, that is a what-if result and a new REVIEW item for the user to decide - it is NOT a re-rating. The SCLK <= 2 MHz claim of R20 / R22 stays
in every document regardless of what step 4 returns. Nothing in this phase may make a failing metric pass by changing what is measured against.
1. Reproduce and bind to the submitted geometry before anything new. Re-extract the flat top PEX from the CURRENT GDS and confirm the census still equals LVS. Note that gds/E02_A.gds is the
   submission copy and AFE/layout/top/dbs_afe_top.gds is the internal working file that deliberately keeps the old name (R21 item 3); the existing scratch netlist is from the PRE-RENAME GDS, same
   geometry but that must be PROVEN by sha1 and census, not assumed. State which file and sha1 every later number came from.
2. Pad models for every type, in AFE/layout/sim/recpad/models/ by extending mk_pad_models.py (do not hand-edit the generated files - its header says so). Each PDK cell copied VERBATIM from
   gf180mcu_fd_io.spice as R13 did, each with the same external chain (2 nH + 0.25 ohm bond wire, 2 pF board) so the new numbers are comparable with R13's: asig_5p0 (exists), in_s, in_c, bi_t,
   dvdd, dvss. Record for each cell what it contains (ESD diodes, clamp, decap) and what it does NOT (asig_5p0 has no series resistor).
3. The analog signal pads, end to end on the extracted cells. asig_5p0 in series on E[x], IPG[x] and REF in tb_top_e2e.py and tb_top_stim.py, 3 corners, with and without the pad, reported as a
   delta per acceptance row exactly as recpad_table.md does. This is the highest-value item: the electrode input is high-impedance, so this is where an ESD structure can actually matter.
   The generalisation of lptb.py's --rec-load to an arbitrary injection node is the mechanism; its default must stay "nothing added, every netlist unchanged", re-verified by check_identity.py.
4. The real supply pad cells. tb_top_supply.py gains the option of dvdd / dvss in place of the abstract Rp + Lp + 1 pF. Re-run typ and ff -40 at **SCLK 2 MHz, the pinned operating point** first,
   then 3 MHz as a what-if. Read the DE-RATE STANDS paragraph above before reporting either.
5. The digital pads: in_s, in_c and bi_t on RSTN / SCLK / DIN / CS / DOUT per the io_type info.yaml declares for each. Expected impact small (low-impedance nets) but it is cheap and it is what
   closes the TA's question completely rather than partly. DOUT is the one to watch: it is an output through a bidirectional cell with eight control pins driven inside the top.
6. The flat full-chip post-PEX run, BOUNDED, and this is the item that may not be reachable. Probe it EARLY with a 90-minute DC-operating-point attempt on the 37-port flat netlist, so the phase
   learns feasibility while there is still time to spend it elsewhere; then, if and only if DC converges, attempt a short transient (a few SCLK cycles at 2 MHz, then as long as fits) at the END of
   the phase. Run it ALONE - 10,888 devices against 8 GB of memory - with a hard timeout. **A partial or negative result is a legitimate outcome of this phase and must be reported as one**:
   "DC converged in X, transient reached Y ns" or "did not converge, here is the error" both answer the TA. This item must not be allowed to consume the phase.
7. The report answers the TA in one paragraph a human can send, stating plainly what was simulated through pads, what was not, and which numbers are ESTIMATES (Lp, the MOS-capacitor ESR, the
   PDK diode leakage - the only leakage data that exists).
DISK, and this is tighter than any earlier phase: /foss/designs has **7.2 GB free of 229 GB (97 % used)**. Everything heavy - .raw, .npz, PEX netlists, extraction output - stays in $AFE_SCRATCH
on /tmp, which has 170 GB. Check `df -h /foss/designs` before every heavy step and STOP AND REPORT below 1.5 GB, per common rule 3. Commit only small files.
Acceptance: steps 1-5 and 7 done; step 6 attempted and its outcome stated whatever it was; a table per bench of value without the pad / with the pad / delta / limit / margin both ways; every
value with its corner and source log; ESTIMATE said where it applies; accept_limits.json and ACCEPT.md byte-identical; gate.py L3b re-run and no row WORSE than the committed L3b result.

### R24 (2026-12-10) to all: FIXED, the R21 rename left dead references to the old deliverable; check_prompts has been FAILing since, and one instance cannot be fixed
Status: closed (monitoring 2026-12-10, found while validating the R2E prompt; documentation only, no simulation, no limit and no protected file touched)
`python3 AFE/layout/scripts/check_prompts.py` FAILs at commit 755e50a - 159 paths, 1 missing, `gds/dbs_afe_top.gds` - and it was already FAILing before this item: the R21 rename moved the
deliverable to gds/E02_A.gds without updating the prompts and documents that spell the old path. Nothing caught it because gate.py does not run check_prompts, so gate L4 PASSED over it.
Two dead references existed:
1. AFE/prompts/layout_run.md steps 1 and 2 of the standing L4 block. FIXED here. Step 1 told a future phase to copy the build GDS to `gds/dbs_afe_top.gds` and only then, conditionally, to rename
   "if the organizer assigned another name" - which is exactly the trap the rev2 L4 prompt had to warn about by hand. It now names gds/E02_A.gds and spice/E02_A.spice as the deliverables, makes
   `rename_top.sh` an unconditional step rather than a conditional one, says that skipping it ships a package whose cell name disagrees with lvs_config.json, and records that rename_top.sh is
   idempotent only FROM the default name. Step 2 now runs DRC / LVS on the renamed files and says to take the name from lvs_config.json TOP_SOURCE rather than typing a literal. While there, step 5's
   "our block is 605 x 1110 um" was corrected to the block being 1110 x 1110 um with the 605 x 1110 um core at x = 150 (the same error the rev2 L4 prompt had to flag by hand).
2. AFE/layout/ACCEPT.md line 285, the macro / top-cell-name row of section 5, which cites `gds/dbs_afe_top.gds` as the file the organizer has. NOT FIXED, deliberately: ACCEPT.md is a PROTECTED file
   and has been byte-identical for the whole revision; editing it to clear a path check would break a stronger guarantee than the one it would restore. So check_prompts stays at FAIL / 1 missing,
   and that single remaining failure is now EXPECTED and explained here. Do not "fix" it by editing ACCEPT.md.
This is a symptom of what R21 already records as an open risk: the top-cell name is inferred, not confirmed by the organizer, and every place that spells it is a place that can fall out of step.
When the organizer answers - whatever the answer - re-run check_prompts and check_submission.py together, because they cover different halves of the rename (spelled paths vs the GDS cell, the SPICE
subckt and its ports). AFE/layout/accept_limits.json and ACCEPT.md verified byte-identical against HEAD when this item was written.

ADDENDUM to R23 (monitoring 2026-12-10, written after main moved): REUSE THE TEAMMATE'S CHIP-LEVEL DECK; DO NOT WRITE ONE.
`main` is now 0d82073, "Merge pull request #1 from gabrielaportomachado/testbench", which brought in a new top-level directory `dbs_afe_tb/` - 30 files, 11,558 insertions, **every one an addition**:
no existing file was modified or deleted, and gds/, spice/, info.yaml, README.md, lvs_config.json, ACCEPT.md and accept_limits.json are byte-identical between rev2 and main. The submission package
is therefore untouched by that merge. main already contains rev2 through 755e50a; only this branch's later commits are not on it.
What it contains that this phase must use instead of building its own: `dbs_afe_tb/xschem/gen_xschem_tb.py` GENERATES a complete chip-level ngspice deck from any netlist, taking the port order from
the `.subckt` line itself (so the instance cannot disagree with the netlist), with SPI stimulus at 2 MHz / 4 kS/s already written (read frames, an RST_AMP pulse, record on all channels), E0 carrying
a modelled neural signal, E1 a 0.45 mV 200 Hz tone, and `dbs_afe_tb/xschem/decode_dout.py` turning the DOUT waveform back into frames with per-channel mean / std and the 200 Hz gain. The committed
example `dbs_afe_tb/build/tb_dbs_afe_top.spice` instantiates all 37 ports with 5,690 lines of stimulus and a 3 ms transient. **Step 6 is therefore not "write a full-chip bench" but "point that
generator at the flat PEX netlist".** That is a one-argument change for a post-PEX run driven at the pad ports, which is the literal thing the TA asked about, and it makes step 6 far more likely to
be reachable than when R23 was written.
Four defects in it that step 6 must fix or work around, none of them the author's fault (they had no simulator):
1. **Level 3 has never been run.** Its own README says "ngspice and xschem were not available, so the deck, .sym and .sch have not been loaded by either tool", and lists level 3 as TODO. The 13
   passing testcases in `dbs_afe_tb/results.xml` are the cocotb / Icarus levels 0-1 - a behavioural frame and signal model - NOT post-layout and NOT SPICE. Do not cite them as post-PEX evidence.
2. Hardcoded paths to `/foss/designs/final_project/...`, which is not this repository, in the generated deck and in results.xml. The deck as committed cannot run here.
3. It includes `AFE/layout/lvs/dbs_afe_top.spice`, the LVS netlist - schematic-equivalent, NO parasitics. Swapping that include for the flat PEX netlist is the whole point of step 6. Mind the cell
   name: the LVS file deliberately keeps `dbs_afe_top` (R21 item 3) while a flat PEX taken from gds/E02_A.gds will carry the subckt name `E02_A`, so the generator must be pointed at a netlist whose
   `.subckt` line matches what it instantiates.
4. One corner only (`.lib ... typical`), and `method=gear` with `.tran 50n 3m`. Keep common rule 4's `.options abstol=1e-12`.
Two things in that directory are claims about OUR documents and should be checked, then answered to its author rather than silently ignored - neither is this phase's work to fix, and neither is a
reason to touch a protected file:
(a) its code mapping says `code = v/3.3*4096 - 30`, so 1.65 V -> 2018. That is the PRE-revision-2 offset. R2B3 / REVIEW R18's comparator reset precharge more than halved it: README.md now says
    code 2034 at -14.2 LSB typ. Their analog model is calibrated to superseded numbers, which will make their expected codes disagree with ours by about 16 LSB.
(b) it reports that `AFE/adc/SPI_FRAME.md` section 3's hex for channels 1-3 (0x17F0, 0x2800, 0x37D8) disagrees with its own binary AND with adc_top.v, and that their tests use 0x47F0, 0x8800,
    0xC7D8 with the ID in bits 15:14. If that is right it is a real documentation bug in a file a reviewer reads; VERIFY it against AFE/adc/rtl and report, do not edit the RTL (protected).

### R25 (2026-12-10) to all: FIXED, AFE/adc/SPI_FRAME.md section 3 gave the wrong hex and bytes for channel words 1-3
Status: closed (monitoring 2026-12-10; documentation only, no simulation, no RTL and no protected file touched)
Reported by the author of the `dbs_afe_tb/` testbench merged into main as pull request #1, and VERIFIED independently here before changing anything. The worked example's DOUT column wrote the two
ID bits as one hex digit instead of as the top two bits of the word, so three of the five rows were wrong while the binary beside them was right:
ch 1 `01 00 0111 1111 0000` is 0x47F0, not 0x17F0; ch 2 `10 00 1000 0000 0000` is 0x8800, not 0x2800; ch 3 `11 00 0111 1101 1000` is 0xC7D8, not 0x37D8. The byte columns and the summary line
"bytes out" carried the same error (`17 F0 28 00 37 D8` -> `47 F0 88 00 C7 D8`). Channel 0 (0x07E2) and the status word (0xA4C0) were already correct, which is why it went unnoticed: ID = 00 makes
the mis-grouping invisible on exactly the row a reader checks first.
The format itself was never in doubt and has NOT changed: `{ID[1:0], 2'b00, code[11:0]}`, ID in bits 15:14, stated that way in SPI_FRAME.md line 47, in the frame table at lines 24-27 and in
AFE/adc/rtl/adc_top.v line 12, and confirmed by the RTL's own structure - adc_top.v shifts code bits only once `p >= 4'd4`, i.e. after two ID bits and two reserved bits. So this was a transcription
error in one example table, not a specification or hardware error, and no simulation result depends on it. Every row of the table was re-derived from its own binary after the fix; all five agree.
It still mattered: SPI_FRAME.md section 3 is the worked example a host implementer copies, and following its hex would have mis-identified every channel but channel 0.
NOT changed: the example's code values (2018, 2032, 2048, 2008). They are illustrative, any code is legal in that table, and 2018 happens to be the pre-revision-2 mid-scale code - the real one is
now 2034 (REVIEW R18) - but rewriting an example's arbitrary inputs would churn the table without making it more correct. The testbench author's own analog model IS calibrated to the superseded
-30 LSB offset, which is a real disagreement with our numbers and is recorded in the ADDENDUM to R23 as something to answer to them.
