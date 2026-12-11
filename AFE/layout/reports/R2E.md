# R2E report (2026-12-11; Claude Sonnet 5.5 / default; branch rev2; REVIEW R23): post-layout simulation with the PDK pad cells, and a bounded flat full-chip run

## 1. Summary and verdict
Plain language (8 lines): the chip was never simulated "from the pads". Now it has been, as far as a laptop allows. (1) The extracted full-chip netlist of the submitted GDS was simulated at the chip pins with a real SPI read: DOUT answered `1 0 1 0 0 0 0` on the first seven SCLK edges, the start of the status word 0xA000. (2) The foundry's analog pad cell in series with the electrode, the stimulator and the reference electrode changes nothing that matters: no acceptance row changes status in any of 36 compared rows; offsets move by <= 0.02 LSB. (3) The foundry's real power-pad cells instead of the abstract supply model give the same supply result: 0.070 / 0.146 LSB at 2 MHz (limit 0.5), and 3 MHz still fails (0.681 / 0.753), so the SCLK <= 2 MHz de-rate stands. (4) The digital pad cells add 1-4 ns of delay and a 5-13 ns DOUT edge, nothing at 2 MHz. (5) NOT reached: the whole 80-edge frame through the flat netlist, and the flat netlist through ALL 20 pad cells beyond power-up (13 times slower than without the pads). Nothing in the tapeout changed; no limit changed.
Verdict: steps 1-5 and 7 DONE, step 6 ATTEMPTED with a partial result (section 4 F). Gate L3b re-run: still FAIL with the same 10 inherited rows (52 PASS / 3 WARN / 10 FAIL), every row identical to the committed result (no row worse). Pad findings that become bench rules: none new (section 8).

**Paragraph for the TA** ("have you run the post-PEX simulation from the pads?"): *Yes, in four parts, and with two limits we state plainly. (a) The flat, fully extracted full-chip netlist of the submitted layout (gds/E02_A.gds, sha1 319dc16e11b786de70a5bab01e874547f7aa203b, 10,936 extracted devices, capacitance-only extraction) was simulated in ngspice at its 37 ports with a 2 MHz SPI read frame; DOUT returned the first seven bits of the expected status word (1010000...), 6 us of simulated time, typical corner only. That run has no pad cells, because with the pad ring in the netlist the same simulation was about 13 times slower and did not get beyond the supply ramp. (b) The foundry pad cell gf180mcu_fd_io__asig_5p0 (with a 2 nH + 0.25 ohm bond wire and 2 pF of board per pad) was put in series with the electrode input E, the stimulation pin IPG and the reference REF of the extracted amplifier and ADC cells, in the end-to-end and stimulation benches at three corners: no pass/fail result changed (offsets moved by <= 0.02 LSB, the output deviation during stimulation by <= 1.1 mV against a 50 mV limit). The record pins REC were studied the same way earlier (R13). (c) The foundry supply pad cells dvdd / dvss replace the abstract supply-pad model in the supply-noise bench: the ADC transition shift at SCLK 2 MHz is 0.070 LSB typical and 0.146 LSB at 3.6 V / -40 C (limit 0.5, before 0.073 / 0.147); at 3 MHz it is 0.681 / 0.753, still above the limit, so the chip is specified for SCLK <= 2 MHz. (d) The digital pad cells in_s (RSTN, SCLK), in_c (DIN, CS) and bi_t (DOUT) were simulated alone with the chip's input capacitances taken from the extraction: delays 1-4 ns, DOUT edges 5-13 ns, no overshoot, at five corners. NOT done: the complete 80-edge SPI frame through the flat netlist, and the flat netlist with all 20 pad cells beyond its power-up (a transient does not finish in the 90-minute limit we allowed). ESTIMATES, not measurements: the bond-wire 2 nH / 0.25 ohm and the 2 pF board capacitance (the organizer gave none), the ESR of the MOS capacitors (model only), the pad leakage (only the foundry diode model exists; it gives picoamps to a few nanoamps and is not reliable below 1 nA), and the input capacitances of the digital pins (from the extraction plus gate area x Cox). The pad cells are the organizer's; nothing in our design or limits was changed.*

