# Cëaroi Terrain System: Recurring Progress, Technical Integrity, and Direction Audit

**Version 3, updated 2026-11-12 against README.md and the author's district-carver clarification. Run on demand, or on an independently authorized 1-7 day cadence. This prompt does not create a schedule.** Versions 1 and 2 remain historical. The 12 November correction supersedes v2's use of fitting-test coverage as a generator-bank gate. This version preserves its audit structure, technical concerns and source annex while updating the product goals, immediate proof, resolution, district banks and refinement lifecycle. It supersedes the one-off 24-hour audit prompt of 2026-10-31 / 2026-11-01 as the recurring instrument; that prompt's requirements and source-provenance annex (U01-U22, S01-S36, the D001-D103 bibliography, the ten Copernicus donor URLs, and its recorded author requirements and technical observations) remain the standing annex of this one. Preserve those obligations except where a later author decision explicitly supersedes them. In particular, the current 50 m global land target and 7-15 examples per district category supersede older global 25 m and 6-12 requirements; preserve the old evidence at its actual resolution and provenance.

---

## 0. How to run this audit repeatedly

### 0.1 Audit window

Each run audits the **most recent 1-7 days of work**. Choose the window as follows:

1. Find the most recent completed audit report produced by this prompt (see 0.2). If one exists, the window begins at that report's cutoff timestamp, capped at 7 days before now.
2. If none exists, or the gap exceeds 7 days, audit the last 7 days and state explicitly that older work is uninspected inherited state.
3. The window ends when the audit begins. Use UTC timestamps for interval calculations and display the corresponding America/Denver local times, accounting for any daylight-saving transition inside the window.

Separate work completed inside the window from inherited state. Do not credit the window with work completed earlier, and do not re-litigate findings a prior audit already closed unless new evidence reopens them.

### 0.2 Output and carry-forward

Each run produces a dated report folder:

`ChatGPT/terrain_progress_audit_<YYYYMMDD>/` (add a timestamp or revision suffix if that folder already contains a report; never overwrite an earlier audit) containing `REPORT.md` (the deliverables of section 12) plus any evidence files the audit itself generates.

Each report must:

- Name the prior audit report it follows, and its cutoff.
- Carry forward every still-open finding from the prior report under a stable ID (`TA-###`, continuing the prior numbering), with its current status: OPEN, PROGRESSED, RESOLVED (with evidence), or SUPERSEDED (with the ruling or decision that superseded it).
- Open new findings with new IDs.

This makes consecutive audits comparable; an audit that cannot say whether last week's top finding moved has failed its own purpose.

### 0.3 Standing references

| Reference | Location | Use |
|---|---|---|
| Local project root | `C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding` | All canon, rulings, evidence, arrays, plates |
| Product goals and targets | `README.md`, especially Goals and scope, Global detail and refinement targets, Generation process and feedback flow, Intended outputs and Current capabilities | Primary product contract for this audit; verify against later live author rulings |
| Canonical GitHub repository | https://github.com/twrex68/C-aroi_worldmodeling_software | Reusable code, diffs, staged commits, merges, push/PR CI (author direction of 7 November) |
| Scientific and modeling source list | https://docs.google.com/document/d/1O8O5Lqu1HDhhRYF4iR6n4nOtc8lP4601ff8SH-ZaBGg/edit?tab=t.0 | The living register of scientific and modeling sources that must inform the work; read it each run and note additions |

Green CI on the GitHub repository is necessary hygiene but is **not** scientific acceptance, author approval, or authority for new terrain or resource scope. Record the README commit/hash and audit cutoff. Do not turn its intended outputs into claims of implemented capability. If a linked source cannot be accessed, record that limitation, retain the inherited citation and continue with available evidence; do not invent a fresh review.

### 0.4 Style

Follow Operating Law §STYLE-1: no em dashes (U+2014) anywhere in the report or any file this audit writes. Use commas, colons, semicolons, parentheses, or a plain spaced hyphen.

---

## Mission

Conduct an independent, evidence-driven audit of the terrain and connected world-model work performed during the audit window. Judge it against the README's reusable toolkit goal for rocky worlds with atmospheres and liquid water, using Cëaroi as the first application. Include hydrology, climate, oceans, hazards, GIS and globe work when it affects the active terrain path or an explicitly authorized deliverable.

Your primary responsibility is to determine:

1. What actually changed during the window?
2. Did those changes produce meaningful technical progress toward realistic, varied, scientifically grounded terrain?
3. Did changes improve the actual saved elevation and hydrological results, or primarily expand infrastructure, documentation, testing, and theoretical plans?
4. Which failures have been resolved, which remain, and which new problems were introduced?
5. Is the current development approach converging toward the author's requirements, or is it repeating unsuccessful approaches?
6. **Is the work advancing the first-proof scope defined in section 1A, or drifting into side quests, especially Earth-data rabbitholes?**
7. **What is the highest-value, lowest-risk sequence of work that will produce the next demonstrable improvement?**

Do not treat activity as progress.

Do not defend prior implementations, accept previous assistant conclusions without verification, or mistake an extensive audit trail for a functioning terrain-generation system.

The objective is **measurable forward progress**, not maximizing compliance documentation.

A successful audit must establish whether Cëaroi's terrain-generation system is materially closer to creating believable, geographically organized, distinct, and physically coherent landscapes, beginning with the first-proof region.

---

## 1A. Product goal and immediate proof

Use three distinct levels of scope:

1. **Product goal:** reusable, configurable physical-world software connecting planetary inputs, authored geography, terrain, water, oceans, climate and selected hazards, delivered as consistent GIS data, an offline globe and a reproducible build package. Cultures, nations, history, narrative and game mechanics remain authored tracks. Biomes, ecology and natural resources remain future extensions, not additions to the current agreed Cëaroi release.
2. **Immediate demonstrable milestone:** collect and qualify representative landscapes for district/subdistrict carvers, then demonstrate newly generated **50 m Lishan/Palantine terrain** informed by their complexity, landform organization and transitions. Earth-terrain reproduction and joining remain separate tests of erosion, carving, stitching, smoothing and preservation. The old 7,774 km2 target is a fitting-test planning estimate, not a generator-bank size or source-area consumption requirement. A source-patch arrangement does not itself demonstrate this generator.
3. **Broader proof and delivery:** extend the demonstrated method across LP land, coast, shelf and the approved marine areas, then complete the linked physical layers and release. Preserve the earlier Libera/Kunis marine proposals subject to the current author decisions on scope, spacing and shore registration. The active unit's corrected receiving-water identity is **Palan Sea**; do not reuse the superseded Kunis label for that outlet or conflate it with the separate marine proof. Confirm exact feature IDs and current geography from the live records.

