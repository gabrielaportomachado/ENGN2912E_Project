# AI Contributions: method, division of labour, and evidence

**Project:** E02_A, a 4-channel neural recording front end with per-channel 12-bit SAR ADC (GF180MCU, Chipathon 2026, team GAJT)
**Course:** Brown University ENGN 2912E
**Document status:** addendum to the final report. Every claim here is checkable against a file in the repository; the paths are given inline.

---

## 1. Summary

This project was designed, laid out and verified by a team of four students working with large-language-model coding agents run through **OpenRouter** in the **Claude Code** CLI, inside the course container (`hpretl/iic-osic-tools:chipathon26`). The agents did the large majority of the keystroke-level work: circuit sizing studies, SPICE testbench authoring, layout generator code, physical verification runs, and the write-ups of each phase. The humans set the specification, made every decision that changed what the chip *is*, and owned the judgement calls the agents were explicitly forbidden to make.

The engineering problem this document describes is not "we used AI to write code". It is narrower and more interesting:

> An agent session has a bounded context and no memory of the last one. A tapeout has hundreds of interacting decisions over four weeks. How do you get from a written specification to a verified GDS when no single worker — human or model — ever holds the whole design in their head at once?

The answer the team converged on was to **externalise the entire state of the project into files with machine-checked invariants**, and to treat each agent session as a stateless worker that reads that state, does one bounded job, and writes its result back. The by-product is that the project is unusually auditable: a reader can reconstruct what happened, who decided it, and on what evidence, without talking to anyone on the team.

By the numbers, as of 2026-12-10: **40 logged agent phases** (`AFE/NOTES.md`, "Results log"), **24 phase reports** (`AFE/layout/reports/`), **70 numbered design Decisions** (`AFE/NOTES.md`), **25 review items** (`AFE/layout/REVIEW.md`), and **235 commits** across four human contributors.

---

## 2. Tooling

| item | what |
|---|---|
| Agent harness | Claude Code CLI, run in the course container at the repository root |
| Model access | OpenRouter (per-phase cost tracked from the OpenRouter Activity page; the Results-log table in `AFE/NOTES.md` carries a Cost column for this) |
| Models used | Claude Sonnet 5.5, Claude Opus 5.5, Claude Fable 5.2 |
| Effort levels | `default`, `medium`, `high`, `xhigh`, `max` — selected per phase, recorded per phase |
| EDA tools | ngspice, Magic, KLayout, netgen, Yosys/LibreLane, xschem — all open source, all run by the agents through scripts in `AFE/layout/scripts/` |
| Credential hygiene | the OpenRouter configuration directory is explicitly denied to the agents in `.claude/settings.json`, along with `env` and `printenv`, so no session could read or echo an API key |

The last row is not incidental. Agents run shell commands; an agent that can `cat` a credentials file can also paste it into a log that gets committed. The deny-list was written before the first layout phase.

---

## 3. The method

### 3.1 One phase, one session, one job

Work was cut into **phases**. A phase is a unit of work with a written brief, a defined input state, a defined output, and a machine-checkable completion test. Each phase ran in a **fresh agent session** — a new context, no memory of the previous phase. The protocol, documented for the team in `AFE/layout/RUNBOOK.md`, was five steps:

1. `git pull`.
2. Start a fresh session; choose the model and effort from the phase table.
3. Paste the phase's prompt block verbatim from `AFE/prompts/layout_run.md` (later `AFE/prompts/rev2.md`).
4. Wait. The agent applies any open review items first, does the work, and handles failures using a pre-authorised escalation ladder.
5. Done = the agent printed `GATE <phase>: PASS`, wrote its report, committed and pushed.

The "fresh session" rule was not a limitation the team worked around; it was the forcing function that made the rest of the method necessary. **If the next worker remembers nothing, everything that matters must be in a file.**

### 3.2 The state files

