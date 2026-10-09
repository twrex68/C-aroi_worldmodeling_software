# Cëaroi S6 — analysis of the Codex L3–L9 proposal, and the execution plan

**Date:** 2026-09-19. **Status:** working plan for author review. Not a ruling; nothing here
changes canon, scripts, or terrain. Companion to `CEAROI_S6_HANDOFF_2026-09-19.md`.

**Documents analyzed:**
- `ChatGPT/CEAROI_L3_L9_BUILD_PROPOSAL_2026-09-19.md` (the Codex proposal)
- `ChatGPT/CEAROI_MAP_INTENT_GUIDE_2026-09-19.md` (annotation/communication guide)
- `ChatGPT/CEAROI_WORLDANVIL_SOURCE_RECONCILIATION_2026-09-19.md` (prose crosswalk)

Cross-checked against: the S6 handoff, the S5 audit (F01–F15), rulings R2–R13 on disk,
`prompts/CEAROI_MASTER_PROMPT_physical.md`, and `AGENTS.md`.

---

## Part I — Assessment of the Codex proposal

### I.1 Verdict

The proposal is sound and should be adopted as the strategic frame. Its core moves are the
right ones and align with both the audit and the S6 handoff:

1. **Repair contracts, not re-extract.** Keep the approved extraction, registrations and
   rulings; rebuild the interfaces between them and the terrain/water/climate code.
2. **Author intent becomes persistent data.** Range ownership, freshwater flags, passes,
   falls, straits and overrides travel as first-class fields with stable feature IDs — never
   again as a caption, filename convention, or one script's memory.
3. **Release manifests with explicit status** (candidate / validated / author-accepted) and
   hashes; audit findings become release gates rather than advice.
4. **LP pilot + three bounded companion cases** (Polnaria polar, a northern range crop, an
   island/strait crop) before any world-wide rerun; first package is A+B (specification +
   pilot), not a full rebuild.
5. **Monotone, anchored mountain calibration** reviewed by the author as cross-sections and
   height legends, not coefficients. Matches handoff §5.1 exactly.
6. **One tested geometry/metric library** with an explicit polar adapter (fixes 4.8/F08).
7. **Water solved jointly** — bodies, levels, shorelines, along-channel grading, outlet
   topology — instead of independent raster passes (fixes 4.4–4.7/F04–F07).
8. The **three-level instruction scheme** (Fixed / Preferred / Discover) and reply-by-feature-ID
   workflow in the intent guide. This is exactly the right author-communication model and I
   adopt it wholesale below.
9. The **time/calendar rigor** for later climate work (16 phases ≠ 30-day months; 620-day year
   vs 360-day precip basis; one lapse-rate treatment) — all real traps, correctly called out.
10. The **World Anvil crosswalk** with retain/recompute/clarify/setting-only statuses, read-only
    until a physical release is accepted.

### I.2 Proposed changes and improvements

Ten specific changes. None reverses the proposal's direction; they close gaps between it, the
handoff, and this host's realities.

**C1. Close the authority loop on the proposal's embedded author statements. (highest priority)**
The proposal records consequential new author clarifications — 13.9 °C and 0.5–3 % BW are
*design goals* not hard targets; the six-region requirements table (Libera, Kunis, Jenti,
fjordlands, peninsula, Riftlands); the R12 wording confirmation; the two-vs-six-stamps
clarification — but their only home is the proposal's own prose in `ChatGPT/`. That is exactly
the failure mode that produced the missing R9/R12 files: authority resting in session prose.
**Fix:** draft `AUTHOR_RULINGS_2026-09-19_R14.md` capturing those statements verbatim, have the
author confirm it in one word, and cite R14 (not the proposal) everywhere downstream. Also
write the still-missing **R9** file (fractal Riftlands rim + lone-peak skirt blending, currently
only inside derivation 18). Verified on disk: R11–R13 exist; R9 does not.