## 2. What was built
Verification only: no layout, cell, design netlist (AFE/amp/spice, AFE/adc/spice), RTL, floorplan or limit changed. Files:
- **Pad models**: AFE/layout/sim/recpad/models/mk_pad_models.py (extended; the existing R13 files are untouched) writes **pads_io.spice**: the PDK cells asig_5p0, in_s, in_c, bi_t, dvdd, dvss copied from /foss/pdks/gf180mcuD/libs.ref/gf180mcu_fd_io/spice/gf180mcu_fd_io.spice, plus wrappers with the R13 external chain (bond wire 2 nH + 0.25 ohm, 2 pF on the board side): `apad` (analog: E, IPG, REF, REC), `ipad_s` (RSTN, SCLK), `ipad_c` (DIN, CS), `bipad` (DOUT), `pwrpads` (VDD + VSS: dvdd on the VDD wire, dvss on the VSS wire, 1 pF per pad to board ground as common rule 8).
- **Hooks, default off** (nothing added without the switch): `--pads FILE` / `--pads-supply` in AFE/layout/tb/lptb.py (cli of every tb_*.py; need --out), `pad_stim_patch` in tb_top_stim.py, X2_PADS / X2_PADS_SUPPLY in AFE/adc/scripts/x2lib.py (E and REF pads in `amp_channel` / `ref_electrode`, pwrpads in `supply`; the on-chip part of the old Rp = 1.369 ohm, 1.119 ohm, stays in series), X2_NPAR (default 3 = unchanged; the phase used 1-2, common rule 4). **AFE/layout/sim/recpad/check_identity.py: 12 benches IDENTICAL; check_identity_r23.py: 17 checks IDENTICAL** (without the switches).
- **Flat deck**: AFE/layout/sim/r2e/mk_flat_deck.py imports the teammate's generator dbs_afe_tb/xschem/gen_xschem_tb.py (unmodified) and fixes its four defects (section 7); decode_flat.py reads DOUT.
- Benches: run_pads_signal.sh (stim + e2e with pads), run_pads_supply.sh, digpads.py (digital pads), mk_tables_r2e.py (tables, format of recpad_table.md) -> AFE/layout/sim/r2e/r2e_table.md / .json.
- Results: AFE/layout/sim/r2e/{stim_pads,e2e_pads,supply_pads_2mhz,supply_pads_3mhz}/, digpads.json, flat/.

