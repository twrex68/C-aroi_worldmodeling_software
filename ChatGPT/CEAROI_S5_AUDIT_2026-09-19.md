# Cëaroi S5 audit — scripts, outputs, instructions and downstream risks

**Audit date:** 2026-09-19. **Disposition:** preserve the approved extraction and useful registration work; correct the terrain and handoff defects before promoting L3 into L4–L9.

This is an audit and repair proposal, not approval of terrain, a terrain rebuild, or a climate result. Production scripts, source art, rulings and model outputs were not edited by this audit. New validation scripts, evidence JSONs and a small source snapshot were saved under `ChatGPT/physical_model/`.

## Scope and evidence boundary

Started with `CEAROI_S5_SESSION_RECORD_2026-09-18.md`, then read AGENTS, the S5 state, the physical master, current constants/build instructions, R3–R11, and derivations 15–18. Inspected all fourteen S5 scripts named in the record, the registration geometry/search helpers, and relevant erosion and downstream consumers. Examined the v9 overview and LP detail renders and checked native arrays, metadata, and projected masks. This is a targeted L3-and-handoff audit, not a numerical revalidation of the entire historical climate pipeline.

The workspace changed during review. v10 is a complete eleven-sheet generation, with all 33 height/report/auxiliary files and its overview/LP renders. A concurrent R13 change created v11; at the close-out measurement, 2026-09-19 15:10:58 UTC, it had two complete sheet triplets. LP v11 was checked separately. Do not read that snapshot as a claim about v11's eventual completion.

Native range measurements cover all eleven v9 and v10 sheets. Lake profiles cover LP v10. A separate LP v11 check applies the actual fjord override. File size/mtime checks confirmed the v9/v10 inputs did not change during the corresponding measurements. Selected source files were copied and hashed because the live script changed during review. Exact evidence is in [the audit inventory](physical_model/outputs/s5_audit_20260919_01/inventory.json), [v10 checks](physical_model/outputs/s5_audit_20260919_01/v10_handoff.json), and [close-out checks](physical_model/outputs/s5_audit_20260919_01/final_checks.json).

**Author clarifications obtained in this audit:**

1. The session record's R12 wording is authoritative: interior freshwater, lake levels slightly below surrounding land, and connecting channels descending toward the falls.
2. R7's “two stamps versus six stamps” was **an example of relative range size**, not an exact calibration requiring six stamps to reach the relief ceiling. The author requests a defensible calibration proposal.

**Later document discovered during the audit:** root `AUTHOR_RULINGS_2026-09-18_R13.md`, internally dated September 19, explicitly opens two identified northern LP bodies to the ocean. This targeted exception leaves the other R12 lake rules intact. The audit does not recommend sealing those two fjords again.

## What is working and should be retained

- R5 explicitly approves the hill-art extraction, with the R4 class correction retained. An audit finding downstream does not revoke that approval or justify repeating all extraction.
- The dry-matched registration baseline addresses the lake-inclusive area mismatch. It preserves the prescribed bounded search, retains trial logs, and checks the target world-mask hash. Residual scale factors above one are not, by themselves, evidence of a bad fit.
- R10 ambiguous ink is included in the lone-mountain treatment. The old 40–60% silent hole is not the same defect as the new range-boundary hole below.
- All eleven inspected v9/v10 elevation arrays contain finite values. In the v9 land-mask checks, no land had zero elevation and no off-land cell had nonzero elevation. Negative LP land is retained rather than mistaken for sea.
- LP v10 lake bodies are level, with exactly zero within-body spread. There are zero native-resolution lake/ocean D8 contacts. R13's 67,382 fjord pixels have zero elevation in LP v11, and the freshwater area becomes 1,431,224 pixels as its ruling records.
- Preserved generations, explicit pre-erosion labeling, and delayed Sil craters are valuable. Missing erosion, missing Sil at this stage, and an unfinished Phase C are **declared work**, not concealed defects.

## Findings requiring correction before dependent work

### F01 — Whole range members lose mountain treatment outside the circles [P1, measured]