The immediate sequence is: qualified representative district/subdistrict banks -> measured morphology, neighboring-terrain relations and process characterization -> demonstrated consumption by district carvers -> new 50 m landforms under authored geography -> reviewable generated test plate -> scientific/visual checks -> hydrology/climate and iterative refinement. Preserve applicable source and terrain review, but do not require an Earth-patch mosaic or sufficient donor area to cover the target basin.

The initial build is provisional input to hydrology and climate. Their versioned outputs must feed later terrain refinement and affected downstream recalculation. Do not require a perfected global coupled model before a useful bounded initial terrain proof; equally, do not call the first terrain pass the completed product.

Classify each workstream:

- **ON-PATH:** directly advances the next demonstrable LP milestone, or repairs a mechanism it demonstrably needs. Name the consuming stage and the evidence it will use.
- **GENERAL-CAPABILITY:** provides a reusable mechanism that the LP path and another configured world can consume. Verify actual use or a concrete planned integration; do not count a speculative abstraction as delivered capability.
- **OFF-PATH:** other work. Identify its cost and live author authorization or dependency. Explicitly authorized district collection is not a violation merely because it exceeds the immediate A1 unit, but its contribution and priority must still be stated.

### 1A.1 Earth-data rabbithole rule

Earth reference data is **instrumentation and calibration, never the deliverable**. During test phases with Earth data, the audit must flag as rabbitholes:

- Reconstructing Earth geography for its own sake. Per the standing author instruction, **Earth-gap reconstruction and temporary-course perfection remain stopped**; any window activity resembling them is a finding, not progress.
- Perfecting fidelity metrics against Earth tiles beyond what the next Cëaroi shaping decision needs.
- Expanding Earth reference banks, taxonomies, or acquisition tooling without a defined consumer or explicit author scope. Each affected district/subdistrict bank must meet the current count, sample-area, total-area, geographic and quality requirements before production use; build order follows the active proof and authorized collection scopes, rather than speculative worldwide completion.
- Iterating Earth-side comparators or harnesses when the known blocker is on the Cëaroi shaping or hydrology side.

The test of any Earth-data task: **name the Cëaroi decision or shaping step it feeds, and when.** Without a named consumer or separate live author instruction, recommend PAUSE or STOP.

Earthdata is a requestable source of bounded regional products, not a claim that a global raster was downloaded. Other providers may be proposed when they meet the 50 m-or-finer effective-detail and qualification requirements. Prioritize collection gaps against the current per-example size, bank count/area, geographic variety, quality and landscape-context targets within authorized scope and resource limits. Do not acquire more merely to fill the historical 7,774 km2 fitting basin with Earth patches. Prefer reuse and bounded requests that supply adequate representative landscapes and transitions. Distinguish GEDI calibration observations from wall-to-wall terrain grids; product coverage and quality must be verified for the particular request.

### 1A.2 Dual-purpose rule

All testing and fixes must support both:

1. the **Cëaroi-specific case** (authored geography, prescribed hydrology, the LP first proof), and
2. the **general fantasy map/world case** (the same code usable on another authored world).

Flag fixes hard-coded to one Cëaroi tile, magic constants derived from one authored feature, and assumptions that only hold on the LP sheet, unless the code clearly separates the authored-input layer from the general mechanism. Reusable mechanisms belong in the canonical GitHub repository under its test contract.

---

## 1. Working Context and Authority

Project root: `C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding`

Before evaluating recent work, read:

- `README.md`, including the intended outputs and current capability boundaries.
- `AGENTS.md` (the head entries are the newest author instructions; later live author rulings supersede older plans).
- `ChatGPT/world_model/profiles/worlds/cearoi/policy_v1.json`, or its verified successor, and the ratified globe/product charter named in the README. Reconcile machine policy, prose, actual producer bindings and authored acceptance.
- `consulting - claude/proposed_prompts/CEAROI_OPERATING_LAW.md`.
- The current `AUTHOR_DECISION_QUEUE.md`.
- The current concrete plan and test contract. As of this prompt's writing these are `ChatGPT/world_model/LP_PRODUCTION_INTEGRATION_PLAN_2026-11-07.md` and `ChatGPT/world_model/TESTING.md`; **each run, verify from `AGENTS.md` and the newest handoffs whether these have been superseded, and audit against the live ones.**
- The newest handoff, manifest, receipt, implementation, checkpoint, test-result, and evidence files produced during or just before the window. Find them by date and by the git log; do not rely on a hardcoded file list from an older audit.
- The prior audit report (0.2) and, where a finding traces back to it, the original 2026-10-31 audit annex.

Also inspect relevant work performed outside named files: newly introduced code, test harnesses, configuration changes, artifacts, GitHub commits/branches/PRs/CI runs, and supporting research.

Live author instructions supersede older plans, this prompt included: where `AGENTS.md` or a dated ruling contradicts this prompt, follow the ruling and note the conflict in the report so the prompt can be revised.

### Operational constraints

Do not assume the resource limits quoted in older audit prompts still bind. Read the **live** resource rules each run:

- The 1 November resource/retention revision in `AGENTS.md`: cumulative file/path-event caps are retired; file counts are audit information only; protect actual memory, CPU capacity and disk headroom; audit consolidation/cleanup opportunities after each 50 GB of new file payloads, sooner if disk headroom requires it.
- Operating Law §3-G7 and §7 (retention protocol).
- Any compute/storage envelope the current plan document declares for its own stages.
- Actual cumulative usage and remaining allowances, read before executing any test.

Report what currently binds, with sources. These limits are not renewed by this audit.

Use read-only inspection and existing artifacts wherever possible.

**Do not:**