## 3. Commands run
```
export PATH="/foss/tools/klayout:/foss/tools/bin:/foss/tools/ngspice/bin:$PATH"; export AFE_SCRATCH=/tmp/rev2_scratch AFE_SLOTS=2; ln -s $AFE_SCRATCH/x2ptmp AFE/adc/sim/.ptmp
git merge origin/main                                     # teammate's dbs_afe_tb/ (30 files, additions only) into rev2
# 1. bind to the submission
python3 AFE/layout/scripts/flow.py pex --gds gds/E02_A.gds --top E02_A --out $AFE_SCRATCH/r2e_flow --lvsnet AFE/layout/sim/flow/E02_A.lvs.spice
# 2. models
python3 AFE/layout/sim/recpad/models/mk_pad_models.py
python3 AFE/layout/sim/recpad/check_identity.py ; python3 AFE/layout/sim/recpad/check_identity_r23.py
# 3. analog signal pads (X2_NPAR=1)
bash AFE/layout/sim/r2e/run_pads_signal.sh   # tb_top_stim.py / tb_top_e2e.py --netlist AFE/layout/sim/flow/amp_ch.pex.spice [--adc AFE/layout/sim/flow/adc_ch.pex.spice] --corner all --pads AFE/layout/sim/recpad/models/pads_io.spice --out $AFE_SCRATCH/r2e/...
# 4. supply pads (2 MHz, then 3 MHz what-if), same netlist and models as the pinned runs
bash AFE/layout/sim/r2e/run_pads_supply.sh   # tb_top_supply.py --netlist AFE/layout/sim/flow/adc_ch.pex.spice --corner typ|ff-40 --model AFE/layout/sim/r2c/supply_model_r2c_<c>.json --sclk 2|3 --pads-supply
# 5. digital pads
python3 AFE/layout/sim/r2e/digpads.py --out AFE/layout/sim/r2e
# 6. flat full chip (details in section 4 F)
python3 AFE/layout/sim/r2e/mk_flat_deck.py --pex $AFE_SCRATCH/r2e_flow/E02_A.pex.spice --out DIR --mode op|tran [--pads] [--spi-short 16 --vdd-ramp 2e-6 --uic --stage 2e-6 --tstop 11e-6]
ngspice -b tb_flat.spice      (one thread, timeout 5400 s)
python3 AFE/layout/sim/r2e/decode_flat.py DIR/tb_out.txt
python3 AFE/layout/sim/r2e/mk_tables_r2e.py stim_pads e2e_pads supply_pads_2mhz supply_pads_3mhz=AFE/layout/sim/r2d/rep3
python3 AFE/layout/scripts/gate.py L3b
```
Failures and re-runs (all stimulus / tooling, none of the design): (1) the first e2e run used x2lib's fixed NPAR = 3 next to a long flat job (4 ngspice processes); stopped after 7 min, X2_NPAR added, restarted with 1. (2) The first flat run with pads left CS at 3.3 V and the electrodes at 1.65 V while VDD was still 0: an unpowered chip fed through ESD diodes, not a power-up; its DC solve ran > 24 min. Stimulus now follows the supply ramp (CS, electrodes, REF). (3) The dvdd / dvss cells as shipped fail with "could not find a valid modelname" (section 7). (4) digpads.py: three bugs of my own (header row, column index, CS-rise window), fixed, bench re-run in full. (5) Two flat runs shared one directory for a few minutes (a command line I started twice); both killed, one restarted clean.

## 4. Results
Limits: AFE/layout/accept_limits.json, byte-identical (sha1 e6ce5508...; ACCEPT.md 64825...). "Without" = the committed AFE/layout/sim/post/top_*.json (same extracted netlists, same corners; the benches are proved identical without the switches). Every row (also the info rows are not listed) in AFE/layout/sim/r2e/r2e_table.md.

**A. Step 1: bound to the submitted geometry** (source: AFE/layout/sim/r2e... / $AFE_SCRATCH/r2e_flow/E02_A.pex.json, copy of the numbers here)
| item | value | source |
|---|---|---|
| file | gds/E02_A.gds, sha1 319dc16e11b786de70a5bab01e874547f7aa203b (the sha1 of AFE/layout/sim/flow/E02_A.drc.json and E02_A.lvs.json) | flow.py pex report |
| AFE/layout/top/dbs_afe_top.gds (build file, old cell name) | sha1 b4d2e215..., NOT used by any number here | sha1sum |
| PEX census vs the LVS extraction E02_A.lvs.spice | census_equal_lvs **True**: 573 MIM, 140 cap_nmos_03v3, 372 nfet_03v3, 4625 nfet_05v0, 4 nfet_06v0_nvt, 420 pfet_03v3, 4635 pfet_05v0, 166 ppolyf_u_1k, 1 rm3 = 10,936 devices; 43,185 C cards, 35 R, 37 ports, 36231.3 fF | E02_A.pex.json |
| against the R2C copy (pre-rename GDS) | the two netlists are identical after renaming the subckt (only line wrapping of the `.subckt` line differs); the pre-rename GDS gave the same census and C total | diff |
| R23 text says 10,888 devices / 43,412 C | not reproduced by either file: both the old (dbs_afe_top.pex.json) and the new report 10,936 devices; 43,185 C cards (grep -c ^C). Documentation figure, no consequence | grep |