The range extractor saves `owner` for the **whole** member component. The height pass ignores it and constructs each range's crest mask as `circle_polygon & range_mnt`. Pixels outside the circle remain marked mountain, so they also fail the lone and hill branches. They receive only incidental apron/blending height.

Across all eleven sheets, **380,213 of 17,449,627 range-mountain pixels (2.18%)** are affected; all remain below 1,500 m in v9 and v10. LP contributes 69,340 pixels, maximum 1,396.38 m; Ela Tarëm 67,202; Maris 55,801; Alturëasia 37,360. LP v11 retains the same 69,340-pixel defect.

This violates the whole-stamp rule and weakens mountain barriers used by rainfall and drainage. Use `owner == range_id` over each owned component's complete bounding box; keep the circle as membership evidence, not as a physical clipping boundary. Add a categorical coverage assertion that every mountain-evidence pixel receives its intended terrain treatment. Do not impose an arbitrary minimum elevation on mountain toes as a substitute for repairing ownership.

Evidence: source snapshot `l3_heights_r7_v1.py:234,257–273`; `l3_ranges_from_circles_v1.py:127–137,249`; `range_*.json`, `v10_handoff.json`, `final_checks.json`.

### F02 — Pass/valley geometry is measured, then discarded [P1, code and reports]

The geometry stage computes enclosed valleys and separation widths, but persists no spatial pass/valley masks. The height stage instead labels **all non-mountain land inside circles** as gaps. That includes the circle margins explicitly excluded by R7, and can include authored hills. It does not load the earlier author-marked pass masks either, although R3 preserves those annotations.

The mismatch is large: LP has 9 measured separations and 6 enclosed valleys, but the height report calls 84 regions passes; Alturëasia has 14 separations and 34 valleys, but 118 height-pass regions. Counts need not match one-to-one in every implementation; here the code confirms they describe different geometries. The height operation can only lower terrain, so it also cannot raise a plain-floor separation into a needed col.

Persist actual pass corridors, valley interiors, endpoints and ownership; reconcile the retained author annotations; explicitly exclude circle margins and preserve R7 hill classifications. Then construct connected ridges and meaningful saddle profiles. Validate corridor connectivity and approach/saddle/flank heights. This protects L6 rain shadows, L8 watershed boundaries, and traversable passes.

Evidence: geometry script `:173–217,249`; height script `:400–422`; `inventory.json` range/height comparison table.

### F03 — Height calibration contradicts the clarified instruction; its reported validation is misleading [P1, author-confirmed]

The formula `8424 * clip(width/6, 0.12, 1)^0.55` converts an illustrative comparison into a fixed physical calibration. The author explicitly rejected that interpretation during this audit. Its exponent, lower clamp, and lone-distance gain are model choices, not figures supplied by R7.

Derivation 18 and the session record suggest seven sheets reach the ceiling because of range width. **All seven reach 8,424 m only in the lone-mountain class; none of their range pixels reach it.** LP's range maximum is 6,646.92 m; Alturëasia's 4,304.48 m; Kal Ushar's 4,029.77 m, while each has 8,424 m lone peaks. This does not prove a lone peak may never exceed a range. It proves the reported evidence does not validate the range-height rule.

Replace the six-stamp calibration as proposed below. Report range, lone, hill, pass and valley distributions separately, before/after polar reduction and erosion. Treat tectonic setting and stamp segmentation as prerequisites, not explanations retrofitted to a clipped maximum.

### F04 — Lake level is based on the hypothetical plain, not the surrounding terrain [P1, measured]

R12 describes the surrounding land. The implementation averages `plain` on a ring, ignoring the built hill/range/apron surface and its subsequent flattening. The report then labels that value `land_mean_m`.

For LP v10's Carrand body, the reported mean is 112.1 m and the lake surface 77.10 m. On the same nominal 13-pixel surrounding band, actual final land averages **190.97 m**: the surface is about **113.87 m below** its surroundings, rather than the nominal 35 m. The independently measured ring assigns each body's full surrounding band; the production code assigns shared-ring pixels by nearest body, so this diagnostic is not a claim that every averaging detail is identical. The use of the wrong terrain field is explicit in the code. R13 retains this Carrand body and its level.

