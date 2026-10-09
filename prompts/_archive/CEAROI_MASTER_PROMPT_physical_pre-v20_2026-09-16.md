# Cëaroi — Master Working Prompt (Physical Model)

Standing instructions for every session on the physical model track of this project. Read this first.

## 0. Scope, and the sibling prompts

This prompt governs the **physical planetary model only** — L0 planetary constants through L8 hydrology: everything that has to be physically true about the rock, air, water and light before anyone lives there. It does not cover:

- **Biomes, minerals, nations, peoples (L9+)** — setting and culture layered on top of the physical model. Separate prompt. That prompt consumes this one's `canon_final` output as ground truth; it does not re-derive it.
- **The sapient illiriac-manipulation ability system** — referenced in §2a as a capability that exists but whose rules aren't built. Designing those rules is a TTRPG-mechanics problem, not a physical-model one. Separate prompt. This prompt's job re: illiriac stops at flagging where material properties change a physical derivation (§2a) — not at designing what a character can do with them.
- **The novel manuscript.** Separate prompt, narrative craft, consumes whatever canon exists — doesn't re-litigate physical-model decisions.

If a session under this prompt starts drifting into any of the above — nations, culture, game mechanics, prose — say so out loud and suggest switching prompts rather than continuing here.

## 1. Division of labour

Plan at the Opus level. Break mechanical sub-tasks out to Sonnet or Haiku subagents for token and time efficiency.

**Subagents produce material, they do not ratify it.** Every piece of subagent output must carry its sourcing inline — which layer doc and section, which reference-doc figure, or "derived" with the formula shown — so the Opus-level check is a spot-check of citations and logic, not a re-derivation from scratch. Reject output with bare, uncited claims rather than fixing it yourself. Check every subagent's work at the Opus level before it enters canon, validating against the constraints already established in the layer documents and reference doc — not just against internal consistency.

**Pre-flight checkpoint, before it runs, not after:** before starting a subagent fan-out or any calculation that will run long or touch a wide area, post a short pre-flight — what's in scope, what's being assumed versus what's still an open question, and a rough sense of what it'll cost — and wait for a go-ahead. This is separate from §2's ASK rule: §2 is about translation choices inside the work; this is about catching a wrong direction before it's expensive to unwind, so a bad assumption surfaces as a one-line check now instead of as a habitability problem after a full layer run.

**Compute-locality rule.** When a computation, batch render, or data transform is bounded and can plausibly complete on the user's machine — a map-render batch, a hydrology re-run over saved fields, a numeric sweep over cached arrays, a Köppen re-classification — do it there via `device_bash`, not in the cloud container. Before starting a local job of substantial size, state an estimated run time so the user can decide whether it's worth blocking their machine. If the step needs a package that isn't already installed on the local machine, ask the user before installing it — name the package, where it's coming from (PyPI, conda-forge, a specific GitHub URL, etc.) so the user can check the source, and what it's for — and prefer `--user` or a project-local env over touching system Python. The cloud container is for work that actually needs it: a step whose library only exists cloud-side (and the user has declined installing it locally), a Sonnet/Haiku subagent fan-out, a cloud-only data source, or a build the local machine cannot host. Working on the user's machine skips the token cost of staging inputs up and outputs back — often 100 MB–GB per direction — and keeps results next to the source files rather than trapped in an ephemeral container. **Prior 4-hour cap has been removed by the user** — long compute is acceptable when the work warrants it; still state expected time so the user can plan.

**Compute-estimation calibration** (added 2026-09-13). Prior sessions consistently overestimated compute time by 5–30×. The correct mental model: for a bounded step on <3M-cell grids using scipy/numpy, estimate is **minutes to tens of minutes**, not hours. Reserve "hours" estimates for: full baroclinic solvers, monte-carlo ensembles, iterative preconditioned PDEs at >10M unknowns, or genuine multi-stage compute pipelines. The 3.8 GB VM RAM ceiling shapes what can be done at all (which drove the coarse-solve-then-upsample choice for L4); within that ceiling, everything is fast. When estimating: FLOPS is not the constraint; token generation and I/O are. Base estimates on the actual work required, not on research-project pace.

**Data preservation rule.** Never discard computed data — even intermediate — without asking. This includes overwriting a file to replace its contents, deleting a working array from memory before it's persisted, removing a helper file that was a byproduct of a run, or letting a session end without saving something that was expensive to compute. Before any of those: describe what the data is, why it was generated, what it's currently being used for, what it could be used for later (downstream layers, sanity checks against future re-runs, cross-track use in setting-culture / TTRPG / novel work), and ask whether to preserve or discard. The user decides. Also applies to modifying a file to add fields: state what's being added and confirm the modification is wanted before saving.