| file | role |
|---|---|
| `AFE/NOTES.md` | The decision log: 70 numbered Decisions, each dated, each naming who decided and why. The single source of truth for "why is the chip like this". Also holds the per-phase Results log. |
| `AFE/layout/SPEC.md`, `floorplan.json` | The physical contract: slot sizes, pitches, keep-outs. Machine-checked by `floorplan.py check`. |
| `AFE/layout/ACCEPT.md` + `accept_limits.json` | The acceptance limits, and — critically — a pre-authorised **escalation ladder** telling an agent what to do when a limit fails, so that a failure at 3 a.m. did not need a human. |
| `AFE/layout/REVIEW.md` | The instruction channel from humans to the next agent. Items are `### R<n> (<date>) to <phase>: <title>` with `Status: open \| closed`. An open item targeted at a phase is picked up automatically by whichever session runs that phase next. |
| `AFE/layout/reports/<phase>.md` | What each phase did, in ten fixed sections, including the commands run, the failures and re-runs, and the review items handled. |
| `AFE/layout/BLOCKED.md` | The honest-failure channel. A phase that cannot meet its target writes this instead of quietly relaxing something. |

### 3.3 The gate

`AFE/layout/scripts/gate.py` is the machine-checked completion test, and it encodes the project's governance rather than just its technical targets. Among its checks:

- **Protected files.** A list — `accept_limits.json`, `ACCEPT.md`, the design netlists `AFE/amp/spice` and `AFE/adc/spice`, the RTL, the top Verilog, `TGATE.spice` — that an agent may not modify *unless a REVIEW.md item authorises it*. The baseline for comparison is the last commit that touched `REVIEW.md`, so the authorisation and the change are structurally linked.
- **The limits table in `ACCEPT.md` must equal `accept_limits.json`.** The prose and the machine-readable limits cannot drift apart.
- **`REVIEW.md` must not be edited by the phase itself.** A worker cannot rewrite its own instructions.
- **Every open review item aimed at this phase or an earlier one must be named in section 9 of some report.** Instructions cannot be silently dropped.
- The phase's report must exist with all ten sections, and its findings must be merged into `AFE/NOTES.md`.

A companion checker, `check_prompts.py`, validates every filesystem path that a prompt file spells, so a prompt cannot send a future session to a file that no longer exists.

The single most important rule, stated in every prompt and enforced by the protected-file check, was: **never change a limit to make something pass.** Over the whole project, `ACCEPT.md` and `accept_limits.json` were modified exactly once by an agent — in phase R8/R9, under an explicit human Decision (51) that recorded each loosened limit and the reason. Through all of revision 2 they stayed byte-identical.

### 3.4 The monitoring session

A separate long-running agent session, held by one team member, did not do phase work. It read each completed phase's report, checked the claims against the artifacts, raised what the phase had missed, and wrote the next `REVIEW.md` item and the next phase prompt. This session is the reason review items exist at all: it is the mechanism that turned "the report says X" into "X is verified, and here is the item authorising what happens next".

It is also, deliberately, the session with the least authority. It could not merge to `main`, could not change a limit, and could not run a phase.

---

## 4. Division of labour

### 4.1 What the agents did

- **Device and circuit characterisation.** Phases A1–A4c: gm/Id sweeps, pseudo-resistor I-V, noise-versus-area studies, the two-stage OTA, the fast-settle reset redesign. Each phase produced a summary file, logs, and figures (`AFE/amp/figs/`).
- **Architecture exploration under constraints.** Phase D0 chose the ADC topology; X2 proved the amplifier-to-ADC chain at transistor level; the AUDIT phase produced a 10-proposal pre-layout critique that found three blockers before any layout existed.
- **All layout generation.** The cells are not hand-drawn: `amp_ch`, `adc_ch`, `bias_genc` and the top are built by Python generators (`AFE/layout/amp/mk_amp_ch.py`, `adc/mk_adc_ch.py`, `top/`) written by agents, so a floorplan change is a parameter change and a re-run rather than a re-draw. This is the single biggest reason the design survived being re-floorplanned four times.
- **All physical verification runs.** DRC, LVS, PEX, STA, and the post-layout testbench suite.
- **All phase reports** and most of the documentation.

