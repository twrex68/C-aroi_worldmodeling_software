# Review basis and implementation implications

Reviewed 2026-09-26. This is a visual/document/source-code review, not a new erosion experiment. The original reference images and terrain generations were read without modification. Existing candidate numbers quoted here are attributed to their reports; they were not independently remeasured.

The principal recommendation is to keep the uplift–erosion architecture and give it an explicit regional landform plan, a complete coverage ledger and final terrain/river acceptance checks. Increasing roughness alone will not deliver the author's connected uplands, varied islands or natural catchments.

## What was inspected

- Every image currently in the requested folders: **65 topography/bathymetry + 9 hydrology = 74**. All were viewed on the 20 new contact sheets, retaining their aspect ratios. The index records every filename, dimensions, hash and individual observation. The earlier 2026-09-25 review contained 47 + 9 = 56 images; its IDs are not interchangeable with this review's IDs.
- ET v4 and LP v5 overviews, their complete detailed review-site plates in legible page slices, the LP v5 fjord comparison and both current river-profile plates. These are the final-surface review plates in [S12_sheet_build_v3](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/overlays and ai output/S12_sheet_build_v3>).
- The current handoff, manifest's S12 rows, audit §0 and §6, dossier §13, batch-14 decision rows, rulings R92–R99, the terrain architecture, physical master prompt and local project instructions. Historical S5 material was read as history, not as a current pointer.
- Relevant Stage C v15, Stage D v14, routing-QA v2, sheet-plate v3 and provenance/registry source. LP uses Stage C v14; the inspected v15 extends the same island/lone logic with ET canyon-apron work. Reviewed memory notes cover texture experiments, anisotropic grids, method and host pitfalls.

## What the images support

**Connected hierarchy.** The Alps/Switzerland (T08–09, T57), Washington (T65), Pennsylvania (T49), India (T01, T32–33) and the larger continental maps show distinguishable regional masses, valleys and interfluves. The detail is organized, with asymmetric branches and quiet ground between rough provinces. The state relief posters use strong tint/shading and are qualitative references; the colours and shadows are not measurements of Cëaroi relief.

**Different types of rough country.** Pennsylvania's elongated ridge belts differ from its branching uplands. Utah (T64) combines plateaus, basin country and incised terrain; Nevada (T07, T40) emphasizes separated ranges and basins. Kansas, Georgia and Texas (T35, T27, T58) demonstrate drainage-rich lower terrain. These support the proposed feature palette and province-specific mixtures, rather than putting mesas everywhere.

**Fjord continuity.** T50–52 show dissection through a continuous Scandinavian highland and a strong coast-to-interior transition. In the LP comparison, large pale plateau surfaces remain between relatively short incisions. That visual concern agrees with the recorded D25 diagnosis. The ocean inlets themselves are authored geometry; Norway cannot justify silently cutting additional sea channels through LP land.

**Island individuality.** Madagascar (T44), Hawaii (T34), Indonesia (T36, T62), and the island-bearing continental views show diverse mass arrangements, flank asymmetry and coastal plains. The author's new height/coverage percentages are design decisions, not quantities measured from these images. T24 is a stylized contour illustration and cannot establish a real island's elevations.

**Drainage hierarchy.** Every hydrology image contributes: H01's South American trunks and tributaries; H02 California's elongated interior and coastal catchments; H03/H07 Europe's large basins and mountain headwaters; H04 Oregon's strong regional contrast; H05 Canada's lake-rich network; H06/H08 the USA at coarse and dense line selections; H09 Washington's branching river hierarchy. Their differing selections and scales rule out copying one sheet-wide blue-line density.

**Marine and ice-field distinctions.** The Monterey canyon (T12), ocean-floor maps (T05, T10–19, T37–39, T42, T59), Hawaii (T34), and shelf examples support connected marine provinces and land–sea sections. Greenland's bedrock, surface and ice-thickness images (T28–30, T61) represent different fields. None authorizes changing the accepted bathymetry during this terrestrial proposal.

**Illustration limits.** Several stock relief images use shallow focus, exaggerated relief, repeated ridge motifs or uncertain geography (notably T03, T20–21, T24, T31, T60). Use their sense of legibility or contrast where useful; do not turn apparent texture, labels or impossible-looking repetition into calibration targets. Source provenance has not been independently authenticated for all downloaded reference pictures.

## Current candidate assessment

