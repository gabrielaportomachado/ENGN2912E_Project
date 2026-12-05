# R2A report (2026-12-05; Claude Opus 5.5 / default; branch rev2)

Phase R2A of revision 2 (Decision 55d and the "before" numbers for 55b / 55c): measurements only. No cell, layout, netlist, floorplan or limit was changed.
Scripts: AFE/layout/tb/r2a/ (new). Small logs: AFE/layout/sim/r2a/. Large files (.npz, .raw): $AFE_SCRATCH/r2a = /tmp/rev2_scratch/r2a (not committed).
All numbers come from the extracted netlists AFE/layout/sim/flow/adc_ch.pex.spice and amp_ch.pex.spice, nominal devices, ideal 3.3 V supply, SCLK 2 MHz, 4 kS/s, unless the line says ESTIMATE.

## 1. Summary and verdict
- ADC alone (ideal sine around 1.65 V), ENOB raw at 0.49 / 0.45 V pk: typ 8.98 / 9.00, ff85 8.22 / 8.15, ss-40 9.32 / 9.14 bit (FS-referred to the usable 0.5 V pk: 9.0-9.4 bit).
- Chain electrode -> code with the amplifier settled (20 s), amplifier noise added analytically: ENOB raw typ 6.88, ff85 6.76, ss-40 7.10 bit. Noise sets it at about 43 dB; the remaining distortion is the ADC's.
- The amplifier output DC rises with the signal (stage-2 feedback pseudo-resistor): +44-46 / +158-161 / +311-318 mV at 100 / 250 / 450 mV pk (typ, ff85). At 450 mV pk the sine reaches 2.42 V, where the ADC error is large; that causes over 99 % of the chain's HD2 (-49 dBc).
- Linearity: the extracted ADC jumps 0.5-3.1 LSB at every 64-code carry and has 40-65 missing codes in the windows (all corners). INL below 2.05 V is 1.3 / 2.4 / 1.3 LSB. Both fail the 55b targets (0.5 LSB, 1.0 LSB): these are the "before" numbers.
- Cause: layout parasitics (static capacitance on the DAC plates; the schematic has none). Per-bit driver sizing alone cannot fix it; the bridge and bit 6 need trimming, and the drivers only fix a second, smaller effect already in the schematic (4.2c).
- Decap: ADC-main 42 units = 66.9 pF (74 planned); 549 more units (874.6 pF) fit east of the core in the 1110 um frame. Cin 20 pF amp_ch: FITS WITH MARGIN (geometry ESTIMATE).

## 2. What was built
Nothing in the design. New measurement scripts in AFE/layout/tb/r2a/:
| file | what |
|---|---|
| r2alib.py | wraps the extracted adc_ch (or the schematic, R2A_ADC=schematic) (lptb.adc_env) for the X2 closed-loop replay (x2lib); NPAR = 2; disk stop at 1.5 GB; predictor seed from the L1b fit (sim/post/adc_codes.json) |
| r2astair.py | many conversions in one transient (ideal staircase source stepping 125 us before each frame, 250 us frames, frame 0 discarded) |
| r2a_lin.py | item 2: stage 1 coarse sweep (12 LSB pitch at typ, 24 at ff85 / ss-40, 0.02 .. 3.28 V) plus the 16 x2_inl_step inputs around each 512-multiple; stage 2 dense windows (8 points at 0.25 LSB, [-1.5, +0.5) LSB around the predicted transition into B, extended where needed) at all 63 64-multiples |
| r2a_lin_report.py | evaluation of item 2 (definitions in its docstring): offset, gain, INL (T- and code-based), DNL, missing codes, x2 step, local step, T jump by carry depth |
| r2a_enob.py | item 1(a): ADC alone, coherent sine from an ideal SIN source, cut into 16-sample transients (each with a dummy conversion of the previous sample) |
| r2a_chain.py, r2a_chain_post.py | item 1(b): electrode -> TGATE -> extracted amp_ch -> extracted adc_ch (X2 S3 / top_e2e method), amplifier noise added analytically; settled start (20 s amplifier pre-run + state handoff); post: drift removal of the superseded unsettled runs |
| r2a_mc.py | item 2 Monte Carlo (D2 mismatch model, d2lib.Dac) |
| r2a_bridge.py | item 2 diagnosis: the full extracted capacitance network of the DAC plates vs the schematic in the D2 algebra, trims (ESTIMATE) |
| r2a_extra.py | additions: ff85 re-run of the failed conversions, schematic windows (R2A_ADC=schematic), 1/16 LSB windows, comparison |
| r2a_amp_settle.py | additions: the amplifier alone for up to 20 s (no signal / sine, amplitude sweep, stage nodes): settling and the DC shift |
| r2a_hd2_split.py | addition: settled chain samples through the measured static ADC transfer, with / without the top-of-range error |
| r2a_decap.py | item 3: decap inventory and free-area fill of the 1110 x 1110 frame |
| bench.py, run_r2a.sh, run_r2a2.sh | throughput benchmark and run queues (attempts 1 / 2, section 7) |

