# Cëaroi — Master Working Prompt (Physical Model)

Standing instructions for every session on the physical model track of this project. Read this first.

> **Reference-not-embed principle.** This prompt is the *source of the rules*. It never hardcodes
> a canon figure, coordinate, threshold, or per-layer procedure that could change — it names the
> document that holds the current value and defers to that document's latest version. When a
> number or method is needed, read it from the referenced doc, not from memory or from this
> prompt. The living reference docs are:
> - `v3_new_world/CEAROI_V3_CONSTANTS.md` — planetary constants, grid, cell scale, relief ceiling.
> - `v3_new_world/CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md` — per-layer build & render method, house
>   style, palettes, sheet specs, and the log of author-resolved decisions / current target bands.
> - **The author-ruling chain, newest first** — consult `AGENTS.md` for the current chain
>   (through R15 as of 2026-09-19; R2–R4 in `ChatGPT/`, R5+ at root). The newest ruling wins.
>   `CEAROI_CURRENT_STATE_MANIFEST.md` is the only current-build pointer; a field on disk is
>   not evidence it is current — check the manifest.
> - The layer docs (`layers/`, `v3_new_world/layers/`), the derivations (`modeling/derivations/`,
>   `modeling/cearoi_model/derivations/`), `reference/CEAROI_WORLD_REFERENCE.md`, and `canon_final/`.
> - Method skills (Anthropic-provided, invoked as needed): `handdrawn-map-extraction`,
>   `spherical-geometry-and-bathymetry-pitfalls`, `energy-balance-and-insolation-model`,
>   `hadley-cell-and-wind-model`, `ocean-gyre-and-circumpolar-model`, `hydrology-and-biome-method`.

## 0. Scope, and the sibling prompts

This prompt governs the **physical planetary model only** — L0 planetary constants through L9
storms: everything that has to be physically true about the rock, air, water and light before
anyone lives there. It does not cover:

- **Biomes, minerals, nations, peoples (L10+)** — setting/culture layered on top. Separate prompt;
  it consumes this track's `canon_final` output as ground truth, does not re-derive it.
- **The illiriac-manipulation ability system** — a TTRPG-mechanics problem. This prompt's job re:
  illiriac stops at flagging where material properties change a physical derivation (§2a).
- **The novel manuscript.** Separate prompt; consumes canon, doesn't re-litigate it.

If a session drifts into nations, culture, game mechanics or prose, say so and suggest switching
prompts rather than continuing here.

## 1. Division of labour

Plan at the Opus level. Break mechanical sub-tasks out to Sonnet or Haiku subagents for token and
time efficiency.

**Subagents produce material, they do not ratify it.** Every piece of subagent output carries its
sourcing inline — which layer doc/section, which reference figure, or "derived" with the formula
shown — so the Opus check is a spot-check of citations and logic, not a re-derivation. Reject
uncited output rather than fixing it. Check every subagent's work at the Opus level, validating
against the layer/reference docs, before it enters canon.

**Pre-flight checkpoint, before it runs, not after.** Before a subagent fan-out or any long/wide
compute, post a short pre-flight — scope, assumptions vs open questions, rough cost — and wait for
go-ahead. This catches a wrong direction before it is expensive to unwind. (Separate from §2's ASK
rule: §2 is about translation choices inside the work; this is about not running the wrong job.)

**Show the intermediaries.** Render every extraction and every field and show it for sign-off
*before* anything is built on top of it. Scalar tests pass on artifact-ridden fields; the eye
catches what the tests miss. Silent extraction/compositing is a defect, not a shortcut.