**C2. Add a Phase 0 that the proposal lacks.** The proposal's Milestone A starts at the
effective specification, but the handoff §3 corrections come first or they poison the spec:
fix the five stale statements (ceiling-attribution claim in derivation 18 and the session
record; the 35 % Polnaria figure in R6-2/session record/derivation 17; the 0.06 % → 0.34 %
projection agreement; derivation 17's rejected NON-WARM-ink prose *and* its `method` metadata
string; the height report's wrong `not_applied` entry). Also the two `c1_*` scripts that now
crash on the `authored_islands` subdirectory (handoff 4.12) — cheap, and they block evidence
regeneration. Phase 0 is a day of hygiene that stops falsehoods propagating into every later
artifact.

**C3. Make coverage invariants executable, not review prose.** The proposal's gate "all
authored mountain membership preserved" should be a runnable assertion: partition every land
pixel of every sheet into exhaustive, mutually exclusive treatment classes (range-crest /
lone / hill / pass-corridor / valley / plain / lake / channel / override) and assert zero
remainder and zero double-assignment, per sheet, per generation, in CI fashion. The clip-at-
the-circle error class has now appeared **twice** (R7-1, then 4.1/F01); only a machine check
prevents the third.

**C4. Don't feed the calibration from measurements the audit discredited.** The proposal's
calibration step 2 still leans on stamp/belt-width measurement, but F13 shows component
geometry is not per-stamp sizing — merged ink components defeat it. **Fix:** make the author's
ordinal judgment of a prepared anchor plate the *primary* calibration input (largest range →
… → rough country, confirmed by eye), with automated width measurements demoted to
tie-breakers that carry explicit uncertainty. Where segmentation can't support a number, the
ordering alone drives the fit. This also shrinks what the author must do: rank seven pictures,
not audit a formula.

**C5. Pin environment guidance to the host.** Proposal §9 says the "old VM limits and
'no Python 3.12' statements are not reliable" — true *for the Codex cloud environment*, and
dangerously wrong if an agent on this Windows host reads it as license. On this machine the
S5 lessons stand: Python 3.13 only, numpy/scipy/pillow installed `--user`, **no OpenCV ever
(R10)**, 8192² int64 casts and full-frame float64 distance transforms have crashed sessions,
and float32 heights would halve 5.05 GB. **Fix:** the effective specification gets a per-host
environment block, and every worker prompt names which host it runs on.

**C6. Specify the feature-ID registry concretely before the pilot.** The proposal mandates
stable IDs (`LP-CARRAND`, `LP-FJORD-A`) but no mechanism. Define in Milestone A: a
`features/` registry (one JSON per sheet) where each feature carries ID, class, name(s),
governing ruling, centroid + mask hash as geometry anchor, status, and provenance; plus the
plate-generator script that renders numbered review overlays from the registry. IDs are
assigned during the pilot, and connected-component integer labels never appear in any author-
facing artifact or approval record.

**C7. Seed the author-decision queue now, and batch it.** The proposal handles decisions
reactively; the handoff already lists six open ones (calibration, visual sign-off, incision
depth, southern flattening, the L2 hotspot question, remaining LP fjords) and the proposal
adds more (Riftlands anomalies, peninsula extent, canal-vs-strait, material properties for
erosion). **Fix:** a standing `AUTHOR_DECISION_QUEUE.md` at root — numbered ADQ items in the
master prompt §2 ask-format (what the drawing shows, 2–4 candidate readings, implication and
rebuild cost of each, a one-word-acceptable recommendation) — delivered as one plate-backed
batch per milestone instead of a dribble of questions. Part III below seeds it.

**C8. Freeze L4–L9 design as a decision register; write no climate code before C-gates.**
Proposal §§5–8 are good design notes but half the document, and their gravitational pull is
the risk — S5 died by building on unrepaired geometry. Extract their decisions (16 phases,
long-year Köppen adaptation, lapse-rate resolution, EBM form, pysheds candidacy, hazard-model
honesty rules) into a short frozen register attached to the spec, and defer everything else.
climlab / pysheds / ExoPlaSim remain candidate dependencies needing the usual per-install
approval; none is needed for Phases 0–C.

**C9. Use the audit's measured numbers as regression fixtures.** The metric library should
assert the exact discrepancies the audit measured (e.g., the polar-fill cells' 157.53 →
151.54 m mean shift against great-circle truth; the ~17 % east-west scale at 80°) as
before/after fixtures, so the fix is proven against the same evidence that exposed the bug.
Same pattern for the erosion fixtures (9/25 unrouted flat cells; 15 protected-cell writes;
the velocity sign case) — the audit's synthetic basins become the permanent test suite.

**C10. Make "single integrator" a named arrangement, not a principle.** The proposal calls
for a single owner of release pointers after the documented concurrent-edit collision, but
doesn't say who. Recommendation to the author (ADQ-1): Claude-side sessions integrate and own
root ruling files, `AGENTS.md`, and the release pointer; the ChatGPT/Codex side audits and
proposes in `ChatGPT/` — the adversarial split that has already worked well. Codex writing
R11–R13 into root mid-stream (helpful as the content was) is the collision pattern to end.

### I.3 On the other two documents

**The intent guide:** adopt as-is. It should be *ratified* in R14 so its vocabulary (Fixed /
Preferred / Discover, the symbol table, "circles stay membership evidence") is citable, and
its verbal form becomes the template for every ADQ item. One addition: a standing rule that
an author mark on a *render* (like the R13 fjord circles) is registered by proportional
position and confirmed back by plate before use — R13 already did this correctly; make it
the documented norm.

**The World Anvil reconciliation:** correct scope and correct caution (canal ≠ natural
strait; floating Kunis islands must not become flow-blocking land; Cair Khila's 375-day
calendar needs migration). Run it as a low-priority parallel workstream feeding name
candidates into the feature registry. No prose updates until after the Phase-C release is
accepted, per the proposal.

---

## Part II — The execution plan

Phases map onto the proposal's milestones (0 and A′ extend its A; B/C keep its letters).
Every phase ends with a manifest update and an ADQ batch to the author.

### Phase 0 — Hygiene (blocks everything; ~1 session)

| # | Task | Source |
|---|---|---|
| 0.1 | Write `AUTHOR_RULINGS_2026-09-18_R9.md` from derivation 18's "R9 refinements" | handoff §7.1 |
| 0.2 | Draft R14 (proposal's author clarifications + intent-guide ratification) → author confirms | C1 |
| 0.3 | Correct the five stale statements (§3 of the handoff) in derivation 18, the S5 session record, R6-2 margin note, derivation 17 prose **and** `method` metadata, height-report `not_applied` | C2 |
| 0.4 | Fix `c1_world_only_land_v1.py` / `c1_placement_review_v1.py` crashes on `authored_islands` | 4.12 |
| 0.5 | Current-state manifest v0: every artifact in handoff §2 with status, path, input hashes; becomes the only current-build pointer, linked from `AGENTS.md` | handoff §7.2 |

Exit: no document asserts a corrected falsehood; one authoritative pointer exists.

### Phase A — Specification, registry, metric (proposal's A, extended)

| # | Task |
|---|---|
| A.1 | Effective specification: one compact doc citing the ruling behind each interpretation; per-host environment blocks (C5); supersession index over old docs |
| A.2 | Feature-ID registry format + per-sheet seed JSONs + plate-generator script (C6) |
| A.3 | Shared geometry/metric library: forward/inverse transforms, great-circle distances, cell areas, gradients, wrap; audit-number regression fixtures (C9); rotated-sheet local metric; polar adapter proven on a small case |
| A.4 | `AUTHOR_DECISION_QUEUE.md` seeded from Part III; first ADQ batch with plates goes to the author |
| A.5 | Release-manifest schema + immutable run-directory convention (new generation, never overwrite); L4/L6/L7 consumers stubbed to *refuse* non-manifest inputs (4.11/F11) |
| A.6 | Frozen L4–L9 decision register (C8) |

Exit: spec reviewed; metric fixtures green; author has the first decision batch.

### Phase B — LP pilot + companions (proposal's B)

Work items keyed to handoff defects; each lands with its executable invariant.

| # | Repair | Invariant added |
|---|---|---|
| B.1 | **4.1 + 4.2 together:** whole-member ownership from the range stage's saved `owner`; hills inside circles stay hills; circle margins stop being gaps | Exhaustive pixel-partition assertion, zero remainder (C3) |
| B.2 | **4.3:** persist pass corridors, valley interiors, endpoints from the range stage; height stage consumes, never re-derives | Range-stage and height-stage pass/valley counts must agree |
| B.3 | **Calibration proposal (ADQ):** anchor plate → author ordinal ranking → monotone piecewise fit to relief bands (8,424 / ~6,740 / ~4,640 / ~1,680 m); prominence vs absolute elevation separated; density stays ridge-spacing only | Larger-ordered feature never receives smaller crest max |
| B.4 | **4.4:** lake levels from saved pre-lake terrain (ring mean, statistic reported); levels + shorelines + outlets solved jointly | No lake above its own shoreline; no overtopping |
| B.5 | **4.7:** water graph — bodies, authored channels, falls; along-channel grading tied to source/receiving levels; incision profiles rendered for ADQ | No flat runs; every run's endpoints connected |
| B.6 | **4.5 + 4.6:** lake IDs, marine/freshwater flags, land/ocean masks and override provenance persisted beside every height output; overrides are manifest inputs, not found-by-convention files; topology carried through the world-grid handoff as connectivity data, not averaged elevation | Zero unintended lake/sea contact at native, composite, solver and display resolutions; R13 fjords open at all four |
| B.7 | **Companions:** Polnaria (4.9 — regenerate world handoff from `polnaria_elev_r7` + fitted projection; polar metric; once-only 20 % reduction), a Kal Torith/Maris northern crop (R8 taper + merged stamps), one world-only island/strait crop (preservation + subgrid connectivity; fix the fringe-proximity test of 4.12) | Handoff regenerated from current generation; island inventory exhaustive |
| B.8 | Review package: source / interpretation / elevation / profile / difference panels per case; visual sign-off request (open decision §5.2) | — |

Exit: author approves pilot terrain magnitude, pass character, water connections; all B
invariants green. **v12 generation; v11 preserved untouched.**

### Phase C — Complete L3 (proposal's C)

Erosion-defect fixtures first (4.10: flat routing, deposition protection, velocity sign —
audit basins as permanent tests, C9), then the scipy port, then: eleven sheets under the
repaired pipeline; erosion (bounded, process-informed; material-property ADQ before any
illiriac-dependent rate is assumed, per master prompt §2a); Sil craters after erosion with
drainage recheck; stitch with sheet/island inventory; bathymetry from reconciled L2
constraints; solver-grid package with subgrid connectivity; full acceptance package per the
proposal's §4.6 list. Preflight with cost estimate before the wide run, per the master prompt.

### Phase D+ — Climate onward

As the proposal's D–G, unmodified, activated only when C's gates pass. The frozen decision
register (A.6) is the entry ticket.

---

## Part III — Requests for the author

> **STATUS 2026-09-19, later the same day: ANSWERED AND LOCKED.** The author approved III.1
> (all three), the anchor-plate and gazetteer workflows, and answered every question in the S6
> session. Answers are recorded as rulings in `AUTHOR_RULINGS_2026-09-19_R14.md` and
> `AUTHOR_RULINGS_2026-09-19_R15.md`; the running queue is `AUTHOR_DECISION_QUEUE.md` and the
> naming tables are `AUTHOR_GAZETTEER_TABLES.md`. Key deltas against the text below: the five
> LP bodies are all lakes (largest = three connected lakes, main lobe Carrand Sea); Minith
> Strait fixed open, 40 mi/~200 mi, deepens east; southern flattening 15 % at 75°S → 0 at 60°S;
> hotspot confirmed (author-dictated layout); Riftlands anomalies specified; drainage mode (c);
> illiriac terrain/airship-pass ruling; layer-separated exports unreliable but 16k exports
> available on request; Polnaria base-sheet provenance (Opus-inferred coastline, authored
> stamps); incision deferral confirmed; compute/install policy set (R15-11). Phase 0 was
> executed the same day — see the manifest. The section below is retained as the historical
> question set.

Batched by kind. Items marked **[plate]** arrive as numbered review images; reply by ID in
the intent-guide form (or one word). Nothing here asks you to redraw the world or learn GIS.

### III.1 Confirmations (one word each)

1. **R14 draft** — ratifies: 13.9 °C / 0.5–3 % BW as design goals; the six-region
   requirements table; the two-vs-six-stamps clarification; the intent guide's vocabulary.
2. **Integrator arrangement (ADQ-1):** Claude side integrates root rulings/pointers, Codex
   side audits and proposes in `ChatGPT/` — yes/no/other.
3. **Plan approval:** Phases 0–B as scoped above.

### III.2 Calibration anchor set **[plate]** (the one that unblocks heights)

I prepare one plate of 6–7 crops from your existing art with candidate labels:
largest/most-imposing range · ordinary major range · substantially smaller range · dramatic
lone mountain · modest lone mountain · typical rough country · one representative pass.
You: confirm or reorder the ranking, and optionally add property-specific comparisons
("Alpine steepness, broader valleys, lower summits" — the property named, not just "like the
Alps"). That ordinal answer *is* the calibration input; no formula review needed. You'll get
back cross-sections and a height legend to approve, not coefficients.

### III.3 Named-feature gazetteer **[plates, one per sheet, spread over milestones]**

Numbered overlays; you attach names/answers by ID. Priority list of what needs identity:
- **Water:** Libera, Kunis, Jenti extents (rough is fine); **Minith Strait** (and whether it
  is Fixed-open); the falls; Carrand Sea (confirm ID); the two R13 fjords (naming optional).
- **The five remaining LP coastal water bodies:** each one — lake, fjord, or unsure?
  (Open question from R13's note; settles handoff §5.6.)
- **Land:** major range names if you have them (optional, but IDs need at least numbers);
  the Riftlands ring extent; Angthran Peninsula / Iruth region boundaries as you conceive
  them *today* (rough boundary or "discover within these bounds").

### III.4 Open physical rulings (can wait for their plates)

1. **Southern non-Polnaria land** below the map edge (to −74.9°): what flattening rule, if
   any? (R8-1 gap.)
2. **Hotspot question for L2:** does a hotspot belong under the authored 6,500 m island peak
   at 5°S 13°E, or is it collision/arc?
3. **Channel incision depth** — you'll get longitudinal profiles (mean 134 m, max 476 m cuts)
   with alternatives where the cut is extreme; decide then, not now.
4. **Riftlands current anomalies:** which observable effects are live physical forcings
   (dim light? water sinking into cracks? temperature offset?) and their rough extent —
   described as effects, mechanism not needed.
5. **Drainage on the other ten sheets:** LP is the only sheet with drainage annotation. Per
   sheet: annotate major intended drainage (arrows source→destination suffice), or say
   "discover by nearest-coast per the existing rule."
6. **Materials for erosion (§2a):** when erosion nears, one targeted question about whether
   illiriac rock strength changes erosion resistance / slope stability beyond the existing
   1.10× height allowance. Flagged now so it isn't sprung on you.

### III.5 New exports — only if convenient; everything works without them

Ranked by value to extraction quality:

1. **Layer-separated Inkarnate exports** (if the projects still have layers): annotation ink
   only — red freshwater, yellow drainage, red range circles — on transparency, same
   dimensions as the base sheet. This removes the single largest extraction ambiguity
   (annotation ink vs terrain art sharing colors) and would let us re-derive masks *exactly*.
2. **Water-only export** per sheet (water layer flat-filled, everything else off): makes
   coast/lake topology exact instead of segmented, and settles "does this lake touch the
   sea" questions permanently.
3. **Polnaria projection info:** anything you know about how the polar sheet was set up
   (center point, how the rim relates to a latitude), or failing that a graticule overlay
   export. The fitted projection is good (0.34 %); ground truth would make it exact.
4. **Higher-resolution re-exports** only if any current sheet was downscaled or recompressed
   from its original — otherwise skip.

If Inkarnate can't produce these (flattened projects, no layers), say so once and we proceed
with the current approved extraction — it is signed off and sufficient.

### III.6 Conventions for future marks (no rework of existing art)

Adopting the intent guide's table as the standing vocabulary; the short version:
- Existing red circles stay **membership evidence** — never literal ridgelines (R7).
- New marks: arrows for flow (source→destination), "open sea" for marine connections,
  a cross-line + "falls", corridors + arrow for passes, "?" for deliberately open questions.
- Words beat colors: a two-word label on a mark outranks any color convention.
- Mark on an unmodified copy (or crop with landmarks + which image it came from);
  marks on renders are fine — they're registered by proportional position and confirmed
  back to you by plate before use (the R13 method).
- Reply format: the intent-guide verbal form (Place / What I mean / Fixed / Preferred /
  May vary), or just "ID → answer" lines. Rank conflicting requirements when you can.

---

## Part IV — Opus execution framework

Per the author's direction, phase work runs on **Opus-class models**. The orchestrating
session plans, integrates, and reviews; Opus workers execute bounded workstreams. Every
worker prompt embeds the template below, which forces identification of the two escalation
lanes instead of silent resolution.

### IV.1 Standing worker prompt template

```
You are an Opus worker on the Cëaroi physical model, workstream: <ID — one Phase-table row>.
Host: <this Windows machine | cloud>. Read before acting:
AGENTS.md → CEAROI_S6_HANDOFF_2026-09-19.md → CEAROI_S6_PLAN_2026-09-19.md (your row)
→ prompts/CEAROI_MASTER_PROMPT_physical.md → the rulings your row cites → the current manifest.

NON-NEGOTIABLE RULES
1. Authored marks are never clipped, resampled away, or reinterpreted by geometric
   convenience. The circle is membership evidence (R7). This error has shipped twice.
2. Measure before asserting. Any claim about the data carries the measurement and the
   script path that produced it. No metric, no claim.
3. New outputs go in a NEW immutable run directory with a _meta block (producer, params,
   input hashes). Never overwrite a generation. Never delete without asking.
4. Batches: count and hash the output files. A final log line proves nothing (two silent
   batch failures on record).
5. No unguarded str.replace on source files; reviewed patches + parse check only.
   Keep code revisions with their run.
6. Host limits (Windows host): Python 3.13, numpy/scipy/pillow only; OpenCV is BANNED (R10).
   Crop to bounding boxes; no full-frame int64/float64 temporaries; prefer float32 where
   verified sufficient; return_distances=False when only indices are needed.
7. Cite sources inline (ruling/doc/section, or "derived" with the formula). Uncited output
   is rejected, not repaired.

ESCALATION — you MUST route these, never resolve them yourself:
[AUTHOR LANE] → append an item to AUTHOR_DECISION_QUEUE.md (ask-format: what the drawing
shows + measurement, 2–4 candidate readings, implication and rebuild cost of each,
recommendation) and continue other work. Triggers: any translation of art with a second
defensible reading; anything touching a ruling's meaning; any empirical constant or sweep;
any habitability-reducing drift (flag with mechanism, wait); any material-property (illiriac)
dependence; anything the author has previously corrected.
[ORCHESTRATOR LANE] → stop the affected thread, report with evidence. Triggers: your
measurement contradicts a prior document or another workstream; an invariant/gate fails and
the fix isn't mechanical; the task needs an architectural or cross-workstream change; you
are about to install anything, touch a file outside your row, or exceed the stated
compute/memory envelope; two rulings appear to conflict.
If unsure which lane: ORCHESTRATOR. Escalating is success, not failure.

DELIVERABLE CONTRACT
Report: what was produced (paths, generation ID), every invariant run and its result,
measurements backing every claim, renders of every field you touched (the eye catches what
tests miss), open items, and your escalations. End with the self-check: outputs counted?
fields rendered and looked at? invariants green? manifest updated? nothing overwritten?
```

### IV.2 Orchestration rules

- One workstream = one Phase-table row; rows within a phase that share no files may run as
  parallel workers, but **root ruling files, `AGENTS.md`, the manifest and the decision queue
  are integrator-only** (C10).
- The orchestrator spot-checks citations and reruns at least one invariant per delivered
  workstream before the manifest advances; workers produce, they do not ratify (master
  prompt §1).
- Preflight before any fan-out or wide compute: scope, open questions, cost estimate
  (minutes-to-tens-of-minutes calibration for <3M-cell scipy work).
- ADQ batches go to the author at phase boundaries; a workstream blocked on an ADQ item
  parks that thread and takes its next task rather than guessing.

---

## Part V — Immediate next actions (this session, on approval)

1. Phase 0.1–0.4: write R9, draft R14, correct the five stale statements, fix the two
   crashing scripts.
2. Phase 0.5: build manifest v0 and link it from `AGENTS.md`.
3. Prepare ADQ batch 1: the calibration anchor plate (III.2), the LP five-lakes plate
   (III.3), and the confirmations (III.1).