Use a saved, pre-lake terrain surface to estimate local surrounding elevation. Define the neighborhood and robust statistic explicitly; distinguish that statistic from the outlet sill. Check level, shoreline, and outlet constraints together. Do not blindly raise every lake to a ring mean if it would overtop another shoreline. The 35 m offset and three-pixel sill are heuristics requiring provenance and review, not literal quantities in the author's sentence.

Evidence: height script `:481–499`; `lp_lakes_v10.json`; v10 LP report and R13.

### F05 — Descending fragments do not constitute the authored drainage system [P1, measured and code]

The channel code labels disconnected runs, ignores runs below 50 pixels, sorts each run by straight-line distance to the falls, and applies a running minimum independently. It neither joins fragments nor connects a run's endpoints to its source/receiving lake levels. Radial distance is not distance along a winding channel. Missing falls metadata is silently caught and replaced with a different ordering.

All 16 inspected LP v10 runs are non-increasing in that radial ordering, so the narrow claim succeeds. **Eleven are completely flat**, including 6,235- and 4,556-pixel runs at 61.20 m. Several other fragments stand above the approximately 71–88 m lake levels. These observations do not identify an uphill connection without a channel graph; they establish why the current per-fragment test cannot certify a Carrand-to-falls route. Some shoreline cells below lake level may be intended outlets and are not independently labeled defects.

Build an explicit graph of bodies, authored links and the falls. Restore below-map-scale links in the marked directions. Grade by along-channel distance, with endpoint levels, flat-routing support, and reviewed incision limits. Fail visibly if required outlet metadata is missing. L3 should establish the surface/outlet constraints; L8 supplies beds and climate-dependent flows. Keep the already documented incision-depth review open.

### F06 — Native lake sealing fails at the world-grid handoff [P1, measured]

A three-native-pixel sill is narrower than the receiving grid can reliably represent. Applying the **existing candidate transforms** to the saved v10 land and lake masks gives lake/ocean D8 contacts: LP 68, Alturëasia 8, Arisca–Ulthwain 10, Kethara 14, Kal Ushar 1. These are diagnostic projected candidates, not a claim that Phase C has already been published.

After applying R13's fjord override to LP v11's land mask, **64 unwanted lake/ocean contact cells remain**. Therefore the risk is not explained away by the two authorized fjords.

A topology-preserving handoff is required: carry lake IDs, marine/freshwater distinctions, land fractions, and intended outlet/channel connections independently of averaged elevation. Represent subgrid sills explicitly or protect their topology in the receiving grid. Recheck at native, stitched and solver resolution. Do not solve this by inventing a universally wide coastal dam.

Evidence: `v10_handoff.json`, `candidate_grid_audit.npz`, `final_checks.json`.

### F07 — R13 modifies land without persisting the resulting land mask [P1, handoff risk]

LP v11 correctly removes the two fjords from land in memory, but its auxiliary file contains only `rough`, `lakes`, `rift`, `_meta`. The updated land/sea mask and the fjord override's provenance are not included in that artifact. A consumer loading the old approved extraction mask can restore **87 projected world cells** of fjord land even while using the new height file. Using elevation sign to recover the mask would create different errors.

Persist the exact land, ocean, freshwater/body IDs and override metadata beside each height output. Require matching hashes in the stitch and downstream consumers. Make an override an explicit manifest input; silently applying any file found at a conventional path is too easy to miss in a rerun. A versioned reproducible helper for the R13 annotation-to-mask conversion was not found in the two script directories searched; retain it before relying on a future rebuild.

### F08 — Physical distance remains distorted despite the registration correction [P1 for metric-dependent work]

The current height pass uses scalar `183.42 / native_px_per_deg` with isotropic raster distances. A rotated equirectangular sheet has latitude-dependent physical scale and directions. Fixing the registration transform and latitude taper does not resolve this separate metric debt. At 80° latitude, one degree east–west is only about 17% of one degree north–south.

The polar fill tries `raster_EDT * sqrt(km_lat * km_lon)`. A geometric-mean cell length cannot correct directional nearest-coast distances. Comparing its 2,625 cells with great-circle nearest-ocean-cell distances changes the mean from 157.53 to **151.54 m**; individual differences range from **−75.49 to +42.99 m**, with a 95th-percentile absolute difference of 33.53 m. This comparison uses the same cell-center convention; it is not a subcell coastline solution.

