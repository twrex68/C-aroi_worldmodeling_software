# District transitions and S8 execution readiness

**20 September 2026. Codex audit and implementation proposal for the integrator. Production inputs unchanged.**

The v6 maps are useful author-corrected regional candidates, but **they are not yet safe as direct terrain-generation masks**. I found reproducible coverage and geometry defects and several missing execution contracts. A smooth-looking district plate cannot certify natural terrain joins.

The author's direction in this task is the governing constraint: transitions should be natural, and grand or extreme departures outside already identified features require individual author review and should be exceptional. This does not revoke existing mountain, fjord, rift, cliff or illiriac rulings. It prevents a broad district label from granting unlimited permission to construct dramatic features throughout its footprint.

Recommended disposition: repair the mapping/consumer issues below, then proceed with OP-STRUCT and the **existing six A/B/C cases**, including their joins. Hold the continent-wide detail rollout until those cases pass. This is a readiness recommendation, not an unauthorized change to the root plan or release pointer.

## What was checked

Read the S8 handoff, current manifest, terrain-detail rev 2, physical master prompt, S5 historical state, district catalogue, current correction JSON and relevant rulings. Inspected `l3_districts_v1/v2.py`, `cearoi_erosion_v3.py`, its existing fixture suite, native geometry, partition/heights interfaces and the historical pilot driver. The current inputs were districts **v6**, heights **v13 on partition v3**.

Measured all eleven district rasters and their JSON records. Streamed current native land, lake and treatment masks in 96-row strips. Extracted every four-neighbour instance adjacency. Checked eight-neighbour connectedness, surviving author-correction footprints, missing IDs, cold-latitude classification and local geometry. Ran three small numerical counterexamples against unchanged function bodies extracted from the live engine source. No terrain simulation, parameter sweep or production regeneration was run.

Results: **351 instances, 552 neighbouring instance pairs, 152 classified blocks without an instance, and 11 disconnected instances. All 351 boundary, structure, physical-parameter and validation fields are null.** Only the KG highland-lake record has a water contract, and that is prose rather than graph data. Some null fields are expected at this preparatory stage; allowing the next operators to silently default them would be the defect.

[Machine-readable evidence](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/district_transition_audit_20260920_01/audit_results.json>) · [552-pair boundary worklist](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/district_transition_audit_20260920_01/boundary_worklist.csv>) · [Numerical counterexamples](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/district_transition_audit_20260920_01/execution_probes_v1/probe_results.json>)

## Findings that affect the next execution

### DT-01 — P1: district joins have no physical contract yet

`l3_districts_v2.py:405–409` emits null structure, physical parameters, boundary contract and validation. The plan promises protection transitions and shared graphs, but no corresponding OP-STRUCT/OP-CARVE consumer implementation was found in the inspected script directories. D11 piedmont, D12 floors and D17 margins are **labels**, not computed joins.

If a consumer independently generates each district and pastes the results, it can create height steps, parallel seam trenches, broken ridges, streams that stop at a colour boundary, and competing outlets. Merely blurring the final elevations can erase real scarps and authored passes while leaving drainage inconsistent.

**Required before consuming districts:** every adjacency resolves to a physical relationship, a permitted support mask, a metric width or justified sharp structure, shared ridge/drainage crossings, and tests. One record belongs to the pair, not two contradictory records on its endpoints. Same-class subdivision boundaries ordinarily share one continuous structural/parameter field. The attached worklist supplies all current pairs; its suggested relation is a review category, **not a geology determination**.

### DT-02 — P1: some classified land has no usable instance record

The instance loop skips components and split pieces smaller than four blocks (`l3_districts_v2.py:365,375`). Their class raster stays nonzero while `instance` stays zero. **152 blocks** fall into that gap, including **66 on LP** and **44 on AU**. A recipe lookup by instance will miss them; treating ID zero as ocean, no-op terrain or an arbitrary default is unsafe.

Separately, the `land > 0.35` block threshold and floor-division grid crop leave **3,844,004 native `land_final` pixels in class-zero blocks**, plus **8,182 pixels beyond the coarse raster's bottom/right extent**. These counts describe the saved land-domain mask, which includes lake surfaces; they are not a measured loss of that much dry land. Thin islands, coast edges and possible source-mask artifacts require different handling. The Polnaria plate exposes circular traces in the uncovered mask: investigate these against the source and partition before extending labels onto them. Do not turn a page/rim artifact into a ring-shaped island.

