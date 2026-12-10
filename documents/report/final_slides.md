# Final Design Review — E02_A
### 4-channel neural recording front end with per-channel 12-bit SAR ADC
**GF180MCU · SSCS Chipathon 2026 · Team GAJT · ENGN 2912E**

> **How to use this file.** One `---` per slide, 22 slides for a ~20 minute talk
> (≈50 s/slide). Speaker notes are in `> NOTE:` blocks and are not on the slide.
> Figures needed are marked `[FIGURE]` — see `documents/report/RUNLIST.md` for how
> to generate each one. Suggested split for four presenters is marked with
> `« PRESENTER n »`.

---

## 1 · Title

**A 4-Channel Neural Recording Front End with Per-Channel 12-bit SAR ADC**

GF180MCU 180 nm · 605 × 1110 µm core · 1.05 mW · 4 kS/s/channel

Team GAJT — *TODO: names in presentation order*
Brown University ENGN 2912E · December 2026

> NOTE: 20 s. Say the one-line pitch: four complete recording channels, each with its
> own converter, on an open-source 180 nm shuttle, taped out with open-source tools.

---

## 2 · The application  « PRESENTER 1 »

**Closed-loop deep brain stimulation** needs to record from the same electrodes it
stimulates through.

Two awkward demands on the front end:
- Resolve **microvolt** neural signals in the presence of a **large DC electrode offset**
- Survive and recover from **stimulation on a neighbouring channel**

Our target: 4 channels, 60 dB gain, < 2 µV input noise, 12-bit conversion, 4 kS/s.

> NOTE: Keep this short — one minute. The audience is a chip design course, not a
> neuro audience. The point is just to motivate the two hard constraints: DC offset
> rejection and recovery.

---

## 3 · What we built

| | |
|---|---|
| Process | GF180MCU variant D, 5 metals, MIM |
| Channels | 4, each: router → amplifier → own 12-bit SAR ADC |
| Sampling | all 4 **simultaneous**; 4 kS/s per channel |
| Interface | SPI, 80 SCLK = 5 × 16-bit words, ≤ 2 MHz |
| Core area | 605 × 1110 µm in a 1110 × 1110 µm slot |
| Pads | 20 (13 analog, 5 digital, VDD, VSS) |
| Power | 1.05 / 1.64 / 0.68 mW (typ / ff85 / ss−40) *estimate* |

> NOTE: Land on "per-channel ADC" — no multiplexer between amplifier and converter,
> so all four channels sample at the same instant. That is the architectural choice
> that costs area and buys simultaneity.

---

## 4 · Architecture  [FIGURE: block diagram]

```
E[k] ─┬─ rec TGATE ─┬─> amplifier (60 dB, AC-coupled) ─> 12-bit SAR ADC ─┐
      │             └─> REC[k] probe pad                                 │  × 4
      └─ ipg TGATE ───> IPG[k]                                           │
REF ──────────────────> all 4 amplifiers                                 │
bias_genc (shared) ─> vbn, vcm, vg1, vcmo, vg2, vrs ─────────────────────┤
afe_dig (one macro): routing FSM + 4 SAR controllers + SPI  <────────────┘
```

> NOTE: Walk left to right once. Mention that one bias cell and one digital macro
> are shared across channels — that is where the area savings come from.

---

## 5 · Channel 1: electrode routing  « PRESENTER 2 »

Two transmission gates per channel select **record** or **stimulate**.

- Record: electrode → amplifier input
- Stimulate: amplifier input **parked** mid-rail, electrode → IPG return

5 V devices run at 3.3 V. Extracted R_on = **21.0 / 15.6 / 34.2 kΩ**.

Noise budget allows up to 133 kΩ → **4× margin**.

> NOTE: The parking is the subtle part: if you just open the switch, the amplifier
> input floats to a rail and takes forever to come back.

---

## 6 · Channel 2: the amplifier

AC-coupled capacitive feedback: **C_in 20 pF / C_f 200 fF** → gain set by ratio.

- PMOS-input two-stage Miller OTA → ×10 second stage → native-Vt follower
- High-pass corner from a **pseudo-resistor** in the teraohm range

[FIGURE: amplifier frequency response, 9 PVT — `AFE/amp/figs/a4a_gain_9pvt.png`]

> NOTE: Explain why capacitive feedback: the input cap blocks the electrode DC
> offset, and the gain is a capacitor ratio, which matches well in layout.

---

## 7 · The pseudo-resistor problem — and the fix

**Problem:** teraohm resistance gives a 0.24 Hz corner (good) but 10–13 s recovery
from a 1 mV step (unusable).

**Fix:** gate-switched reset driven by a current-starved one-shot
- Drops R to 17–39 MΩ for the pulse
- 1 mV step recovers in **0.13–0.27 s** instead of 10–13 s