## 3. Commands run
From /foss/designs/ENGN2912E_Project, with `export AFE_SCRATCH=/tmp/rev2_scratch AFE_SLOTS=2`. AFE/adc/sim/.ptmp was a symlink to $AFE_SCRATCH/x2ptmp during the runs and is restored to an empty directory at the end. Each ngspice job had a job-local .spiceinit with num_threads=1 (x2lib), abstol 1e-12, and was killed by x2lib after 5400 s.
```
git switch rev2; git pull origin rev2
python3 AFE/layout/tb/r2a/r2a_decap.py                                    # item 3 -> sim/r2a/decap.log, decap.json
git worktree add $AFE_SCRATCH/fp20 HEAD; (floorplan.py check --gds amp_ch=<ce3560d amp_ch.gds> adc_ch=AFE/layout/adc/adc_ch.gds in it); git worktree remove $AFE_SCRATCH/fp20   # item 4
python3 AFE/layout/tb/r2a/bench.py                                        # throughput: 33 frames, 1 job alone vs 2 jobs
AFE/layout/tb/r2a/run_r2a.sh A & AFE/layout/tb/r2a/run_r2a.sh B &         # attempt 1: STOPPED by PID after its first pass (section 7)
timeout 14400 python3 r2a_lin.py typ all                                  # (in AFE/layout/tb/r2a) pitch 12
timeout 7200  python3 r2a_enob.py typ 0.49 256
AFE/layout/tb/r2a/run_r2a2.sh A & AFE/layout/tb/r2a/run_r2a2.sh B &       # attempt 2 queue (sim/r2a queue log in $AFE_SCRATCH/r2a/queue.log), runs:
  timeout 7200  python3 r2a_enob.py typ 0.45 256
  timeout 14400 python3 r2a_chain.py typ 128 3
  timeout 7200  python3 r2a_enob.py ff85 0.49 128 13;  timeout 7200 python3 r2a_enob.py ff85 0.45 128 13;  timeout 14400 python3 r2a_chain.py ff85 64 1
  timeout 7200  python3 r2a_enob.py ss-40 0.49 128 13; timeout 7200 python3 r2a_enob.py ss-40 0.45 128 13; timeout 14400 python3 r2a_chain.py ss-40 64 1
  timeout 14400 python3 r2a_lin.py ff85 all 24
timeout 14400 python3 r2a_lin.py ss-40 all 24                             # started by hand (the lane-A loop was stopped by PID)
python3 r2a_chain_post.py typ 128; python3 r2a_chain_post.py ff85 64; python3 r2a_chain_post.py ss-40 64
python3 r2a_lin_report.py typ; python3 r2a_lin_report.py ff85; python3 r2a_lin_report.py ss-40
python3 r2a_mc.py 200
python3 r2a_bridge.py
# additions requested by the user (2026-12-05), same rules:
timeout 7200 python3 r2a_extra.py ff85fix                                 # the 32 failed ff85 conversions
timeout 7200 python3 r2a_extra.py fine pexfine_typ typ 128,512,2048        # 1/16 LSB windows, extracted
R2A_ADC=schematic timeout 14400 python3 r2a_extra.py win schem_typ typ 64,128,512,1024,1536,2048,2560
python3 r2a_extra.py eval schem_typ pex_typ; python3 r2a_extra.py eval pexfine_typ pex_typ
timeout 5400 python3 r2a_amp_settle.py <ff85|typ> 0.2 dc                   # no-signal drift (the first try failed: TGATE include missing; fixed)
timeout 5400 python3 r2a_amp_settle.py <typ|ff85|ss-40> 20 sine 3 128      # 20 s with the 450 mV pk sine
R2A_APK=<0.45|0.25|0.10> timeout 5400 python3 r2a_amp_settle.py <ff85|typ> 20 sine 3 128     # amplitude sweep with the stage nodes
timeout 14400 python3 r2a_chain.py <typ|ff85|ss-40> 128 3 5               # FAILED x3: wrnodev file name lower-cased by ngspice, then wrnodev skips the amp-internal nodes: stopped by PID
R2A_HANDOFF_ONLY=1 timeout 1500 python3 r2a_chain.py typ 128 3 0.05      # handoff test of the .save all / .ic method: 0.010 LSB
timeout 14400 python3 r2a_chain.py <typ|ff85|ss-40> 128 3 20s             # first try FAILED (ngspice "memory required 616 MB": tstep 10u over 20 s; tstep 1m), then the settled runs
R2A_VMID=1.962 timeout 7200 python3 r2a_enob.py ff85 0.458 128 3          # ADC alone over the settled chain's input range
python3 r2a_hd2_split.py ff85; python3 r2a_hd2_split.py typ
python3 r2a_lin_report.py ff85                                            # after ff85fix
```

## 4. Results
R2A has no acceptance limits of its own. The "limit" column gives the Decision 55b / 55c targets that R2B / R2C must meet, for reference: the as-built values below are the "before" numbers.