**Fix:** persist a complete native-domain coverage policy with explicit water/land identities; retain tiny real land components as records or explicit parent-linked subcomponents; handle partial edge blocks. Resolve source-mask artifacts separately. Refuse incomplete coverage at ingest. Do not repair this by blindly nearest-filling across ocean or great lakes.

### DT-03 — P1: engine geometry is still unsuitable for general rotated native sheets

The v3 API accepts **row arrays**, then sets `dg_r = hypot(dy_r, dx_r)` (`cearoi_erosion_v3.py:408`); all diagonal directions use that same length (`:189–194`). Rotating a native sheet into latitude/longitude and then applying latitude-dependent scale makes the native axes nonorthogonal in physical space. Opposing diagonal lengths differ, and lengths/areas can vary across a row. The existing native geometry library already supplies the affine transformation needed to calculate this correctly.

A source-level probe at **Sironia block (10,65), 78.33°N** finds an actual local diagonal of **0.21772 km** represented as **0.73233 km** by the engine's assumption: **236.36% longer**. Even granting correct local cardinal lengths, a 3×3 test routes east while the physically steepest neighbour is northwest. Other maximum local diagonal discrepancies in the current district footprints include KT **97.61%**, KG **55.73%**, Kethara **47.90%** and Alturasia **25.90%**. These are lengths, not measured terrain-output errors.

**Fix:** represent the full local metric or per-cell directional edge lengths and cell areas, including both diagonal families. Review diffusion face geometry as well as routing. Test against independently computed great-circle edges on rotated sheets and the polar transform. Do not substitute `dx*dy` for area on a skew grid. LP alone cannot validate this interface because its current registration is unrotated.

### DT-04 — P1: diffusion can undo the repaired downhill connection

The min-donor deposition cap is a useful repair. However, diffusion follows deposition (`cearoi_erosion_v3.py:454–459`) without a final bed-connectivity gate. In the recorded toy fixture a protected upstream cell stays at **30 m** while its initially lower receiver rises from **29.9999 m to 31.510885 m** under the default diffusion parameters. High lateral banks supply the material. The donor-cap repair therefore does not establish end-of-step downhill continuity.

This matters particularly at district/protection boundaries and lake seals. The fixture demonstrates a mechanism, not its frequency in Cëaroi. A new route after diffusion may be physically legitimate, but an authored required connection cannot simply be lost.

**Fix:** reassess actual-bed drainage after the last height-changing operation, including blending/refinement. Check required endpoints and body connections, not just the conditioned flood surface or mass balance. Reject or explicitly reconcile a failed connection. Avoid clipping pixels back to a desired profile without recording its effects on sediment and adjacent slopes.

### DT-05 — P1 for a district-varying erosion candidate: spatial coefficients are unsupported

`incise_implicit` uses `k_eff` as a scalar (`cearoi_erosion_v3.py:228`), as do the surrounding defaults and diffusion parameters. The approved plan explicitly calls for scalar-versus-spatial K verification. Passing an array to the unchanged incision function raises `ValueError: setting an array element with a sequence` in the source-level probe; the scalar control remains monotone.

**Fix:** add deliberate scalar/field handling and tests before recipe-dependent execution. Use local coefficients in a shared routing solve, with appropriate face coefficients for diffusion. **Do not work around this by running each district as a separate closed catchment**—that would manufacture drainage boundaries exactly where the user wants natural joins.

### DT-06 — P2: arbitrary splits and coarse labels must not become landforms

Raw native-pixel k-means has no connectedness constraint (`l3_districts_v2.py:84–96,368–371`). Eleven resulting instances have disconnected pieces. Examples: **KT-E009 = 167 + 70 blocks**, **Sironia-E010 = 121 + 73**, **Sironia-E013 = 175 + 63**, **LP-E021 = 130 + 24**. These are real raster disconnections even under eight-neighbour adjacency. Multipart districts may be legitimate, but require explicit component relationships; this output has none.

The same 96-pixel block spans very different physical distances: audited axis lengths range from about **12.6 to 230.8 km**. A fixed “one-block transition” or 250-block subdivision is not a consistent physical rule. Additionally, **1,873,945 existing mountain-treatment pixels lie inside coarse D09 quiet-plain blocks**. That is not proof of a wrong district class: minor mountains may occur inside a broad plain. It is proof that the district raster cannot replace the native terrain membership.