Use a shared, versioned geographic coordinate/metric helper for distances, areas, slopes and routing. For the world grid, use spherical geometry with longitude wrap. For native rotated sheets, use the inverse transform plus a local metric or suitable projected work tiles. Differentiate art-space stamp comparisons from physical-kilometre operations. Revisit inherited erosion parameters after the metric correction rather than silently compensating with tuned coefficients.

Evidence: height script `:235–244,310`; polar-to-world script `:92–97`; `polar_fill_metric.json`.

### F09 — Polnaria's world handoff and off-grid summary still use superseded data [P1, measured]

`c1_polnaria_to_world_v1.py` requires `polnaria_elev_native.npy` and an old `elev_report.json`. The R7 height pass instead produces `polnaria_elev_r7.npy`. The preserved `world_filled` output therefore is not a current R7 height handoff and must not be silently reused in the stitch.

The repeatedly quoted **35% off-grid** figure was computed using the earlier projection. With the R10 fitted center and 149 px/degree, the current land mask gives **2,143,487 / 7,326,073 pixels = 29.26% off-grid**. Azimuthal-equidistant area-Jacobian quadrature gives about **29.34% of Polnaria's area**, approximately 3.25 million km². Its current 6,570.76 m maximum remains off-grid. The polar omission is still serious, but the old percentage is stale.

Regenerate the handoff from the selected current native height/mask generation and the fitted projection, including current cap metrics. Integrate explicit north-ocean and south-polar-cap area/albedo boundary data into the later model. Preserving native arrays is necessary; it does not itself include their effects in a world-grid energy budget.

Evidence: polar-to-world script `:54,110`; `polar_cap_corrected_frame.json`. The reported area is a derived quadrature estimate, not a newly adopted canon figure.

### F10 — The SciPy erosion port must also repair algorithmic defects [P1 before erosion]

Three defects are independent of OpenCV:

1. **Filled flats do not route.** Priority flood produces flats; D8 only accepts a strictly lower neighbor. Executing those existing functions on a 7×7 synthetic basin leaves **9 of 25 land cells without receivers after filling**. The docstring's promise that every cell reaches the coast is false. Add explicit flat resolution or a priority-flood drainage ordering/parent tree, while retaining intended lakes and endorheic basins.
2. **Protected cells can receive deposition.** The droplet's current-cell and erosion-brush checks honor the erodibility mask, but deposition writes to four bilinear neighbors without mask checks. A 20×20 fixture with a protected strip, 400 droplets and seed 7 changed **15 protected cells**, maximum **2.886 m**. Re-normalize deposition over permitted recipients, with an explicit outflow/sediment policy.
3. **The velocity update has the wrong downhill sign under its own convention.** `dh = new_height - old_height`; `speed² + dh*grav` removes speed downhill and adds it uphill. At speed 1, dh −10 and its grav 9, the result is zero speed. Derive the intended units and sign, then recalibrate if necessary; do not blindly substitute a new gravity value into dimensionally informal texture code.

Also test rotation/reflection invariance, mass accounting, protected masks, timestep stability and restart equivalence. In-place incision and repeated chunk seeds can make order/restart behavior matter. Those latter effects were not quantified here. Do not attribute all historic gouging to the library, and do not promise a vectorized droplet implementation is equivalent before testing its update order.

Evidence: `erosion_synthetic.json`, `final_checks.json`; snapshot fluvial script `:29–95`, droplet script `:41–66`.

### F11 — Existing downstream entry points can silently consume stale or misclassified terrain [P1, prospective]

The inspected L4 consumer defines `OCEAN = elev < 0`. That would treat the below-sea-level Riftlands as marine water. L6/L7 load fixed L1 masks and `l3_elevation.npy` paths without a generation contract. The L3 layer document still describes an 8,011 m ceiling and a positive 450 m Riftlands floor. Those are historical products, not valid descriptions of the current rebuild.

