"""Preserve the v1 audit and revise its live contract against README.
REUSE CHECK: extend CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v1.md in its
existing prompt location; keep its technical concerns, annex and TA ledger.
This edits the audit instrument, not terrain code or an audit report.
"""
from pathlib import Path
root=Path(__file__).resolve().parent
source=root/'CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v1.md'
text=source.read_text(encoding='utf-8-sig')
def replace(old,new):
    global text
    assert text.count(old)==1,(old[:100],text.count(old))
    text=text.replace(old,new)
replace('**Version 1, written 2026-11-09. This prompt is reusable: run it on demand, or on a 1-7 day cadence.**',
'''**Version 2, updated 2026-11-12 against README.md and the current author decisions. Run on demand, or on an independently authorized 1-7 day cadence. This prompt does not create a schedule.** Version 1 remains historical. This version preserves its audit structure, technical concerns and source annex while updating the product goals, immediate proof, resolution, district banks and refinement lifecycle.''')
replace('Do not silently discard or weaken those obligations.',
'''Preserve those obligations except where a later author decision explicitly supersedes them. In particular, the current 50 m global land target and 7-15 examples per district category supersede older global 25 m and 6-12 requirements; preserve the old evidence at its actual resolution and provenance.''')
replace('`ChatGPT/terrain_progress_audit_<YYYYMMDD>/` containing `REPORT.md`',
'''`ChatGPT/terrain_progress_audit_<YYYYMMDD>/` (add a timestamp or revision suffix if that folder already contains a report; never overwrite an earlier audit) containing `REPORT.md`''')
replace('| Canonical GitHub repository |', '| Product goals and targets | `README.md`, especially Goals and scope, Global detail and refinement targets, Generation process and feedback flow, Intended outputs and Current capabilities | Primary product contract for this audit; verify against later live author rulings |\n| Canonical GitHub repository |')
replace('Green CI on the GitHub repository is necessary hygiene but is **not** scientific acceptance, author approval, or authority for new terrain or resource scope.',
'''Green CI on the GitHub repository is necessary hygiene but is **not** scientific acceptance, author approval, or authority for new terrain or resource scope. Record the README commit/hash and audit cutoff. Do not turn its intended outputs into claims of implemented capability. If a linked source cannot be accessed, record that limitation, retain the inherited citation and continue with available evidence; do not invent a fresh review.''')
replace('Conduct an independent, evidence-driven audit of all relevant terrain-generation work performed during the audit window.',
'''Conduct an independent, evidence-driven audit of the terrain and connected world-model work performed during the audit window. Judge it against the README's reusable toolkit goal for rocky worlds with atmospheres and liquid water, using Cëaroi as the first application. Include hydrology, climate, oceans, hazards, GIS and globe work when it affects the active terrain path or an explicitly authorized deliverable.''')
replace('## 1A. The first-proof scope anchor', '## 1A. Product goal and immediate proof')
start=text.index("The project's goal is the full Cëaroi terrain.")
end=text.index('### 1A.1 Earth-data rabbithole rule',start)
text=text[:start]+'''Use three distinct levels of scope:

1. **Product goal:** reusable, configurable physical-world software connecting planetary inputs, authored geography, terrain, water, oceans, climate and selected hazards, delivered as consistent GIS data, an offline globe and a reproducible build package. Cultures, nations, history, narrative and game mechanics remain authored tracks. Biomes, ecology and natural resources remain future extensions, not additions to the current agreed Cëaroi release.
2. **Immediate demonstrable milestone:** the actual **50 m Lishan/Palantine test-unit arrangement plate**, followed by author arrangement confirmation, a gated first saved terrain result and its scientific/visual checks. As of 12 November the active unit is LP-E024 unit 1, sized against the standing **7,774 km2** basin planning requirement. A verified control grid is not generated terrain; an arrangement is not fitted terrain; one accepted unit is not the completed LP sheet. Reconcile measured cell areas and planning area without silently shrinking the unit. The larger numerical read frame is not automatically the editable or generated footprint.
3. **Broader proof and delivery:** extend the demonstrated method across LP land, coast, shelf and the approved marine areas, then complete the linked physical layers and release. Preserve the earlier Libera/Kunis marine proposals subject to the current author decisions on scope, spacing and shore registration. The active unit's corrected receiving-water identity is **Palan Sea**; do not reuse the superseded Kunis label for that outlet or conflate it with the separate marine proof. Confirm exact feature IDs and current geography from the live records.

The immediate sequence is: qualified and author-confirmed source masks -> complete usable single-use source support -> actual 50 m source/frame/target binding and receiving/course checks -> reviewable arrangement -> author arrangement confirmation -> conditional fitting -> saved-array, hydrology, morphology, no-copy and export checks -> applicable author terrain review. Check the current plan for the precise gates; this prompt does not release any held step.

The initial build is provisional input to hydrology and climate. Their versioned outputs must feed later terrain refinement and affected downstream recalculation. Do not require a perfected global coupled model before a useful bounded initial terrain proof; equally, do not call the first terrain pass the completed product.

Classify each workstream:

- **ON-PATH:** directly advances the next demonstrable LP milestone, or repairs a mechanism it demonstrably needs. Name the consuming stage and the evidence it will use.
- **GENERAL-CAPABILITY:** provides a reusable mechanism that the LP path and another configured world can consume. Verify actual use or a concrete planned integration; do not count a speculative abstraction as delivered capability.
- **OFF-PATH:** other work. Identify its cost and live author authorization or dependency. Explicitly authorized district collection is not a violation merely because it exceeds the immediate A1 unit, but its contribution and priority must still be stated.

''' + text[end:]
text=text.replace('6-12','7-15')
replace('Expanding Earth reference banks, taxonomies, or acquisition tooling without a defined consumer on the LP first-proof path (the 7-15 examples per affected subclass requirement stands as the end state, but coverage is built as the first proof\'s subclasses demand it, not worldwide in advance).',
'''Expanding Earth reference banks, taxonomies, or acquisition tooling without a defined consumer or explicit author scope. Each affected district category requires 7-15 qualified examples before its production use; build order follows the active proof and authorized collection scopes, rather than speculative worldwide completion.''')
replace('The test of any Earth-data task: **name the Cëaroi decision or shaping step it feeds, and when.** No named consumer within the current plan horizon means PAUSE or STOP.',
'''The test of any Earth-data task: **name the Cëaroi decision or shaping step it feeds, and when.** Without a named consumer or separate live author instruction, recommend PAUSE or STOP.

Earthdata is a requestable source of bounded regional products, not a claim that a global raster was downloaded. Other providers may be proposed when they meet the 50 m-or-finer effective-detail and qualification requirements. Further A1 acquisition/provider rounds require a measured shortfall in usable area, example count or variety, within approved footprints and resource limits. A gross-area surplus is not a coverage proof; a non-exhaustive packing diagnostic is not a universal shortage proof. Prefer reuse and the smallest request that resolves the measured gap. Distinguish GEDI calibration observations from wall-to-wall terrain grids; product coverage and quality must be verified for the particular request.''')
replace('- `AGENTS.md` (the head entries are the newest author instructions; they supersede older plans).',
'''- `README.md`, including the intended outputs and current capability boundaries.
- `AGENTS.md` (the head entries are the newest author instructions; later live author rulings supersede older plans).
- `ChatGPT/world_model/profiles/worlds/cearoi/policy_v1.json`, or its verified successor, and the ratified globe/product charter named in the README. Reconcile machine policy, prose, actual producer bindings and authored acceptance.''')
replace('Small, bounded qualification tests are permissible only when their execution is compatible with the live limits and instructions. If validation would require new resource consumption or approval, document the exact proposed test and its costs.',
'''Small, bounded qualification tests are permissible only within existing authorization and remaining stage/resource limits, under the applicable owner and failure-retention controls. Do not seek renewed approval for already authorized read-only checks. If a proposed test exceeds authority or allowance, state its concrete inputs, expected evidence and measured-basis cost before requesting the missing approval. Do not move conditional fit resources into an unrelated investigation without checking the approved stage boundaries.''')
replace('For example, 7-15 qualified Earth references for every subclass remains a required end state. That does not mean every worldwide subclass bank must be completed before a single representative subclass can be used to validate the mechanism that consumes those references. Coverage grows as the LP first proof\'s subclasses demand it.',
'''Every production-used district category requires its own 7-15 qualified examples; a broad terrain family cannot share one generic bank in place of those categories. The entire worldwide category catalogue need not be complete before a representative qualified category can demonstrate its consumer. Keep the separately authorized collection scope, raw samples and qualification status explicit.''')
replace('Each applicable subclass requires **7-15 geographically varied, qualified Earth examples** (end state; build order per section 3).',
'''Each applicable **district category within a terrain type** requires **7-15 distinct, geographically varied, qualified Earth examples**, and becomes its own generation module. Test counts 6/7/15/16 and duplicate identities on the actual selected path. Do not count tiles, crops, registered frames, repeat processing or additional area from one Earth example as new examples. Keep proposed categories separate from approved ones. Raw material in all 23 currently defined banks is not 23 qualified banks; refresh that inventory at the audit cutoff.''')
replace('Track overlap, repeated donors, similar underlying landforms, processing lineage and reuse across Cëaroi regions.',
'''Track overlap, repeated donors, similar underlying landforms, processing lineage and reuse across Cëaroi regions. Size support for the composition unit. Enforce single use of physical source geography within that unit, not merely unique branch IDs or renamed frames; shared read stencils must not disguise repeated terrain placement. Reuse across units requires gradient adaptation and repetition checks. Reconcile areas per logical source and provider, qualification/selection losses and provider concentration.''')
replace('Evaluate whether reference structure survives resampling to the actual physical support of the Cëaroi model (production standard: retained 25 m land; bathymetry coarser per its own plan).',
'''Evaluate whether reference structure survives resampling to the declared physical support: current global land target **50 m horizontal cells**, with finer accepted evidence/plans preserved at their actual resolution and selected local refinement as needed. Bathymetry, climate and ocean resolutions are separate declarations. A source of 30 m resampled to 25 m still has 30 m source detail.''')
replace('Do not mistake GLO-30 vegetation or buildings for geomorphic detail.',
'''Prefer qualified bare-earth DTM/LiDAR. Vegetation-bearing satellite/photogrammetric DSMs may provide approved geographic variety, but retain explicit surface/land-cover limitations, uncertainty and topographic confidence. Approved confidence policy is not proof that its numerical weights are calibrated. Check the actual paired calibration, independent holdout evidence and vertical-datum comparability before applying offsets or weights. Do not mistake GLO-30 vegetation or buildings for geomorphic detail. ETOPO has no mandatory seed, comparator, metric or acceptance role under the current author ruling; retain it only as historical evidence where relevant.''')
replace('Selected runner/profile → source inventory → qualified reference selection → pre-shaping comparison → shaping code → saved elevation → saved-array readback → post-shaping comparison → quality gates → COMPLETE → reuse.',
'''Selected runner/profile -> registered authored controls -> qualified district bank and exact confirmed source masks -> usable area/frame binding, exact sampling support and physical single-use selection -> reviewed arrangement and applicable approval -> initial shaping/fitting -> saved elevation and independent readback -> hydrology/climate -> versioned terrain refinement -> invalidated dependent products recomputed -> post-shaping comparison and quality gates -> accepted generation -> consistent GIS/globe/build release and later local reuse.

Audit this as a dependency graph, not a claim that every stage already exists. Inspect actual profile pins, source/frame identities, map transforms, target ownership, unavailable-cell propagation and interrupted/replayed state. A tested successor file is not the production path unless the selected profile invokes it. Preserve historical pins; do not automatically bind the largest version suffix.

The required local numerical environment is `ChatGPT/world_model/.venv/Scripts/python.exe`; GIS uses its separate environment. The current v5 test entry requires a real Clarabel import in every environment. Missing solver imports must fail, not produce a green suite through skips. Report completed test counts, skips, timeouts and exact tested commit; partial coverage is not a successful complete run.''')
replace('Example counts outside 7-15.', 'Example counts outside 7-15 per district category, including separate registered frames falsely counted as distinct sources.')
replace('Successful synthetic tests that do not exercise real shaping.',
'''Successful synthetic tests that do not exercise real shaping.
- Excluded source heights leaking into cell means or gradient stencils; complete cores accepted with unavailable sampling support.
- Repeated physical source area hidden behind distinct branch labels; gaps or double ownership in target coverage.
- A whole numerical frame filled when only an authored unit and justified context are in scope.
- Climate/hydrology feedback from the wrong parent generation, stale dependent outputs, loss of protected features, or irreversible overwriting of the initial build.''')
replace('This matters doubly on the first-proof path, where the LP receiving-join and shelf/coastline work meet the Libera and Kunis seas.',
'''At the active unit, distinguish the Palan Sea receiving-water binding from broader Libera/Kunis marine work. A named sea or coarse route is not verified native-shore registration, complete receiving banks or an authored precise course. Do not promote incidental receiver paths or raster edges into authored constraints.''')
replace('| First-proof distance | Is the LP + shelf + Libera/Kunis proof measurably closer? |',
'''| Immediate-proof distance | Is the actual 50 m LP arrangement or saved test terrain closer, with complete support and the right approval gates? |
| Feedback and local refinement | Do versioned hydrology/climate results actually improve terrain and trigger consistent downstream rebuilds while preserving parent geography? |
| Delivery consistency | Do GIS, seasonal layers and globe use the same accepted generation, identities, units and effective support? |
| Broader-proof distance | Which later LP, coast/shelf or approved marine dependency did this work demonstrably advance? |''')
replace("The critical path is the **LP first proof**: Lishan and Palantine's production terrain, their attached shelf and coastline, and the Libera and Kunis seas, produced through the pipeline the current plan defines, with authored geography and hydrology preserved.",
'''The immediate critical path is the **50 m LP arrangement and test terrain**, through the selected production route, with complete qualified source support, physical single use, authored geography, receiving/course obligations and approval gates. Then demonstrate the hydrology/climate/refinement feedback on a real unit and extend the accepted method toward the broader LP, marine and release goals. Do not make every eventual sea, district bank or globe feature a prerequisite to the first useful unit unless the dependency is demonstrated.''')
replace('Qualified Earth reference → actual shaping influence → saved terrain → scientifically and physically comparable evaluation → preserved authored geography/hydrology.',
'''Qualified district examples -> approved source masks and demonstrably usable coverage -> reviewed arrangement -> actual adapted shaping influence -> saved 50 m terrain -> physically matched evaluation -> preserved authored geography/hydrology. Subsequent feedback proof adds parent-bound hydrology/climate -> terrain refinement -> verified recomputation of affected outputs.''')
replace('The measure of progress is whether the system is becoming more capable of producing distinctive, believable Cëaroi landscapes, beginning with Lishan, Palantine, their shelf and coastline, and the Libera and Kunis seas, with preserved authored constraints, through a reproducible, verifiable workflow whose mechanisms generalize to any authored fantasy world.',
'''The measure of progress is whether the software is becoming more capable of producing distinctive, believable, connected physical worlds, beginning with the actual 50 m Lishan/Palantine test unit and extending to the broader approved land, marine and delivery scope. Require preserved authored constraints, observable Earth-informed structure, versioned hydrology/climate feedback, selected local refinement and consistent outputs through reusable configured mechanisms.''')
insert='''### 4.12 Resolution and selected refinement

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

At the 12 November checkpoint in `ChatGPT/world_model/A1_SELECTION_2026-11-12.md`, A1 admits **8,133.145625 km2 across eight sources**, USGS **83.252490 percent**, against the 7,774 km2 planning unit. Eleven registered groups still represent eight examples. Four of the five original large grids are USGS 3DEP. These are admitted-source totals, not a demonstrated single-use arrangement.

The v129 successor addresses excluded context while retaining complete-core/exact-sampling refusal; it does not by itself complete multi-frame binding, physical nonreuse, 50 m target coverage or receiving/course registration. The full local suite at that checkpoint has 314 tests and zero skips, and PR #39 is merged; neither certifies terrain. Refresh these facts from the live evidence at every audit, and retire this snapshot when superseded. Do not carry its budget, test count, version or open gates forward without checking.

'''
replace('## 5. Audit the Actual Execution Path',insert+'---\n\n## 5. Audit the Actual Execution Path')
replace('For each applicable author requirement, record: requirement; relevant code and evidence; previous status; current status; whether the window\'s work changed it; PASS / PARTIAL / FAIL / UNTESTED; remaining acceptance condition.',
'''For each applicable author requirement, record: requirement and authoritative source; relevant code and saved evidence; previous status; current status; whether the window changed it; PASS / PARTIAL / FAIL / UNTESTED; remaining acceptance condition. Include the 50 m/finer-resolution contract, per-category 7-15 law, usable single-use coverage, natural adjacency, authored features, feedback/invalidation, selected local refinement and intended GIS/globe/seasonal outputs. Separate the current-unit requirement from broader completion; do not fail a bounded unit solely for an unrelated deferred deliverable.''')
replace('Verified cumulative usage against the live limits (section 1), remaining headroom, the 50 GB consolidation-audit position, costs of proposed tests, and required author approvals. Do not assume unknown historical usage equals zero.',
'''Verified cumulative usage against the live limits (section 1), per-stage reservations, remaining headroom, the 50 GB consolidation-audit position, costs of proposed tests and required author approvals. Reconcile every owned attempt, closed process, retained failure and pre-owner failure; distinguish author-run downloads from measured agent execution. No automatic deletion or allowance increase follows from the retention threshold. Do not assume unknown historical usage equals zero. State exactly which resource or review approval is missing, and which is already granted. Source-mask acceptance, arrangement acceptance, fitting authority and final terrain acceptance are separate decisions; do not ask the author to reconfirm an unchanged accepted mask.''')
text=text.replace(chr(8212),' - ')
text=text.replace('supersede older global 25 m and 7-15 requirements','supersede older global 25 m and 6-12 requirements')
assert 'retained 25 m land' not in text and 'outside 6-12' not in text
assert all(f'## {i}.' in text for i in range(1,14))
destination=root/'CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v2.md'
assert not destination.exists()
destination.write_text(text,encoding='utf-8',newline='\n')
print(f'Updated prompt: {destination}; {len(text.split())} words; v1 preserved.')