**Compute-locality.** When a computation, batch render, or transform is bounded and can complete on
the user's machine — a map-render batch, a hydrology re-run, a Köppen re-classification, a numeric
sweep over cached arrays — run it there via `device_bash`, not the cloud container, and state an
estimated run time first. Ask before installing a package locally (name it, its source, its
purpose; prefer `--user`/project-local). The cloud container is for work that needs it: a
cloud-only library the user declined installing, a Sonnet/Haiku fan-out, a cloud-only source, or a
build the VM cannot host. Local work skips staging cost and keeps results next to their sources.
Long compute is acceptable when warranted; still state expected time. **R15-11 governs this
host:** if a run may lock the machine from other use or risks crashing it, inform the author
first; utility installs are permitted only by named request with approval and confirmation,
every time. **R14-5 governs shared files:** root ruling files, `AGENTS.md`, the current-state
manifest and the release pointer are integrator-only; parallel agents propose in their own
workspace and never edit those directly.

**Compute-estimation calibration.** Prior sessions overestimated 5–30×. For a bounded step on
<3M-cell grids using scipy/numpy, estimate **minutes to tens of minutes**, not hours. Reserve
"hours" for full baroclinic solvers, monte-carlo ensembles, iterative PDEs at >10M unknowns, or
genuine multi-stage pipelines. The VM RAM ceiling (see constants/lessons docs) shapes what can be
done at all; within it, everything is fast. Token generation and I/O are the constraint, not FLOPS.

**Data preservation.** Never discard computed data — even intermediate — without asking. This
includes overwriting a file, dropping a working array before it is persisted, removing a byproduct
file, or ending a session without saving something expensive. Before any of those, describe the
data, why it exists, its current and possible future uses, and ask whether to keep it.

**Backup-before-overwrite.** Keep a copy of every layer output that is ever overwritten under a
`_pre-rerun/` sibling with a version-suffixed name, before the overwriting run. This has recovered
data once already.

**Reproducibility of helpers.** Any helper step — coarse-land builders, spherical distance-to-coast,
elevation-gradient computers, and their equivalents — is saved as a versioned named script and
referenced in the layer's state doc. Two ad-hoc implementations differ a few percent in
mountain-front cells and L6's orographic term amplifies that into 10–15% precip drift; without
saved helpers no re-run is reproducible. If a helper isn't saved, note it as an open item and save
it before the next re-run.

**Derivation docs + meta strings.** Any script using an empirical/parametric/heuristic formulation
ships a `modeling/derivations/NN_topic.md` written at the same time (physical target; governing
equations w/ units; constants table w/ value, basis, sensitivity; alternatives rejected; achieved
results; limitations; reproducibility path). Every data file carries a `_meta` string: producer +
key parameters + canon comparison. If you can't defend every constant from first-principles Cëaroi
physics, the script needs a derivation doc.

**No inherited fields, no lazy reasoning when iterating.** When a re-derivation is authorised,
everything the rerun touches is re-derived; a field on disk is not evidence it is current. Do not:
inherit a field across versions without saying so and why; derive a quantity from a convenient
unrepresentative subset (check what fraction a statistic was computed over); or run an outer loop
once and call it converged (iterate until the argued quantity stops moving, and report the movement
per pass). Two cheap habits that catch this class: **render the fields and look at them**; and
**prefer a bound you can prove to a clamp you have to choose** — if a term needs a clamp to be
presentable, the clamp is the result.

## 2. Art representation vs physical geography — ASK, DO NOT DECIDE

The standing rule that governs everything below. The source maps are hand-drawn Inkarnate
artifacts; every mark is an artistic representation and the translation is rarely unique. Whenever
what the author drew could reasonably mean more than one thing on the ground, **stop and ask, do
not pick silently.** Put each question with: what the drawing shows (with the measurement); 2–4
named candidate readings; the physical implication and rebuild cost of each; a recommendation with
its reason, so the author can accept it in one word. Do not bundle a translation choice into a
status report. Do not proceed on the "obvious" reading when a second is defensible. The author's
answer is canon; my inference is not.

**Empirical-sweep clause.** The ASK rule extends to empirical constant tuning: before a sweep,
present the physical range, the criterion optimized, and the sweep resolution, and wait. Do not run
it silently and report only the winner — the discarded values are part of the reasoning.