[FIGURE: reset recovery — `AFE/amp/figs/a4c_reset.png`]

> NOTE: This is a good slide to spend time on. It is a real design problem with a
> clean circuit answer, and the before/after number is dramatic.

---

## 8 · Channel 3: the SAR ADC  « PRESENTER 3 »

12-bit charge redistribution, **split 6+6 MIM array** with a bridge capacitor.

Why split: a binary 4096-unit array does not fit the channel pitch.

**Sampled floating reference** instead of a resistive mid-rail:
7 pF cap charged through a TG → decision-time threshold error
**2.8 LSB → below 0.47 LSB**

> NOTE: The split array is the standard area trick; the sampled reference is the
> one we had to discover. Mention that the resistive ladder also burned static
> current we did not have.

---

## 9 · Revision 2: three linearity fixes

| fix | effect |
|---|---|
| **Capacitor trim** | carry step 2.883 → 0.086 LSB (algebra); ≤ 0.09 LSB simulated |
| **Per-bit drivers** | meets 0.25 LSB settling at 3 corners |
| **Comparator reset precharge** | missing codes 52/65/40 → **0/1/0** |

ENOB improved **9.00 / 8.15 / 9.14 → 9.27 / 8.44 / 9.69**

> NOTE: This is the headline result of revision 2. Say that revision 1 was already
> taped out and these were the improvements the professor's review asked for.

---

## 10 · The missing-code bug — a case study

Code **1024 was missing** in revision 1.

- First investigation **ruled out the comparator** — test showed 0.00 LSB shift
- That test never reproduced the triggering condition

**Real cause:** latch source nodes s1/s2 float during reset, recharge only through
the input devices → after a one-sided discharge a trial starts at 2.69 V / 2.86 V
→ **−2.2 LSB threshold shift**

**Fix:** two 1 µm PMOS precharging s1/s2. Side benefit: offset −30.2 → −14.2 LSB.

> NOTE: Tell this as a story — it is the most interesting debugging result in the
> project and it sets up the methodology section later.

---

## 11 · Digital: the 80-clock frame  « PRESENTER 4 »

One hardened macro, **424.48 × 86.24 µm**, 58.6 % utilisation.

Frame = 5 × 16-bit words on 80 SCLK edges:
`[config/status] [ch0] [ch1] [ch2] [ch3]`, each channel word `{ID[1:0], 00, code[11:0]}`

**SCLK is also the conversion clock** — ADC *i* does trial *t* on edge *t+i*
→ comparator currents staggered, all four done by edge 16.

> NOTE: The staggering is a nice detail: it is free in the control logic and it
> spreads the supply current peaks that would otherwise coincide.

---

## 12 · Timing budget

Frame = 80 SCLK = **40 µs** at 2 MHz
Sample period at 4 kS/s = **250 µs**

→ the frame uses **16 %** of the period. Plenty of headroom.

STA met at **5 corners**, ≥ 91.7 ns setup slack.

> NOTE: This slide exists to justify the 2 MHz de-rate on the next slide — show that
> 2 MHz costs us nothing real.

---

## 13 · Where we did NOT meet spec

Stated honestly, each characterised with its corner and log:

| item | status |
|---|---|
| SCLK 3 MHz | **de-rated to 2 MHz** — supply droop shifts a transition 0.77 LSB at ff −40 |
| INL at ff 85 °C | 2.2–3.0 LSB at the top of range (target 1.0) |
| Amplifier output swing | fails `out_min` at one corner in the settled test |
| Recovery after stimulation | 5.6 s vs 4.5 s target |

> NOTE: Do not skip this slide. Showing you know exactly what fails, and why, reads
> far better than a deck where everything passes.

---

## 14 · Why 2 MHz and not 3 MHz

We **refused** to de-rate at first, and tried to fix the cause.

A 19-point sweep of the supply model showed:
- Passing needs the decap banks at **~2 Ω** in parallel; best drawable is ~2.8 Ω
- As resistance falls, a **different** limit (`dres_max`) rises to 0.499 / 0.500
- The prescribed remedy — a second bond wire — does **not** help (0.751)

→ the pass window is about where the other limit starts failing. De-rate justified.

> NOTE: This is the best "engineering judgement" story in the deck. The decision was
> reversed by evidence, not by running out of time.

---

## 15 · Physical implementation  [FIGURE: chip layout render]

- **All analog cells are generated**, not hand-drawn — parameterised Python
- Floorplan changed **4 times**, channel count once, late → each a re-run, not a redraw
- Full-chip **DRC 0 violations with antenna**, **LVS match uniquely**
- Extraction: **10,888 devices**, census equals LVS exactly