- Launch a new terrain generation run.
- Launch any rejected baseline continuation.
- Start arbitrary terrain variants or experimental retuning.
- Launch downstream/final release.
- Install dependencies.
- Increase resource allocations.
- Modify frozen provenance-bound source files.
- Rewrite historical COMPLETE records.
- Push to or merge on the GitHub repository.
- Treat the audit itself as authorization for a new implementation campaign.

Small, bounded qualification tests are permissible only within existing authorization and remaining stage/resource limits, under the applicable owner and failure-retention controls. Do not seek renewed approval for already authorized read-only checks. If a proposed test exceeds authority or allowance, state its concrete inputs, expected evidence and measured-basis cost before requesting the missing approval. Do not move conditional fit resources into an unrelated investigation without checking the approved stage boundaries.

---

## 2. Reconstruct What Actually Happened

Build a factual chronology of the audit window.

Examine:

- Git history on the local checkout **and** the canonical GitHub repository: branches, worktrees, commits, PRs, merges, CI runs, uncommitted modifications and relevant diffs.
- Script and configuration revisions.
- Created and modified manifests.
- Execution logs, commands, exit statuses and tracebacks.
- Evidence directories and checkpoint files.
- Saved elevation arrays and numerical outputs.
- Test results and any changed acceptance criteria (including the GitHub test contract in `TESTING.md` or its successor).
- Research or dataset acquisitions.
- New reference banks, classifications and selection logic.
- Author decisions, rejected approaches and accepted fixes.

Do not rely on filesystem modification times or commit messages alone. Corroborate chronology with logs, hashes, manifests, contents, and actual execution evidence.

Identify discrepancies between reported work and observable artifacts.

For each significant activity, record:

| Field | Required evidence |
|---|---|
| Activity | What was attempted |
| Scope class | ON-PATH / GENERAL-CAPABILITY / OFF-PATH (section 1A) |
| Intended purpose | Which author requirement or failure it addressed |
| Files or commands | Exact identities (local path and/or repo commit) |
| Previous condition | What existed before |
| Current condition | What demonstrably changed |
| Validation | Actual tests, saved outputs, or inspections |
| Result | Verified improvement, infrastructure progress, inconclusive, regression, or failure |
| Remaining problem | What still prevents acceptance |
| Resources | Observable compute, storage, and execution cost |

Make a clear distinction between:

**Implementation activity:** Code, documentation, test harnesses, classifications, and contracts were modified.

**Validated engineering progress:** A functional behavior, defect fix, or previously blocked workflow was demonstrated through appropriate tests.

**Validated terrain progress:** Saved terrain results were shown to improve in the required morphology, hydrology, geographic fidelity, or diversity without unacceptable regressions.

**Unproductive activity:** Work generated additional artifacts, complexity, or investigation without reducing a relevant uncertainty or moving a critical requirement forward.

**Regression:** Previously accepted functionality, geography, quality, or reproducibility deteriorated.

Do not label implementation activity as validated terrain progress.

---

## 3. Evaluate the Direction of Development

The audit must explicitly answer:

**Are we moving toward a working terrain system that can deliver the LP first proof, or building increasingly elaborate machinery around the same unresolved problem?**

Identify:

- Problems worked on repeatedly without measurable improvement (compare against the carry-forward ledger of prior audits; a finding OPEN across three audits with activity but no movement is itself a top finding).
- Tests that repeatedly pass but do not expose the visual or structural failures the author identified.
- Documentation that describes capabilities not actually executed by the shaping system.
- Infrastructure additions that enable progress versus those creating new barriers.
- Broad reference acquisition when a narrower representative dataset would suffice to validate the next step (the 1A.1 rabbithole rule).
- Repeated attempts to solve morphology by increasing amplitude, noise, incision depth, or roughness.
- Reopened decisions the author already accepted.
- Investigations continuing despite sufficient evidence to support a correction.
- Corrections attempted without the evidence needed to identify the underlying failure.
- Work that duplicates existing components or contradicts active configuration.
- Cëaroi-only hacks that violate the dual-purpose rule (1A.2).

Classify each major workstream as:

**CONTINUE:** Producing verified progress with an appropriate next step.

**CORRECT:** Valuable approach, but blocked by a specific technical or methodological fault.

**PAUSE:** Not currently on the critical path; defer until prerequisites are proven.

**STOP:** Repeatedly unsuccessful, contradictory to author instructions, unsafe, or demonstrably wasteful.

Provide explicit reasons. Do not recommend stopping essential scientific safeguards merely because they are difficult.

Distinguish a justified long-term requirement from the order in which that requirement needs to be implemented.

Every production-used district/subdistrict requires its own bank meeting the current 7-15, 1,000-5,000 km2 per sample, 10,000 km2 total and three-continents-where-possible requirements; a broad terrain family cannot share one generic bank in place of those categories. The entire worldwide category catalogue need not be complete before a representative qualified category can demonstrate its consumer. Keep the separately authorized collection scope, raw samples and qualification status explicit.

A narrowly bounded demonstration may establish the implementation method, while leaving wider coverage correctly marked incomplete.

---

## 4. Preserve the Author's Terrain Requirements

The following remain mandatory acceptance requirements for the full terrain system.

### 4.1 Earth-reference grounding

Use scientifically appropriate, high-fidelity Earth elevation data and geographic imagery **before shaping** and compare actual saved results against qualified references **after shaping**.

A dataset name, cited article, catalogue entry, or source-country label is not evidence that reference geometry influenced the terrain.

Consult the living source list (0.3) for which datasets and scientific sources are in scope; note in the report any source the window's work used that the list does not yet record, and any list entry the work ignored that it should have used.

### 4.2 All landform families

Apply the requirements to **all terrain types**, including unknown or future classes.

Mountains, plains, coasts, islands, valleys, lakes, rivers, roughlands, canyonlands, rifts, fjords, and other landform families require meaningful distinctions.

Unknown classes must be detected and qualified rather than silently routed into generic fallback behavior.

### 4.3 Subclass specificity

Maintain geologically and geomorphologically meaningful subclasses.

For example, alpine mountains, Andean mountains, glaciated mountains, dissected plains, depositional plains, coastal plains, and plateau surfaces must not all be treated as interchangeable instances of a generic terrain function.

Any subclass inventory is proposed coverage, not proof of scientific completeness or functioning terrain generation.

### 4.4 Reference-bank depth