Use explicit masks and an accepted-build manifest. Require L4–L9 to reject mismatched or unapproved upstream hashes; invalidate their old products when L3 changes. Update the layer state so nobody treats the old files as newly ratified. The older L6 script produces two seasonal fields and an annual mean; it is not yet the master's annual-plus-four-season deliverable. Its report's generic `mm/yr` also does not establish the required precipitation-year basis. Reconcile the build document's Earth-month wording with the constants' local-month convention before seasonal integration.

These are concrete rerun hazards, not claims that new L4–L9 products already contain these errors.

## Additional correctness and audit-trail findings

### F12 — World-only island preservation is not yet exhaustive [P2, coverage risk]

The four-island constructor and inventory use the cached world mask, while the earlier source comparison found 171 detached fresh-only components totaling 484 cells. That diagnostic source is not consumed by the island constructor. There are **3,262 fresh-only cells outside the cache and the assembled candidate land**, but this includes contested coastline and is **not** a count of missing islands.

Further, the inventory declares an entire world-only component “fringe” if any part lies within three cells of placed land. Proximity is not proof it is the same landmass; a genuine nearshore island over blank detail ocean can be discarded this way. Review disconnected fresh-only land and nearshore components against the art, then assign an explicit preservation/deletion reason. Do not union every fresh pixel into the model, which would violate detail-coast precedence.

The authored island's native summit is 6,500 m; the block-averaged world raster peaks at 3,802.56 m. That is expected averaging, not loss of the native summit. Preserve both statistics and native coordinates so future code does not erroneously boost a whole coarse cell to 6,500 m. The L2 explanation and downstream fertile-plains check remain valid open items.

### F13 — Component geometry is still not per-stamp sizing [P2, method limitation]

R3 explicitly warns that connected glyph components are not individual stamps. R7 classifies connected components, and range width is the largest inscribed width of ink, rather than a measured count of stamps across a connected belt. This can be a useful proxy, but its label and certainty overstate it. `MIN_LONE_SAMPLE`, the plausible-kilometre interval and 141 km fallback require their documented author-approved status to remain distinct from physical derivation.

Before calibration, validate a representative sample of stamps and belts against the art, retain uncertainty for merged chains, and test the proxy across scales. The finite 60-pixel dilation search and size filters in pass measurement can miss wider separations or change component eligibility as dilation grows. Persist unresolved separations instead of silently treating the measurement as exhaustive.

### F14 — Documentation and metadata materially disagree [P2]

- State text points to v9, its sign-off item to v8, its preservation list calls v8 current; derivation 18 calls v7 current; the session record predates v10 completion. These are dated historical snapshots, but there is no reliable current-build pointer.
- Derivation 17 still advocates splitting warm mountain slopes into hills, directly contrary to R7. The production Polnaria code uses whole ink, but its method metadata still says “NON-WARM.” Updating prose matters because a later agent may reintroduce the rejected method.
- Height output metadata says apron grassfire was “not applied,” although the code applies the apron. The height report does not fully identify/hashes its range, resolved-mask, transform, override, source-code and parameter inputs.
- Polnaria projection reports retain the old center/rim while consumers sometimes use a separate fitted file. The stated 149.0 versus 149.5 px/degree agreement is approximately 0.34%, not 0.06% at the printed precision. This does not negate the fit improvement; it weakens the asserted precision of the independent confirmation.
- No standalone R12 document was found. The author's confirmation in this audit resolves its authority, but should be reflected in the canonical ruling index. R13's filename says September 18 while its internal date is September 19.
- R5 signs off extraction, not placements/heights. Later metadata still calls several stages proposals. A missing approval record is an **audit-trail gap**, not proof the author never approved something verbally. Before promotion, link the exact approved artifact hashes; do not ask the author to reapprove the already approved extraction.

Create an explicit current-state manifest with statuses `candidate`, `validated`, `approved`, `superseded`, and links to author decisions. Keep historical prose intact with clearly dated supersession notices. Do not edit old outputs to make their metadata appear current.

### F15 — Re-running named helpers can now fail or overwrite evidence [P2]