### 4.2 What the humans did

- **The specification and every change to it.** Channel count (8 → 4), pad budget, the input-amplitude limit, the sample rate, the host interface rules.
- **Every Decision in `AFE/NOTES.md`.** The agents proposed; the Decision line records a human choosing.
- **Every protected-file change.** The comparator fix in revision 2 is the clearest case: an agent found the cause and had a working fix, and still had to stop, because the fix touched a protected netlist. A human approved it, the monitoring session wrote `REVIEW R18`, and only then was it adopted.
- **Accepting or refusing a de-rate.** When the supply check failed at 3 MHz, the de-rate was offered and *refused*, then authorised only after two further pieces of evidence arrived (§5.3).
- **An independent implementation.** One team member wrote a chip-level testbench (`dbs_afe_tb/`) from the written specification, deliberately without reusing the design's own scripts. This found a documentation bug forty agent-phases had walked past (§5.4).
- **Everything outward-facing.** Merging to `main`, the export-control signature, the submission to the organizer.

---

## 5. Worked examples

These four are chosen because together they show the method working, failing, and being corrected from both directions.

### 5.1 A missing ADC code, ruled out and then found

Revision 2 began with a known defect: ADC code 1024 was missing. Phase **R2B** investigated and **ruled out the comparator**, on the strength of a purpose-written test (`r2b_cmpmem.py`) that measured 0.00 LSB of history-dependent shift. That conclusion was wrong.

Phase **R2B3**, a fresh session with no memory of R2B's reasoning, found the real cause: the comparator latch source nodes `s1`/`s2` float during reset and recharge only through `Mn1`/`Mn2`, so a trial following a one-sided large-signal discharge starts from 2.69 V / 2.86 V and has a −2.2 LSB threshold. R2B's test had never reproduced the condition — it exercised the comparator without the preceding large-|x| discharge, so the effect it was looking for could not appear.

The fix was two 1 µm PMOS devices precharging `s1`/`s2`. Results: missing codes in the measurement windows went from 52 / 65 / 40 to **0 / 1 / 0** (typ / ff 85 / ss −40), and the code offset more than halved as a side effect (−30.2 → −14.2 LSB typ).

**What this shows.** An agent can close a question with a test that does not reproduce the failing condition, and state the negative result with complete confidence. What caught it was not a better model — R2B3 ran on Sonnet 5.5 at *lower* effort than some earlier phases. It was that the question was re-opened by a worker with no attachment to the earlier answer, and that the earlier answer was written down precisely enough to be contradicted.

### 5.2 Measuring the wrong thing

Phase R2B reported that the chosen per-bit DAC drivers did not fit: `adc_ch` would need about 254 µm against a 222 µm slot, and it stopped and asked for a floorplan decision.

The follow-up found no floorplan change was needed. The "+34 µm" was an artifact of a generator parameter: `tilemax=1,2.9` was splitting each driver into 1 µm parallel tiles costing 3–4 µm of x each. The generator's `add_tile` builds single-finger devices, so an untiled driver grows in **height**, not width. With `tilemax=4,23.2` the cell stayed 219.50 µm wide, and the extra height was paid for by moving 24 µm from the amplifier to the ADC within the fixed channel pitch.

**What this shows.** The agent measured, correctly, the thing it had built; it did not question whether the thing it had built was the thing the question was about. Catching this needed someone to ask "why would a driver row get *wider*?" — a sanity check about physical plausibility, not a measurement.

### 5.3 A specification claim that the evidence killed

Phase **R2C** met every frame, decap, DRC, LVS and submission target but left the supply check failing at SCLK 3 MHz (`dt_max_lsb` 0.682 typ / 0.757 ff −40, limit 0.5). The obvious move — change the claim from 3 MHz to 2 MHz, where it passes at 0.073 / 0.147 — was **offered to the team and refused**.