**Fix:** use connected, geography-aware subdivisions with declared multipart exceptions; use metric support widths; preserve stable IDs and full split/merge lineage. Keep native range/lone/hill/pass/water/protection masks as the authority for where a recipe may act. Intersect district recipes with them. A quiet regional setting must not erase a lone peak, and a mountain label must not fill an approved pass.

### DT-07 — P2: the cold-family selector misuses latitude and area

The district generator evaluates latitude at the centre column only, uses −75° everywhere on Polnaria, and selects entire D13 instances by the latitude of their bounding-box middle row (`l3_districts_v2.py:130–138,417–431`). The per-pixel geometry repair is not being used here. The largest actual-versus-row latitude error over current district blocks is **17.61° on KG**. Across the six rotated sheets, **1,079 blocks** disagree on the `|latitude| > 55°` classification.

Concrete consequence: **KG-E031** is automatically labelled glacial by the “cold-latitude default”, but its blocks are **42.72–44.10°S**. An ancient/high-altitude glacial interpretation could be valid; this implementation supplies neither and should not invent it. Conversely, LP-E036 crosses from **41.10 to 66.96°N** yet the bbox-centre test excludes its northern portion from the default. Only **5 of 79 genuinely cold D13 blocks** in LP have the glacial note; the block-centre area estimate for cold lake pixels is about **7.5%**, not a claim to exact physical lake area.

**Fix:** evaluate actual location and eligible area, preserve explicit author designations, and treat glaciation as an overlay that can cross district boundaries. Use area weighting and choose the closest feasible share rather than adding whole giant districts until the counter first exceeds half. Do not reinterpret author-confirmed glacial Alturasia or LP instances just because their present latitude is warm. Detailed ice history remains reserved under R29.

### DT-08 — P2: a generic cordillera note can become invented volcanic authority

Every Kethara D03 record receives the note “volcanic arc (L2 Kethara north-coast)” at `l3_districts_v2.py:385–387`, regardless of which classification branch assigned it. The component-specific `notes_grid` is never consumed. Current **Kethara-E038** carries that note at **40.98–47.83°N**; E037 is at **51.06–54.97°N**. This audit does not relocate or deny an authored arc. It establishes that the note is not evidence of an intersection with one of the named L2 arcs.

**Fix:** require an explicit tectonic feature ID and footprint for volcanic construction. D03 alone authorizes a cordillera recipe, not cones, calderas or a whole new volcanic belt. Keep D04 as a candidate until actual structural evidence is reviewed. Likewise, KG's D07 class must never import the exceptional physical rules of LP's canonical corruption basin.

### DT-09 — P2: require explicit provenance and reject missing corrections

v6 reports/plates still describe v2 or rounds 1–3. IDs are rebuilt by class traversal, and corrections depend on v1/v3/v4/v5 rasters; several are applied only if the old file happens to exist. The records have no geometry/input hashes or complete lineage. An omitted historical raster can silently skip an author correction, and a renumbered display ID can change a seeded choice.

**Fix:** source generation hashes, stable feature IDs distinct from display numbering, complete parentage, declared mandatory correction inputs and refusal on missing files. Write a fresh candidate generation; preserve all old versions. Bring the manifest's stale handoff/status prose into agreement during integrator adoption. Its specific current-build rows already identify v6/v13 correctly.

## Per-continent mapping review

All continents need the DT-01 join contract. “Missing” below means classified blocks with instance zero; “multipart” means unrecorded disconnected pieces. Boundary counts exclude pairs involving ID zero, coast/water and mere corner touches, so they are a lower bound on the final interface inventory.