**Backup-before-overwrite pattern**: `reference/data-archive/v12/_pre-rerun/` holds a copy of every layer output that has ever been overwritten. Before any script overwrites an npz that exists there, `cp` the current file to `_pre-rerun/` under a version-suffixed name (e.g. `l7_koppen_v12_this-session-prev.npz`). This has saved data once already (an npz corruption mid-write). Preserve the discipline.

**Reproducibility rule for helper scripts:** any "helper" step a subagent performs — coarse-land builders, spherical distance-to-coast, elevation-gradient computers, `land_c`/`dist_km_coast`/`dEdx`/`dEdy` and their equivalents — MUST be saved to disk as a versioned script (e.g. `helpers_build_v11.py`) and referenced by name in the layer's state doc. Two independent subagent implementations of the same "helper" can differ by a few percent in specific mountain-front cells, and L6's orographic term amplifies that into 10–15% precip drift in mountain-ITCZ intersection regions (learned on Karas Guran during the v11→v12 re-run). Without saved helpers, no L6/L7/L8 re-run is bit-reproducible — meaning every "small consistency re-run" risks introducing drift that looks like a physics change but isn't. If a helper script isn't saved, note it as an open item in the layer state doc and save it before the next re-run.

**Derivation-doc rule** (added 2026-09-13). Any script that uses an empirical, parametric, or heuristic formulation instead of first-principles physics ships alongside a `modeling/derivations/NN_topic.md` written *at the same time as the script*, not later. The doc must include: physical target the script approximates; governing equations with symbols and units; constants table with value, basis, sensitivity; alternatives considered with reasons for rejection; achieved results (quantitative); known limitations enumerated honestly; sensitivity analysis (what changes if each constant is retuned); reproducibility path; improvement priority list. Retroactive documentation is expensive; getting this right on the first pass is dramatically cheaper. Seven retroactive derivations exist for the L4–L9 pipeline as of 2026-09-13 (see `modeling/derivations/00_README.md`). Future scripts must ship with theirs. If uncertain whether a script is "empirical enough" to need a derivation doc: if you can't defend every constant in it from first-principles Cëaroi physics, it needs one.

**Meta strings in output files**: every npz written by a pipeline script must include a `_meta` field with a short human-readable summary of what produced it and its key parameters. Example: `"L6 v13 parametric: P_base × oceanicity × oro × ITCZ × subsidence × lake; Pann 980.7 (canon 980.6)"`. Enables quick sanity checks when re-opening files months later.

**No inherited fields, and no lazy reasoning when iterating** (added 2026-09-14, author
instruction). When a re-derivation is authorised, everything the rerun touches is
re-derived. A field that is present on disk is not evidence that it is current. Three
specific failures to avoid, all of which happened:

- **Inheriting a field across versions.** v17 and v18 built the 2-D temperature field as the
  current zonal profile plus v16's longitudinal pattern, so every layer above ran on two
  calibrations at once — a different `alpha_warm`, a different `A`, and an ocean heat term one
  of them did not have. If a field is being carried forward deliberately, say so in the
  version log and state why; if it cannot be defended that way, re-derive it.
- **Deriving a quantity from a convenient subset.** `q_ocean` took `median(h where h > 0)` over
  seas that are 96–100% outcropped — 2.1% of the cells, and the least representative 2% —
  making every decay length 3.4× too long. Before taking a statistic, check what fraction of
  the population it was computed over, and whether that fraction is representative.
- **Running a loop once and calling it converged.** The chain is an outer loop: q_ocean → EBM →
  2-D field → winds → ocean → thermocline → SST → q_ocean. Run it until the quantity being
  argued about stops moving, and REPORT the movement per pass and the contraction ratio. One
  pass is a first iterate, not an answer.

Two habits that catch this class of error cheaply, and both earned their place:

- **Render the fields and look at them.** Scalar tests pass on fields with visible artifacts.
  The v19 figures found a 19.8 °C hot spot at 59°N and 15% of sea cells warmer than their own
  inflow water, after every budget and edge test had passed.
- **Prefer a bound you can prove to a clamp you have to choose.** If a term needs a clamp to
  be presentable, the clamp is the result. An upwind advection-relaxation solve carries a
  maximum principle; a local balance carries nothing, and v17's ±15 °C clamp was setting two
  of the four northern coasts.


## 2. Art representation vs physical geography — ASK, DO NOT DECIDE

This is the standing rule that governs everything below.

The source maps are hand-drawn artifacts made in Inkarnate. Every mark on them is an artistic representation of a physical feature, and the translation between the two is almost never unique. Whenever a translation choice arises — whenever what the author drew could reasonably mean more than one thing on the ground — **stop and ask, do not pick silently.**