**B. Step 3: analog signal pads (asig_5p0 + 2 nH / 0.25 ohm + 2 pF on E, IPG, REF), extracted amp_ch + adc_ch, typ / ff85 / ss-40** (r2e_table.md sections stim_pads, e2e_pads; logs AFE/layout/sim/r2e/{stim,e2e}_pads/top_*_<corner>.log)
| check | without the pad | with the pad | limit | result |
|---|---|---|---|---|
| e2e offset_lsb typ / ff85 / ss-40 | -14.063 / -17.734 / -11.050 | -14.066 / -17.733 / -11.067 (delta <= 0.017) | typ, ff85 FAIL, ss-40 PASS (|change| <= 15) | status unchanged |
| e2e inl_lo_lsb | 0.651 / 1.260 / 0.490 | 0.651 / 1.261 / 0.486 | <= 1 / 3.1 / 1 | PASS / PASS / PASS |
| e2e amp_minus_adc_lsb | 0.7204 / 0.8344 / 0.5165 | 0.7238 / 0.8394 / 0.5082 | <= 0.5 | FAIL / FAIL / FAIL both (inherited, R2C) |
| e2e gain_sine_code_db | 59.796 / 59.647 / 59.798 | 59.796 / 59.649 / 59.801 | 58.8 .. 61 (59 .. 61) | PASS |
| e2e unresolved | 0 / 0 / 0 | 0 / 0 / 0 | <= 0 | PASS |
| stim rec_dev_mv (record switch open, 130 Hz 2.9 V pp on IPG) | 0 / 0 / 1e-5 | 0 / 0 / 1e-5 | <= 5 | PASS |
| stim out_dev_mv | 2.962 / 3.757 / 1.195 | 3.863 / 4.825 / 1.345 (delta +0.90 / +1.07 / +0.15) | <= 50 | PASS (margin 46 mV) |
| stim final_v | 1.6529 / 1.6530 / 1.6512 | 1.6527 / 1.6530 / 1.6512 | 1.6 .. 1.7 | PASS |
| stim t_1mv_s (recovery after stimulation) | 5.228 / 5.187 / 4.875 | 5.146 / 5.189 / 4.810 | <= 4.5 | FAIL / FAIL / FAIL both (inherited, L3b item 2) |
The same rows with 200 pA of leakage on E and REF (`_leak`): identical to within 0.01 mV / 0.1 s. Rows with a limit: stim 21, e2e 15; **0 rows worse with the pad**, FAIL counts 3 and 5 with and without. The pad costs a shunt of the ESD diodes (1.9 pA at 85 C in R13) and 2.9 pF: against the 1 kohm electrode source that is below every limit.

**C. Step 4: real supply pad cells (dvdd + dvss with their clamp, MOS decap and bond wires, 1 pF per pad)** (r2e_table.md supply_pads_2mhz / _3mhz; logs sim/r2e/supply_pads_*/top_supply_*.log; model AFE/layout/sim/r2c/supply_model_r2c_<c>.json, netlist adc_ch.pex.spice, as the pinned runs)
| SCLK | corner | dt_max_lsb without -> with (limit 0.5) | dcode_max | droop main rail (mV) | result |
|---|---|---|---|---|---|
| **2 MHz (pinned)** | typ | 0.073 -> **0.070** | 1 -> 1 | 4.71 -> 4.63 | PASS -> PASS |
| 2 MHz | ff-40 3.6 V | 0.147 -> **0.146** | 1 -> 1 | 9.34 -> 9.14 | PASS -> PASS |
| 3 MHz (what-if) | typ | 0.682 -> **0.681** | 1 -> 1 | 4.6 -> 4.62 | FAIL -> FAIL |
| 3 MHz (what-if) | ff-40 3.6 V | 0.757 -> **0.753** | 2 -> 2 | - -> 11.03 | FAIL -> FAIL |
Sources without: AFE/layout/sim/post/top_supply.json (2 MHz, R20 re-pin), AFE/layout/sim/r2d/rep3/top_supply.json (3 MHz). The real cells move the result by <= 0.004 LSB: their clamp and decap are small next to the 117.9 + 66.9 pF of the on-chip bank. **The 3 MHz what-if still fails; it is not a new REVIEW item and the SCLK <= 2 MHz de-rate stands.** AFE/layout/sim/post/top_supply.json was not touched.