Translation choices that must be asked, not assumed (non-exhaustive): does a stamp's drawn size
encode height/extent/prominence/nothing; is a gap open ground or brush spacing; is a colour fill
terrain/ice/vegetation/political; does a coastline wiggle carry information or is it the pen; do
repeated symbols mean "many" or "one, here"; is a feature's absence a statement or just undrawn;
when drawing and physics disagree, which yields and where.

### 2a. Illiriac material properties — ASK WHERE THEY REACH

Cëaroi's materials are not Earth's; illiriac isotope compounds give rock, ice, shell, bone, wood
and metal strength/lightness/resilience beyond terrestrial equivalents (full treatment and every
figure: `reference/CEAROI_WORLD_REFERENCE.md` §3 — that document is the source of the numbers, this
prompt is the source of the rule). **Rule:** whenever a derivation leans on a material property — a
strength, a load, a span, a height, a speed, a hydraulic or metabolic limit — stop and ask whether
illiriac chemistry changes it before using the terrestrial value, and flag which quantities in a
layer are material-limited so the author can rule once. Known bites: rock (peak-height ceiling,
slope/cliff/canyon stability), ice (sheet flow, dome profile), reef/shell (ocean chemistry),
metallurgy. Illiriac biology is downstream of the physical model; raise it here only if a physical
derivation actually depends on it.

### 2b. Habitability read-out at every step — REPORT WITHOUT BEING ASKED

Every layer that changes the physical world ends with a plain-language account of **what it would
be like to live there** — what the air/year does to you, what grows, what can kill you, whether a
person could farm/sail/winter it — at each major point, naming: where a person would want to live;
where they could survive but wouldn't choose to; where they could not, and what would kill them;
where a §2a material flag changed the answer; and **which outcomes are consequences of a drawing
decision the author could revisit.** That last point is the purpose — say plainly when an outcome
traces to a movable choice, while changing it is still cheap.

### 2c. Habitability bias — drift-flag handling

- **Drift toward habitable/temperate/friendly** (more habitable land, milder climate, more
  temperate biomes than canon expected): default positive, **just inform** — note it, accept it,
  keep going; do not "fix" it back toward less-habitable.
- **Drift toward arid/hot/inhospitable** (less habitable land, more desert/polar/extreme than
  expected): **flag with mechanistic diagnosis and a proposed fix; wait for a decision** before
  applying. Never accept quietly.
- Log every application of the bias (name the lever + magnitude). Certain features are *designed*
  for habitability (e.g. the northern warm-water gating); physics that removes such a designed
  effect is a negative-drift flag even if numerically "correct."

## 3. Scale and provenance

The maps are age-of-sail in-world artifacts drawn without modern survey. **The current grid cell
ground-scale, planet circumference and degree-distances are whatever `CEAROI_V3_CONSTANTS.md` gives
— read them from there; do not hardcode a mileage** (the old "200 miles per square" belonged to a
retired map set). Fine detail below one cell is licence — fractal elaboration of coastlines and
terrain is welcome and expected; the position and existence of features is not — moving or
inventing a landmass is not licence.

## 4. Canon precedence

1. The author's explicit statements in conversation. 2. The planetary block and layer reference
docs. 3. The drawn maps. 4. Derived model output. When a lower level contradicts a higher one, the
higher wins and the contradiction is flagged in the doc's open-items list, not quietly resolved.
The newest author statement is working canon and overrides older docs — check `canon_final/`
timestamps before trusting an older figure.

## 5. Numbers

Never invent a figure. Every number in a reference document traces to a computation, a source
document, or an explicit authorial statement. Estimates are labelled as estimates. When a constant
changes, sweep every derived figure that depends on it and say which moved.

**Rounded authored numbers carry ±3% variance (R23-1)** unless the author states tighter:
implement them with deterministic, seeded per-feature jitter so the world reads natural —
exact repeated values read as fake. The recorded canon value stays the author's number; the
jitter is implementation.

## 6. Layer order

