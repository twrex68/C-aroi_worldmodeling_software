# Author rulings — 2026-09-22 (R46)

Recorded by the integrator (S9). Authority: the author's session instruction
of 2026-09-22.

Author verbatim:

> *"include a line in the master prompt to look for prior scripts, models,
> and data when working and responding. if you find information, tools, or
> data that might help or inform things analyze them, explain to me what you
> found, when it's from, what it's use would be for adopting/reusing, and if
> it seems to conflict with current work/discussion/canon and how. I will
> then direct you to use the information/tools, incorporate it, or replace
> it."*

---

## R46-1 — STANDING RULE: search for prior work before building

Added to `prompts/CEAROI_MASTER_PROMPT_physical.md` as **§3a — "Search for
prior work before building — SEARCH, ANALYSE, REPORT, WAIT"**, sitting
between §3 (scale and provenance) and §4 (canon precedence).

The rule: before writing a script, model or layer — **and before answering a
question prior work would settle** — search the repository. Search by method
name and physical quantity, not just filename. On finding something
relevant, do not silently use it and do not merely mention it; **analyse and
report**:

1. **what it is** — files, what they compute, the method;
2. **when it is from** — version, date, which chain;
3. **what it would be used for** — adopt as-is, re-point at current inputs,
   mine for constants/method, or read as a record only, and what must change;
4. **whether it conflicts** with current work, the current discussion, or
   canon, and *how* — naming the number, method or ruling. **A conflict
   includes the case where the prior work is RIGHT and something current is
   wrong**; say so plainly and correct the current record rather than
   defending it.

**Then wait.** The author directs: use, incorporate, or replace. Prior work
is neither adopted nor discarded on grounds of age alone — both are the
author's call.

## R46-2 — The rule applied immediately: the prior-work survey

Delivered as **`CEAROI_PRIOR_WORK_SURVEY_2026-09-22.md`**. Headline: this
session rebuilt L4 currents and L5 winds from scratch while a complete,
heavily iterated cascade sat in `modeling/cearoi_model/` — **165 scripts,
75 arrays, 60+ reports, versions v13–v26 (2026-09-13 to 09-15)**, covering
L3 bathymetry through L7 Köppen, including the SST/thermocline/overturning
chain the author had just asked for as "heat budget transport".

**Three conflicts named:**

1. **Geography — severe.** The prior chain ran on the pre-redraw g9 grid
   (2625×5250, full sphere) carrying **162.23 M sq mi of land (30.27%)** and
   a **14.81 M sq mi Polnaria** — the source of canon's 14.4. R44-5 ruled
   the drawn sheet's **4.33 M sq mi** is truth. Every southern result in
   that chain rests on a boundary condition the redraw removed, so its
   **values cannot be carried forward** even though its **method and
   constants can**.
2. **Prior work right, canon wrong.** `VERSION_LOG` records *"R_CHAN = 0
   (the ACC reproduces with no form-drag brake, contra canon's calibrated
   1.47e-6)"*. `canon_final/03` still carries 1.47e-6 from the retired 30-h
   build. A canon correction is proposed, not applied (→ R46-3).
3. **The integrator was wrong twice, now corrected.** This session asserted
   canon's ocean came from "a Sverdrup+Munk solve with a form-drag brake
   (R_CHAN = 1.47e-6)" and recommended a Munk upgrade on that basis. The
   prior solver is **barotropic Stommel with the Godfrey island rule** — the
   same method rebuilt here — and R_CHAN is 0. What made it work was
   **depth-dependent friction (r = R_B/H + R_EDDY)** on a **656×1312 grid**,
   not a different formulation. **The Munk recommendation is withdrawn.**
   Corrections written into `rf1/l4_currents_20260921_v1/report.json` and
   the manifest.

## R46-3 — Proposed canon correction, NOT applied

`canon_final/03`'s **R_CHAN = 1.47e-6** should become **0**, citing the
prior chain. Held pending the author's word because it is a locked-canon
edit and R46-1 requires waiting for direction (→ **ADQ-37**).

---

**Consequent open items:** ADQ-36 (re-run the heat budget on a Polnaria
one-third its former size?), ADQ-37 (the R_CHAN canon correction), plus the
standing ADQ-34 (ridge siting) and ADQ-35 (trench revision).