| Continent | Instances / neighbouring pairs | Missing / multipart | First focused review |
|---|---:|---:|---|
| Alturasia | 40 / 66 | 11 / 1 | E017 connectivity; corrected D05 uplands and author-glacial lake region; full-coordinate cold proxy |
| Arisca Ulthwain | 22 / 26 | 44 / 0 | **E018 D02 front → E003 D08 high plain**, one Y-system structure and outward drainage; repair island coverage |
| Ela Tarëm | 21 / 35 | 5 / 1 | E007 split; preserve ET-61 lake-to-sea route across the district system and protected throat |
| Kal Torith | 32 / 49 | 0 / 3 | E008/E009/E010 connectivity, light mainland fjord fringe, rotated geometry |
| Kal Ushar | 22 / 44 | 0 / 0 | NW D06 blocks meeting surrounding uplands/plain: coherent fault trends, piedmont and documented outlets |
| Karas Guran | 42 / 61 | 13 / 0 | **E038 D14 highland lakes → authored receiving region**, E007/E008 ordinary D07 rift, E031 cold-proxy error |
| Kethara | 44 / 44 | 12 / 0 | Northern fjord–lake–cordillera joins; identify actual arc footprints; SW **E044 D06** transition |
| LP | 67 / 108 | 66 / 1 | **E002/E051/E008** three-range continuity; **E066/E067 D06** pocket joins; northern fjordland against freshwater Carrand system |
| Maris | 27 / 62 | 0 / 3 | E012/E015/E016 connectivity; high latitude and strong within-row metric variation; no recipe-border valleys |
| Polnaria | 11 / 19 | 1 / 0 | Resolve uncovered circular traces; native azeq geometry, ice/bed distinction, existing flattening preserved |
| Sironia | 23 / 38 | 0 / 2 | E010/E013 connectivity; skew-grid regression before trusting structural or drainage orientation |

The current most-specific author instance corrections checked against their preserved footprints survive with their intended classes: KG highland lakes and rift, AU front/hinterland, Kethara lake/D06, Alturasia corrections and LP glacial/fjord overrides. The old AU alpine footprint now contains D02/D08 **because the later author ruling superseded it**, not because of a detected regression. Regional correction semantics and every coastline reach have not been independently certified by these overlap checks.

Review maps: [page 1: Alturasia, AU, ET, KT](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/district_transition_audit_20260920_01/review_maps_v2/contact_01.png>), [page 2: KU, KG, Kethara, LP](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/district_transition_audit_20260920_01/review_maps_v2/contact_02.png>), [page 3: Maris, Polnaria, Sironia](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/district_transition_audit_20260920_01/review_maps_v2/contact_03.png>). Full-size individual maps are beside them.

## How the transitions should be implemented

1. **One existing broad landscape.** Keep v13 as the common base. Generate bounded detail changes using native treatment/protection masks. Do not independently assign an absolute elevation to every district or use the class colour as a new height target.
2. **Shared structure and drainage first.** Ridge spines, folds, faults, trunks, lake nodes and receiving seas must connect across district borders before carving. Smooth axial orientations using an appropriate line/tensor representation, not raw angle averaging; keep phase/ridge identity across the join. Water graphs require actual body IDs and legal lake-ring ports. A coarse ID boundary is neither a drainage divide nor an outlet.
3. **Classify the join.** Ordinary slope/texture changes grade naturally; piedmont grades into a depositional/plain setting where supported; a plateau/fault scarp stays sharp only where there is evidence for that structure; fjordland preserves freshwater identities; same-family administrative subdivisions leave no visible seam. The physical explanation must precede its numerical width.
4. **Vary compatible controls together.** Taper incision amplitude, drainage density, structural expression and material coefficients over supported metric distances. Use continuous seeded fields tied to geographic features, not unrelated random seeds for neighbouring display IDs. Blending a height delta is permissible only if it passes the shared graph, slope and relief checks; cross-fading two arbitrary surfaces is not a boundary model.
5. **Respect subgrid limits.** The 96-pixel map locates regional context. It cannot define a 3–15 km ravine or a narrow channel port. Resolve those on the native grid; retain genuinely unresolved features as records instead of making them enormous to fit.
6. **Validate after the final operation.** Compare actual bed connectivity, broad relief, crests, protected water/passes, seam-normal sections, ridge continuity, directional bias and quiet controls. Include a no-op and an identical-recipe artificial split: the latter must not create a seam. Include real sharp structures so the test does not reward indiscriminate smoothing.