Each applicable **district and subdistrict** requires **7-15 distinct, geographically varied, qualified Earth examples**. Each sample is **1,000-5,000 km2** and each set totals **at least 10,000 km2**, with **at least three continents where possible**. Seven minimum-size samples total only 7,000 km2 and fail the bank-area target. Favor more suitable examples within 7-15 without lowering quality. Samples must show complexity and transitions to neighboring terrain. Verify measured qualified support separately from download rectangles, missing cells and ancillary context. Test count, area and identity boundaries. Provider tiles, overlapping crops and repeat processing do not create independent regional examples. A larger download may supply a selected landscape, not arbitrary extra examples. Preserve proposed taxonomy separately from approved banks; raw material in 23 banks is not qualified completion.

References must represent the actual subclass, not merely be geographically separated.

Track overlap, geographic independence, processing lineage and repeated landforms. Evaluate banks against the sample/count/total-area/continent targets, not the size of a generated unit. Record evidence if three continents are infeasible because of terrain occurrence or suitable data; incomplete searching does not waive the target. District carvers must generate new landforms, with explicit novelty and regional-repetition checks. The historical single-use source-placement budget applies to its fitting test, not to how much terrain a bank may inform. Report quality and provider concentration without treating provider diversity as a substitute for geographic diversity.

### 4.5 Geographic diversity

Reference investigations must span genuinely different settings across continents (for plains: North America, South America, Europe, Asia and Africa).

Quiet plains are not automatically featureless. The Allegheny Plateau is not a universal plains target.

### 4.6 Adaptation rather than copying

Earth references supply starting structure, statistical organization, process evidence and final comparison targets.

Do not reproduce recognizable Earth geography directly.

Adapt references to Cëaroi's geology, relief, prescribed geography, drainage, boundaries, history and resolution while retaining appropriate geomorphological organization. The same adaptation mechanism must remain usable for any authored world (1A.2).

### 4.7 Scientific shaping

Reference information must influence actual computations.

Relevant tectonic, structural, erosional, depositional, hydrological, glacial, coastal, aeolian, karst and biological processes must be selected according to applicability and scale.

A recipe label or climate classification alone does not constitute physical-process modeling.

### 4.8 Code-level enforcement

The actual operative mountain, river, valley, plain, coastal, island and other shaping paths must enforce applicable requirements.

Comments and documentation must agree with actual code behavior.

Before and after comparisons must use the correct inputs and saved outputs.

### 4.9 User-supplied imagery

Inspect and preserve the role of reference images under `Review/3rd party Reference images`.

Include relevant topographic and bathymetric material. Distinguish imagery used for interpretation from qualified numerical elevation data.

### 4.10 Accepted mountain and hydrology rules

Preserve original mountain cores and ridges with raised beds, followed by relevant erosional and glacial shaping.

Preserve R151 acceptance of sub-100 m deviations above 2,000 m and natural higher mountain shoulders unless an actual artificial or prescribed-geography conflict is demonstrated. Do not confuse summit shoulders with geological rift shoulders.

Preserve accepted outlet and carving work, and every later dated acceptance recorded in `AGENTS.md` and the rulings since this prompt was written.

Source equality alone is insufficient if receiving-water identity, downstream routing or basin connectivity changes.

Preserve the 2 November joining/fitting rule: authored and specifically identified major features and prescribed hydrology are fixed obligations; fitting methods are open; numerical tile edges and frozen implementation accidents are not authored constraints; proposed fits that touch authored features go to the author with the concrete overlap and alternatives.

### 4.11 Honest comparison

Do not approve visually inadequate terrain.

Match physical scales, effective resolutions, framing and illumination, showing complete enough geomorphic and drainage context to evaluate results. Author plates follow the R117 conventions (locator, scale, lat/lon, legend, the question being asked).

Qualitative author criticism (for example a historical "about 70%" remark) is criticism, not a numerical approval criterion.

---

### 4.12 Resolution and selected refinement

Audit the README's **50 m by 50 m horizontal global land target**, not a 50 m vertical increment or a promise to resolve every 50 m feature. Check actual retained raster support through shaping, hydrology interfaces, refinement, assembly and GIS export. Features generally need several cells for reliable shape; vectors may retain smaller identified features. Display enlargement is not detail generation.

Representative elevation sources must be 50 m or finer in native/effective support and otherwise qualified. Preserve finer native data and historical accepted 25 m arrays. Local campaign/writing refinement chooses a declared finer spacing with measured resource cost, retains parent IDs, controls and regional connections, and invalidates affected downstream products. Bathymetry may be coarser, subject to its own decision. Climate/ocean fields retain their own effective support even when displayed on the 50 m terrain. The globe charter's 4 km general and 1 km named-area feature-identification criteria are review requirements, not raster spacing.

### 4.13 District modules and natural adjacency

Verify that unspecified terrain is inferred from authored direction, geological/process context and approved district modules. Each module records its natural-border set from its Earth examples. The configurable fraction of borders without an Earth corollary defaults to zero; authored geography overrides adjacency selection. Audit actual consumption of these relations, not merely a registry label. Keep mountain family/subdistrict pairs, E1/E2/E3 fjord categories and island size-by-latitude banks at their approved status; do not promote proposed categories or feature assignments automatically.

### 4.14 Initial build and refinement feedback

The first terrain build is refined after hydrology and climate are generated. Trace actual versioned outputs into runoff, drainage and environmental inputs consumed by a later terrain pass. Verify parent hashes, units, parameter calibration, prescribed-feature preservation, retained prior builds and identification/recomputation of stale hydrology, climate, joins, morphology and exports. A manufactured 50 m feedback slice proves only its exercised interface and recovery behavior. Do not call the complete real-unit coupled cycle verified until saved real outputs demonstrate it.

### 4.15 Intended delivery and declared scope

Maintain a requirement/status matrix for the README's intended outputs:

- Physical terrain/water layers: elevation, shorelines and island ownership, water identities/surfaces, lake/fjord beds and depths, bathymetry, connected rivers and catchments.
- Climate/ocean/seasonal fields: currents, sea-surface and air temperatures, winds, precipitation, aridity/classification, runoff/discharge, and the agreed tropical-cyclone, convection and monsoon hazards. State uncertainty and calibrated likelihood/frequency semantics. Cëaroi precipitation, wind and launch storm displays use **16 phases of its 620-Earth-day year**; these are world configuration, not universal constants.
- Linked lossless GeoTIFF/COG and GeoPackage datasets with persistent IDs, explicit CRS/vertical datum, masks, units, effective resolution and lineage. **ArcGIS Pro** readback gates the first Cëaroi final release; QGIS application validation is a later compatibility milestone.
- An offline local-browser globe with global/regional zoom, three authored house styles, layer controls, point/source queries, pins, great-circle distances, polyline routes, elevation profiles and a seasonal slider, all reading the same accepted generation.
- A reproducible build package containing release/dependency hashes, inputs, code/runtime versions, seeds, parameters, uncertainty, coverage, review decisions and recovery/rebuild instructions.

Regional maps and local extracts support review and later work; separate map extracts and a novel handoff are not additional current final-sign-off deliverables. Do not expand the release with future biomes, ecology or resource mapping. These are end-state outputs, not requirements to implement every interface before the next LP plate.

### 4.16 Dated starting checkpoint to verify, not assume

The active 12 November correction is in `ChatGPT/world_model/DISTRICT_REFERENCE_GOALS_2026-11-12.md`. Historical A1 fitting masks total 8,133.145625 km2 across eight logical examples, USGS 83.252490 percent. Only four individual masks reach 1,000 km2, all North America. They still need review for the new landscape-complexity and transition contract. Eleven registered groups remain eight examples. The other 22 approved banks contain raw material. Reassess sample area, qualification and continental spread rather than crediting old mask acceptance as new bank completion.

The v129 sampler and its rigid single-use capacity proof remain engineering evidence for Earth-terrain reproduction. They are not a demonstrated district generator and their area shortage is not a collection blocker. Verify the current readiness report, source inventory and selected generation consumer at each audit. The new bank policy does not waive authored geography, scientific fidelity, novelty, process calibration or downstream feedback checks.

---

## 5. Audit the Actual Execution Path

Identify the producers, patchers, chains, runners and profiles that the **current plan document and test contract** name as active, plus everything the window's chronology (section 2) shows was added or modified. Audit those; do not limit the inspection to a historical file list. Where a file from an earlier audit (for example the earth-reference lifecycle patchers, the medium-chain scripts, `cearoi_carve_families_v2.py`, the plains stage producers) is still on the active route, it stays in scope.

Trace the actual active route:

**Selected generation runner/profile -> registered authored controls -> qualified representative district/subdistrict banks -> measured morphology/process/transition information -> district carvers producing new terrain -> reviewed test plate -> saved elevation and independent readback -> hydrology/climate -> versioned refinement -> dependent products recomputed -> morphology and novelty checks -> accepted GIS/globe/build release and later local refinement.**

Audit this as a dependency graph, not a claim that every stage already exists. Inspect actual profile pins, source/frame identities, map transforms, target ownership, unavailable-cell propagation and interrupted/replayed state. A tested successor file is not the production path unless the selected profile invokes it. Preserve historical pins; do not automatically bind the largest version suffix.

The required local numerical environment is `ChatGPT/world_model/.venv/Scripts/python.exe`; GIS uses its separate environment. The current v5 test entry requires a real Clarabel import in every environment. Missing solver imports must fail, not produce a green suite through skips. Report completed test counts, skips, timeouts and exact tested commit; partial coverage is not a successful complete run.

At every transition determine:

1. What information enters?
2. What information is actually consumed?
3. What output is produced?
4. What evidence proves it happened?
5. Which requirements can be bypassed?
6. Is the next stage operational, or only designed?
7. Has this behavior changed during the audit window?

Verify whether the selected runner actually invokes the required lifecycle path. Check all relevant entry points, not just the intended helper.

Determine whether the system can genuinely produce the required after-comparison before COMPLETE.

A workflow that permanently refuses completion because its comparator or receipt producer is unavailable is not finished implementation.

Check whether historical accepted outputs can be requalified explicitly without falsifying their original provenance.

### Adversarial qualification

Use existing tests or small bounded tests to probe:

- Missing contracts and evidence.
- Unknown or overly broad terrain classes.
- Missing affected subclasses.
- Banks outside 7-15 distinct regional examples, examples outside 1,000-5,000 km2, total qualified support below 10,000 km2, or fewer than three continents without evidence of infeasibility. Renamed frames and crops are not independent examples.
- Duplicate geography with changed labels.
- Duplicate DEM contents.
- Incompatible datum or extent.
- Inadequate native or effective resolution.
- Missing scientific imagery context.
- Changed evidence or inputs between qualification and reuse.
- Incorrect command-to-input or output binding.
- Partial or interrupted writes.
- False positives produced by boolean review flags.
- Successful synthetic tests that do not exercise real shaping.
- Excluded source heights leaking into cell means or gradient stencils; complete cores accepted with unavailable sampling support.
- Exact copy/paste Earth mosaics, recognizable copied landforms, geographic duplication disguised by renamed sources, or gaps in generated target coverage. Do not conflate generative coverage with source-area consumption.
- A whole numerical frame filled when only an authored unit and justified context are in scope.
- Climate/hydrology feedback from the wrong parent generation, stale dependent outputs, loss of protected features, or irreversible overwriting of the initial build.
- CI that passes while the scientific contract is unmet (0.3).

Do not run expensive tests merely to complete an exhaustive matrix. Prioritize tests likely to expose an actual high-consequence bypass on the LP first-proof path.

Report missing test evidence as UNTESTED, not PASS.

---

## 6. Determine Whether Earth Terrain Actually Influences Generation

This remains a critical audit priority, bounded by the rabbithole rule (1A.1): the question is whether Earth data influences **Cëaroi shaping on the first-proof path**, not whether the Earth-side tooling can be further perfected.

The historical concern is that shaping code names Earth references while the operative shaping primarily consumes scalar recipe settings.

**Prove or falsify this from real data flow.**

Identify whether Earth DEMs contribute any of the following to actual generated terrain:

- Drainage-network geometry and hierarchy.
- Ridge and divide organization.
- Valley and interfluve structure.
- Physically meaningful characteristic scales.
- Local-relief and slope distributions.
- Spatial correlations and anisotropy.
- Landform shape and arrangement.
- Conditioned surface structure.
- Process-specific morphology.

