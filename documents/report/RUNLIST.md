# Final report + presentation: what is left, and what to run

**Due: Monday 2026-12-14, 23:59** (report *and* presentation recording + slides).
Tapeout deadline is 2026-12-15, i.e. **the report is due first**. Written 2026-12-10.

Deliverables in this directory:
- `final_report.tex` — IEEE conference template draft, numbers filled in and traced
- `final_slides.md` — 22 slides / ~20 min, with speaker notes and a 4-way presenter split
- `../AI_CONTRIBUTIONS.md` — the AI contributions addendum

---

## 0. Do this first (data-loss risk)

**Every raw sweep that the report's figures need lives in `/tmp/rev2_scratch`, not in the
repository.** `/tmp` is cleared by reboots and routine cleanup. Losing it means
re-simulating, which is hours.

```bash
mkdir -p ~/report_data
cp -a /tmp/rev2_scratch/r2a /tmp/rev2_scratch/r2b3 ~/report_data/
du -sh ~/report_data
```
Do not copy it into the repository: `/foss/designs` has ~7 GB free of 229 GB (97 % used).

---

## 1. Status of each requirement

| requirement | state | who |
|---|---|---|
| IEEE template, correct class file | draft written, compiles as IEEEtran | — |
| Title, abstract, keywords | **done**, numbers traced | review |
| Author block | **TODO** — names, order, affiliations | human |
| Introduction + motivation | drafted; needs 2–3 real citations | human |
| Architecture section | **done** | — |
| Implementation section | **done**, area table filled | — |
| Results: amplifier, ADC, system, power | **done**, all traced to logs | — |
| Comparison with prior art | **TODO** — table scaffolded, needs real papers | human |
| Methodology section | **done** | — |
| Conclusion incl. honest limitations | **done** | — |
| References | **TODO** — placeholders must be removed | human |
| Acknowledgment | **TODO** | human |
| **Figures (5 needed)** | **1 of 5 exists** — see §2 | mixed |
| Slides | drafted, 22 slides, needs figures + names | review |
| Presentation recording | **TODO** — not started | human |
| AI contributions addendum | **done** | review |

**The template ships with placeholder guidance text and example references. IEEE's own
note says a paper may be rejected if template text is left in. Delete all of it.**

---

## 2. Figures — the real gap

| # | figure | data? | effort |
|---|---|---|---|
| 1 | Block diagram | structure in `README.md` | draw by hand (Inkscape/draw.io), ~1 h |
| 2 | **Chip layout render of `gds/E02_A.gds`** | GDS exists | script below, ~15 min |
| 3 | Amplifier frequency response, 9 PVT | **exists**: `AFE/amp/figs/a4a_gain_9pvt.png` | reuse — but it is **pre-layout**; see note |
| 4 | Reset recovery | **exists**: `AFE/amp/figs/a4c_reset.png` | reuse (pre-layout) |
| 5 | **ADC INL vs code, post-fix** | raw data in scratch | plot script, ~1 h |
| 6 | **ENOB / output spectrum** | `~/report_data/r2a/enob_*.npz` | plot script, ~1 h |

**Note on 3 and 4:** those figures are from the pre-layout A-phase, not from the
extracted cell. Either caption them honestly as schematic-level, or re-plot from the
post-layout data. Captioning them accurately is the cheap and defensible option.

### 2.1 Chip layout render (do this one — it is the figure every reviewer looks at)

No render capability exists in `flow.py`; write a small KLayout script:

```bash
export PATH="/foss/tools/klayout:/foss/tools/bin:$PATH"
cd /foss/designs/ENGN2912E_Project
cat > /tmp/render.py <<'PY'
import pya
ly = pya.Layout(); ly.read("gds/E02_A.gds")
cv = pya.Application.instance().main_window().create_layout(0)
PY
# Simpler and more reliable: use klayout in batch with -z and the built-in screenshot
klayout -z -nc gds/E02_A.gds -rd out=/tmp/E02_A.png \
  -r /dev/stdin <<'PY'
import pya
lv = pya.LayoutView.current()
lv.load_layout("gds/E02_A.gds", 0)
lv.max_hier()
lv.zoom_fit()
lv.save_image("/tmp/E02_A.png", 2000, 2000)
PY
```
If the batch viewer is unavailable in this container, open `gds/E02_A.gds` in the
KLayout GUI and use *File → Save Image As* at 2000 px. Annotate the four channels,
the digital macro, the bias cell and the decap banks afterwards.