`c1_world_only_land_v1.py` and `c1_placement_review_v1.py` enumerate every subdirectory of the refit directory as a continent. It now contains `authored_islands`, which has no `candidate_transform.json`; both helpers will attempt that nonexistent input. Use an explicit sheet manifest, validated once.

Most S5 generators use `mkdir(exist_ok=True)` followed by ordinary saves to deterministic filenames. They do not enforce the preservation promise or atomic output sets. Registration's exclusive new directory/trial stream is a stronger pattern worth reusing. Write into a new generation staging directory, validate, then publish a completion manifest atomically; never overwrite an existing generation. Preserve complete stdout/stderr and nonzero exit codes. `BATCHDONE` or file counts alone do not establish validity.

The session's catastrophic unguarded text replacement was recovered, but guarded replacement is still weaker than a reviewed patch plus parse/import checks. Keep code revisions with the run, rather than using the same mutable `v1.py` filename for all generations.

## Efficiency improvements

| Change | Evidence and expected benefit |
|---|---|
| Keep large working/output heights float32 where accuracy permits | All eleven v10 heights are float64, totaling **5,049,419,136 bytes**. Float32 would approximately halve that storage and much working memory. Float64 EDT/LUT expressions promote the initially float32 field. Preserve old data; apply to new runs with an explicit error check. |
| Remove unused full-frame `np.indices(h.shape)` in channel processing | `yy,xx` are allocated and never used. On LP they consume about **0.99 GB** combined; at 8192², about 1 GiB. Component `np.where` already supplies the coordinates used. |
| Crop per-component operations | Range assignment, gap processing, channel masks and disagreement classification repeatedly scan whole frames. Use bounding boxes or label reductions. There is no need to allocate/dilate an entire continent to inspect one small gap. |
| Request only needed EDT results | Calls that need nearest indices currently also allocate distances. Use `return_distances=False`, crop appropriately, and do not retain float64 distance arrays longer than needed. |
| Reuse explicit geometry and stage inputs | Parameterize masks, transforms, source generation and output root. Cache immutable geometry keyed by hashes; do not inherit an unproven field merely because it exists. |
| Separate cheap lake-only updates from expensive terrain construction | R13 changes only LP masks, yet a new eleven-sheet generation was starting. An explicit dependency graph can reuse unchanged sheets by hash with a declared reason, satisfying the master's no-silent-inheritance rule. |
| Use compiled/sequential droplet kernels deliberately | The old kernel is already Numba-compiled; “needs vectorizing” is not a complete performance diagnosis. Correct physics/mask defects first, then benchmark chunk size, mask-aware spawning and alternatives without silently reducing texture. |
| Avoid recomputing invariant trigonometry in Polnaria fitting | Rotation/handedness grids can be cached per tested orientation. Retain all trial scores, not just the winning fit, if a new authorized sweep is performed. |

No claimed speedup was benchmarked here. These recommendations follow concrete allocation/loop evidence. The small validation fixtures and sequential array reads completed without a production rebuild or a package installation.

## Proposed calibration and repair sequence