### 4.1 ENOB (item 1)
#### (a) ADC alone, ideal sine at the ADC input (source: AFE/layout/sim/r2a/enob_<ck>_<mV>mV_N<N>.log, summary enob_summary.log; codes in *_codes.txt)
Usable input range: 1.15 .. 2.15 V (Decision 40c; the code offset of -24 .. -43 LSB and the top-of-range plate error, 4.2, limit it). "Near full scale" is therefore 0.49 V pk around 1.65 V (1.16 .. 2.14 V); 450 mV pk is the amplifier's test amplitude.
Coherent sine, M = 13 cycles in N samples, no window, frame 0 discarded. ENOB raw = (SNDR - 1.76) / 6.02 at the test amplitude. FS(3.3 V) = raw + log2(1.65 V / A), referred to the converter's 0 .. VDD scale (the X2 S3 convention). FS(usable) = raw + log2(0.5 V / A), referred to the usable 0.5 V pk range.
| corner | A [V pk] | N | SNDR [dB] | SFDR [dB] | HD2 / HD3 [dBc] | ENOB raw | ENOB FS(usable 0.5 V pk) | ENOB FS(3.3 V) | ideal 12-bit quantiser, same samples [dB] |
|---|---|---|---|---|---|---|---|---|---|
| typ | 0.49 | 256 | 55.79 | 62.33 | -67.1 / -62.3 | **8.98** | 9.01 | 10.73 | 63.78 |
| typ | 0.45 | 256 | 55.92 | 67.67 | -67.7 / -69.8 | **9.00** | 9.15 | 10.87 | 62.80 |
| ff85 | 0.49 | 128 | 51.27 | 55.02 | -55.0 / -59.2 | **8.22** | 8.26 | 9.98 | 63.89 |
| ff85 | 0.45 | 128 | 50.81 | 54.10 | -54.1 / -57.9 | **8.15** | 8.30 | 10.03 | 62.52 |
| ss-40 | 0.49 | 128 | 57.88 | 68.55 | -76.0 / -73.5 | **9.32** | 9.35 | 11.08 | 63.89 |
| ss-40 | 0.45 | 128 | 56.81 | 66.52 | -82.4 / -70.0 | **9.14** | 9.30 | 11.02 | 62.52 |
Closed loop: 2-3 passes per run, 0 unresolved decisions; code - ideal code mean -32.6 (typ), -43.3 (ff85), -23.7 (ss-40) LSB (the offset, removed by the spectrum's DC bin).
The gap to the ideal quantiser (7-12 dB) comes from the 64-code steps and missing codes of 4.2. At ff85 the larger HD2 matches the larger code-dependent error at that corner (4.2).

#### (b) Chain electrode -> code, amplifier SETTLED (user addition 1; source: AFE/layout/sim/r2a/chain_<ck>_N128_settled.log, enob_summary.log "CHAIN SETTLED")
Method of X2 S3 / top_e2e, with the amplifier settled first. One channel: electrode Randles network -> record TGATE (closed) -> extracted amp_ch (lptb.amp_x2_env convention) -> extracted adc_ch, real bias_genc, ideal 3.3 V. Electrode amplitude = 450 mV pk / the as-built end-to-end gain (sim/post/top_e2e.json): 462.5 / 470.3 / 466 uV pk; coherent sine 93.75 Hz (M = 3 of N = 128 at 4 kS/s).
Settling (which method): neither a reset pulse nor 5 tau_lo is enough (4.1c). With the sine on, the output DC level walks for 15-20 s. So the amplifier ALONE (same netlist part, 20 fF load) runs from the DC operating point with the sine ON for TS = 20 s = 30.3 / 34.6 / 35.6 tau_lo (typ / ff85 / ss-40; tau_lo = 1 / (2 pi f_lo), f_lo of sim/post/amp_ac.json). All node voltages at TS are saved (.save all from TS - 1 ms) and the chain transient starts from them (.ic, held during the operating point and released; SIN phase continued). The record starts 1 ms later (frame 0 discarded). Handoff check: the amplifier restarted from that state follows the continued 20 s run within 0.010 LSB over 9.5 ms at every corner. Drift of the amplifier output over the 32 ms record: +0.024 / +0.015 / +0.036 LSB.
Amplifier noise is added ANALYTICALLY (white, as X2 S3): output rms = X2 S3 value x post / pre-layout input-noise ratio (sim/post/amp_noise.json / baseline/amp_noise.json) = 1.841 / 2.073 / 1.649 mV rms. No transient noise (one noise transient per corner would cost hours here).
| corner | ADC input range (settled amp output) | codes, no noise: SNDR / SFDR [dB] (largest spur bin) / HD2 / HD3 [dBc] | bins 1 / 2 (drift) in the codes [dBc] | **with amplifier noise: SNDR [dB] / ENOB raw / FS(usable) / FS(3.3 V)** | amplifier output alone, unquantised: SNDR [dB] / HD2 |
|---|---|---|---|---|---|
| typ | 1.520 .. 2.418 V (mean 1.969) | 48.64 / 49.64 (bin 6 = HD2) / -49.6 / -67.2 | -75.6 / -74.2 | 43.20 / **6.88** / 7.05 / 8.77 | 79.22 / -81.4 |
| ff85 | 1.504 .. 2.420 V (mean 1.962) | 48.12 / 49.32 (bin 6 = HD2) / -49.3 / -66.5 | -89.9 / -79.1 | 42.43 / **6.76** / 6.90 / 8.62 | 81.51 / -85.1 |
| ss-40 | 1.530 .. 2.414 V (mean 1.972) | 51.26 / 53.51 (bin 6 = HD2) / -53.5 / -59.6 | -69.2 / -77.7 | 44.50 / **7.10** / 7.28 / 9.00 | 69.65 / -74.1 (its largest spur is bin 1 at -73.2 dBc: the residual drift, 0.036 LSB per record) |
- In the codes, bins 1-2 are no longer the largest spur at any corner: the largest is HD2 (bin 6), and bins 1-2 sit 20-40 dB below it. The settled amplifier itself is clean: 79-82 dB SNDR with HD2 below -81 dBc at typ / ff85; 69.7 dB at ss-40, where its own largest spur is bin 1 at -73 dBc (residual drift 0.036 LSB per record), still 20 dB under the codes' HD2. Its drift over the record is 0.015-0.036 LSB.
- The chain is now limited by the ADC's top-of-range error. The settled amplifier output is centred at 1.96-1.97 V, so the 450 mV pk sine reaches 2.42 V, far into the region above 2.05 V where the ADC's error grows (4.2: -1.4 / -3.5 / -8.1 LSB from the 1.15-2.05 V line at 2.05 / 2.15 / 2.42 V, ff85). Replaying the settled amplifier samples through the MEASURED static transfer of the same extracted ADC (r2a_hd2_split.py, sim/r2a/hd2_split_<ck>.log, no simulation) reproduces the chain HD2: -48.4 vs -49.3 dBc simulated at ff85, -49.7 vs -49.6 at typ, -53.5 vs -53.5 at ss-40. With the error above 2.05 V replaced by the 1.15-2.05 V line it drops to -73.2 / -72.7 dBc. So **99.7 % (ff85) / 99.5 % (typ) / 99.9 % (ss-40, -53.5 vs -53.5 dBc, -85.7 without) of the HD2 power comes from the ADC's top-of-range error**. Direct check with the ADC alone and an ideal sine of the same range (1.962 V +- 458 mV, ff85, N = 128, M = 3; sim/r2a/enob_ff85_458mV_N128_mid1962.log): SNDR 48.13 dB, HD2 -49.3 dBc, HD3 -66.9 dBc. That is identical to the settled chain (48.12 / -49.3 / -66.5), so the chain HD2 is entirely the ADC's. The same ADC around 1.65 V (4.1a) gives HD2 -54 to -55 dBc at ff85.
- Amplifier noise sets the chain at about 43 dB SNDR even with an ideal ADC. Without noise, the ADC's top-of-range HD2 sets it at about 48-49 dB.
- Loading: code mean minus the unloaded amplifier output -0.037 / -0.022 / +0.088 LSB: the ADC does not load the amplifier measurably.
- SUPERSEDED (kept in chain_typ_N128.log, chain_ff85_N64.log, chain_ss-40_N64.log and enob_summary.log, marked there): the first chain runs started 5 ms after the DC operating point, so the amplifier was still walking. Those records showed bins 1-2 (typ) or a slow drift of 3 / 37 / 1.4 mV p-p, and at ff85 an apparent amplifier HD2 / HD3 of -36 dBc that was the unsettled start, not amplifier distortion. That reading (ENOB raw 7.08 / 5.06 / 7.24 with drift removal) is withdrawn.

#### (c) Amplifier output DC level under a large signal (user addition, report only; source AFE/layout/sim/r2a/amp_settle_<ck>_sine_<mV>mV.log, amp_settle_<ck>_dc.log)
Amplifier alone (electrode -> TGATE -> extracted amp_ch, 20 fF), sine 93.75 Hz from the DC operating point, 20 s, means over the last 32 ms (settled: slow component <= 0.03 LSB per record). The internal nodes are the lptb ANCHORS of the extracted amp_ch: vn2 = stage-2 input summing node after its coupling cap, v1 = stage-1 output.
| corner | no signal: out | 100 mV pk: out mean / shift / peak | 250 mV pk | 450 mV pk | stage-2 input vn2 (100 / 250 / 450) | stage-1 output v1 (100 / 250 / 450) |
|---|---|---|---|---|---|---|
| typ | 1.6506 V | 1.6969 V / +46.3 mV / 1.797 V | 1.8119 V / +161.2 mV / 2.061 V | 1.9690 V / +318.3 mV / 2.418 V | 1.6506 / 1.6504 / 1.6503 V | 1.6495 / 1.6526 / 1.6602 V |
| ff85 | 1.6510 V | 1.6948 V / +43.8 mV / 1.797 V | 1.8094 V / +158.4 mV / 2.064 V | 1.9619 V / +310.9 mV / 2.420 V | 1.6509 / 1.6508 / 1.6506 V | 1.6489 / 1.6502 / 1.6530 V |
- No signal: the output holds its DC operating point (0.000 mV drift over 0.2 s at typ and ff85). The shift is caused by the signal.
- The stage: STAGE 2. Its input summing node vn2 stays within 0.3 mV of its no-signal level, and the stage-1 output moves by only 3-11 mV. Stage 1's 20-92 mV p-p swing could not explain a 46-318 mV output shift through the coupling capacitor anyway. So the DC shift builds up across stage 2's feedback, the pseudo-resistor between vn2 and the output, which carries the full output swing (0.2-0.9 V p-p). Its asymmetric I-V passes a net rectified current until the output DC has moved enough to cancel it. The time constant is many seconds (the 15-20 s walk), because the pseudo-resistor is very high-ohmic.
- Effect: the usable ADC range (1.15-2.15 V, error small up to 2.05 V) holds the settled output up to about 240 mV pk (interpolated: 2.061-2.064 V peak at 250 mV pk). The amplifier's 450 mV pk test amplitude settles to a 2.42 V peak. The ADC-alone ENOB of 4.1a (sine around 1.65 V) is therefore not what the chain sees at large amplitude.
- Caveat: lptb.amp_x2_env uses the design convention with the pseudo-resistor junction area stripped (as in L2b / L3b). The rectification of the real devices with their junctions may differ in size; it was not checked here. No fix in R2A.

### 4.2 ADC linearity, ADC alone (item 2; source AFE/layout/sim/r2a/lin_<ck>_report.log, lin_<ck>.json; raw lin_<ck>.log; data $AFE_SCRATCH/r2a/lin_<ck>.npz)
Sweep: stage 1 covers the whole range 0.02 .. 3.28 V at 12 LSB pitch (typ) or 24 LSB (ff85 / ss-40), plus the 16 x2_inl_step inputs at 5 LSB pitch around every 512-multiple. Stage 2 is dense: 8 inputs at 0.25 LSB (4 per LSB) around the predicted transition into every 64-multiple B = 64 .. 4032 (all bit boundaries of bits 6-11), from B - 1.5 to B + 0.5 LSB, extended by 2 LSB on either side when the window did not straddle the carry.
Definitions are in the r2a_lin_report.py docstring. LSB = 3.3 V / 4096 = 0.806 mV. "T" is the sub-LSB residue measure of x2_adc. The code-based numbers include the code-dependent comparator threshold.
| quantity | typ | ff85 | ss-40 | limit (55b, for R2B) |
|---|---|---|---|---|
| conversions (stage 1 / stage 2), failed | 401 / 704, 0 | 256 / 696, 0 (32 failed in the first run, re-run: section 7) | 258 / 624, 0 | |
| code offset, 1.15-2.05 V (L1b definition) | -32.37 LSB | -42.42 LSB | -23.56 LSB | reported, not a limit |
| gain error, 1.15-2.05 V (T fit; window-transition fit) | -0.043 % ; -0.077 % | -0.125 % ; -0.195 % | -0.023 % ; -0.106 % | |
| INL below 2.05 V, window transitions, best-fit line (fixed offset only) | **1.33 LSB** (2.26) | **2.44 LSB** (4.17) | **1.27 LSB** (2.04) | 1.0 LSB |
| INL 1.15-2.05 V: window transitions fit / code-based fit / T fit | 1.26 / 1.01 / 1.52 LSB | 2.19 / 1.76 / 2.16 LSB | 1.20 / 0.74 / 1.34 LSB | |
| INL whole range 0.03-3.27 V, window transitions, best fit | 55.9 LSB (top of range) | 70.4 LSB | 41.7 LSB | |
| top-of-range error vs 1.15-2.05 V at 2.15 / 2.4 / 3.0 / 3.2 V | +1.4 / +7.4 / +21.1 / +41.9 LSB | +4.4 / +9.8 / +25.0 / +49.1 LSB | -0.2 / +3.0 / +17.7 / +31.9 LSB | |
| max |DNL| in the windows (166 codes at typ); below 2.05 V | 1.00 LSB; 1.00 LSB | 1.25 LSB (169 codes); 1.00 LSB | 1.00 LSB (151 codes); 1.00 LSB | |
| missing codes in the windows | **52** (every 64-carry with a jump >= 1 LSB; list in the log) | **65** | **40** | none implied by step <= 0.5 |
| non-monotonic neighbour pairs | 0 | 0 | 0 | |
| step at the carry, by the bit that turns on, mean: local step from the codes (n carries) / T jump (n): bit 6 (odd 64-multiples) | **+0.58** (6) / +0.65 (30) | **+0.68** (7) / +0.72 (30) | **+0.50** (5) / +0.59 (31) | 0.5 LSB |
| bit 7 (odd 128-multiples) | **+1.91** (7) / +1.93 (15) | **+2.00** (8) / +2.15 (15) | **+1.75** (8) / +1.79 (15) | 0.5 LSB |
| bit 8 (odd 256-multiples) | **+2.00** (6) / +2.47 (8) | **+2.12** (3) / +2.74 (7) | **+2.06** (4) / +2.26 (8) | 0.5 LSB |
| bit 9 (512, 1536, 2560, 3584) | **+2.00** (3) / +2.82 (4) | **+2.25** (4) / +3.11 (4) | **+1.88** (1) / +2.57 (4) | 0.5 LSB |
| bit 10 (1024, 3072) | **+1.81** (2) / +2.50 (2) | **+2.25** (2) / +2.71 (2) | **+1.25** (1) / +2.25 (2) | 0.5 LSB |
| bit 11 (2048) | - / **+1.52** (1) | - / **+1.68** (1) | +1.50 (1) / **+1.35** (1) | 0.5 LSB |
| step, x2_inl_step definition (+-40 codes), at 512 / 1024 / 1536 / 2048 / 2560 / 3072 / 3584 | +1.30 / +0.92 / +1.17 / +1.42 / +0.80 / +0.49 / -0.13 | +1.30 / +1.42 / +1.42 / +1.92 / +0.80 / +0.88 / -0.51 | +1.05 / +0.67 / +1.17 / +0.67 / +1.05 / -0.18 / -0.13 | 0.5 LSB |
| verdict against 55b (step <= 0.5, INL < 2.05 V <= 1.0) | FAIL (before) | FAIL (before) | FAIL (before) | |

#### 4.2a Bit-boundary steps (typ, as asked: 1024, 1536, 2048, 2560, 3072 and the 512-multiples)
Two measures are given. The local step comes from the codes: the shift of the transition line across the carry in the dense window, +-0.18 LSB. It exists at the 24 carries whose window holds transitions on both sides; it is the primary number. The T jump (x2_adc residue measure, constant comparator threshold assumed) exists at all 63 carries. Both agree at bits 6-7 (within 0.2 LSB). At bits 8-10 the T jump is 0.5-1.2 LSB larger, because the code-dependent comparator threshold (the predictor's per-bit shifts, lin_<ck>.log) is in the codes but not in T.
| B | 512 | 1024 | 1536 | 2048 | 2560 | 3072 | 3584 |
|---|---|---|---|---|---|---|---|
| T jump [LSB] | +2.78 | +2.50 | +2.81 | +1.52 | +2.80 | +2.50 | +2.91 |
| local step, windows [LSB] | +2.25 | +1.75 | - | - | +2.00 | +1.88 | +1.75 |
| x2_inl_step (+-40 codes) [LSB] | +1.30 | +0.92 | +1.17 | +1.42 | +0.80 | +0.49 | -0.13 |
The x2_inl_step value is smaller because its +-40-code averages straddle the odd-64 carries at B +- 64 only partly and include the offset slope. It is the X2 / L1b definition, kept for continuity. The local measures are the physical jump. A positive step means the codes above B come early, so about n codes go missing for a +n step.

#### 4.2b Monte Carlo DNL / INL (ESTIMATE; AFE/layout/sim/r2a/mc.log, mc.json)
Model: D2 (d2lib.Dac, exact charge sharing of the split 6+6 array; every unit and the bridge independent Gaussian). A_C 0.5 %*um, drawn unit 5.085 x 5.0 um -> sigma_u 0.0992 %. 200 chips, typ, seeds 1000+s.
| case | DNLmax mean / max | INLmax mean / max | chips with |DNL| > 1 LSB | chips with a missing code (DNL <= -1) |
|---|---|---|---|---|
| (a) mismatch alone | 0.514 / 1.351 LSB | 0.387 / 0.942 LSB | **4.0 %** | **1.5 %** |
| (b) mismatch + the as-built nominal DNL (typ windows, 166 codes) | 1.177 / 1.601 LSB | - | 100 % | 100 % |
(a) is what matching alone costs once the systematic steps are fixed. Worst carry most often: 2048 (106 of 200 chips), then 1024 (39), 3072 (15), 1536 (8). (b): every chip already has the as-built missing codes.

#### 4.2c Cause of the steps and missing codes: schematic vs extracted (user addition 2)
Sources: AFE/layout/sim/r2a/win_schem_typ_vs_pex_typ.log (+ .json; runs win_schem_typ.log), win_pexfine_typ_vs_pex_typ.log (win_pexfine_typ.log), bridge.log (r2a_bridge.py, FULL NETWORK block).
(i) Same windows on the SCHEMATIC adc (AFE/adc design cells, x2lib default netlist, R2A_ADC=schematic), typ, boundaries 64, 128, 512, 1024, 1536, 2048, 2560. Stage a: 12 inputs at 1 LSB; stage b: 24 inputs at 0.25 LSB over [t - 3.5, t + 2.5) LSB around the found transition. 252 conversions, 0 failed.
| B | schematic: T jump / local step (codes) / missing codes | extracted: T jump / local step (codes) / missing codes |
|---|---|---|
| 64 | +0.04 / -0.26 / none | +0.65 / - / 63 |
| 128 | +0.04 / -0.44 / none | +1.94 / +1.75 / 126, 127 |
| 512 | -0.05 / -1.14 / none (DNL(511) +1.25) | +2.78 / +2.25 / 510, 511 |
| 1024 | -0.04 / -0.95 / 1024, 1025 (DNL(1023) +2.79) | +2.50 / +1.75 / 1024 |
| 1536 | -0.13 / -1.05 / 1536 (DNL(1535) +2.47) | +2.81 / - / 1536 |
| 2048 | -0.05 / +1.16 / 2044, 2048 | +1.52 / - / 2048, 2049 |
| 2560 | -0.10 / -1.07 / none (DNL(2559) +0.72) | +2.80 / +2.00 / 2558, 2559 |
Two different effects are present:
- STATIC, from the layout (extracted only). The T jump (the charge-redistribution weight error, residue measure) is +0.04 to -0.13 LSB in the schematic and +0.65 to +2.81 LSB in the extracted cell. In the extracted capacitance network of the two DAC plates (all MIMs plus every extracted coupling on T and M, D2 charge algebra, bridge.log), every bottom-plate net carries extra capacitance to its own plate beyond its MIM units. That is 0.51-0.57 fF per unit for the big bits (about 1.0 %, the same for all, so a gain error only), plus a fixed part that does not scale. Bit 6 (1 unit) has +1.24 fF = 2.28 % and bit 7 +1.35 fF = 1.24 %; the LSB array has bit 0 at 2.50 % and +0.37 fF from the bit-3 net straight to T; T-M carries 1.68 fF beside the bridge. The algebra on that network predicts steps at the bit 6..11 carries of +0.72 / +2.03 / +2.57 / +2.88 / +2.50 / +1.62 LSB. The closed-loop T jumps are +0.65 / +1.93 / +2.47 / +2.82 / +2.50 / +1.52. The match is within 0.1 LSB with no fitted parameter; the schematic network gives -0.04. **So the steps and the missing codes of the extracted ADC are real (in the extracted netlist) and caused by layout parasitics.** The old partial model (T-M + M-vss only, -1.69 LSB) is superseded: the bottom-plate couplings on M partly cancel the T-M coupling.
- DRIVER / THRESHOLD, already in the schematic. The comparator decision threshold depends on which bottom plates are held by PMOS or NMOS drivers (the X2 S1 finding; the predictor's per-bit shifts b11 / b10 / b9 are -2.35 / -1.97 / -0.91 LSB in the schematic and -2.68 / -1.95 / -1.01 in the extracted cell: unchanged by the layout). In the codes this gives steps of -0.3 to -1.1 LSB and +1.2 at 2048, with wide codes (DNL +1.25 to +2.8) and some missing codes, already in the schematic. This is the part X2 P2 and Decision 55b address with per-bit driver sizing. It also explains why the extracted local step (codes) is 0.5-1.0 LSB smaller than the T jump at bits 8-10 (4.2a): the two effects have opposite signs there.
(ii) Can per-bit driver sizing fix it? Only the driver / threshold part. The static part is a ratio of capacitances: it is the same at any settling time and any driver strength (the schematic, with the same drivers, has no T jump). It needs a capacitor trim or a layout change (ESTIMATE, bridge.log, nominal units, no mismatch):
- bridge only: 55.40 -> 54.75 fF (-0.65 fF, -1.2 %; c_width 5.085 -> 5.023 um at 5 um length). This removes the bit-6 step (+0.72 -> 0.00) but leaves +1.32 / +1.85 / +2.16 / +1.79 / +0.90 LSB at bits 7-11.
- the MSB array also needs bits 7-11 heavier against bit 6 by +1.03 / +1.24 / +1.30 / +1.26 / +1.22 % (+1.13 / +2.72 / +5.72 / +11.11 / +21.47 fF). Equivalently, bit 6 needs to be lighter and its bottom-plate routing less coupled to T.
- a two-value trim: bit-6 unit -0.66 fF (c_width 5.000 -> 4.937 um) plus bridge 54.06 fF (c_width 4.956 um). That leaves steps of 0.00 / -0.22 / +0.32 / +0.63 / +0.25 / -0.63 LSB: inside +-0.5 LSB except at bits 9 and 11. A full fix needs a per-bit trim, or bottom-plate routing that makes the fixed per-net coupling proportional to the unit count. Then the driver part still has to be fixed by 55b.
(iii) Can the 0.25 LSB window method report a false -1.00 DNL? In principle yes, for a code narrower than 0.25 LSB: all 8 inputs can miss it, so the window shows it as missing although its DNL is between -1 and -0.75. It cannot report -1.00 for a code 0.25 LSB or wider. Checked at 1/16 LSB on the extracted cell at typ (65 conversions around 128, 512 and 2048; win_pexfine_typ_vs_pex_typ.log): codes 126 / 127, 510 / 511 and 2048 / 2049 are still missing, and the neighbouring DNL agrees within the 0.25 LSB resolution (e.g. DNL(509) -0.13 fine vs -0.25 coarse). These missing codes are real. They also follow from the steps themselves: a +2 LSB jump must skip about two codes.
(iv) The "+1.00 LSB" local steps of the checkpoint were the first definition (-DNL(B-1)), which saturates at 1 LSB when codes are missing. The present definitions (4.2 table) give 1.75-2.25 LSB.

### 4.3 Decap inventory (item 3; source AFE/layout/sim/r2a/decap.log, decap.json; GDS AFE/layout/top/dbs_afe_top.gds; LVS AFE/layout/lvs/dbs_afe_top.spice)
| rail | units | pF | um2 drawn (22.16 x 22.41 um/unit) | where | limit (55c, for R2C) |
|---|---|---|---|---|---|
| ADC-main VDD | 42 | 66.9 | 20,857 | 38 in the west bank (block x 153.4) + 2 at the east end of each strap corridor | >= 74 units = 117.9 pF |
| analog VDD | 32 | 51.0 | 15,891 | 16 under the Cref plates (4 per ADC, on the analog spur) + 16 in the spare regions east of the channels | |
| vdd_dac | 30 | 47.8 | 14,898 | 15 per strap corridor | |
| total | 104 | 165.7 | 51,646 | | |

The LVS netlist has `Xu_dcm VDD VSS m=74` (117.9 pF) and `Xu_dcd vdd_dac VSS m=30` (47.8 pF). LVS cannot tell ADC-main from analog VDD (one net VDD), so the 74 is split 42 / 32 in the drawn layout. This agrees with L3a section 7 and L3b section 8 item 6.
Unit value 1.593 pF = PDK cap_nmos_03v3, 400 um2 x 3.983 fF/um2 at 3.3 V (the supply_geom.py constant).

Free area in the 1110 x 1110 um frame of E02_A.def (DIEAREA 222000 x 222000 at 200 / um), with the core kept at x = 150. A unit counts as fitting when its 22.16 x 22.41 um box, grown by 2 um, touches no drawn shape on any drawing layer (merged polygons decomposed into trapezoids) and stays 2 um inside the frame. Units sit on the as-built 24 x 24 um pitch, greedy fill, best lattice offset:
| region | units | pF | um2 | to the ADC-main strap end (block x 595), bank centroid, Manhattan | strap R, Metal5 8 / 20 um wide (ESTIMATE, 0.04 ohm/sq) |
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
| floorplan.py check (a git worktree of HEAD in $AFE_SCRATCH/fp20, removed afterwards) | `floorplan.py check --gds amp_ch=<ce3560d GDS> adc_ch=AFE/layout/adc/adc_ch.gds`: 18 PASS, 0 FAIL, incl. "PASS 5 as-built amp_ch 218.75 x 309.25 um fits its slot 222.00 x 336.88 um" | section 3 |
| in-slot placement | with the amp_ch top kept at slot y 433.88 (mk_afe_ch.py AT; TGATE zone 15 um), its bottom is at 124.63 um: 20.96 um above adc_ch (103.67 um) for amp_out, instead of 57 um now | mk_afe_ch.py |
| decap cost | 0 units of the proposed east area. The 36 um band it takes inside each channel slot holds 34 of the in-cell pockets of 4.3, which are not counted as decap area anyway | decap.json |
**Verdict: FITS WITH MARGIN** (geometry only).
Caveats (already reflected in phase R2B2 of rev2.md, d57a06d):
- the ce3560d cell predates the amp_ch antenna fix (ladder D-5, c50e3b6), so a 20 pF cell is regenerated with mk_amp_ch.py, not reused;
- mk_afe_ch.py hard-codes the 15 pF cell's pin offsets (AMP_BOX, pin y);
- the electrical 20 pF numbers are the *_cin20 baselines (AFE/layout/baseline), not re-simulated here.

## 5. Gate output
gate.py has no R2A phase (choices L2a, L1a, L1d, L2b, L1b, L3a, L3b, L4: `python3 AFE/layout/scripts/gate.py --help`). R2A is analysis only, so no gate line exists. Not run.

## 6. Ladder decisions
none (measurement only; no limit was applied to change anything).

## 7. Deviations
- Run time. In this container two ngspice jobs each run at half the speed of one job alone: the host gives about one core of real throughput (33-frame benchmark: 2.4 s / frame alone, 4.6 s / frame with two jobs; no cgroup CPU limit, both at 100 % CPU). The prompt's full plan would have taken about 10 h, so N and the sweep density were reduced at ff85 / ss-40. typ is complete as asked: N = 256, chain N = 128, coarse pitch 12 LSB. ff85 / ss-40: ADC-alone N = 128 (the prompt says N >= 256 "where run time allows"), chain N = 64 with M = 1, coarse pitch 24 LSB. All 63 dense windows ran at every corner, so the bit-boundary resolution (4 points / LSB) is the same at all three corners.
- Attempt 1 was stopped by PID after its first pass. One 257-frame transient and 64-conversion chunks caused too many reruns. Attempt 2 uses 16-conversion chunks, the sine included. Attempt 1's partial logs are in $AFE_SCRATCH/r2a/*_attempt1.log; no number from it is used.
- Chain: amplifier noise analytic (X2 S3 method), not transient noise (item 1b allows either; transient noise not feasible at this throughput). The slow amplifier output drift after TPRE 5 ms is removed by a fit in r2a_chain_post.py. Both values are given in 4.1b.
- The local-step definition of r2a_lin_report.py was changed after the first typ evaluation. The first version took -DNL(B-1), which is capped at 1 LSB by missing codes and so under-reported the jumps (that version's log line is in the checkpoint commit 1ea552e). The shift of the transition line and the T jump replace it.
- ff85 linearity: in the first run, 2 of the last 16-conversion chunks failed (x2lib "no raw file"). The host was stalled then: ff85 stage 2 pass 3 took 18,280 s for 6 runs, against about 900 s normally, and ss-40 pass 2 took 19,440 s. Those two ngspice jobs hit x2lib's 90-minute per-job watchdog and were killed. That is a wall-clock kill, not a disk or simulation failure (their raw files would have been on /tmp, see below). They held the 32 extension inputs of the windows at 3840 / 3904 / 3968 / 4032 (> 3.1 V). Re-run with the same method and the same predictor state (`r2a_extra.py ff85fix`, 189 s, 0 failed, appended to lin_ff85.log). The ff85 numbers above include them; only the whole-range values above 3.1 V changed (INL whole range 74.1 -> 70.4 LSB, DNL codes 163 -> 169).
- /foss/designs at 0.4 GB (x2lib pass line of ff85 pass 3, about 10:18 on 2026-12-05; 6.9 GB again at 10:19). It was not this phase. All large scratch (.raw, .npz) is in /tmp/rev2_scratch on the container's overlay disk, not on /foss/designs. A watcher (AFE/layout/sim/r2a/disk_watch.log, one line per minute) measured the scratch at 1-54 MB during the later runs (137 samples, 10:37-12:53). `find /foss/designs -newermt '2026-12-05 02:00' -size +5M` finds nothing (19 files changed after 02:00, all small logs; the repository is 1.2 GB). /foss/designs is a folder of the Mac's /Users volume, whose free space it shares with everything else on that disk. The container cannot see what used it. The dip came at the end of the host stall (the Mac asleep / suspended), which points at macOS itself: a sleep image or swap written at sleep / wake, Time Machine local snapshots, or the Docker Desktop disk image growing. This is not confirmed (ESTIMATE). On the Mac: `ls -lh /private/var/vm`, `tmutil listlocalsnapshots /`, `du -sh ~/Library/Containers/com.docker.docker`. x2lib checks the disk only between passes, so rule 3 ("below 1.5 GB: stop") did not trigger: the next check saw 8.5 GB.
- Chain settling (user addition 1): the user asked for at least 5 high-pass time constants or a start after the reset pulse. Neither settles this amplifier. After 5 tau_lo (3.3 s) the output is still walking at +0.03 V/s = 1.2-1.4 LSB per record, and after a reset the DC walk starts again from 1.65 V. TS = 20 s (30-36 tau_lo) was used, the point where the slow component falls below 0.03-0.07 LSB per record (4.1c table source). The amplifier-alone pre-run plus the .ic state handoff keeps this affordable (about 220 s of ngspice per corner); the handoff is checked to 0.010 LSB.
- Chain: N = 128, M = 3 at all three corners (the unsettled first runs had N = 64, M = 1 at ff85 / ss-40, where HD2 fell into bin 2 next to the drift).
- `timeout` wraps every task (rev2 override 4). Each ngspice job is also killed by x2lib after 5400 s (90 min).
- The 222 x 274 um slot named by item 4 is the 8-channel one; the check uses the current floorplan.json (4.4).

## 8. Open issues and risks
- 55b (R2B): the extracted steps (0.6-2.9 LSB) are mainly STATIC, from layout parasitics on the DAC plates (4.2c). Per-bit driver sizing, the 55b wording, changes only the threshold part that is already in the schematic (-0.3 to -1.1 LSB in the codes). To reach steps <= 0.5 LSB, R2B also needs a capacitor change: the bridge (-0.65 fF) plus bit 6 (-0.66 fF), or per-bit trims, or bottom-plate routing with per-net coupling proportional to the unit count (ESTIMATES in bridge.log). That is outside the 55b wording and needs the user's decision before R2B starts.
- Amplifier DC shift under signal (4.1c): with the 450 mV pk test amplitude the settled ADC input reaches 2.42 V. Options for the user (R2B2 / R2C, not R2A): test amplitude <= ~240 mV pk; a symmetric (or reset-refreshed) stage-2 pseudo-resistor; or making the ADC accurate up to ~2.45 V. The junction-stripped pseudo-resistor model (lptb design convention) may change the size of the shift: worth one check with the junctions in.
- Any chain test with a sine must settle for ~20 s (not 5 tau_lo, not TPRE 5 ms): top_e2e, X2 S3 and the amp_thd benches all start from the DC operating point and may contain the same start transient. The ff85 amp_thd HD2 / HD3 of -36 to -45 dBc (baseline/amp_thd.json, sim/post/amp_thd.json) are suspect for that reason. Settled, the ff85 amplifier gives HD2 -85 dBc at 450 mV pk.
- The x2_inl_step definition reports 0.5-1.9 LSB where the physical jump is 1.5-3.1 LSB (4.2a). R2B's acceptance should name the definition; the R2A local step / T jump are the stricter ones.
- Top of range: the error from the 1.15-2.05 V line reaches -2 / -3.5 LSB at 2.15 V and -7 / -8 LSB at 2.42 V (typ / ff85, codes); +42 / +49 LSB at 3.2 V. A full-scale INL quoted over 0..VDD would be 42-70 LSB.
- ff85 / ss-40 used ADC-alone N = 128 and a 24 LSB coarse pitch (section 7). R2C's final numbers should use N = 256 where time allows.

## 9. REVIEW.md items handled
none (no open item: all 18 items of AFE/layout/REVIEW.md are closed).

## 10. Files changed and commit
Branch rev2. Commits: 1ea552e (checkpoint: decap, fit, MC), 0c74f81 (R2A results), plus this section's commit.
0c74f81 (71 files, all small; largest AFE/NOTES.md 260 kB):
- AFE/NOTES.md: "## R2A findings" (before "## Open questions") and a Results-log row
- AFE/layout/reports/R2A.md: this report
- AFE/layout/tb/r2a/: r2alib.py, r2a_enob.py, r2a_chain.py, r2a_lin_report.py (changed); r2a_amp_settle.py, r2a_bridge.py, r2a_chain_post.py, r2a_extra.py, r2a_hd2_split.py (new)
- AFE/layout/sim/r2a/: enob_*, chain_* (settled and superseded), lin_*, win_*, amp_settle_*, hd2_split_*, bridge.log, mc.json / mc.log (updated), disk_watch.log
Not committed: the .raw / .npz files in $AFE_SCRATCH=/tmp/rev2_scratch (r2a/lin_<ck>.npz, chain_*_settled.npz, win_*.npz, amp_settle_*.npz). AFE/adc/sim/.ptmp is an empty directory again.