Abrupt terrain is not automatically implausible: the Basin and Range/Colorado Plateau boundary includes a genuine fault-controlled escarpment. Trellis terrain likewise needs folded/tilted structure and selective water gaps, not parallel noise applied everywhere. These sources support the mechanisms; **their Earth dimensions are not calibration targets for Cëaroi**. [NPS: province boundary](https://www.nps.gov/para/learn/nature/parashant-a-boundary-between-geologic-provinces.htm), [NPS: Valley and Ridge](https://home.nps.gov/articles/valleyandridgeprovince.htm).

## Keeping exceptional geography exceptional

Apply the user's instruction through an **exception ledger and a rejection gate**, not a new random “spectacle percentage”. Ordinary recipes stay within the existing terrain/height/material authority and later approved candidate envelopes. No special feature is added merely to make every district interesting.

An exceptional candidate needs a named feature ID, localized geometry/hash, concrete physical or authored justification, affected waterways/passes, a baseline comparison, a 1:1 hillshade and cross-section, and an explicit author decision tied to that version. Unreviewed exceptional candidates remain outside the production result. A general review of a district colour does not approve a new giant canyon, volcanic system, extensive scarp, major drainage reversal, large unexpected closed basin or marine breach. Ordinary variation within an approved family and its supported envelope remains part of the authorized detail work.

Already authored features retain their **specific** authority: LP's canonical Riftlands anomaly is local; KG's ordinary rift class does not inherit it. Titha's volcano does not authorize other cones. LP's northern fjordland does not authorize opening the Carrand lakes to the sea. The existing R23 cliff allowance and R15 illiriac character remain scoped to their established rules. Do not treat steep but already authorized mountains as newly forbidden extremes.

Record relief/slope/height and hydraulic departures relative to the baseline and approved family, plus their connected extent and source. Numerical rejection limits must come from canon, supported measurements or the approved bounded candidates; this audit does not invent a universal canyon depth, scarp height or rarity percentage. If a candidate changes pass viability, drainage availability or a designed habitable region, include that consequence in the author plate.

## Concrete execution sequence for the integrator

1. Fix DT-02/06/07/08/09 in a new mapping generation; preserve authored placements and stable lineage. Publish correction diff maps.
2. Repair and fixture-test DT-03/04/05 in the new kernel/consumer generation. Retain the existing v3 fixtures and add these counterexamples; obtain actual JIT results on the execution host.
3. Resolve the boundary worklist into shared structural, drainage and protection contracts. Freeze all inputs, hashes, no-default loader checks and exception policy before OP-CARVE.
4. Build inspectable OP-STRUCT and graph/port intermediates. Confirm D04 and any newly proposed exceptional structure through the existing author review process.
5. Run the authorized six frozen A/B/C cases. Position their crops to include representative joins: mountain→piedmont/plain, D04→neighbour, AU front→high plain, same-family quiet-plain split, volcano→surrounding ground, and fjord/lake/coastal margins. Include the authorized D06 variant. Add cheap unit fixtures and the planned northern/shared-boundary regression without silently enlarging the six-case candidate budget.
6. Run the marine proofs under the annex with separate water/bed/material semantics and reconciled L2 inputs. The land fixes do not by themselves certify marine preserve-mode behavior or circulation.
7. Only after numerical and 1:1 author acceptance: LP re-pilot, then sheets. Revalidate actual drainage and all protected topology after every final composition.

## Verification and limits

The mask/district audit took **6.0 seconds** inside its timed section, with strip-sized native reads and small persisted intermediates. No dependencies were installed. The current tool environment exposes bundled Python **3.12.14 / NumPy 2.3.5**, not the handoff's Python 3.13/numba environment. Thus the numerical probes are explicit **source-algorithm tests without JIT**, not a claim that the full 15-group numba suite was rerun. All three targeted counterexamples reproduced, and the scalar-incision control passed.

Block-centre geometry and lake-area estimates are diagnostic. Coverage counts are exact native-mask counts; the audit does not adopt masks as new coastline authority. No new terrain was generated, so actual final relief, plausibility and 1:1 terrain appearance remain to be demonstrated by the next candidates. The current v13 landscape is not declared defective by missing future detail contracts.

**Evidence verification:** 115 checks passed, including reduction against a brute-force fixture with partial edge blocks, coverage reconciliation against independent partition reports, unchanged source hashes/archive members, image/link checks and an independent great-circle check of the diagonal probe. This verifies the audit evidence, not production terrain readiness. [Verification record](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/district_transition_audit_20260920_01/verification_v1/verification.json>).

Audit scripts, maps, hashes and findings are confined to `ChatGPT/`, respecting the integrator arrangement. Root rulings, manifest, current district generations and height fields were not edited.