**D. Step 5: the five digital pads, standalone (in_s / in_c / bi_t + the R13 chain), 2 MHz SPI, host edges 2 ns, 50 ohm source** (AFE/layout/sim/r2e/digpads.json; script digpads.py). Chip-side loads are ESTIMATES from the extraction (wire C + gate area x Cox): SCLK 94 fF, DIN 40 fF, CS 222 fF, RSTN 812 fF; DOUT: A driven as afe_dig drives it (OE = 1, IE = 0, PD = PU = 0, CS = 0, SL = 0, PDRV = 00), 15 pF + 2 pF load.
| quantity | typ | ff85 | ss-40 | ff-40 (3.6 V) | ss125 (3.0 V) |
|---|---|---|---|---|---|
| SCLK pad -> chip delay, rise / fall (ns) | 1.78 / 2.30 | 1.61 / 2.13 | 1.96 / 2.47 | 1.14 / 1.68 | 3.01 / 3.67 |
| DIN delay rise / fall (ns) | 1.25 / 1.50 | 1.06 / 1.40 | 1.45 / 1.62 | 0.66 / 1.08 | 2.40 / 2.43 |
| CS delay fall / rise (ns) | 1.68 / 1.46 | 1.56 / 1.25 | 1.82 / 1.67 | 1.20 / 0.79 | 2.72 / 2.78 |
| RSTN delay rise (ns) | 2.35 | 2.11 | 2.58 | 1.42 | 4.19 |
| DIN setup before the SCLK edge at the chip (host gives 240 ns) | 240.3 | 240.3 | 240.3 | 240.3 | 240.4 |
| CS lead at the chip (host gives 150 ns, rule >= 100 ns) | 149.9 | 149.8 | 149.9 | 149.7 | 150.1 |
| DOUT delay A -> pad rise / fall (ns) | 5.93 / 5.27 | 5.40 / 5.02 | 6.41 / 5.45 | 3.65 / 3.33 | 10.7 / 9.38 |
| DOUT 10-90 / 90-10 edge (ns) | 7.6 / 5.1 | 7.2 / 5.2 | 7.6 / 4.8 | 4.7 / 3.2 | 13.4 / 9.2 |
| DOUT over / undershoot (V) | +0.015 / -0.016 | +0.015 / -0.015 | +0.015 / -0.016 | +0.017 / -0.016 | +0.014 / -0.014 |
| DOUT level error at the host's sampling edge (V) | < 1e-6 | < 1e-6 | < 1e-6 | < 1e-6 | < 1e-6 |
The input-pad delays differ by <= 1.3 ns between SCLK (Schmitt) and DIN / CS (CMOS): negligible against the 250 ns half period. DOUT is settled to < 1 uV at the sampling edge at every corner, also at the slowest (ss125: 13.4 ns edge against 250 ns). Pad nodes show no overshoot with the 2 nH bond wire. Tri-state leakage of the DOUT pad (OE = 0, pad at 0 V and at VDD): -19 .. +28 nA scatter between corners with no trend (typ 0.04 nA at 0 V, -8 nA at 3.3 V): this is the DC solution of a tri-stated driver in a model without junction leakage detail, NOT a leakage figure (ESTIMATE; bound < 30 nA, the organizer's README gives about 200 pA for the analog pad).

**E. Step 2: what each PDK cell contains** (read from the copied cells, in pads_io.spice header)
| cell | contains | does not contain |
|---|---|---|
| asig_5p0 | ESD diode ASIG5V -> DVDD (diode_pd2nw_06v0, m = 4 x 150 um2), DVSS -> ASIG5V (diode_nd2ps_06v0, m = 4 x 150 um2), clamp diode DVDD / DVSS (4 x 40 um2), MOS decap 36 x 15 x 15 um (cap_nmos_06v0) | series resistor |
| in_s / in_c | PAD input stage: 13 + 1 diodes, 83 + 83 06v0 MOSFETs (+ 8 + 8 dss), 14 ppolyf_u resistors, 2 MOS decaps, PD / PU options, output Y | - |
| bi_t | the same input stage + output driver (A, OE, IE, CS, SL, PDRV0/1): 12 ppolyf_u | - |
| dvdd / dvss | RC-triggered power clamp nfet_06v0 (W = 4 mm), 3 pfet + 4 nfet, 12 ppolyf_u (11 x 30 kohm trigger chain), 2 MOS decaps (8 x 10 x 25 um and 4 x 15 x 15 um), clamp diode | - |

**F. Step 6: the flat full-chip post-PEX run (outcome stated, partial)** (E02_A.pex.spice of gds/E02_A.gds, 37 ports, deck by the teammate's generator, corner typ, one ngspice thread, `.options abstol=1e-12 reltol=1e-3 gmin=1e-16 vntol=1e-7 chgtol=1e-17`, no `method=gear`; peak resident memory 0.24-0.65 GB, so the "run it alone" premise was not needed and a second job ran beside it)
| attempt | outcome | source |
|---|---|---|
| DC operating point, no pads, VDD 3.3 V DC, inputs at their t = 0 levels | **converged in 76 s** (dynamic gmin stepping): vdd 3.3 V, dout 3.3 V, e0 1.65005 V, ref 1.65 V | $AFE_SCRATCH/r2e_flat_op/op.log (summary in flat/) |
| transient, no pads, VDD ramp 2 us, generator stimulus | 3.24 us reached in 8 min, then stopped by me (about 6.5 ns of simulated time per second of wall time while nothing switches) | $AFE_SCRATCH/r2e/flat_tran20_probe.log |
| **transient, no pads, SPI read frame at the pins** (VDD ramp 2 us, RSTN released at 2.6 us, CS falls at 2.75 us, SCLK 2 MHz from 2.9 us, DIN = 0), 90 min limit | **6.0 us simulated (stage file), then the limit**: DOUT 3.3 V (preset) before CS falls, then **1 0 1 0 0 0 0 on SCLK edges 1-7** = the status word 0xA000 (SPI_FRAME.md 2.2). Speed fell to 0.5-0.7 ns of simulated time per second once SCLK / the ADC clocks switch | AFE/layout/sim/r2e/flat/flat_nopads_spi_decode.txt, flat_nopads_spi_tb_out.txt.gz |
| DC operating point, ALL 20 PAD CELLS in the netlist, inputs at their t = 0 levels (CS 3.3 V, electrodes 1.65 V, VDD ramping from 0) | not reached in > 24 min and stopped: the stimulus put 3.3 V / 1.65 V on pads of an unpowered chip (ESD-diode conduction); not a result about the design | note (2) of section 3 |
| transient, 20 pads, VDD ramp 2 us, inputs following the ramp, `uic` (no DC solve), first try without staged output | runs; 0.9 us in 29 min (0.5 ns/s, 13 times slower than without the pads); a first 90 min limit without staged output left no data | $AFE_SCRATCH |
| transient, 20 pads, supply ramp 0.2 us | **aborts** ("run simulation(s) aborted") at 0.166 us / VDD 2.75 V: a fast supply slope trips the RC-triggered dvdd / dvss clamp model | $AFE_SCRATCH/r2e/flat_pads_fast_aborted_run.out |
| **transient, 20 pads, VDD ramp 2 us, inputs following the ramp, `uic`, staged output, 90 min limit (the last attempt)** | **power-up only, to 1.0 us** (stage file; the run reached 1.08 us when the 5400 s timeout stopped it, exit 124; 0.2 ns/s): chip rails follow the pad supply, vddc = VDD (0.399 / 0.825 / 1.650 V at 0.24 / 0.50 / 1.00 us), chip ground vssc <= 0.3 mV, DOUT pad released at 0.12 V, no abort. No SPI edge is reached through the pad ring | AFE/layout/sim/r2e/flat/flat_pads_powerup_summary.txt, flat_pads_powerup_tb_out.txt.gz |
Reading: the flat extracted netlist DOES simulate (DC in 76 s, transient 3-6 ns/s), and the SPI interface works through it; what does not fit in the 90-minute bound is the frame beyond 7 edges and the full pad ring. Memory was never the limit.

## 5. Gate output
`python3 AFE/layout/scripts/gate.py L3b` (re-run 2026-12-11; no gate of R2E's own exists, as for R13). Verbatim:
```
gate.py L3b  (L3b)
--- common
PASS  ACCEPT.md limits table equals AFE/layout/accept_limits.json
PASS  AFE/layout/REVIEW.md not edited by this phase
PASS  protected files (limits, ACCEPT.md, design netlists, RTL) unchanged since the last REVIEW.md commit bd356bb
INFO  no open REVIEW.md item for L3b or an earlier phase
INFO  AFE/layout/BLOCKED.md exists: # BLOCKED: phase R2D (REVIEW R19), `top_supply dt_max_lsb` at SCLK 3 MHz (2026-12-07, branch rev2)
PASS  AFE/layout/BLOCKED.md does not block L3b (its first lines do not name it)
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
PASS  MIM top-plate correction applied (moved a_101938_175600# 15.1 fF, a_101938_46200# 15.1 fF, a_105694_136624# 14.6 fF, a_105694_85276# 14.6 fF)
PASS  no unknown device model in the PEX netlist 
--- post-layout limits
FAIL  compare.py --phase L3b: FAIL (52 PASS, 3 WARN, 10 FAIL, 0 missing)
      -> DO: AFE/layout/sim/post/compare_L3b.md lists every FAIL; apply the ACCEPT.md ladder entry of that check (R amplifier, Q ADC, S supply, X crosstalk)
PASS  post-layout results were simulated on extracted netlists
GATE L3b: FAIL  (1 FAIL)
```
Compared with the committed L3b result (git show HEAD:AFE/layout/sim/post/compare_L3b.json against the re-run): 95 rows, **0 rows changed status or value, 0 worse**; 52 PASS / 3 WARN / 10 FAIL in both. The 10 FAIL rows are the inherited ones named in the L4 report (top_e2e offset typ / ff85 and amp_minus_adc x 3, top_pwrup8 err_max typ / ss-40, top_stim t_1mv x 3). The committed gate_L3b.log of 2026-12-07 still carried the older 50 / 3 / 12 count; this re-run refreshes it.

## 6. Ladder decisions
None applied. No ACCEPT.md ladder entry was needed: no row got worse with a pad, and nothing was changed to make anything pass.

## 7. Deviations
1. **Pad cells not VERBATIM in two devices per supply cell.** In dvdd and dvss the pfet X2 (w = 120 um, nf = 2) and the clamp nfet X17 (w = 4 mm, nf = 80) have a total width above 100 um, the upper end of the single bin of nfet_06v0 / pfet_06v0 in sm141064.ngspice (ngspice bins by the TOTAL w, not w / nf): "could not find a valid modelname". Rewritten as w/nf, m x nf, nf = 1, as / ad / ps / pd divided by nf (electrically the same device); each is marked `* REWRITTEN` in pads_io.spice and listed in its header. Every other line is verbatim (asig_5p0, in_s, in_c, bi_t unchanged).
2. **Generator defects of the teammate's deck (ADDENDUM to R23)**: (1) never run: now run, DC and transient; (2) hardcoded /foss/designs/final_project paths: none used, everything is derived from the repository / arguments; (3) it includes the LVS netlist: replaced by the flat PEX (a COPY with `.subckt E02_A` renamed to `dbs_afe_top`, because read_ports() hardcodes that name; the PEX file and geometry are untouched; the copy in $AFE_SCRATCH/r2e_flat*/dbs_afe_top_flatpex.spice is what was simulated); (4) one corner, `method=gear`: corner typ only here (a corner argument exists in mk_flat_deck.py), `gear` dropped, abstol 1e-12 / gmin 1e-16 / vntol 1e-7 / chgtol 1e-17 kept. A fifth defect: its default `.lib` loads only `typical`; the PEX needs mimcap_typical, res_typical and moscap_typical as well (passed with --lib-section).
3. The flat transient could not be run "alone" at one corner for the full frame; two jobs ran concurrently (rule 4 allows two), memory peaked below 0.7 GB per job.
4. The 3 MHz what-if ran with the abstract-supply on-chip wiring resistance kept (Rp - 0.25 = 1.119 ohm in series with the pad cell), as the R2C / R2D model had it; this is the only place the pad model and the old model are combined.
5. Chip-side input loads of the digital-pad bench are estimates (section 4 D), not the flat-netlist input impedances, because the flat DC + AC run could not share the two slots with the pad runs.
6. check_prompts.log and gate_L4.log show as modified in git status from before the phase; not touched by this phase and not added to its commits.

## 8. Open issues and risks
1. **Not simulated** (said in the TA paragraph): the 80-edge frame through the flat netlist (it reached 7 edges); the flat netlist with the complete pad ring beyond power-up; ff85 / ss-40 flat runs; the seconds-long amplifier settling in the flat netlist (the post-layout results of those come from the extracted cells, as before).
2. **ESTIMATES**: bond wire (2 nH, 0.25 ohm), 2 pF board, MOS-capacitor ESR (inside the PDK cell models, never measured), diode leakage (PDK model only; the organizer README says about 200 pA for the analog pad, which tb_top_stim already applies as 200 pA), chip-side input capacitances of the digital pins.
3. **Bench rules from pads: none new.** A pad did not break any acceptance row. The supply what-if says what the lab already knows (short supply leads, 3.3 V rather than 3.6 V, decoupling at the pins); a fast supply slope tripped the clamp model at 0.17 us / 16 V/us in the flat run: power the board with the usual ramp (>= a few us), not a hard switch (ESTIMATE: this is the simulator reacting to the cell's RC-trigger, no data sheet value exists).
4. **For the teammate (answers to the ADDENDUM)**: (a) their `afe_model.py` and README map `code = v/3.3*4096 - 30` (1.65 V -> 2018): that is the pre-revision-2 offset; since the comparator precharge (R2B3 / REVIEW R18) README.md line 68 gives code **2034** at -14.2 LSB typ (2030 at ff 85 C .. 2037 at -40 C); this phase's end-to-end bench gives -14.07 / -17.73 / -11.05 LSB at typ / ff85 / ss-40, so their expected codes are about 16 LSB low. Their decoder expectation (status word 0xA000, IDs 0-3) is right: the flat netlist produced 1010000... (b) the SPI_FRAME.md hex complaint was real and is fixed (REVIEW R25, bd356bb): AFE/adc/SPI_FRAME.md lines 80-82 now read 0x47F0 / 0x8800 / 0xC7D8 (ID in bits 15:14), verified against the file, not edited here. Their level-3 deck now has run (DC and transient) after the fixes of section 7; their results.xml cocotb tests remain behavioural, not post-layout.
5. Inherited rows (not this phase's): the 10 L3b FAILs and L2b amp_thd out_min_v; unchanged.
6. The flat 0.5-6 ns/s speeds mean a full frame (40 us) would need about 18-24 h per corner: not planned.

## 9. REVIEW.md items handled
**R23** (and its ADDENDUM): steps 1-5 and 7 done, step 6 attempted with a stated partial outcome; acceptance: tables per bench (r2e_table.md), accept_limits.json and ACCEPT.md byte-identical (sha1 above), gate.py L3b re-run with no row worse. Also verified: R25 (SPI_FRAME hex) and read R24 (the one expected check_prompts FAIL on ACCEPT.md line 285 was not touched). REVIEW.md not edited (gate.py checks it).

## 10. Files changed and commit
Changed: AFE/adc/scripts/x2lib.py (default-off pad hooks, X2_NPAR), AFE/layout/tb/lptb.py, AFE/layout/tb/tb_top_stim.py (default-off --pads / --pads-supply), AFE/layout/sim/recpad/models/mk_pad_models.py (+ pads_io.spice), AFE/layout/sim/recpad/check_identity_r23.py, AFE/layout/sim/gate_L3b.log (re-run), AFE/layout/sim/r2e/ (scripts, results, tables), AFE/layout/reports/R2E.md, AFE/NOTES.md (R2E findings + Results-log row). Merge of origin/main (teammate's dbs_afe_tb/) into rev2: b1fb42b. Checkpoint commit 0745186 (pushed). Final commit: dc34c8c (this commit; the hash cannot be inside itself, see git log). Disk: /foss/designs free 7.7-11 GB throughout (minimum 7.7 GB); all .raw / PEX netlists / x2 files stayed in /tmp/rev2_scratch.