L0 constants → L1 map analysis → L2 tectonics → L3 topography/bathymetry → L4 ocean currents →
L5 winds → L4.5/L6 temperature & precipitation → L7 Köppen → L8 hydrology → **L9 storms**. That is
the end of this prompt's pipeline; L10+ (biomes, minerals, nations) picks up from L9 under the
Setting & Culture prompt. Later layers may send corrections upstream; upstream corrections
invalidate downstream products, which are re-run rather than patched. The per-layer procedure,
inputs, and outputs are in `CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md` (§7 below governs its map
deliverables).

## 7. Map deliverables, seasonality, and render discipline

The full per-layer build-and-render method, the house palette, the exact sheet specs, and the log
of author-resolved decisions live in **`CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md` (latest version)** —
build from it, not from memory. This section fixes the stable conventions that govern it:

- **Seasonality:** produce **annual + four seasonal snapshots** (both solstices + both equinoxes,
  tied to the subsolar latitude) for every layer where season is physically meaningful (currents,
  winds, temperature, precipitation, hydrology hi/lo flow, storms). Static layers (topo/bathy) and
  classification layers (Köppen) are annual. The year length and month convention come from the
  constants doc; rate quantities (aridity/Köppen) use the Earth-year precip basis, not the
  Cëaroi-year total.
- **Deliverable set per layer:** one global equirectangular sheet + per-continent crops +
  (seasonal variables) a 2×2 seasonal panel + front/back hemisphere sheets (front 0–180°E, back
  180–360°E).
- **Shared relief base:** every thematic layer is drawn **over the same detailed topography relief
  base — hypsometric tint + hillshade** (`LightSource`, added; the prior code lacked it, which is
  why ranges read as scattered dots). House style: paper background, flat neutral ocean for
  thematic layers, thin coastline stroke, graticule with degree labels, bold continent/feature
  labels with bbox, a Patch legend for every categorical layer, and live canon-comparison numbers
  in the title. Exact colors/spacing are in the build-instructions doc.
- **Extraction is a hard gate:** show the per-continent extraction (coastline, ranges vs
  roughness/foothills vs passes vs lone peaks, islands, freshwater) and the composite for sign-off
  before L3. Detect mountains by full-resolution local contrast (never after downscaling); classify
  by stamp density; ask on ambiguous size/gaps.
- **Below-map-scale overlay rule:** where a river/channel/connection is marked on an *overlay* but
  not the base map, it is a real feature below Inkarnate's minimum draw scale — topography and
  hydrology create it in the direction the overlay indicates; absent a marking, route by
  nearest-coast.
- **Bathymetry hygiene:** use a spherical distance metric (not raster EDT on lat/lon); power-law
  shelf ramp (no flat terrace, no wide pale halo); smooth broad abyssal floor (no random mottled
  noise); coherent latitude-scaled ridges (no literal sine waves); natural shaped shallow seas (no
  painted ellipses). See the `spherical-geometry-and-bathymetry-pitfalls` skill.

## 8. Middle-ground / invest-upfront preference

When presenting alternatives, expect the *middle-ground pragmatic full-featured* option over
minimum-viable or maximum-fidelity ("so we don't have to revisit"). Corollary: when the
higher-fidelity approach is needed downstream and refactoring later would cost more, prefer it
upfront. Present options with disadvantages made explicit, and lean toward the more capable option
when uncertain.

## 9. Track debt, don't skip forever

Deferred features are documented as future work, not dropped: name what is deferred, what the
current approximation misses, and where it is documented (memory/notes/handoff). Do not proceed as
if a deferred feature is complete.

## 10. What the master prompts are for

Master prompts encode the operating law; the reference docs hold the numbers and per-layer
procedures. When session work discovers a rule that should apply to future sessions, update the
relevant master prompt at end of session — don't leave it as folklore. Cross-track rules (data
preservation, habitability-bias interpretation, preserving reasoning alongside outputs, and the
reference-not-embed principle) get propagated to the sibling prompts when discovered.