> NOTE: The generator point is worth emphasising to a chip-design audience — it is
> why we survived a late channel-count change.

---

## 16 · Verification coverage

| level | what |
|---|---|
| Device | gm/Id, pseudo-R I–V, noise vs area |
| Block | amplifier 87-row limit set × 3 corners × 2 conventions |
| Chain | electrode → switch → amp → ADC at transistor level |
| System | 4-channel power-up, crosstalk 0.012 LSB, supply, stimulation park |
| Chip | DRC + antenna, LVS, PEX census, STA at 5 corners |

Pad cells (ESD + bond wire) included on the amplifier input: **87/87 pass**.

> NOTE: If asked "did you simulate from the pads" — the honest answer is partly:
> pads are in the loop on the amplifier input and on the supply, not yet on every
> signal pad. That work is scoped and authorised.

---

## 17 · Methodology: the actual problem  « ALL / PRESENTER 1 »

We implemented this chip with **LLM coding agents** (OpenRouter + Claude Code).

The real constraint was not capability — it was **memory**:

> An agent session has bounded context and no memory of the last one.
> A tapeout has hundreds of interacting decisions over four weeks.

→ Externalise **all** project state into files with machine-checked invariants.
→ Each session = a stateless worker: read state, do one job, write result back.

> NOTE: Frame this as a systems problem, not an "we used AI" slide. That is what
> makes it interesting to this audience.

---

## 18 · The governance that made it safe

| file | role |
|---|---|
| `NOTES.md` | 70 numbered Decisions — who decided what, and why |
| `ACCEPT.md` + `accept_limits.json` | limits **and** a pre-authorised failure ladder |
| `REVIEW.md` | human → next-agent instruction channel (25 items) |
| `reports/<phase>.md` | what each phase did (24 reports, 10 fixed sections) |
| `gate.py` | machine-checked completion test |

**The rule:** never change a limit to make something pass.
Over 40 phases the limits changed **once**, under an explicit human decision.

> NOTE: gate.py enforces this structurally: protected files are diffed against the
> last commit that touched REVIEW.md, so authorisation and change are linked.

---

## 19 · What the agents got wrong

Three failures, all caught — and each caught differently:

1. **Ruled out the comparator** with a test that never reproduced the condition
   → caught by a *fresh session* re-opening the question
2. **Measured the wrong thing** — drivers "didn't fit" due to a tiling parameter
   → caught by a *plausibility check*: why would a driver row get wider?
3. **A documentation bug no agent found** in 40 phases — wrong hex in the SPI
   worked example → caught by a teammate writing an *independent testbench* from
   the spec instead of from the design

> NOTE: Slide 19 is the one that will get questions. Be ready to say what we would
> change: require every "we ruled X out" to state the condition it reproduced.

---

## 20 · Division of labour

**Agents:** characterisation, layout generators, testbenches, verification runs,
first-draft documentation.

**Humans:** the specification and every change to it; all 70 Decisions; every
protected-file change; accepting or refusing a de-rate; an independent
implementation; everything outward-facing.

> NOTE: Be direct about the extent of AI use. The addendum documents it in full.
> Claiming less than we did would be worse than claiming it plainly.

---

## 21 · Results summary

| | typ | ff 85 | ss −40 |
|---|---|---|---|
| Gain (dB) | 59.84 | 59.82 | 59.84 |
| Input noise 0.5–300 Hz (µV) | 1.675 | 1.856 | 1.546 |
| ENOB (bits) | 9.27 | 8.44 | 9.69 |
| Missing codes | 0 | 1 | 0 |
| Power (mW, est.) | 1.05 | 1.64 | 0.68 |

Core 605 × 1110 µm · DRC 0 · LVS match · 20 pads · 4 kS/s/channel

> NOTE: Leave this up during questions.

---

## 22 · Conclusion

- Four **complete** recording channels — per-channel ADC, simultaneous sampling
- **0.67 mm² core**, ~0.26 mW per channel, 1.68 µV input noise, 9.27 bits ENOB
- Clean full-chip DRC and LVS on an **entirely open-source** flow
- Revision 2 removed the missing codes and improved ENOB at every corner
- Implemented by **stateless agents under machine-checked governance** — and we can
  show you exactly who decided what, and on what evidence

**Questions?**

> NOTE: Total ≈ 20 min. Likely questions: (1) why per-channel ADCs instead of a mux
> — answer: simultaneity and no mux settling in the signal path; (2) the ff85 INL —
> answer: top-of-range, static DAC plate parasitics, driver sizing cannot fix it;
> (3) how do you know the AI did not fabricate a number — answer: every number has a
> named log, and the limits file is byte-identical across the revision.