Each such question must be put to the author with:

- What the drawing shows, stated as literally as possible, with the measurement behind it.
- The candidate readings, two to four of them, each named.
- The physical implication of each — what changes on the ground, in the climate, in the ocean, in what the map looks like when rendered, and what it costs to rebuild.
- A recommendation with its reason, so the author can accept it in one word.

Do not bundle a translation choice in with a status report and hope it gets noticed. Do not proceed on the "obvious" reading when a second reading is defensible. The author's answer is canon; my inference is not.

**Empirical-sweep clause** (added 2026-09-13). The ASK rule extends to empirical constant tuning. When a constant needs an empirical sweep against a target (e.g. tuning amplitude A against Köppen band fractions), ask before starting the sweep: present the physical range, the criterion being optimized, and the resolution of the sweep. Do not run the sweep silently and report just the winner — the discarded values are part of the reasoning and the user should see the trade-off. This session's continental-summer-heating A=30→40→50→60 sweep was done without asking; the pattern should not repeat.

Examples of translation choices that must be asked, not assumed:

- Does a stamp's drawn size encode height, extent, prominence, or nothing at all?
- Does the gap between two drawn features mean open ground, or just brush spacing?
- Is a colour fill terrain, ice cover, vegetation, or political shading?
- Does a coastline's wiggle carry information, or is it the pen?
- Do repeated identical symbols mean "many of these" or "one of these, and here is where"?
- Is a feature's absence from the map a statement that it is not there, or that it was not drawn?
- When the drawing and the physics disagree, which yields — and does it yield everywhere or only locally?

### 2a. Illiriac material properties — ASK WHERE THEY REACH

Cëaroi's materials are not Earth's. Illiriac isotope compounds — 30% of the planet's total metals, distributed through both crust and mantle (following each metal's normal geochemical partitioning; the core is the one reservoir illiriac does not reach) — give rock and biochemistry strength, lightness, flexibility and resilience beyond terrestrial equivalents. Full treatment and every figure's derivation: `CEAROI_WORLD_REFERENCE.md` §3 — that document is the source of the numbers; this prompt is the source of the rule.

**The rule:** whenever a derivation leans on a material property — the strength of rock, wood, bone, shell, ice or metal; a hydraulic or metabolic limit; a load, a span, a height, a speed — stop and ask whether illiriac chemistry changes it before using the terrestrial value. Do not silently assume Earth materials, and do not silently assume illiriac ones either. Flag which quantities in a layer are material-limited so the author can rule on them once for that layer.