1. **Freeze an auditable baseline.** Select a complete candidate manifest; include R13's exact override, current masks/transforms and code hashes. Record the two clarifications above. Mark old L3/climate products stale. Coordinate shared-file ownership while another build is running.
2. **Fix geometry before tuning height.** Use whole-member ownership, persist pass/valley geometry and authored connections, resolve physical-coordinate metrics, and preserve water topology through the intended solver grids. Keep accepted extraction intact unless a specific contradiction requires a targeted correction.
3. **Propose a bounded height calibration for approval.** Use the verified drawing to rank local belt width, stamp size and density, with uncertainty for merged stamps. Anchor those ranks to the existing approved relief bands: major-collision upper envelope up to 8,424 m, typical collision around 6,740 m, secondary around 4,640 m, and rough-country scale around 1,680 m. Treat the old 2,950 m northern hard cap as superseded by R8. Use monotone interpolation between explicit terrain anchors rather than declaring six stamps a physical constant. Keep density's ridge-spacing role separate from its height effect. Tie exceptional lone peaks to their drawn size, prominence and L2 setting, without awarding every distant large component a ceiling summit. Apply R8/R6 reductions once, after the base calibration. Exact anchor assignments and curve parameters remain a proposal; no numerical sweep was run during this audit.
4. **Solve the surface-water constraints.** Base local levels on real surrounding terrain, preserve five LP lakes plus the two R13 fjords, connect the authored lake/channel/falls graph, and present longitudinal profiles and incision depths. Keep beds in L8. If the approved local lake levels make a required downhill connection impossible, show that particular conflict and ask which local level/route may adjust; do not silently rewrite the drawing.
5. **Port and repair erosion together.** Implement SciPy utility equivalents, flat routing, protected deposition and the corrected droplet convention. Validate small fixtures and one representative crop before a full eleven-sheet run. Preserve polar treatment and lakes. Add Sil after erosion as R8 requires.
6. **Complete Phase C with explicit invariants.** Stitch current native fields and authored islands, regenerate Polnaria's handoff/cap metrics, build spherical bathymetry, then downsample elevation and masks with topology checks. Preserve native peak/subgrid information without forcing coarse averages to equal native maxima.
7. **Render and obtain the pending visual decisions.** Present height, classification, lake/outlet, pass, seam and polar diagnostic views, with generation identifiers. Author approval must refer to the actual artifacts. Then rerun L4–L9 using the accepted manifest, annual/four-season requirements and explicit rate units.

Acceptance checks should include: complete mountain-class coverage; pass/valley geometry consistency; finite data and ceiling limits; preserved Riftlands; one lake level per body; no unintended marine contacts at every output resolution; authored outlet reachability; no protected-cell erosion; routing across artificial flats; longitude-wrap behavior; pole-area accounting; complete provenance; and rejection of stale inputs. These target the demonstrated failures rather than merely mirroring the implementation.

## Practical consequences and remaining author decisions

The main habitability risk is uncertain mountain barriers and drainage: these can change rainfall shadows, river reliability, floodplain location and coastal access. Under-height range edges can make interiors look wetter or easier to cross; excessively high lone summits can create misleading cold/highland pockets. Wrong lake connections can erase freshwater basins or route their rivers to the wrong coast. Incorrect polar area/terrain can alter the later ice and heat budget. These are mechanisms, not quantified new climate predictions.

Preserve the goal of broad fertile plains on the authored islands as a downstream check; L3 cannot certify fertility. If corrected L6/L7 later produces a material adverse habitability change, report the cause and a proposed remedy before applying a discretionary adjustment, as the master requires.

Already answered here: R12 authority, and the nonliteral six-stamp comparison. Still legitimately open: the defensible calibration's specific terrain anchors; whether non-Polnaria southern land needs an additional flattening rule; the L2 explanation for the authored 6,500 m island peak; and the already pending visual sign-offs. None prevents preserving this audit or proposing the concrete repairs above.

## Reproducible evidence

New scripts:

- `ChatGPT/physical_model/scripts/audit_s5_20260919_v1.py` — metadata, all-sheet range coverage, LP lake profiles, small erosion routing fixture, spherical polar-fill comparison.
- `ChatGPT/physical_model/scripts/audit_s5_followup_20260919_v1.py` — v9/v10 comparison, projected water contacts, fresh-world coverage, source snapshot.
- `ChatGPT/physical_model/scripts/audit_s5_final_checks_20260919_v1.py` — protected-deposition fixture, LP R13/v11 checks, generation inventory.
- `ChatGPT/physical_model/scripts/audit_s5_polar_cap_20260919_v1.py` — corrected-frame polar-cap measurements.

Results: `ChatGPT/physical_model/outputs/s5_audit_20260919_01/`. Outputs use exclusive creation; a repeated audit should select a new result directory. The audit used the bundled CPython 3.12 runtime and the existing project SciPy/NumPy packages for the first script; the remaining checks work with bundled NumPy/Pillow. This demonstrates that the old handoff's blanket “no 3.12 interpreter exists here” is not true for the present Codex environment. Access to the existing project packages required sandbox approval; no packages were installed.

**Limits:** no full erosion rerun, no bathymetry rebuild, no new empirical sweep, no climate rerun, and no claim that every historical author conversation was available. Source snapshots and timestamps bound findings while concurrent v11 work continues.