### 2.2 INL and ENOB plots

The post-fix linearity data is `~/report_data/r2b3/drv_PEXfinal_*.npz`; the ENOB /
spectrum data is `~/report_data/r2a/enob_*.npz`. Inspect the array names first —
do not assume them:

```bash
python3 -c "
import numpy as np, glob
for f in sorted(glob.glob('$HOME/report_data/r2b3/drv_PEXfinal_*.npz'))[:2]:
    z = np.load(f, allow_pickle=True)
    print(f.split('/')[-1], {k: z[k].shape for k in z.files})
"
```
Then write one plot script producing: INL vs code at three corners (one panel), and
an FFT magnitude spectrum with the ENOB annotated (one panel). Match the style of the
existing figures in `AFE/amp/figs/` so the paper looks consistent.

---

## 3. Simulations — what still needs running

**Short answer: nothing is blocking the report.** Every number in the draft is already
measured and traced. Two optional items:

| run | why | status |
|---|---|---|
| **Phase R2E** — pads in the post-layout sims, flat full-chip post-PEX | answers the TA's "did you simulate from the pads"; strengthens §Results | **running now** in another session — see §3.1 |
| 4-channel power re-derivation | the power table is an ESTIMATE scaled from an 8-channel log | optional; label it ESTIMATE either way (the draft does) |

### 3.1 R2E is already in progress — and the headline result is in

As of 22:29 today, the R2E session has built the flat full-chip PEX deck and run it.
**The DC operating point converged** on the 10,888-device extracted netlist in
**76 seconds**, with sensible node voltages (`v(e0) = 1.650050 V`, `v(ref) = 1.650 V`,
`v(vdd) = 3.3 V`); log at `/tmp/rev2_scratch/r2e_flat_op/op.log`. A transient run and a
pads-in-the-loop variant were launched after it.

This matters for the report: **"full-chip post-layout extracted simulation" is now a
claim the paper can make**, not a gap to apologise for. Wait for the R2E report before
writing that sentence, and quote whatever the transient actually reached — including if
it reached less than a full frame.

Do not start anything else in `/tmp/rev2_scratch` while that session is running: the
memory budget allows two ngspice jobs and the flat netlist is being run alone.

---

## 4. Honest-content checklist

The draft already does these; keep them when editing.

- Every corner is named with every number (typ / ff 85 / ss −40), never a bare figure.
- Anything not simulated is labelled **ESTIMATE** — the power table and the bond-wire
  inductance in particular.
- Section "Where we did NOT meet spec" (slide 13) and the Conclusion's limitations
  paragraph stay in. Four items: ff85 INL, amplifier `out_min`, stimulation recovery,
  and the 3 MHz → 2 MHz de-rate.
- The de-rate is presented with the evidence that forced it, not as a choice of
  convenience.

---

## 5. Suggested schedule

| when | what |
|---|---|
| **Thu 11 Dec, am** | Copy scratch data (§0). Render the layout (§2.1). Assign author block. |
| **Thu 11 Dec, pm** | Literature search → 3–4 references + comparison table. This is the longest human task. |
| **Fri 12 Dec** | INL + ENOB plots (§2.2). Block diagram. Drop figures into the `.tex`. R2E report should land; fold its result into Results. |
| **Sat 13 Dec** | Full read-through of the report. Build slides from `final_slides.md` with real figures. Rehearse once for timing. |
| **Sun 14 Dec** | Record the 20-minute presentation. Final compile. Submit both. |
| **Mon 15 Dec** | Tapeout items: merge to `main`, export-control signature, repository push to the organizer. |

The binding constraint is the literature/comparison table, because it cannot be
generated from the repository and nobody has started it.