| Finding | Evidence and consequence |
|---|---|
| Major improvement already exists | Both overview pairs show widespread dissection compared with the smooth record. Detailed range crops contain nested ridges/valleys. Preserve the successful architecture and regression windows. |
| Uplands still need regional organization | ET review groups 10006/10026 and LP groups 10110/10095 retain conspicuous individual high masses and surrounding skirts. Their visible connectivity does not demonstrate coverage of all newly described provinces. The regional schedule must be implemented explicitly. |
| Fjord plateau remnants need work | LP's x-quantile 0.8 crop has extensive pale, smooth upland tops. The fjord profile plate also shows long level remnants. This agrees with audit D25; it is not resolved by a good mean erosion-depth statistic. |
| Flat passes and basin problems remain distinct | The ET worst-basin crops include flat tan polygons; audit D23 identifies these as held pass/corridor classes. Adjacent low basins are D16. Do not merge them into one “flat terrain” defect or apply one generic texture fix. |
| Lone shape remains a constraint | LP group 10095 includes small spike-like lones and ringed skirts. Audit D26 documents this. The separate D24 case is lone 148 below its raised surroundings. New ADQ-113 requires an all-lone check. |
| Rivers need final-surface evidence | Both profile plates show local rises/dips or long steps. The plate producer routes on a filled surface and plots the physical heights along the resulting paths. These shapes therefore do not prove the routing engine literally sends water uphill; they demonstrate why physical/conditioned differences and sanctioned controls must be shown together. |
| Existing numerical success is useful but incomplete | The handoff reports river-in-valley shares of 96.4% ET / 97.0% LP, with 99.7% / 99.5% for large rivers. Those sheet averages cannot establish that each new canyon, pass, island or tributary junction works. These are inherited report values, not fresh measurements. |

The handoff's D27 measurement is **19,109 hill cells (8.3%) on ET and 32,564 (6.7%) on LP** at the cap. The inspected driver raises plateau-adjacent hill starts but lifts the ceiling over the upland mask only. This supports prioritizing the source repair before adding more relief. The handoff's approximate 45 minutes per sheet applies to re-fitting compatible checkpoints, not to a new Stage C design or the full regional rollout.

## Concrete code implications

| Current implementation | What the new instruction requires |
|---|---|
| [Stage C v15: lone membership](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/l3_uplift_field_v15.py:509>) derives qualifying groups from two lones or a lone near a range | Add region-aware coverage for the author's rough-country areas and preserve specified plain corridors. Tuning membership distance alone cannot guarantee this. |
| [Island limits](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/l3_uplift_field_v15.py:108>) include a 2,000 m stamp-less peak cap and 150,000 km² maximum eligible island area | Distinguish plateau height from extra hill prominence and authored mountains. Explicitly include massive islands and inventory the small unresolved ones. |
| [Island generation](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/l3_uplift_field_v15.py:563>) draws flat/rolling/hilly/rugged character, then a coast-distance form with highland centres | Replace this as the authority for the new 10/40/50 feature-abundance mix. Separate plateau coverage, height and feature richness; add union-area and post-carve checks. Simply raising the cap does not implement ADQ-111. |
| [Plateau-hill start/ceiling logic](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/l3_mountain_lem_v14.py:458>) uses different masks | Repair D27 consistently across start, fit and ceiling; do not hide the clipped plateau with render noise. |
| Existing peak and protection gates reflect earlier absolute-height/flat-pass assumptions | Encode the new prominence and usable-saddle outcomes, carry explicit old-height conflicts, and retain a null path. An old gate must not force the new authorized geography back into its rejected form. |

Two historical claims should not be copied uncritically. The audit's old D6 wording says final routing/conditioning reporting did not exist, but the current handoff and routing-QA products are newer. Require completeness of that evidence, rather than claiming no QA exists. Also, the handoff calls routing QA “unseeded”; the inspected [v2 source](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/c1_terrain_routing_qa_v2.py:204>) uses `default_rng(7)`. That is a fixed seed, although it does not use the project's named seed library. Match any corrective record to the candidate's as-run code closure before amending the shared audit.

## Prior work retained, and what changes

The [2026-09-25 fidelity instructions](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/terrain_fidelity_review_20260925/SUGGESTED_INSTRUCTIONS.md>) already make the case for landform hierarchy, family-specific texture and final river/terrain agreement. Their older candidate diagnoses are historical. This proposal retains those principles, updates the candidate pointers and adds the author's new decisions and regional/island acceptance contract.

The [hydrology polish proposal](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/hydrology_terrain_polish_20260925/POLISH_INSTRUCTIONS.md>) offers useful repair ledgers, cumulative budgets and matched terrain/L8 releases. Its proposed small-edit budgets and strict frozen climate-interface policy concern final polishing. They must not be imposed on this newly authorized structural uplift work, and they are not automatically adopted by this request.

The [S12 architecture](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_S11_TERRAIN_DETAIL_ARCHITECTURE_2026-09-24.md>) remains the method and downstream order. The root rulings, queue, manifest and production data were not edited. No extra tectonic province, water body, fjord extent or source-map region ID was silently ratified.

## External checks

Limited primary-source checks support the proposed geology and hydrology distinctions: [NPS plateau/mesa/butte relationships](https://www.nps.gov/scbl/learn/nature/geologic-landforms.htm), [NPS Mesa Verde cuesta/caprock discussion](https://www.nps.gov/meve/learn/nature/geology.htm), and [USGS synthetic drainage lines](https://www.usgs.gov/streamstats/what-are-blue-pixelated-lines-are-they-real-streams-why-are-there-so-manyfew-them). The numerical design choices in the instruction set come from the author or explicitly labelled proposals, not from these sources.

The viewing helpers were run sequentially through `c1_tracked_run_v2.py`. Each viewing generation has its own explicit provenance sidecar because that wrapper does not discover ChatGPT output directories. The package provenance preserves the reviewed source documents/code and hashes the plates and final outputs. All original reference images remain unchanged.