Instead, review item `R19` authorised an attempt to fix the cause by lowering the decap bank's series resistance, with an explicit instruction to **sweep the model before drawing any layout**, because the supply model had already proven non-monotonic in capacitance (adding the east decap bank had moved `dt_max_lsb` from 0.007 to 0.682).

Phase **R2D** did that sweep — 19 points — and drew no layout. It produced two findings that changed the decision:

1. The pass window is about where a *different* limit starts failing. As the series resistance falls, `dres_max_lsb` climbs, reaching 0.499 against its own 0.5 limit at 3 Ω per bank.
2. The remedy the acceptance document itself prescribes — a second bond wire per supply pad — does not cure it (0.677 / 0.751).

The team then chose the de-rate, and the analysis that justified it is itself recorded: SCLK is the conversion clock, a frame is 80 SCLK = 40 µs at 2 MHz, and the sample period is 250 µs, so the frame occupies 16 % of the period and the 3 MHz claim bought nothing that the design needs.

**What this shows.** The governance did its job in both directions. It stopped an agent from quietly making a failing number pass by editing what it was compared against; and when the humans' first answer turned out to be unreachable, the mechanism that overturned it was evidence the agents generated, not fatigue.

### 5.4 The bug no agent found

In parallel with the layout phases, a team member wrote an independent chip-level testbench (`dbs_afe_tb/`) from `AFE/adc/SPI_FRAME.md` — the normative host-interface document — deliberately not reusing the design's own scripts. Building the frame decoder, they reported that the worked example in section 3 of that document disagreed with its own binary and with the RTL.

They were right. The example wrote each channel word's two ID bits as a single hex digit: channel 1's `01 00 0111 1111 0000` was printed as `0x17F0` when it is `0x47F0`; channels 2 and 3 were wrong the same way. Channel 0 and the status word were already correct — because `ID = 00` makes the mis-grouping invisible on exactly the row a reader checks first.

The format itself was never wrong. The RTL is right, the frame table is right, the prose at line 47 is right, and no simulation result depended on it. But the worked example is the thing a host implementer copies, and following it would have mis-identified every channel but one.

**What this shows.** Forty agent phases read, edited and cross-referenced that file without noticing, because none of them ever had to *use* it as a specification — they had the RTL. The error was found the only way it could be: by someone implementing against the document instead of against the design. For a specification, an independent reimplementation is a stronger check than any amount of review.

### 5.5 Smaller cases, briefly

- **A checker that would have failed on being right.** `check_submission.py`, written by an agent, asserted the top cell was literally named `dbs_afe_top` — so it would have failed on *any* rename, including a correct organizer-assigned one, while its own error message told you to rename. Found by the monitoring session when the rename actually happened.
- **The monitoring session corrected by a phase.** The monitoring session flagged an apparent threshold "cliff" in R2D's supply sweep. R2D explained it better: those rows came from a screen using one test case alone, whose input depends on what the other cases teach the predictor, so the values were simply invalid. The monitor was wrong and the phase was right.
- **Name drift after a rename.** Renaming the top cell left dead references in the standing prompts, which `check_prompts.py` caught — but `gate.py` does not run `check_prompts.py`, so the phase gate passed over it. Fixed, and recorded as `REVIEW R24`.

---

## 6. Model selection

Models and effort levels were chosen per phase and recorded per phase. The pattern that emerged:

| work type | typical choice | reasoning from experience |
|---|---|---|
| Open-ended architecture, audit, critique | Claude Fable 5.2 / `max` | The pre-layout AUDIT and the F1 fix phase were the broadest-scope jobs in the project; the audit found three blockers (a non-existent resistor model, a missing pad port pair, an unresolved organizer interface) that no narrower phase would have looked for. |
| Layout generation and physical verification | Claude Sonnet 5.5 / `high` | Long, mechanical, many tool invocations, well-specified success test. |
| Post-layout simulation sweeps | Claude Sonnet 5.5 / `default` | Mostly orchestration of runs whose correctness is checked by `compare.py`. |
| Analysis, monitoring, decision support | Claude Opus 5.5 | Phases where the output is a judgement about what the numbers mean, and where being wrong is expensive. |

