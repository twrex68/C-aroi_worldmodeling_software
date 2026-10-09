# Prompts and instruction sets worth retaining

The evidence here comes from preserved author decisions and session outcomes. A successful run does not prove that a particular wording caused it. No new prompt below is represented as experimentally tested.

## Master prompts and practical instruction sets

| Resource | Status and recommended use |
|---|---|
| [prompts/CEAROI_MASTER_PROMPT_physical.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/prompts/CEAROI_MASTER_PROMPT_physical.md>) | Governing L0–L9 physical track. Retain source-search, author interpretation, provenance, preservation, empirical-sweep and visual-sign-off rules |
| [prompts/CEAROI_MASTER_PROMPT_setting-culture.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/prompts/CEAROI_MASTER_PROMPT_setting-culture.md>) | Governing downstream setting/culture track; catalogue it separately from physical derivation |
| [prompts/CEAROI_MASTER_PROMPT_ttrpg.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/prompts/CEAROI_MASTER_PROMPT_ttrpg.md>) | Mechanics track; separate from physical effects of illiriac materials |
| [prompts/CEAROI_MASTER_PROMPT_novel.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/prompts/CEAROI_MASTER_PROMPT_novel.md>) | Prose/continuity track; consumes canon |
| [AGENTS.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AGENTS.md>), [ChatGPT/AGENTS.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/AGENTS.md>) | Ownership and startup instructions. Propose a shorter current startup path; keep historical rulings linked |
| [v3_new_world/CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md>) | Useful rendering/delivery specification: common relief base, annual/seasonal views, sheet set, palettes and intent. Check later rulings for changed figures |
| `guidelines/L0_…` through `L9_…` and `L10plus_handoff.md` | Reusable method checklists and pitfalls. Their local numeric examples need reconciliation before becoming generic defaults |
| [ChatGPT/CEAROI_MAP_INTENT_GUIDE_2026-09-19.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/CEAROI_MAP_INTENT_GUIDE_2026-09-19.md>) | How to communicate intended landforms and authored exceptions without letting render artifacts become measurements |
| Terrain-detail proposal rev 2, feature/district catalogue, bathymetric annex | Strong task specifications for visible terrain variety, connected structure, authored contracts and staged review |
| [CEAROI_S10_COMPLETE_RECORD_2026-09-22.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_S10_COMPLETE_RECORD_2026-09-22.md>) §§7–9 | Best evidence library for prompt refinements: mistakes, lessons, successful checks and why they helped |

[prompts/CEAROI_MASTER_PROMPT_physical_PROPOSED_v20.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/prompts/CEAROI_MASTER_PROMPT_physical_PROPOSED_v20.md>) is a historical **proposed** alternative, not the governing master prompt. [prompts/_archive/](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/prompts/_archive>), `.pre-v19.bak`, [modeling/NEXT_SESSION_PROMPT.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/NEXT_SESSION_PROMPT.md>) and `_archive-legacy/*/CEAROI_MASTER_PROMPT*` belong in prompt history. Keep them as comparisons; do not concatenate them into a larger live prompt.

The physical prompt names Claude-specific models and skills. A reusable edition should express the required capability and verification standard, with a short host/tool adapter. It should not claim that named unavailable tools were used. The documented subagent/pre-flight policy is part of that operating environment, not a reason to introduce agent fan-out into every task.

## Useful instruction patterns with recorded outcomes

| Pattern to preserve | Existing source | Outcome supporting its usefulness |
|---|---|---|
| Search the entire prior-work corpus before implementing; report conflicts and intended reuse | Physical prompt §3a, R46; S10 complete record mistakes 1, 8, 13 | The legacy log already contained the overflow-mouth and heat-capacity lessons. Reading only a selected script missed later corrections |
| Measure a lever's premise before building it | R70-8 and derivation 38; complete record mistake 16 | The proposed SST-asymmetry explanation failed measurement; investigation identified the seasonal-lag problem |
| Change one lever at a time and retain a null-case comparison | R70-5: “Both, one at a time”; R70-7: “Build it, measured alone”; complete record lesson 3 | Storm-track, convection, lag and upwelling effects remained distinguishable; the f/H null regression caught an unintended friction change |
| Apply a proposed seasonal change consistently through dependent layers | R70-9: “Consistent lag, full chain”; derivation 38 | The recorded full-chain lag removed much of the summer-dry excess; a rainfall-only screen was not treated as the final climate |
| Inspect intermediates and final plates, not just scalar summaries | Physical prompt §§1, 7; R38-2; complete record mistakes 15, 19 | Orographic speckle and radial monsoon spokes became obvious on review plates and were repaired |
| Use independent benchmarks and conservation/maximum-principle checks | Complete record lessons 3–4 and §9; existing test suites | Detected heat-capacity, boundary and solver defects without fitting results back to old canon |
| Preserve every generation, its exact source and its reasoning | R8-4, R70; S10 session author entries 21 and 28; complete record §5 | Source-loss incident prompted a reconstructed historical file, saved patchers, run logs and a hash manifest |
| Explicitly state what is adopted, experimental and deferred | R71-2: “adopt lag and highs, keep upwelling experimental, accept 4.5% desert” | Created a clear release boundary despite experimental directory names; prevented silently tuning desert back to an obsolete target |
| Keep operating rules separate from changeable values | Physical prompt reference-not-embed principle | Suitable foundation for reusable planet/map configurations; current scattered constants show why it needs enforcement |

These patterns belong in a small reusable **task brief template**, with links to the full rules, rather than another copy of the whole master prompt. Include: objective; accepted input release; requested change; author constraints; prior-work findings; one changed variable; acceptance evidence; expected outputs; cost; unresolved decisions; and preservation path.

## Proposed reusable task brief (new template, not a tested historical prompt)

> Work on [layer/task] using release [ID] and map package [ID]. Read the named governing prompt, current manifest, relevant rulings, derivation and defect history. First identify reusable prior work and any conflicts. Keep authored geography, calibration choices and scientific assumptions explicit. Implement only the authorized change; record exact inputs, code version, resolved parameters and random seeds. Check the null case and applicable independent benchmarks. Show the field/plate at its meaningful scale, report remaining limitations and downstream invalidation, and preserve the full candidate bundle. Adoption follows the project's existing author-review rules.

For **cataloguing/auditing** tasks like this one, use a distinct brief: inventory, verify, distinguish authority from timestamp, report coverage gaps, propose changes in the audit workspace, and leave original data and current pointers untouched. A modelling pre-flight/sweep request is not needed merely to enumerate and read existing files.

## Updating the instruction library

Recommend the integrator keep one current master per track, one short current-start page, one per-layer method library and versioned reference data. Replace embedded numbers and personal-memory-only pointers with repository references. Maintain a prompt change log that says which observed failure each revision addresses, and link successful examples rather than asserting that a prompt is universally effective.

Do not carry historical instructions literally when superseded: the S10 handoff's ocean hold was released by R62; older documents' L9-biomes scope is replaced by the current physical/setting boundary; old Earth-comparison figures and map scales require provenance checks. Preserve the historical prompt text and record the supersession separately.