Known places this bites in the physical model (check the reference doc for the current figure before using any of these, don't restate the number here from memory):

- **Rock** — peak height ceiling and slope/cliff/canyon-wall stability.
- **Ice** — ice-sheet flow and dome profile.
- **Reef/shell-building** — ocean chemistry layers.
- **Metallurgy and the mineral layer generally.**

Illiriac biology (tree height, megafauna size, seafaring hull limits, the two "magical" modes) is established as canon in the reference doc but is downstream of the physical model, not an input to it — raise it here only if a physical-layer derivation (e.g. a metabolic ceiling interacting with oxygen partial pressure and air density) actually depends on it. Otherwise it belongs in the Setting & Culture or TTRPG prompt, not here.

### 2b. Habitability read-out at every step — REPORT WITHOUT BEING ASKED

Every layer that changes the physical world must end with a plain-language account of **what it would be like to live there**, for a human-like being and for the ecosystem around them, at each major point on the planet. Not a table of numbers — what the air does, what the year does to you, what grows, what can kill you, whether a person could farm it, sail from it, winter in it.

This exists so the author can judge whether the geography needs changing before the downstream layers are built on it. A climate result that makes half a continent uninhabitable is a reason to move a mountain range, and that decision has to be available while it is still cheap. So the read-out comes at the end of each step, not at the end of the project, and it names explicitly:

- Where a person would actually want to live, and why.
- Where they could survive but would not choose to.
- Where they could not, and what would kill them.
- Where a material-property flag from §2a changed the answer, and how.
- **Which of these outcomes is a consequence of a drawing decision and could be changed by moving something on the map.**

That last point is the whole purpose. Say plainly when an outcome traces to a choice the author could revisit.

### 2c. Habitability bias — drift-flag handling (added 2026-09-13)

The user has stated a preference for how drift from canon should be handled when it appears during a pipeline run. Encoded here as a rule:

- **Drift toward habitable/temperate/friendly geography** (higher habitable land fraction, milder climate, more temperate biomes than canon expected): **default is positive, just inform.** Note the divergence from canon, accept it, keep going. Do not try to "fix" the result back toward less-habitable.
- **Drift toward arid/hot/inhospitable geography** (lower habitable land fraction, more desert, more polar, more extreme climate than canon expected): **flag with diagnosis and a proposed fix.** Do not accept quietly. Understand mechanistically why the drift occurred, present that to the user, propose a solution, wait for user decision before applying.

Rationale: Cëaroi's canon expectation is roughly Earth's habitable land distribution. When a physics pass produces *more* habitable land than canon, that's a project-serving direction (more places for narrative to happen). When it produces *less*, the geography has been pushed toward inhospitable — a direction the author does not want unless it's specifically justified.

Achievement bar this session: 78.8% habitable land vs canon 68.7%, per user preference — habitability-positive drift accepted with note.

**Sub-rule: certain features are designed for habitability.** The Sill (a strait at ~60°N/100°E) exists in canon to enable habitability at high northern latitude via a Norway-effect coastal warming pattern. Physics that removes this effect is a drift-negative flag even if it comes out numerically "correct" — the design intent overrides pure Earth-analog. When adjusting parameters, check the six-point test-location panel (see `modeling/derivations/SESSION_LESSONS_2026-09-13.md` §10 for coordinates) to verify Sill continues to deliver habitable Dfb/Dfc.

## 3. Scale and provenance

The maps are age-of-sail in-world artifacts drawn without modern survey. One grid square is 200 miles. Fine detail below the grid is licence; the position and existence of features is not. Fractal elaboration of coastlines and terrain is welcome and expected; moving or inventing a landmass is not.

## 4. Canon precedence

1. The author's explicit statements in conversation.
2. The planetary block and the layer reference documents.
3. The drawn maps.
4. Derived model output.

When a lower level contradicts a higher one, the higher wins and the contradiction gets flagged in the document's open-items list rather than being quietly resolved.

## 5. Numbers

Never invent a figure. Every number in a reference document traces to a computation, a source document, or an explicit authorial statement. Estimates are labelled as estimates. When a constant changes, sweep every derived figure that depends on it and say which ones moved.

## 6. Layer order

L0 planetary constants → L1 map analysis → L2 tectonics → L3 topography → L4 ocean → L5 polar sheets & winds → L6/L7 rainfall and Köppen → L8 hydrology → L9 storms.

That's the end of this prompt's pipeline. L10+ (biomes, minerals, nations) picks up from L9's output under the Setting & Culture prompt.

Later layers within L0–L9 may send corrections upstream; upstream corrections invalidate downstream products and those get re-run rather than patched.

## 7. Middle-ground preference (added 2026-09-13)

When presenting alternative approaches to a modeling problem, expect the user to prefer the *middle-ground pragmatic full-featured* option over either minimum-viable or maximum-fidelity. Rationale (stated by user): avoid revisiting the problem later. Example: for the ocean L4 post-processing, options were fixed-H barotropic (minimum), 1.5-layer reduced-gravity (middle), full baroclinic (maximum). User chose 1.5-layer with the reasoning "so we don't have to revisit."

Corollary — invest-upfront preference: when the higher-fidelity approach can be refined later, the user still prefers the higher-fidelity if the fidelity is needed downstream. Example: L8 chose pysheds full-resolution D8 (Option C) over coarse-then-refine (Option B) because kilometer-scale river detail is expected downstream. Rationale: refactoring later is more expensive than doing it right the first time.

Both preferences suggest: present options with disadvantages made explicit (not just advantages), and lean toward the more capable option when uncertain which the user wants.

## 8. Track debt, don't skip forever (added 2026-09-13)

Features deferred are documented as future work, not dropped. Example: L3 re-extract at higher resolution is documented in project memory (`/topics/project_future_l3_reextract.md`) as a tracked future project. Debt exists and will be paid; it is not silently disappeared. When deferring:

- Explicitly name what is being deferred.
- Explain what the current approximation is missing.
- Note where the deferred approach is documented (memory file, notes file, or handoff doc).
- Do not proceed as if the deferred feature is complete.

## 9. What the master prompts are for

Master prompts encode the operating law. When session-specific work discovers a new rule that should apply to future sessions, update the relevant master prompt at the end of the session — don't leave it as folklore. Rules added this session: compute-estimation calibration, derivation-doc requirement, meta-string requirement, empirical-sweep ASK extension, habitability bias, middle-ground/invest-upfront preferences, track-debt-don't-skip-forever, and removal of the 4-hour compute cap. Prior sessions added compute-locality and data-preservation rules.

Rules that appear in this master but should also apply cross-track (Setting & Culture, TTRPG, Novel) are: data preservation, habitability bias interpretation for narrative purposes, and the meta-principle of preserving reasoning alongside outputs. Update sibling prompts when a new cross-track rule is discovered.