The honest caveat: this allocation was shaped as much by cost and wall-clock as by capability, and the project has no controlled comparison. R2B's wrong conclusion (§5.1) came from an Opus phase and was corrected by a Sonnet phase. **We have no evidence that model choice predicted correctness; we have good evidence that the re-opening protocol did.**

---

## 7. Limitations of the method, as observed

1. **Agents answer the question asked.** Both §5.1 and §5.2 are cases of a correct measurement of the wrong thing. The ladder and the gate catch limit violations; nothing automatic catches a well-executed irrelevance.
2. **A negative result is the dangerous one.** "We ruled X out" closes a line of investigation and is rarely re-tested. In retrospect every ruling-out should have been required to state the condition it reproduced.
3. **Documents the agents do not have to obey can rot.** The SPI frame example (§5.4) and the post-rename path drift are both this.
4. **Models can mislead when they are non-monotonic.** More decap made the supply result worse. An agent trusting the direction of a fix without sweeping would have drawn layout for nothing; `R19` had to say "sweep before you draw" explicitly.
5. **The method has real overhead.** Twenty-five review items, 24 reports and a governance script are not free, and on a smaller project they would not pay for themselves. They paid here because the design was re-floorplanned four times and the channel count changed once, late.
6. **Stateless workers make continuity the human's job.** Nothing in the protocol prevents two phases from making locally sensible, mutually inconsistent choices. The monitoring session exists to catch that, and it is the least automated part of the whole method.

---

## 8. Verifying the claims in this document

Everything above is reconstructible from the repository:

| to check | look at |
|---|---|
| Which model ran which phase, and what it produced | `AFE/NOTES.md`, "Results log" — one row per phase with date, model, effort, cost and result |
| What a phase actually did, including its failures and re-runs | `AFE/layout/reports/<phase>.md`, section 3 (commands run) and the failure notes |
| Who decided what, and when | `AFE/NOTES.md`, Decisions 1–70 |
| What humans instructed between phases | `AFE/layout/REVIEW.md`, items R1–R25 |
| That no limit was moved to make something pass | `git diff` on `AFE/layout/accept_limits.json` and `AFE/layout/ACCEPT.md`; the one authorised change is Decision 51, with the pre-change file kept as `accept_limits_pre_R8R9.json` |
| That the governance was machine-checked, not aspirational | `AFE/layout/scripts/gate.py` and the committed `gate_*.log` files |
| The agent-facing instructions themselves | `AFE/prompts/layout_run.md`, `AFE/prompts/rev2.md` |

Each phase report also carries its own authorship line naming the model and effort — for example, `AFE/layout/reports/L3b.md` opens "L3b report (2026-12-03; Claude Opus 5.5 / default; branch l3b-postlayout)".

---

## 9. Statement for academic integrity

The team used LLM agents as the primary implementation workforce for this chip, and this document exists so that the extent of that is on the record rather than inferred. To state it plainly:

- The agents wrote the overwhelming majority of the code, the layout generators, the testbenches and the first draft of most documentation in this repository.
- Every decision that determined what the chip is was made by a human and is recorded with a date and a rationale in `AFE/NOTES.md`.
- No result in the final report was produced by asking a model what the answer should be. Every number traces to a named simulation log or tool report, and the ones that are estimates rather than simulations are labelled **ESTIMATE** wherever they appear — a convention enforced by the prompts.
- Where the agents were wrong, this document says so, with the specific case and how it was caught.

The team's own contribution is not diminished by this accounting. The specification, the architecture choices, the acceptance limits, the decision to re-floorplan rather than accept a degraded channel, the refusal to de-rate until the evidence demanded it, and the governance machinery that made an agent workforce safe to point at a tapeout — those are the engineering, and they are ours.