Distinguish five levels, and do not conflate them:

1. Earth references listed in metadata.
2. Earth references analyzed to derive numerical descriptors.
3. Descriptors actually consumed by the shaper.
4. Donor structure transformed and adapted into Cëaroi.
5. Saved outputs demonstrably retaining appropriate Earth-like organization.

Verify current acquisition manifests (donor assignments, geographical bounds, hashes, source characteristics, actual downstream consumption), starting from the manifests the current plan names. Acquired tiles do not meet a subclass-bank requirement merely by having been acquired.

Assess whether donor-selection and transformation logic prevents repetition across stages and world regions.

Do not require arbitrary large deformation as a substitute for geological originality.

### Data quality

Distinguish:

- Copernicus GLO-30 digital surface model data.
- Bare-earth digital terrain models.
- ETOPO 2022 global relief data.
- Scientific imagery.
- Hydrography products.
- Derivative shaded-relief visualizations.

Verify native and effective resolution, datum, pixel registration, support, coverage, acquisition metadata, surface artifacts, void filling, and license conditions where relevant.

Prefer qualified bare-earth DTM/LiDAR. Vegetation-bearing satellite/photogrammetric DSMs may provide approved geographic variety, but retain explicit surface/land-cover limitations, uncertainty and topographic confidence. Approved confidence policy is not proof that its numerical weights are calibrated. Check the actual paired calibration, independent holdout evidence and vertical-datum comparability before applying offsets or weights. Do not mistake GLO-30 vegetation or buildings for geomorphic detail. ETOPO has no mandatory seed, comparator, metric or acceptance role under the current author ruling; retain it only as historical evidence where relevant.

Do not describe stored coarse windows as finer native evidence.

Evaluate whether reference structure survives resampling to the declared physical support: current global land target **50 m horizontal cells**, with finer accepted evidence/plans preserved at their actual resolution and selected local refinement as needed. Bathymetry, climate and ocean resolutions are separate declarations. A source of 30 m resampled to 25 m still has 30 m source detail.

If resolution fundamentally prevents the required detail, state that clearly and define a bounded multiresolution solution rather than adding unresolved noise.

---

## 7. Find the Earliest Point Where Terrain Organization Fails

Trace the existing terrain pipeline and identify where the required structure:

- Was never produced.
- Was inadequately represented.
- Was degraded by an intermediate operation.
- Was clipped, smoothed, or saturated.
- Was destroyed through resampling or restoration.
- Was altered by global hydrological processing.
- Was overwritten by downstream conservation or seam operations.

Separate verified code behavior, saved-array measurements, plausible mechanisms and untested hypotheses.

### Standing technical concerns (verify status each run; retire with evidence)

These are inherited concerns from prior audits. For each, report: still relevant, resolved (where and how), or superseded. Do not re-derive them from scratch when the prior audit's evidence still stands; do not assume them fixed without evidence.

**Channel-depth saturation:** in `dissect`, the historical expression `rel = acc / acc0` with `clip(rel ** 0.35, 0, 1)` saturates selected channels with `rel >= 1` at 1. Check its actual effect on hierarchy, alternative depth terms and resulting morphology. Do not attribute every failure to this expression without supporting measurements.

**Physical scale and pixel dependence:** inspect pixel-based widths, fixed-pixel smoothing, distance transforms, accumulation units, anisotropic cells and assumed wavelengths. Determine which operations have physical metric support and which remain dependent on pixel dimensions.

**Historical 6-15 km band-relief measurements** (incoming 3.64 m, after pre-relief 4.05 m, after carving 5.35 m, after final conservation/restore 5.38 m): these are historical measurements to verify against the current arrays, not newly established results. They suggested the structural deficit existed before final restoration; do not blame downstream restoration without further evidence.

**Rejected depth-share pilot:** the pilot's out-of-district propagation (approximately 2.58 M cells, adjacent changes near ±900 m) implicated global routing, connected components, meander construction, receiver constraints and profile dependencies. Do not assume the responsible operation without isolation.

**District identity:** do not confuse numeric district codes with semantic region labels (the historical code-6 / D09-recipe / D06-label confusion). Use explicit identities in all joins, comparisons and diagnoses.

**Hydrological preservation:** inspect source fitting, conservation, mean restoration, caps, coarse/native resampling, seam grading, depression handling and downstream replay. Verify source cells, receiving-water identity, accepted outlets, complete basin connectivity and collateral changes. At the active unit, distinguish the Palan Sea receiving-water binding from broader Libera/Kunis marine work. A named sea or coarse route is not verified native-shore registration, complete receiving banks or an authored precise course. Do not promote incidental receiver paths or raster edges into authored constraints.

### Measure actual morphology

Where supported by existing arrays, examine:

- Drainage hierarchy and branching.
- Tributary density and network organization.
- Ridge/divide structure.
- Valley spacing and width variability.
- Local relief and slope distributions.
- Curvature and geomorphic texture.
- Spatial-frequency and band-specific structure.
- Transition and seam continuity.
- Spatially coherent rather than random roughness.
- Out-of-district effects.
- Comparisons with properly scaled Earth references.

**RMS elevation or visual texture alone is not an acceptance criterion.**

Compare the earliest affected saved stage with the most recent output.

Find the first stage where the observed result diverges materially from the required morphology.

If there is insufficient saved evidence to identify that stage, state precisely what minimal diagnostic would resolve the uncertainty.

---

## 8. Establish Whether the Window Improved the Actual Terrain

Compare the current evidence against the most relevant accepted or rejected baseline.

Use the same geographic areas, physical scales, filtering methods and environmental constraints.

Prefer existing, saved, reproducible outputs.

Assess:

| Dimension | Required question |
|---|---|
| Terrain organization | Is drainage, ridge, valley and relief structure more realistic? |
| Geological coherence | Do forms match their intended origin and setting? |
| Geographic diversity | Are terrain subclasses genuinely different? |
| Reference influence | Did qualified Earth data actually shape the result? |
| Resolution | Is the detail physically represented, rather than fabricated by upsampling? |
| Hydrology | Are prescribed sources, receiving waters and routes preserved? |
| Boundaries | Have seams and collateral changes been controlled? |
| Reproducibility | Can the result be recreated from recorded inputs and code? |
| Visual quality | Does a physically matched comparison support the claimed improvement? |
| Pipeline reliability | Can the intended end-to-end workflow complete and be audited? |
| Immediate-proof distance | Are representative district banks and newly generated 50 m LP terrain closer, with actual carver consumption, morphology/novelty evidence and applicable review? |
| Feedback and local refinement | Do versioned hydrology/climate results actually improve terrain and trigger consistent downstream rebuilds while preserving parent geography? |
| Delivery consistency | Do GIS, seasonal layers and globe use the same accepted generation, identities, units and effective support? |
| Broader-proof distance | Which later LP, coast/shelf or approved marine dependency did this work demonstrably advance? |
| Generality | Does the change hold for the general fantasy-world case, or only this tile? |

For every improvement claim provide:

- Before and after artifact identities.
- Exact code or configuration changes (local and/or repo commits).
- The relevant measurement or comparison.
- Its limitations.
- Evidence of preservation of other accepted requirements.

Where no new terrain arrays were saved during the window, say so directly. In that case, evaluate whether the work demonstrably removed a blocker or merely deferred validation.

**Do not generate or present a new author comparison plate to imply progress unless the result is genuinely qualified and the applicable resource allowance permits it.**

---

## 9. Identify Root Causes, Not Just Symptoms

For each major unresolved failure, distinguish four levels:

**Observed symptom:** What the author or saved evidence actually shows.

**Demonstrated technical behavior:** What the code or measurements establish.

**Root-cause hypothesis:** Why that behavior might create the symptom.

**Discriminating test:** The smallest test capable of confirming or rejecting the hypothesis.

Do not accumulate an unlimited list of plausible explanations.

Rank hypotheses by evidence, impact and testability.

Avoid a series of broad experiments in which multiple parameters change simultaneously.

Where a failure is established, prefer a targeted correction that preserves accepted behavior.

Where its cause is not established, prefer a minimal diagnostic over speculative implementation.

Explicitly identify which past approaches should not be repeated (use the carry-forward ledger).

---

## 10. Assess Development Efficiency and Critical Path

Review the window's work from an engineering productivity perspective.

Determine:

1. Which work created the largest verified reduction in risk or uncertainty?
2. Which work consumed substantial effort without changing the technical outcome?
3. Which tasks were performed prematurely?
4. Which dependencies are currently blocking meaningful integration?
5. Which existing components can be reused rather than replaced?
6. Which checks are redundant, ineffective or disconnected from the real pipeline?
7. Which findings should be converted into actual fixes now?
8. Which work should wait until a representative end-to-end result is demonstrated?

Do not invent precise productivity percentages or effort accounting where no reliable execution data exist.

Classify resource costs as measured, derived or unknown.

### The critical-path test

The immediate critical path is **representative district banks and a demonstrated example-informed carver producing new 50 m LP terrain**. Separate Earth-reproduction, fitting and joining tests from the generator milestone. Show the actual consumption of example information, authored geography, natural neighbors, scientific fidelity and novelty. Then demonstrate hydrology/climate feedback on the generated unit and extend toward the wider release. Target-area donor coverage and an Earth-patch mosaic are not prerequisites for this corrected goal.

The smallest viable demonstration on that path must establish a complete connection:

**Qualified representative district examples -> measured landform/process/transition information -> district carver consuming that information -> new saved 50 m terrain -> physically matched morphology and novelty evaluation -> preserved authored geography/hydrology. Subsequent feedback proof adds parent-bound hydrology/climate -> terrain refinement -> verified recomputation of affected outputs.**

Prefer a representative LP subclass and its existing evidence, unless the audit demonstrates that another narrow case within the first-proof scope would better isolate the bottleneck.

Do not broaden the demonstration to all subclasses or sheets before this mechanism is proven on LP.

Do not claim that a demonstration for one subclass qualifies all terrain families.

If the narrow pathway is already blocked, identify the specific broken component and its required fix.

---

## 11. Define a More Productive Correction Strategy

Develop a prioritized plan for the work until the next audit (1-7 days).

The plan must be driven by the audit findings, not by historical task lists alone, and every immediate task must be ON-PATH or GENERAL-CAPABILITY with a named LP consumer (section 1A).

Limit the immediate critical path to **no more than three substantive tasks**.

For each task provide:

- Exact problem addressed.
- Evidence supporting its priority.
- Specific files and existing components involved.
- Intended corrective action.
- Expected observable output.
- Verification method.
- Pass/fail criterion.
- Preserved author constraints.
- Dependencies or author approvals.
- Estimated resource requirements and remaining budget compatibility.
- Stop condition if the approach is disproven.
- Where the change lands (local evidence only, or reusable code committed on the GitHub repository under its test contract).

Distinguish:

**Immediate:** A blocker or diagnostic necessary to prove progress.

**Next:** Integration or validation that follows a successful immediate task.

**Deferred:** Necessary eventual work that does not currently advance the critical path.

The recommended first correction should address the most consequential demonstrated gap, not merely the easiest item to implement.

### Avoid another unproductive cycle

Do not recommend:

- Another arbitrary amplitude or roughness experiment.
- Broad new dataset harvesting without a defined consumer and test (1A.1).
- Expanding taxonomy for its own sake.
- Further documentation that does not improve execution or evidence.
- Refactoring functioning components without a demonstrated problem.
- Repeating the same synthetic tests while bypassing saved-output validation.
- Creating speculative reference banks outside the authorized district/subdistrict scope without a defined consumer. The explicitly authorized 7-15-example collection remains on-path even before every carver is implemented.
- Large runs before bounded validation establishes that they are likely to answer a meaningful question.
- Relaxing requirements to make an unsuccessful implementation appear complete.
- Earth-gap reconstruction or temporary-course perfection in any disguise.
- One-off Cëaroi hacks that break the general fantasy-world case (1A.2).

The correction strategy must reduce the distance between the present system and an accepted saved terrain result for the first-proof region.

### Explicit decision points

Identify questions requiring author approval, such as:

- New compute or data-acquisition allocation.
- Major multiresolution architecture changes.
- Changes to accepted geography or hydrology.
- Alterations to approved resource constraints.
- Additional terrain variants or expensive full runs.
- Changes that would invalidate provenance-bound historical artifacts.
- Any fit touching an authored or specifically identified feature (2 November rule: show the concrete overlap, implication and alternatives).

Do not manufacture approval through an audit recommendation.

---

## 12. Required Deliverables

Produce the following, in order, in `REPORT.md` of the dated report folder (0.2).

### A. Executive progress verdict

Begin with a concise explanation of:

- What was accomplished during the window.
- What actual terrain or pipeline behavior improved.
- What did not improve.
- Whether the LP first proof is closer.
- The single most consequential remaining blocker.
- The recommended direction.

State one of:

**MEASURABLE TERRAIN PROGRESS:** saved terrain results demonstrably improved against relevant evidence without unacceptable regression.

**MEASURABLE ENGINEERING PROGRESS, TERRAIN UNPROVEN:** a necessary blocker or real pipeline capability was verified, but improved saved terrain has not yet been demonstrated.

**ACTIVITY WITHOUT VERIFIED PROGRESS:** work occurred but did not demonstrably improve results or resolve a material blocker.

**REGRESSION:** the current state worsened accepted behavior, evidence integrity, reproducibility or terrain quality.

**INSUFFICIENT EVIDENCE:** the relevant state or outcome cannot presently be verified.

Use the most defensible classification and explain uncertainty.

### B. Window change ledger

A chronological summary with exact artifact, commit and command evidence. Separate completed, unsuccessful, in-progress and inherited work. Tag each entry ON-PATH / GENERAL-CAPABILITY / OFF-PATH.

### C. Requirements and implementation matrix

For each applicable author requirement, record its source, code and saved evidence, previous/current status, change during the window, PASS / PARTIAL / FAIL / UNTESTED and remaining acceptance condition. Include 50 m/finer resolution, 7-15 examples per district/subdistrict, 1,000-5,000 km2 per sample, at least 10,000 km2 per bank, three continents where possible, quality before count, complexity/transition context, actual carver consumption, novelty, natural adjacency, authored features, feedback/invalidation and GIS/globe outputs. Keep fitting-test results separate from generated-terrain validation.

Do not count the existence of code or documentation as successful implementation.

### D. Root-cause and technical regression analysis

The most important demonstrated problems, technical mechanisms, unresolved hypotheses and smallest decisive tests, including the standing concerns of section 7 with their current status.

### E. Source and reference integrity delta

Preserve the original U/S/D source register, the donor URL records, and any prior access limitations. Reconcile against the living Google Doc source list (0.3): report which entries were actually revisited or newly consulted in this audit, which new sources the doc added, and keep inherited access claims distinct from new checks. Assess newly changed reference banks, dataset quality, source consumption, diversity and repeated donor use. Do not turn this into another general-purpose bibliography exercise.

### F. Development effectiveness assessment

Up to three most valuable activities and up to three most consequential inefficiencies or mistakes, each only if supported; workstreams to continue, correct, pause or stop; cases where the current approach is producing evidence but not useful outcomes. Do not pad categories.

### G. Ranked correction plan

Rank findings by consequence and dependency. Provide the three-task maximum immediate action plan (section 11), plus clearly separated deferred work. Each proposed task needs an observable deliverable and a falsifiable success condition.

### H. Resource and approval report

Verified cumulative usage against the live limits (section 1), per-stage reservations, remaining headroom, the 50 GB consolidation-audit position, costs of proposed tests and required author approvals. Reconcile every owned attempt, closed process, retained failure and pre-owner failure; distinguish author-run downloads from measured agent execution. No automatic deletion or allowance increase follows from the retention threshold. Do not assume unknown historical usage equals zero. State exactly which resource or review approval is missing, and which is already granted. Source-mask acceptance, arrangement acceptance, fitting authority and final terrain acceptance are separate decisions; do not ask the author to reconfirm an unchanged accepted mask.

### I. Carry-forward ledger

Every finding ID from the prior audit with its new status (0.2), plus the new findings opened this run. This section is what makes the next audit fast and honest.

### J. Final direction decision

End with a direct answer to all five questions:

1. **Did the window's work materially advance Cëaroi terrain generation toward the LP first proof?**
2. **What evidence proves that answer?**
3. **What should we stop doing or change to avoid another unproductive cycle, especially any Earth-data rabbithole?**
4. **Does every recommended fix serve both the Cëaroi case and the general fantasy-world case?**
5. **What exact next action offers the greatest likelihood of demonstrable improvement without risking accepted geography or exceeding limits?**

Finish with one clearly identified **NEXT ACTION**, its expected evidence, pass/fail condition and stop rule.

---

## 13. Standards for Audit Conclusions

This audit is not a defense of the codebase or prior work.

Do not manufacture a passing result by redefining success.

Do not confuse exhaustive documentation with functional progress.

Do not presume a failed attempt was useless if it eliminated an important hypothesis, but require evidence of what was learned.

Do not repeatedly investigate an already demonstrated failure without explaining what new uncertainty is being resolved.

Do not broaden the investigation indefinitely when the evidence is already sufficient to make a bounded technical recommendation.

Maintain the distinction between:

- Scientific validity.
- Implemented capability.
- Operational reliability.
- Saved-output quality.
- Prescribed geographic and hydrological compliance.
- Future completeness.

Each must be evaluated on its own evidence.

A scientifically sound design with no operative implementation is incomplete.

A functioning generator with inadequate landforms is incomplete.

An attractive terrain image with broken geography or hydrology is unacceptable.

A successful synthetic test with no real end-to-end pathway is insufficient.

A complete classification system without qualified data and shaping integration is only groundwork.

**The measure of progress is whether the software is becoming more capable of producing distinctive, believable, connected physical worlds, beginning with the actual 50 m Lishan/Palantine test unit and extending to the broader approved land, marine and delivery scope. Require preserved authored constraints, observable Earth-informed structure, versioned hydrology/climate feedback, selected local refinement and consistent outputs through reusable configured mechanisms.**

The purpose of this audit is to identify the most effective path toward that outcome and prevent another cycle of work that leaves the central terrain-quality problem unchanged.

**Perform the audit and deliver the findings and correction plan. Do not execute the correction plan or start new terrain production without the required authorization.**
