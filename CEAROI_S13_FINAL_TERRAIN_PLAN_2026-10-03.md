# Cëaroi S13 — THE PLAN FOR THE FINAL TERRAIN RUN (2026-10-03, revision r2)

**Revision r2** (the integrator, Claude Fable 5.1, session ce718594, 2026-10-03 evening), after the Codex plan review
`ChatGPT/topography_audit_20261003/plan_review_20261003/` (PLAN_REVIEW.md, PROPOSED_AMENDMENTS.md) and the author's two
clarified preferences. **r1 is preserved verbatim** at `v3_new_world/modeling/archive_plans/CEAROI_S13_FINAL_TERRAIN_PLAN_2026-10-03_r1.md`
(sha256 `8debc39c1a822a8d…`, the version the review cites). §0.1 is the change table; everything else is the plan as it now
stands. **Status: PROPOSED, for the author's and Codex's review. Not a ruling. No compute beyond read-only probes was run for
it; nothing was promoted, moved, deleted or installed.**

Companion: `CEAROI_DISK_RETENTION_TRIAGE_2026-10-03.md` (updated the same evening; the disk operation is separate and paused).

---

## 0. Read this first

### 0.0 The goal, restated with the author's two preferences (amendment A)

The terrain system must deliver **coherent, reference-informed regional maps everywhere, with finer detail in selected
important locations**. The author directs composition by **choosing layouts and sketching occasional corrections**; the
system develops tributaries, ridge structure and subordinate detail from those choices. Completion has three independent
parts: the applicable author constraints, measured geometric and hydrologic validity on the exact final product bundle,
and visual acceptance at the intended map scale. A good texture score never compensates for a wrong height or a blocked
outlet. The approved composition is the **persistent design input**: a preview the production solver erases does not count.

The "smooth ramp under uniform forcing makes combs" explanation is a **supported hypothesis** to be tested by controlled
comparison (E2a), not a declaration that every comb is correct physics; renderer artefacts (F122), field construction (D40),
raster routing, fitting and imposed boundaries remain distinct mechanisms with distinct tests.

### 0.1 Change table: the review's P1–P10 → what r2 does

| finding | r1 said | r2 does | where |
|---|---|---|---|
| **P1** scaffold interface unproven | "no driver change needed"; a `valley_seed` layer | The driver reads z_start, k_mult, u_shape, acc_crit_km2, ceiling, upl_*; it does not read a seed layer, and the type-1 pre-raise `pre = zs + (upeak − zs)·q1`, q1 up to 0.95 inland (`l3_mountain_lem_v41.py:2092`), attenuates a z_start seed to as little as 5%. **W0.5 proof 1** pushes one hand-authored trunk, junction and divide through the real v41 path, saves every stage, measures survival, and decides the integration point; an explicit control hook with a null path is expected, not assumed | §4.1, §5 W0.5, App. A1 |
| **P2** H3 misses mountain-enclosed basins; lake masks hide closed systems | mountain share of the floor ≥ 0.5 | **Enclosure classification** (rim/spill ring, R124 interior extent, mapped mountain districts) besides floor class; nesting and spill chains; lakes as graph nodes with bed, level, inflow, outlet or an authorized balance; a producer's "sanctioned" label is evidence, not authority. Synthetic and real cases in **W0.5 proofs 2–3**; inventory producer v2 | §2.1 H3, §4.5, App. A3 |
| **P3** gate readings mislabeled as rulings | several thresholds "as ruled" | Every criterion now carries **status RULING / IMPLEMENTATION READING / PROPOSED**, population, method, authority and exception policy. Fixed: Alturasia basin (elevation protection vs drainage quota), H5 (ruled targets first; F80 regression PROPOSED), H6 (R117-7 proportions are guidance), H7 (specks keep prominence; no blanket moat waiver), H8 (R108's shore cell + talus reading, not a 2-cell buffer), H10 (−170 m at LP's two R13 mouths, R117-6 / R119-3), H4 budgets inside edit masks too | §2 |
| **P4** outlet constants mutually infeasible | 2–6 m/km, 30° walls, 50 km³ budget | **Solve, then dimension**: spill search → endpoint-consistent profile → cross-section from depth, material and process → feasibility and dimensional cost comparison of 2–3 candidates; infeasibility returns alternatives, never an automatic endorheic label; lake balance level-dependent | §4.5 |
| **P5** allowance "small by construction" | one short pilot; median gate | **Net** lowering under matching forcing/duration/resolution, validated on a second duration or window; z_target includes the approved macroform and scaffold; acceptance on fit tails, spatial clusters, spectrum and connectivity; a regime needing large corrective fitting is rejected | §4.4 |
| **P6** presets without editable follow-through; preview ≠ production | three layouts; a 5-minute toy preview | The **control/preview contract**: semantic controls with persistent IDs and physical geometry; contextual plates with an unpainted base and a registered sketch overlay; vector previews for choice, **the production kernel** for terrain previews; hard anchors / bounded corridors / soft elaboration; trough network and river graph as related but separate structures; trunk counts from the **measured** coast (the district is 1.13 M km², raster coast ≈ 10,000 km at 1.2 km cells, not "~700 km") | §4.2–4.3 |
| **P7** no resolution contract | — | **Multiresolution contract**: regional master + named local-patch queue + display products; parametric narrow-feature geometry with sampled profiles; family checks before transfer | §4.6, §8 |
| **P8** ArcGIS order; ETOPO downloader | Fill → Sink → Watershed; "new window list" | Corrected branches (raw DEM → D8 → Sink; Fill-minus-raw depth; D8 + pour points → Watershed; MFD labelled separately); the downloader is **hard-coded to the 30″ surface** (`c1_etopo_windows_v1.py:28`) → a product-aware v2 with tile indexing and metadata validation; existing R117-5 authorization kept, only additional scope asked | §3.3, §9 |
| **P9** experimental isolation; final acceptance scope | E2 changed geometry+K+acc; F124 site called LP; "MEDIUM_ACCEPTED" as if final | E2a geometry-only; F124 site bound to the **ET pilot field m1**; a **window manifest** (`scripts/s13_windows_v1.json`) with generation hashes, core and context; determinism vs sensitivity separated; v41 forces window perimeters to outlets, so context is fixed physically; acceptance is a **phase bundle** (heights, bed, water, wet mask, vectors, controls, routing) re-run after fjords, rivers, b2, bathymetry and climate-sensitive edits; plates show failures and worst cases | §2.0, §5, §7, §8 |
| **P10** roles; line caps; cache; disk | Sonnet runner assigned builds; 60/400-line caps; "resume tiles" | New **`cearoi-builder-sonnet5`** role (scratch-only candidate code; the integrator promotes); runners and checkers separate; work bounded by interface, proof cases and stop conditions; **invalidation inventory from the driver's own tile plan** (`--plan-only --tile-plan` vs a reference plan) before any rollout estimate; the disk operation requires full paired hashes and a path-resolution test | §6, §10, §11, triage doc |

### 0.2 Where we are (verified on disk this evening)

- Candidates unchanged: F80 (eleven sheets) and F81 (Farhold). ET baseline final sha `62ed9e8d…`.
- Medium pilots: m1/m2 are failed records (F123/F124). **m3 was stopped by the author before Stage D finished; no `m3`
  generation exists; its partial tiles are archived.** Nothing is running.
- New this session (tracked): `rf1/basin_inventory_20261003_w1c2_ela_tarem`, `_w1m2_`, `rf1/alturasia_low_basin_20261003_v1`
  (the R124-2 mask, sha `bc19c3f9…`); installed from the archive with matching hashes: `scripts/l3_fjord_extension_v1.py`
  (4512ca9b), `plates_fjord_extension_v1.py` (11c5f7c8), `make_comparison_plate.py` (7b82a828), `cearoi_diag_render_v3.py`
  (8bdd4a09); the comb/district helper modules under `scripts/_s12_patchers/scratch_archive/`.
- New role file `.claude/agents/cearoi-builder-sonnet5.md` (loads at the next session start).
- Authority: rulings through R125; order R120-2; models R118; installs R119-2; plates R117-2. The author's two preferences
  (§0.0) are recorded from the review's `evidence/user_clarifications.json`; they are not re-asked.

### 0.3 The critical path (the review's §4, adopted)

1. **Contract and interface repair** (this document; the window manifest; the role file) → exit: no mislabeled ruling, no
   unidentified waiver, every window bound.
2. **W0.5 minimal proofs** (scaffold survival through v41; mountain-enclosed basin; lake semantics; completion records) →
   exit: controls survive or every loss is assigned to a stage; the detector and the records behave.
3. **Author composition choice** (three contextual layouts, sketch overlay, production-kernel preview) → exit: a chosen or
   corrected major structure saved as a control version.
4. **Bounded experiments** (E2a geometry-only → E3 allowance → E4 outlet → E2b only if needed → E5 transfer).
5. **Integration preflight and the ET pilot** (invalidation inventory, measured resources, chain v4 completion records, the
   final acceptance bundle, the author's plates) → promotion only on recorded acceptance.
6. **Controlled rollout** one sheet at a time, with the local-refinement queue.
7. **The ruled downstream sequence**: fjords → rivers → b2 → bathymetry → GIS → combined climate → final layers, each with
   its own acceptance bundle.

The expensive run is step 5. Steps 1–4 cost CPU minutes to an hour at a time plus Sonnet 5 briefs. No Opus workload is
requested.

---

## 1. W0 — Current-state reconciliation (carried from r1, corrected)

The reconciliation table of r1 §1.1–1.3 stands with these corrections: the fjord extension and renderer v3 are now
installed in `scripts/` (hashes above); the Alturasia mask is tracked; the ET district is 1.13 M km² of land spanning
−74° to −60° latitude and 330°–350.5° longitude (bbox rows 6556–7852, cols 2365–4332 at ~1.17 km); its raster coastline
is ≈ 10,073 km of cell edges (the generalized length is measured in W2, §4.3). The authority order is unchanged: the author's
instructions and R117–R125 → the manifest and the 3 Oct handoff → older rulings → the audit and the review (proposals).

---

## 2. The acceptance contract

### 2.0 Form of the record

One producer, `c1_final_acceptance_v1`, writes `ACCEPTANCE.json` for a **phase dependency bundle**: the elevation (bed)
array, the water-level array, the current wet/water mask, the lake table, the vector ledgers (fjord sections, outlet
reaches, river graph), the control versions, the geometry id, the partition and mask ids, the routing product, the
reference set id, and every input/code hash. States: `RUNNING → INCOMPLETE | COMPUTED_FAILED_QA | REVIEW_PENDING →
ACCEPTED(phase)`. Phases: `MEDIUM`, `FJORDS`, `RIVERS`, `STITCH_B2`, `BATHYMETRY`, `CLIMATE_ADJUSTED`, `FINAL`. An edit to
any bundle member after acceptance invalidates that phase's record and every later one. Every criterion row records:
id, phase, population/mask, method, units, threshold, **threshold status** (RULING / IMPLEMENTATION READING / PROPOSED),
authority, exception IDs (each with a cited decision, object geometry and scope), independent evidence. Listing a failure
by ID does not authorize ignoring it.

### 2.1 Hard constraints

| id | criterion | population and method | threshold | status | authority / exceptions |
|---|---|---|---|---|---|
| H1 | identity and bundle | every bundle member hashed; shape, dtype, units, geometry id, finite values; `COMPLETE.json` per stage validated against current inputs | all present and consistent | IMPLEMENTATION READING | R73-1; amendment C |
| H2 | protected cells and authorized edits | water, channels, lake seal rings, cliff arcs, craters, Riftlands walls, passes, authored lone summits: bit-identical to the phase baseline except inside an **edit mask that names its operation and bounds** (fjord corridor carve to the ledger profile; outlet reach to its design; interior raise ≤ its floor target; collapse ≤ talus geometry) | 0 unauthorized changed cells; inside masks, change within the named bounds | RULING for the protections (R7, R12, R16, R23-3, R80-2, R91, R104-1, R107); the mask bounds IMPLEMENTATION READING | — |
| H3 | complete depression and lake inventory | priority-flood from sea + fjord + **current** water mask; every component with area, depth, volume, sink, **spill point and spill target**, nesting chain to its terminal; **mountain-enclosed** = floor class share ≥ 0.5 OR rim ring (the catchment boundary within 30 km of the component, PROPOSED) mountain share ≥ 0.5 OR inside an R124 interior extent OR inside a mapped mountain district; lakes as nodes (bed, level, inflow, outlet cell or authorized terminal balance); continent ID per component | every mountain-enclosed component ≥ 1,000 km² has a **proven physical outlet chain to the sea or to an authorized terminal** (lake with proven outflow, Riftlands aquifer, Sil crater) or is the continent's ONE balanced endorheic basin with a recorded level-dependent balance; lowland components ≥ 1,000 km² listed with authority (ADQ-109 "as built" or a designed outlet); tiny pits (≤ 3 m, < 100 km²) counted and allowed | the 1,000 km² and the one-per-continent are RULING (R117-9); "mountain-enclosed" and the 30 km ring are IMPLEMENTATION READING; the pit limits PROPOSED | R117-9; R105 (underground drainage) ; R80-2; R8-3; **R124-2: the Alturasia low basin is protected from raising; if closed it IS Alturasia's endorheic slot and must balance** |
| H4 | cumulative and incremental cut/fill | final − phase baseline and stage − stage, **inside and outside** edit masks: signed p50/p90/p99/max, volume, connected components of |Δ| > 150 m with extent, protected-feature impact, topology changes (new islands, broken necks, moved passes) | outside masks |Δ| p99 ≤ 10 m, no component > 150 m or > 20 km³; inside masks within the mask's named bounds | PROPOSED (basis: the baseline's own integrity cuts ≤ 150 m with 25 km³ components; sensitivity to be reported on the pilot) | A6; amendment C |
| H5 | heights | per range, lone tier, region binding, upland band and interior: mean, p50, p90, p99, max against the **ruled targets** (R22 lone tiers, R94 bands, R100–R103 regional schedule, R121-2 / R123-1 floors, R125 district base, R107-7 1,100 m world constant); the F80 values beside as a regression diagnostic | ruled targets met within R23's ±3%; **regression vs F80 (range/lone/region means ±5%, crest p99 ±1%) is a PROPOSED diagnostic**, reported, not a pass/fail unless the author adopts it | RULING for the targets; PROPOSED for the regression | R19, R22, R94, R100–R103, R121-2, R123-1, R125, R23-3 |
| H6 | interiors and passes | interior floors: p5 of the floor band vs the R123-1 band; pass plains: broad raised plains **above the adjoining lowlands and below the flanking crests**, traversable long profile, proportions to the flanking crest mean **reported**; exit valleys descend continuously; Alturasia low basin not raised; Farhold untouched | floors ≥ band (RULING); pass character (RULING); 65–85% proportions **reported only** (R117-7 calls 70/80% examples) | mixed, as stated | R117-7, R121-2, R123-1, R124, R123-3 |
| H7 | lones | on the FINAL surface: prominence per tier, one summit, no spike/crater/moat in Stage D domain cells; **specks (< 5 px) keep the prominence rule and are exempt from the shape gate only**; lones 41/45/47's moats re-measured | as ruled; no new blanket exception | RULING | R22, R100-5, R102, R104-1 |
| H8 | sea, fjord and lake cliffs | **R108-1 reading**: every shore cell (land cell 8-adjacent to water) ≤ water level + 1,100 m; inland from a shore cell the ground may not exceed the shore height by more than tan(35°) × distance (the talus); profiles at the worst 20 sites; after the last edit of the phase | 0 violating shore cells; talus respected; exceptions by ID | RULING (R107-7, R108-1) with the talus angle as IMPLEMENTATION READING | — |
| H9 | seams | plateau/cliff joins: extreme share ≤ 15%, plateau core ≥ 60% of local width intact (local width and core defined against the Stage C support field of the phase baseline); range fronts measured and **reported separately** | as ruled | RULING (R106-2, R121-3) | — |
| H10 | fjord contract (phase FJORDS) | selection ledger (N, K = floor(0.4N + 0.5), weights, seed, IDs); mouth floor **−100 m, except LP's two R13 mouths at −170 m**; fork continuity; 5 m per 8–15 km on the thalweg; natural terminations; new shores obey H8; the **parametric U-section** per station in the ledger, validated at each product resolution (§4.6) | exact | RULING (R117-1, R117-6, R119-3, R120-1); new-district thresholds PROPOSED (R120-1 impl) | — |
| H11 | rivers (phase RIVERS) | the terrain-derived graph: every reach connected to a mouth, lake node or authorized terminal; **completed** super-river systems reaching the sea: ET ≥ 1, KG ≥ 2, LP ≥ 1; current mouths and branch paths saved; lake links | exact | RULING (R97, R121-5) | — |
| H13 | no stamp-moat rings (D47, R129) | every range/lone/volcanic stamp component inside raised ground (island contract, region upland, fjord upland, interior raise): the ring-minimum profile around the stamp base vs the surrounding upland level within 20 km [PROPOSED]; a ring sitting > 30 m [PROPOSED] below the surrounding level flags | 0 flagged, except oddities listed by ID (the author allows occasional ones) | RULING (R129) with the thresholds PROPOSED | R129; the fix at source in the medium chain |
| H12 | reproducibility | (a) determinism: same inputs, same **physical context** → same hashes; (b) sensitivity, reported separately: grid shift, larger context, native vs coarse; normalization domains and boundary conditions recorded | (a) bit-exact; (b) reported with tolerances PROPOSED after the pilot | PROPOSED | — |

### 2.2 Morphology diagnostics and 2.3 author acceptance

As r1 §2.2–2.3, with two changes: every diagnostic is computed on model and Earth windows of the same footprint at the
same effective resolution from the window manifest; and the author's decision plates may focus on the new choice, but the
diagnostic plates **must include known failures and the worst-case locations** (the review's correction of r1's "no plate
that mostly shows known defects").

---

## 3. W1 — Review evidence and the independent checker

### 3.1 What the saved surfaces establish (the review's reading, adopted)

ET baseline c2: 11 closed mountain-floor components ≥ 1,000 km² (21,865 km³); m2: 19 (8,172 km³); components deeper than
100 m: 291 → 1,277; small deep ones (10–1,000 km²): 206 → 1,086. Large mountain-component volume improves while small/deep
count and total depression volume worsen. **The "about 900 new" is not a demonstrated causal count**: of m2's 1,086, 237
overlap baseline labels and 849 do not, by pixel overlap only (`plan_review_20261003/evidence/inventory_reconciliation.json`).
W1 tracks footprints through the stage ladder before assigning causes. The producer's floor-share classification is the one
P2 corrects; the inventory is a reporting pass on the project's own fill kernel, not yet an independent engine.

### 3.2 W1 deliverables (unchanged list from r1 §3.3, corrected items)

1. Renderer v3 is installed; `plates_fjord_review_v2` built on it; the fit-to-width renderer retired from chain v4.
2. The ET stage ladder at the manifest's windows (baseline → m2 D raw → fitted → seam → E → F → collapse → interiors A/B/B2
   → final), native cells, profiles; **footprint tracking of depression components across stages** (to assign the small/deep
   increase to a stage: candidates are the fill texture, the outlet side cuts and the texture-preserving fit).
3. Per-class height table for all twelve F80/F81 surfaces against the ruled targets.
4. **Inventory producer v2** (enclosure, nesting, spill chain, lake nodes, continent IDs) on all twelve candidates.
5. The continent-ID raster (`rf1/continent_ids_20261003_v1`); LP and Arisca-Ulthwain split; ambiguities to the author on a plate.
6. The Karas Guran super-river record re-read (requested vs built vs reaching the sea).
7. **The ArcGIS independent repeat (corrected procedure)** on the exported ET GeoTIFF (the GIS pilot's exporter, custom
   sphere CRS): (a) raw DEM → Flow Direction D8 → **Sink** (the original sinks); (b) raw DEM → **Fill** on a diagnostic copy →
   Fill − raw = depth → connected depressions and spill analysis; (c) the conditioned copy + D8 directions + explicit pour
   points → **Watershed**; (d) MFD / DINF accumulation as separately labelled sensitivity. Boundary outlets, water semantics,
   nodata and registration matched to the project's; slopes compared only on bounded, locally metric windows (the sphere CRS
   does not make angular-grid slopes equal to the project's metric-aware ones); distinct engines need not agree on IDs. First a
   licence test: `arcpy.CheckOutExtension("Spatial")` must return `CheckedOut` from the bundled Python, else the in-app window.

---

## 4. W2 — Design: controls, the ET district, allowance, outlets, resolution

### 4.1 The scaffold-to-driver interface (P1): what the code does, and the proof that decides the hook

The driver reads from the Stage C field: `u_shape`, `k_mult`, `z_start`, `ceiling`, `family`, `protect`, `outlets`,
`acc_crit_km2`, `d_mult`, `upl_type/group/mean/peak`, `lone_target`, `pass_col`, `canyon_*`
(`l3_mountain_lem_v41.py:1897–1918`). Inside a fjord district (type 1) the transient pre-raise sets
`pre = zs + max(upeak − zs, 0) · q1`, `q1 = clip(0.95·rr·(1+nz) + 0.05·st, 0, 1)` (line 2092–2093): near the water `rr` is
small and a z_start seed survives; inland `q1 → 0.95` and a 300 m authored valley survives as ~15 m before erosion. The fjord
detail set can then replace `acc_crit_km2` on fjord cells (line 2292), and the group fits rescale about the record start.
**Therefore a seed in z_start is not a control.** The candidate integration points, in order of preference:

1. **A control input applied after the pre-raise and before the run** (`--control <npz>`): corridor cells take
   `pre = min(pre, pre_corridor)` where `pre_corridor` is the designed trough floor plus the design wall profile; divide cells
   take `pre = max(pre, pre_divide)`; `k_mult` and `acc_crit_km2` take the control's per-object multipliers; the ceiling is
   lifted to the pre-raised divide where needed. Null path: without the flag, v41 bit-exact.
2. If the fits erase it: the fit's group statistics exclude control corridors, or the control is re-imposed after the fit
   with the design depth (reported as a post-model edit).
3. If the glacial stage reorganizes it: the trough network is seeded from the control graph (Stage E reads the designed
   trunks as its glaciated trunks).

**W0.5 proof 1 decides** which of these is needed by measuring one hand-authored trunk, one junction and one divide at
every stage: field read, after pre-raise, after the run (raw), after the fits, after seam, E, F, interiors, final. Measures:
corridor position error, width and depth retained, junction continuity, divide retention, and the effective K, uplift and
channel-threshold maps along the design. The result is a table per stage; the smallest integration change that keeps the
design is implemented as a new driver version with a null proof. "Do not counteract attenuation with enormous negative
seeds" (the review) is a rule of the brief.

### 4.1a PROOF 1 RESULT (2026-10-04; W0.5 complete — all four proofs done)

Measured on the ET district context (1297×1968 cells, the real v41 path, control vs baseline runs; the builder's report
and the integrator's independent recomputation agree; workspace `builder_P1`, `survival_table.json` b1a75d1f…):
- **The pre-raise formula behaves exactly as documented** (predicted (1−q1) matches the measured survival to ~0.1 pp at
  7 of 8 stations): inland it discards 78–94% of a z_start design before erosion starts.
- **The transient growth then replaces what remains**: features drift 0.5–12 km laterally, rescale ×0.01 (erased, with
  sign flips at the mouth and tributary mid) to ×3.7 (the junction), and the glacial stage only occasionally reasserts a
  correct-signed trough. The hand-carved route ends with a WORSE bed inconsistency (266 m max uphill step) than the
  untouched baseline (102 m).
- **Decision (the integrator): the "z_start edit, no driver change" route is DEAD.** A control must act THROUGH the
  regime, not before it. The hook is **driver v42 `--control <npz>`** combining the plan's options 1+2+3:
  (a) during the transient, corridor cells carry persistent forcing — K × [PROPOSED 1.5–3], channel-initiation area ×
  [PROPOSED 0.25], and the pre-raised surface clamped to the corridor profile; divides the inverse;
  (b) the group fits and the texture-preserve guard EXCLUDE control cells, and after the fits the corridor bed is
  re-imposed as a minimum envelope with blended walls (reported as a post-model constraint);
  (c) Stage E's glacial trunk network is seeded from the control graph wherever control trunks exist.
  Null path: without the flag, v41 bit-exact. The proof-1 window and its saved baseline run are the v42 acceptance test:
  station deltas within ±30% of design magnitude, centreline offset ≤ 1 cell, junction bed monotone [PROPOSED].
- The junction-monotonicity defect is recorded here as a property of the dead route; no defect number (it does not
  exist on any production surface).

### 4.1b V42 RESULT AND THE MECHANISM PIVOT (2026-10-04 evening)

Driver v42 (`--control`: persistent K / channel-threshold forcing + pre-raise clamp + post-fit floor; builder_V42;
null path proven bit-exact; all nine gates green in every run) was acceptance-tested twice on the proof-1 window:
- **Mechanism (a) fixes design ENTRY** (start-stage fidelity 90–100%, vs 6–22% without it) **but not design SURVIVAL**:
  after the 600-step transient the confluence overshoots to ~330%, one divide station sign-flips in both attempts, and
  the junction bed is less monotone than the baseline. The defect is present in the RAW surface, so the fits are not
  the cause; set-key tuning moves magnitudes, not the pattern.
- **Two scale disqualifiers:** outside-footprint changes p99 ≈ 10 m / max ≈ 1,100 m against a < 1 m target (the forcing
  reorganizes the whole basin's drainage), and the forced upland tile runs **5–7× slower** (≈ 2.3 h vs ≈ 20 min).
- **Decision (the integrator): the design-carry mechanism moves to STAGE E.** Stage D runs WITHOUT control (unchanged
  cost, no contamination, archived-tile resume unaffected). A new `l3_glacial_v6 --control <npz>` takes the control
  graph as its glaciated trunk network: centreline cells become trunk cells, per-station widths and floor depths come
  from the design (v5's own U-trough profiler, overdeepening and hanging-tributary behaviour unchanged elsewhere);
  null path = v5 bit-exact. Divides stay a Stage C `z_target` matter. v42 is a RECORDED candidate (not installed);
  its (a) remains available if a future case needs mild bias, at its measured cost.
- Acceptance for the pivot, same window and stations, on the glacial surface then integrity: delta within ±30% of the
  design with the right sign at every station; centreline offset ≤ 1 cell (structural, since the network is imposed);
  junction bed monotone; zero change outside the trough corridors; the glacial gates green [PROPOSED].

### 4.1c GLACIAL V6 RESULT; THE MECHANISM IS THE RIGHT ONE; ONE FIX ROUND (v7) (2026-10-04 night)

Glacial v6 (`--control`: the control graph as imposed trunk network; builder_G6; null path bit-exact to v5; all five
gates green; ~5 s per run) carried the proof-1 design through glacial AND integrity: ~100% of the cap-feasible target
at 5 of 6 carved stations, deltas unchanged by integrity at every station. Three gaps, dispositions decided (the
integrator; the author may override any):
1. **Overlap rule** (a control cell with a shallow target can erase a deeper native carve through the same pixel):
   v7 merges POST-PROFILE outcomes (pointwise min of the native-carved and control-carved surfaces), not pre-profile floors.
2. **The ±30% denominator where v5's 35%-of-local-relief cap binds** (it bound at 5/6 stations on the plateau window):
   Earth fjords cut 70–80% of local relief (Sognefjord), so v5's cap is for its OWN acc-scaled troughs, not authored
   trunks. v7 gives control trunks their own cap `control_rcap` [PROPOSED 0.7] of local 10-km relief, bindings reported;
   acceptance stays measured AGAINST THE DESIGN, with cap-bound stations reported as explicit shortfalls. W2's
   composition tool sets station depths informed by the local upland so designs are feasible by construction.
3. **Integrity-stage non-locality** (cut/fill cell identity churns window-wide while aggregates stay identical): this is
   D29's known property of the installed integrity producer, not the carve's. The outside-footprint locality rule (zero
   changed cells beyond corridor + 2 km) applies at the GLACIAL stage; integrity churn is judged on aggregates
   (residual depressions, unresolved km², worst-basin list — identical in the test).
   Also in v7: the imposed floor made monotone along the control bed after capping (no uphill step > 20 m by
   construction where the cap allows). v42 remains a recorded, uninstalled candidate.

### 4.1d GLACIAL V7: THE MECHANISM IS READY; the amended locality rule (2026-10-04 night)

v7 (builder_G7; INSTALLED as `scripts/l3_glacial_v7.py`, patcher kept; null path proven bit-exact to v5) closed the
v6 gaps: Gap #1 exactly (the native −103 m carve retained, no wrong sign; pointwise-min of the two carved surfaces),
~100% of the cap-feasible target at the junction and tributary stations under `control_rcap` 0.7, integrity aggregates
unchanged. Dispositions on the two residuals (the integrator; the author may override):
- **Outside-corridor changes**: the integrator's own re-measure shows 23k cells = **1,696 scattered components, the
  largest 58 cells, median |Δ| 0.6 m both signs** — the global epsilon-fill re-solving in a different flood order, not
  a coherent basin rewrite; deep tails sit on trough shoulders just outside a crude 2-cell corridor test. The W2/W5
  locality rule becomes: outside the design corridor (the actual half-width + wall run + 2 km), no coherent changed
  component > 200 cells or |median| > 25 m [PROPOSED]; the speckle is reported, not gated to zero. This run passes it.
- **Monotonicity**: the 386 m median running-min demand came from the proof design's single flat −300 m over 156 km of
  ±950 m relief — an unrealistic test profile, not a producer fault. W2's composition tool sets station depths from the
  local upland (feasible by construction), and the delivered bed's residual uphill steps (max 90.6 m) already beat the
  native baseline (102.1 m). River-grade beds are W7's job; fjord trunks take the R117-1 profile at the carving stage,
  which also supersedes the mouth station's shortfall (mouths are carved to −100 m below sea level there).

### 4.1e D47 DIAGNOSED: one root cause, near-ubiquitous; the fix flags (2026-10-04 night)

The builder_D47 diagnosis (read-only, on the F80 candidates) confirmed the author's R129 reading AT THE CODE LEVEL: the
stamp's elevation program (Stage C ~lines 500–529) never references the surrounding upland's targets, every upland
membership (lone-cluster, region, island contract, the v17 plain-kept branch) EXCLUDES cls 4/5 cells, and the same
`ceiling` array is written by two mutually exclusive code paths. All of R129's named mechanisms are one structural root
cause. The octant-stratified non-monotonic moat detector (installed: `scripts/c1_s13_moat_check_v1.py` + `lib_moat_v1.py`;
calibration [PROPOSED] margin 100 m, min-octants 1, collar 20 km) catches all four named sites and flags **82–95% of all
stamps on Altruëasia and Ela Tarëm** — the defect is structural and sheet-wide, exactly as R129 says ("many ranges and
mountains"). Consequences:
- **H13 can only gate the REBUILT sheets**; the F80 candidates cannot pass it at any reasonable threshold.
- The fix (specs from the diagnosis, being built): Stage C **v24 `--stamp-base-rise`** — a generic post-pass that extends
  the neighbouring upland's base-rise under every stamp footprint, adding it to the stamp's start AND ceiling, clipped to
  the R22 tier caps with bindings reported (covers every branch without special cases); seam **v7 `--stamp-upland-seam`**
  — the stamp-to-upland join graded like the R106-2 joins; interiors' `--lift-remap` is expected to inherit the fix (its
  crest fields derive from the post-fix surface) and is verified on a window, not patched blind. Null paths bit-exact.
- Note for the author (not blocking): the measurements read R129's "a few places" on upland 40001 as INCIDENCE (a few of
  that region's many lones), not lower per-instance depth — the fix is the same either way.
- The diagnosis also corrected a session-manifest slip: Altruëasia's F80 field is `uplift_field_20260929_v1_alturasia`
  (the `20260927_v2` tag belongs to Ela Tarëm).

### 4.1f D47 FIX BUILT AND INSTALLED; one design question open (2026-10-04 late night)

Builder D47FIX delivered both producers; the integrator re-verified and installed them:
- **Stage C `l3_uplift_field_v24` `--stamp-base-rise`** (sha 9506b887…8638; patcher `_s12_patchers/make_uplift_field_v24.py`).
  Null proof on the REAL full Altruëasia sheet (66.26 M cells): the output npz **byte-identical** to v23's
  (sha 00bbe3f9…, integrator re-hashed both). Flag on (`radius=10;smooth=5;margin=100` [PROPOSED]): 98 of 125 stamp
  components risen; at the four R129 sites the stamp base rises **+683…+1,912 m** and stands that much further above
  the ring minimum (`site_table_v24.json`, `zs_moat_check_v24.json` in the builder workspace). 27 components with no
  upland neighbour within 10 km stay bit-exact (isolated stamps — no raised surround, no moat possible).
- **Seam `l3_seam_grade_v7` `--stamp-upland-seam`** (sha 23065ff8…6af38; patcher `make_seam_grade_v7.py`). Null proof
  on the ET district window: `_seam_graded.npy` **byte-identical** to v6's (integrator re-hashed). Flag on
  (`band=8;smooth=3;thresh=30;adj=1` [PROPOSED]): 2,502 km of stamp-upland seam graded, extreme share 0.095 → 0.082,
  frozen cells bit-exact, the R106-2 gate untouched. Built as a self-contained pass, NOT threaded through
  `grade_cluster`'s ramp/valley-fill machinery — recorded as **debt T-D47a** (fold-in with `apron_frac` if the author
  wants rivers/valley fill at these seams).
- Both carry the codebase's existing `$CEAROI_PROJECT` override (no-op when unset; same line as glacial v7 l.75).
  Backporting it to older producers is **debt T-D47b**, not done.
- **RESOLVED — ADQ-S13-1 answered by R135-1 ("option 3", 2026-10-05):** summits rise WITH the base; the ONLY cap is
  the planetary limit — the gravity relief ceiling ×1.10 illiriac = **8,424 m** (CEAROI_V3_CONSTANTS.md, author-
  locked). The R22 tiers / range-type heights were GENERAL design heights, not caps; raises of 500–2,000 m are
  accepted; ranges are never squashed; if 8,424 m binds, the build presents what happened and the habitability
  implications (area pushed above the ~2,500–3,000 m ice band). **Stage C v25 BUILT, VERIFIED AND INSTALLED
  (2026-10-05)**: `l3_uplift_field_v25.py` (sha e0c08577…a947a; patcher `_s12_patchers/make_uplift_field_v25.py`,
  aaaad2e7…b7c). Same `--stamp-base-rise` flag; `ceiling_new = min(ceiling_old + rise, 8424.0)`, zs rises by the
  SAME applied delta (relief held exactly constant — [PROPOSED] reading, only distinguishable where the cap binds),
  `lone_target` re-derived, `margin` now informational (near-cap report). Null proof: full-Altruëasia npz
  byte-identical to the v23/v24 baseline (00bbe3f9…, integrator re-hashed). Flag-on (Altruëasia): **0 cap-bind
  cells/components**; site 7 base and summit both +1,270.854 m (v24 had summit +0 — the squash, fixed); 10,886 px
  newly above 3,000 m, concentrated −35°…−45°; 32 small components flagged >30% newly above the ice line; the
  largest riser (comp 84, median +2,201 m) was already fully above 3,000 m. **Polar-taper note:** risen summits
  exceed the tapered design envelope by exactly their rise (median 1,424 m) — the taper is no longer the effective
  ceiling where the fix fires. **Open before the medium rebuild: a window proof that driver v41's envelope
  rescale/`ceiling_zero_exceedance` gate behaves with post-taper-raised ceilings (queued, held until the LP/KT
  carve batches free the host's memory).**
- **THE WINDOW PROOF RAN (2026-10-06, builder V25PROOF; 3 windows, all four R129 sites, driver v41
  3955599c… unmodified, medium-chain args):** `ceiling_zero_exceedance` GREEN in all six runs — the named concern
  is clean. **On the CARVED surface the D47 moat closes where the author named it**: row 4 −57% depth-below-upland,
  island 25033 −35% with its azimuthal-mean moat flag clearing entirely, island 25032 −47%; relief preserved
  (range means move TOWARD the authored record; at-ceiling share ≤4.6%). Row 5 (upland 40001) got zero rise —
  it is one of the 27 no-neighbour-within-10 km components; consistent with R129-1(2)'s "occasional moat
  forgivable" (row 5 was the author's forgivable example), recorded as a known residual. **One stale gate found:
  `one_summit_per_lone` goes RED under the raise on lone-CLUSTER terrain (w2 7/7, w3 1)** — it compares tops to
  the PRE-raise record and treats equal-height lifted summits as ties; under R135-1 summits legitimately rise, so
  the gate must compare against the raised targets (and accept legitimate ceiling-ties in cluster components)
  while still catching growth BEYOND target+rise. **Driver v43 (gate-logic only; v42 is a burned name from the
  abandoned design-forcing experiment) ordered 2026-10-06**; null path = gate behaviour bit-identical on unraised
  fields. Plates `builder_V25PROOF/plate_w*.png`; full numerics `w*_analysis.json`.
- **DRIVER v43 BUILT, PROVEN AND INSTALLED (2026-10-06)**: `l3_mountain_lem_v43.py` (sha 64c9f18e…8847; patcher
  `_s12_patchers/make_mountain_lem_v43.py`, 1cf86fa1…). The gate now checks every near-top pixel against ITS OWN
  per-cell `lone_target` when the component's tie-spread exceeds 5 km (ordinary case bit-identical to v41). Null
  proof: w2 OFF — all four arrays AND all nine gates identical to v41. Acceptance: w2/w3 ON — gate green, 0
  genuine overshoots (7+1 flagged ties all legitimate), carved arrays byte-identical to v41's (gate-only, proven
  by hash). **The "lone 6 blow-out" was a red herring**: the old report displayed `z_rec` (2,470 m) but the gate's
  real reference `lone_target` was 4,788.845 m under OFF and ON alike — top within 0.045 m of target; v43's report
  now shows `target_used_m`. **Secondary note (Stage C, recorded not actioned):** v25's radius-local rise makes
  per-cell targets NON-UNIFORM within one connected cls-5 blob (observed 4,065→6,903 m in one component) — the
  carved result passes all gates and looks healthy on the window plates; flagged as a characteristic to watch at
  the pilot's H13/moat review, not a defect.

### 4.2 The control contract (amendment D)

Semantic controls are stored separately from derived rasters, in a versioned JSON with: persistent object IDs; process
type; geometry in **physical coordinates with a declared transform** (sheet pixel coordinates are carried as a derived
cache, not as the identity, so a local patch can refine without breaking IDs); topology (parent, junction station, receivers);
profile and width stations with **adaptive vertices** (curve control points, not a fixed minimum count); confidence; source
(reference card, ruling, author stroke id); constraints (hard anchor / bounded corridor / soft elaboration); the author's
selected version. Spatial noise is evaluated in **fixed world coordinates with fixed normalization domains** (a seed hash
alone is not enough: local centring or scaling changes overlapping samples).

| object | fields |
|---|---|
| `trunk` / `tributary` | id, parent, junction station and angle, centreline control points, order, width_left/right(s), floor depth(s) below the local upland, long-profile knots, process (`fjord_glacial`, `fluvial`, `structural`), `hanging` |
| `divide` | id, control points, crest band, breaks (stations), `shared_breach` (two trunks may share one breach with declared receivers; no cycles) |
| `quiet_area` | polygon, detail weight, preserved broad form |
| `focal_form` | polygon, kind, silhouette notes, allowed deviation |
| `grain` | polygon, strikes, correlation lengths, amplitude (only if E2b is adopted) |
| `anchor` | mouths, lake levels/outlets, protected summits, district extent, required connections (hard) |

The glacial **trough network** (overdeepenings, hanging tributaries, breached divides, lake nodes) and the **directed river
graph** are related but separate structures; a shared divide breach declares its receivers so no flow cycle or dangling
receiver can arise.

### 4.3 The ET district: three compositions, the sketch loop, and the previews (P6)

The district: ELA_TAREM-FD-1, 1.13 M km² land, −74° to −60°, 330°–350.5°, ~1,300 × 1,970 cells at ~1.17 km. **Before any
layout is drawn, the coast is measured**: the generalized coastline length at 25 km (PROPOSED) and 100 km smoothing,
embayment heads as candidate mouths, and the land depth from the coast to the inland taper. Trunk counts are then derived
from the reference cards' spacing distributions applied to that measured length (not from r1's "~700 km", which was an
assumption and wrong by an order of magnitude on the raster edge measure). The Norway window (59.5–64°N, 4.5–10.5°E) is a
~500 × 330 km sample; the district needs several reference windows along Norway's and British Columbia's coasts to get a
spacing distribution rather than one crop.

The three compositions keep R125's base profile and extent, the drawn ranges and lones, and the coast; they differ in valley
organization: **L1** few dominant trunks with broad quiet interfluves; **L2** several unequal glacial systems with hanging
tributaries and interrupted ridges; **L3** structural valleys following two local strikes. Each is delivered as a contextual
plate (locator, scale bar, lat/lon, legend, the question), an **unpainted base** and a **registered overlay** (the controls
drawn in stroke colours whose meaning is in the legend: trunk, tributary, divide, quiet area, focal form, erase) in the plate's
pixel frame with an affine registration to native cells, the reference panels at equal footprint and resolution, and the
measured spacing/branching numbers beside the reference band. **Previews:** the composition decision uses vector previews
(the overlays over the base hillshade and the R125 base); **terrain previews use the real production kernel** on the
district window with the chosen controls (the full context, the production T, dt and steps; a bounded run, measured). An
approximate preview, if ever shown, is labelled illustrative and shown beside the production prototype before any layout is
locked.

**The sketch loop:** the author draws on the plate (any tool that writes a PNG or an SVG over the base); the integrator
registers the strokes, interprets them into control edits (a table: stroke → object → change), shows the interpretation back
for a yes, saves it as a new control version, and runs the bounded elaboration (secondary branches, ridge breakup, asymmetry
inside the corridors) with the production kernel; the resulting geometry and profiles come back as a plate. A new artistic
choice never changes coastlines, ruled heights, endorheic exceptions or the rollout scope.

### 4.4 Build above, grade down: the bounded allowance (P5)

1. `z_target` = the approved macroform (R125 base, R94 bands, R19 variance, the drawn ranges) **plus the selected scaffold**
   (corridor floors, divides) with crest/floor bounds and required connectivity.
2. **Net lowering** `B̂(x)` is estimated under the matching regime, resolution, time basis and constraints (uplift during the
   run, deposition, boundaries) by the real kernel on the context window, and **validated on a second duration (half and full
   T) and on a second window**; smoothed per process unit at 20 km (PROPOSED); zero or negative where deposition dominates;
   masked at coasts, lakes, summits, floors.
3. `z_initial = z_target + B̂` inside feasible process units only; fixed water and base levels and protections untouched.
4. Report the fit's **signed bias, p50/p90/p99/max, spatial clusters, relief-spectrum change and connectivity change**, in
   absolute metres near zero local relief. The median-15% and 0.8–1.25 group-scale numbers from r1 are **initial diagnostics**,
   not gates.
5. **Reject a regime that needs large corrective fitting** instead of hiding it behind a good median; report infeasible
   crest/floor/outlet combinations rather than clamping.

### 4.5 Outlets and lakes: solve, then dimension (P4)

For each mountain-enclosed component ≥ 1,000 km² without an authorized terminal:
1. **Spill search**: candidate spill points on the component's rim (the lowest col and the next two), each with its receiving
   terrain traced on the final surface to a terminal (sea, lake node with proven outflow, authorized basin); a candidate whose
   receiver is itself closed is a chain, not a solution.
2. **Endpoint-consistent long profile**: from the floor band (R123-1) at the basin edge, through the col, to the receiver level,
   over the actual path length; concave, with the slope drawn from the process class and contributing area (fluvial outlet:
   slope decreasing downstream; PROPOSED bounds 0.5–8 m/km, to be set per case from the reference cards); feasibility: the
   required drop fits the available length; if not, the next candidate or a different receiver.
3. **Cross-section from depth and material**: wall angle by class (PROPOSED 25–35° for rock, 15–25° for fill), so a cut of
   depth d needs a horizontal wall run of d / tan(θ) per side; floor half-width from contributing area (PROPOSED 0.25–1.5 km);
   the transition width follows from the wall run, not the other way round.
4. **Dimensional cost** per candidate: excavation km³, fill km³, length km, loss of authored forms km², protected-feature
   contacts; weights PROPOSED and frozen before E4; the ledger records the chosen candidate and the rejected ones.
5. **Fill texture only within a drainage-preserving constraint** (the thalweg monotone; texture amplitude below the local
   fall); re-run the inventory after texturing.
6. The small-pit integrity stage enforces **component eligibility** (≤ 3 m depth, < 100 km²) explicitly; its numerical cap
   (30 m, PROPOSED) is a safety limit, not the rule.
7. An infeasible outlet returns the alternatives for diagnosis and the author's choice; it never becomes an unbalanced
   endorheic designation by default.

**Lakes:** each closed lake carries `dV/dt = Q_in + P_lake·A(h) − E_lake·A(h) − Q_out(h) − G(h)` with the units, the
seasonality basis (the 620-Earth-day year; pass-2 runoff provisional) and any authorized underground drainage (R105,
R80-2); a balanced level must exist within an acceptable lake area, else the case returns to the author.

### 4.6 The multiresolution contract (P7, amendment G)

Three linked products:
1. **The regional master** (the native sheets as now): authoritative for macroform, catchments, outlets, lake levels, divides.
2. **A named local-refinement queue**: each patch declares its intended map use, the feature dimensions it must resolve, the
   effective sampling (several cells across the feature's width; **4–8 for shape inspection, PROPOSED**, proven sufficient by
   a small resolution comparison), the parent generation and boundary heights/flows it inherits, and the persistent control
   IDs it refines. A patch cannot move a regional outlet or change a lake level. First entries: the selected R117-1 fjord
   mouths (the 100 m shore transition), the LP R13 mouths, the Sil craters, Titha, one canyon reach, the author's story places.
3. **Display products**: scale-appropriate generalized rivers and relief with the effective source resolution disclosed.
Narrow features (fjord U-sections, outlet reaches, river beds) are stored as **parametric geometry with station profiles**;
their actual sampled profiles are tested at each product resolution; coarse wet fractions and connectivity are defined so a
fjord mouth is not lost when aggregating. Reference acquisition stays proportional to the next decision; a family is checked
before an operator is applied to it (fjord, alpine/himalayan/andean, plateau/canyon, rift, volcanic, plains, lakes).

---

## 5. W0.5 and W3 — Proofs and bounded experiments

### 5.0 W0.5 — the four minimal proofs (before any network generator)

| proof | what | exit |
|---|---|---|
| **1 scaffold survival** | one hand-authored trunk (with a tributary junction) and one divide, as a control file, on the ET district window of the manifest, through the **actual v41 path** (the production T, dt, steps, fjord-detail set, `--fit-texture-preserve --ftp-guard`), then seam v6, E v5, F v9, interiors v11 pass A and integrity v5; stage arrays and effective K/uplift/threshold maps saved; geometry measured per stage | a stage table; the integration point chosen (§4.1); the driver hook built only if needed, with a null proof |
| **2 mountain-enclosed basin** | synthetic: a plain-floor basin with a mountain rim; nested basins; a receiving basin that is itself closed; real: ET components 1985 (yx 3567,3988) and the m2 205 (yx 2216,4239) | the v2 detector classifies by enclosure and spill chain; the floor-share test alone is shown insufficient on the synthetic case |
| **3 lake semantics** | a connected lake with a blocked outlet; a draining lake; an authorized closed lake (Alturasia's low basin as the real case) | lake labels cannot pass an unbalanced closed system; the balance equation runs with the provisional runoff |
| **4 completion semantics** | tiny scratch products: empty directory, partial result, stale input hash, red gate; an elevation/mask/vector edit after acceptance | none can be reused or promoted; acceptance recomputes; the location-stub resolution is tested against folder-exists skipping |

Each proof returns PASS / FAIL / INSUFFICIENT with hashes, deltas, plates, elapsed time and peak memory. A failed proof returns
the cause and the smallest integration change; no gate is loosened, no carve deepened to force a pass.

### 5.1 W3 — the experiment matrix (amendment F)

| order | single question | held fixed | result required |
|---|---|---|---|
| E0 | do authored controls survive the real pipeline? (= proof 1) | all process parameters | stage-by-stage geometric proof |
| E2a | does **geometry alone** (the scaffold in the pre-carve surface) improve hierarchy and comb structure? | K, uplift, channel thresholds, T, dt, context, normalization | matched render and metrics vs the no-scaffold run; heights and drainage preserved |
| E3 | does the bounded allowance reduce fitting damage? | the approved geometry and regime | small, localized corrections; tails reported; no displaced problem downstream |
| E4 | can one problematic basin receive a credible outlet? (components 1985 and m2-205) | protected forms, receiver level, floor rules | feasible grade/width/volume; verified final connectivity on the edited surface |
| E2b (only if a residual defect names it) | does one material/grain change solve it? | geometry and every other process field | independent benefit without F124's height/shape regression; bands stay withdrawn |
| E5 | does the selected treatment transfer? | the frozen recipe and controls contract | the Kethara holdout window and the Kal Torith small-cell window pass without retuning |

Windows: `scripts/s13_windows_v1.json` binds each to sheet, generation + sha256, core and context. **F124's band-test site
(yx 4142,4059) is on the ET pilot field m1, in ET's eastern belt, not LP**; the LP high-range window is a separate family
check (y4201–4317, x3393–3527). Because v41 forces a window's perimeter to outlets (line 1919), the **context** of every
window is fixed physically (the catchments closed) for determinism, and grid-shift/extent/resolution sensitivity is a
separate, labelled test. Time and memory are measured on the first context-sized run before any "sub-hour" promise.

---

## 6. W4 — Independent check (unchanged in substance)

A fresh `cearoi-runner-sonnet5` checker recomputes H1–H9 on the prototype windows with its own code, runs the corrected
ArcGIS procedure, performs the determinism and sensitivity tests separately, inspects the plates for hierarchy, confluence
continuity, asymmetry, quiet interfluves and repeated patterns, and returns PASS / FAIL / INSUFFICIENT per criterion with
coordinates. It never edits code or gates. The integrator saves the report.

---

## 7. W5 — The ET pilot, and W6 — the ten sheets

**Chain v4** = v3 plus: the control hook (if proof 1 requires it) and the scaffold stage; `--upland-allowance` if E3 passed;
the outlet designer between interiors A and the final integrity (interiors B/B2 outlet passes off); the small-pit integrity
eligibility rule; renderer v3 plates; `COMPLETE.json` per stage (schema, generation, status, input and code hashes,
parameters, seeds, output hashes, shape/dtype/units, completed stages, dependency bundle, acceptance state), written to a
temporary name and renamed atomically; **a stage is reused only when its record validates against the current inputs**;
infrastructure retries ≤ 2 for exceptions that left no output, never for a red gate; the acceptance producer last.

**Before m4 (the preflight, §11):** the tile dependency/invalidation inventory from the driver's own plan (`--plan-only
--tile-plan` on the new field against a reference plan generated from the archived F80 field and arguments), distinguishing
raw-tile reuse from re-fitting/recomposition; measured time and memory from the context-sized proof runs; the chain's stop
behaviour validated on scratch; the acceptance bundle and the author's plates specified. Launch detached, one heavy job at a
time, fresh scoped runner and checker, the integrator reviews every result, stop at a new hard failure or repeated visual
defect. Promotion only on the recorded `ACCEPTED(MEDIUM)` of the actual output and the author's recorded yes.

W6: the ten sheets one at a time in the r1 order, each with its invalidation inventory, its acceptance bundle and its family
check; the local-refinement queue is kept beside regional completion so the world is finished regionally before any patch.

---

## 8. W7 — The ruled downstream sequence, each with its own acceptance

1. **Fjords** (R117-1 at R120-1; `l3_fjord_extension_v1` now in `scripts/`): H10 plus a recheck of H2–H4, H8 and H3 on the
   carved surface → `ACCEPTED(FJORDS)`.
2. **Rivers re-derived** (R121-5; the graph of §4.2): H11 plus H3 (lake nodes), the coastal dependency ledger →
   `ACCEPTED(RIVERS)`.
3. **Stitch b2** (lib v2): its own final terrain acceptance on the master grid (heights, water, vectors, connectivity, the canon
   land figure) → `ACCEPTED(STITCH_B2)`.
4. **Bathymetry** B-0…B-7 (its package) → marine acceptance; the land bundle rechecked where coasts changed.
5. **GIS conversion** (the author's plan, Codex's track) consumes the accepted bundle.
6. **One combined climate pass** (R121-5 note) → river adjustments only at thresholds → `ACCEPTED(CLIMATE_ADJUSTED)` → final
   layers → `ACCEPTED(FINAL)` on the distributed terrain/vector/water bundle.

---

## 9. Tools, data, installs (P8; nothing installed by this plan; R119-2)

- **ArcGIS Pro 3.7 Spatial Analyst** is the first independent engine, with the corrected procedure of §3.2 item 7; its
  bundled GDAL 3.12 for GeoTIFF/VRT; the Pro map view for native-resolution inspection.
- **ETOPO**: `c1_etopo_windows_v1` hard-codes the 30″ surface product (URL, 1/120° step, 21,600 × 43,200). A **v2** must be
  product-aware (30″ surface / 15″ surface / 15″ bedrock; the 15″ products are tiled on NOAA's THREDDS, so tile indexing per
  window, the 1/240° step, orientation, nodata and the surface/bedrock meaning are validated against NOAA's product pages
  before any card is written). The R117-5 download authorization stands; **additional scope asked here**: the 15″ bedrock
  product for Greenland and the new families (Rockies, PNW/BC, Serengeti, Kilimanjaro, Kenya rift, Great Lakes land), and
  the USGS 3DEP / Copernicus crops of r1 §9 (unchanged request).
- **Requested installs, unchanged from r1** (scikit-image + shapely into the project Python; WhiteboxTools only when a named
  breach/fill question needs a second engine; QGIS optional).
- Standards: CF-style metadata in every record and ISO 19157 quality headings are documentation conventions, not conformance claims.

---

## 10. Roles (P10) and the process contract

| role | definition | does | never |
|---|---|---|---|
| integrator | this session | designs, writes briefs, reviews every number and plate, installs/promotes code into `scripts/`, edits root files | foreground runs > 1.5 h; adopting a lever on one metric |
| builder | **`cearoi-builder-sonnet5`** (new; Sonnet 5) | candidate code and proofs in its scratch workspace from a brief; null proofs; measured smoke tests | writes under `scripts/`, `rf1/`, the archive, `.claude/`, root; tracked runs; installs; gate changes |
| runner / checker | `cearoi-runner-sonnet5` | runbooks exactly; independent checks with own code | edits; ratification; relaxing a gate |
| bookkeeping | `cearoi-runner-haiku` | extraction, registry refresh, hash manifests | run-and-compare claims without the integrator verifying the outputs |
| Opus 4.8 | `cearoi-design-opus48` | **not requested by this plan** (R118: per-task permission) | — |

Work is bounded by **interface, proof cases and stop conditions**, not by line counts. The handoff §7 lessons remain in every
brief. One heavy tracked job at a time; at most two scoped agents; fresh agents with tight briefs; plates self-checked
against R117-2; preserve everything (the move policy is the triage document's, and it is a separate authorized operation).

---

## 11. The resource preflight method (replaces r1's hours table)

1. **Invalidation inventory first.** For each sheet: generate the reference tile plan from the archived F80 field and the
   recorded arguments (`l3_mountain_lem_v41.py --plan-only --tile-plan ref.json --sig-field-as <archived field>`), then the
   new plan from the chain v4 field (`--tile-plan new.json --tile-plan-ref ref.json`); the diff lists tiles that **re-roll**
   (changed dependency hash: the districts, any control or allowance cell, Stage C warp/blend/taper changes) and tiles that
   **resume**; re-fitting and recomposition are counted separately from raw growth (the fits are post-model and cheap).
2. **Measured rate.** From the context-sized proof runs (not the 60 k-cell core): cell·steps per second per worker and peak
   RSS per worker, at the production T, dt and steps, including preprocessing; cross-checked against the m1 anchor
   (district tile 8.5 M cells × 600 steps in ~4.5 h ≈ 3 × 10⁵ cell·steps/s in that process; the whole ET Stage D 9,119 s with
   the chain's workers).
3. **Projection.** Per sheet: Σ over re-rolling tiles of cells × steps / rate, scheduled over `workers ≤ min(cpu_budget,
   floor(memory_budget / peak_per_worker))` (BLAS/OpenMP threads counted), plus the measured downstream stage times (~1 h per
   sheet in m1), with a stated ±30% band until the pilot replaces it.
4. **Disk.** The pilot wrote ~11 GB of rf1 generations for ET (m1 + m2); plan ~6 GB per sheet plus Stage D work tiles; C: must
   keep ≥ 150 GB free, so the approved disk operation precedes W6.
5. **Stop behaviour.** Validated on scratch (proof 4) before the pilot; a killed chain resumes only from validated records.

---

## 12. Decisions needed from the author

Settled and not re-asked: layouts + occasional sketches; regional everywhere, finer in selected places; R117–R125.
Open, each answerable in a word when its plate exists:
1. The ET district composition (after the W2 plates), or a sketch on one of them.
2. Additional reference scope beyond R117-5 (15″ bedrock for Greenland; the new-family windows; the 3DEP/Copernicus crops).
3. Installs: scikit-image + shapely (pip); WhiteboxTools and QGIS only when a named need appears.
4. The endorheic slots per continent, once the inventory v2 and the continent map name the candidates.
5. The fjord thresholds for the new districts (ET 1,500 km²; KT/Maris/Sironia 500 km²) — a confirmation.
6. Authorization to start W0.5's builder and checker tasks (Sonnet 5; scratch only; no tracked run; ≤ 1 h CPU each).

---

## 13. Self-review of r2

- Every P1–P10 item has a concrete change (§0.1) and a place in the plan; the review's amendments A–H are each adopted or
  answered (A → §0.0; B → §5.0; C → §2; D → §4.2; E → §4.4–4.5; F → §5.1; G → §4.6; H → §3.2 item 7, §9, §10, §11).
- No new threshold is presented as a ruling; the status column names each one's standing.
- The expensive run still comes after the proofs, the composition choice, the experiments and the independent check.
- Verified this evening rather than narrated: the driver's reader and pre-raise lines, the downloader's constants, the F124
  site attribution, the ET district size and coast, the installed-script hashes, the m3 state, the running processes.
- Remaining risks: the control hook may need to reach into the group fits and Stage E as well as the pre-raise (proof 1
  tells); the production-kernel preview of a composition is itself a bounded run of hours on the full district context
  (measured first on the proof window); arcpy may not check out Spatial Analyst outside the application; the host crashes.

---

## Appendix A — First-task briefs (ready to paste; each needs the author's go, §12 item 6)

### A1 — Builder brief: W0.5 proof 1, scaffold survival through v41 (`cearoi-builder-sonnet5`)

```
You are the scoped builder for Cëaroi S13 proof 1 (plan r2 §4.1, §5.0). Workspace: <scratchpad>/builder_P1/ only.
Inputs (read-only; hashes in scripts/s13_windows_v1.json): the ET pilot field rf1/uplift_field_20261003_m1_ela_tarem,
fjord regions rf1/fjord_regions_20261003_m1_ela_tarem, partition partition_20260925_v17e_ela_tarem, the driver
scripts/l3_mountain_lem_v41.py, the chain's recorded ET Stage D arguments in scripts/s12_medium_stage_args_v1.json plus
"--fit-texture-preserve --ftp-guard --fjord-detail --fjord-detail-set rel=24:0;kvar=0;peakfit=1;t=50".
Window: ET_district_comb from the manifest; enlarge the CONTEXT until the core's catchments reach the sea inside it (report
the final box and cell count). Use --window and --work under your workspace; never touch rf1/ or the archive.
Task: (1) hand-author ONE trunk with ONE tributary junction and ONE divide as a control JSON per plan §4.2 (physical km;
widths at 3 stations; floor depth 300 m below the local upland; divide crest band +150 m), rasterize them into a COPY of the
field (z_start corridor lowering with a smooth wall profile; divide raise) in your workspace; (2) run v41 UNCHANGED on the
window with the field copy, then seam v6, glacial v5, plains v9, interiors v11 pass A (the chain's flags) and integrity v5,
each on the window outputs; (3) save at every stage: the surface, and at Stage D the effective K, uplift and channel-
threshold maps and the pre-raise surface (patch a COPY of v41 in your workspace to dump them if needed; null-prove the copy);
(4) measure per stage: corridor centreline position error (km), retained depth and width at the 3 stations, junction
continuity (bed monotone through the junction), divide crest retention (m), and the same for a no-control run of the same
window; (5) render native-cell hillshades per stage (renderer v3) with the control overlay.
Return: the stage table, the plates' paths, elapsed time and peak RSS of each run, the context box, hashes of every input and
output, and your reading of WHERE the design is lost (pre-raise, run, fits, E, F, interiors, integrity). Build no network
generator. Do not enlarge the seed to force survival. Do not change any gate. Install nothing.
```

### A2 — Checker brief: proof 1 (`cearoi-runner-sonnet5`, fresh agent)

```
Check builder_P1's proof 1 report against its files (plan r2 §5.0). Recompute the stage table with your own code from the
saved stage arrays and the control JSON; confirm the context box closes the core's catchments (flow from every core cell
reaches the sea inside the box on the integrity surface); confirm the null proof of any patched driver copy (np.array_equal
with the flag off against v41 on the same window); confirm hashes. Report PASS / FAIL / INSUFFICIENT per measure with
numbers and coordinates. Change nothing. Install nothing.
```

### A3 — Builder brief: W0.5 proofs 2–3, inventory v2 semantics (`cearoi-builder-sonnet5`)

```
Workspace <scratchpad>/builder_P23/. Source: scripts/c1_s13_basin_inventory_v1.py (copy to c1_s13_basin_inventory_v2.py in
your workspace). Add: (a) per component the spill point, spill elevation and spill target component (chain until sea, lake
node or no target); (b) enclosure classification per plan §2.1 H3 (floor share; rim ring within 30 km; R124 interior extent
from the interiors report when given; mapped mountain districts); (c) lakes as nodes (bed from lake_id cells, level from the
elevation surface, inflow from the provided L8 runoff npz when given, outlet cell if the flood finds one); (d) continent id
per component from a provided raster (optional). Proof cases: synthetic 1 (plain floor 2,500 km² inside a 1,000 m mountain
rim, sea outside); synthetic 2 (nested basins; receiver itself closed); synthetic 3 (lake at the centre with no outflow);
real: ET baseline components 1985 (yx 3567,3988) and the m2 component 205 (yx 2216,4239) on the manifest's surfaces.
Return: v1 vs v2 classification on each case, the code and hashes, elapsed time and memory. Change no gate; install nothing.
```

### A4 — Builder brief: proof 4, completion semantics (`cearoi-builder-sonnet5`)

```
Workspace <scratchpad>/builder_P4/. Build a 150-line chain shim that writes COMPLETE.json per stage (plan r2 §7 schema),
atomically (temp name + os.replace), validates it against the current input hashes before reuse, and a tiny acceptance
stub. Proof cases on scratch products: an empty output directory; a partial result (missing one file); a stale input hash;
a red gate; an edit of the elevation, of the water mask, of a vector ledger after acceptance; a moved folder replaced by a
location stub (must NOT be treated as an existing output). Return the case table (reused? promoted? invalidated?), the code
and hashes. Install nothing.
```

### A5 — Runner brief: the invalidation inventory for ET (`cearoi-runner-sonnet5`; after proof 1)

```
Generate the reference tile plan for ET's F80 Stage D (field rf1/uplift_field_20260927_v2_ela_tarem, the recorded arguments
of scripts/s12_medium_stage_args_v1.json) with l3_mountain_lem_v41.py --plan-only --tile-plan <ws>/ref.json, and the new
plan for the chain v4 field with --tile-plan <ws>/new.json --tile-plan-ref <ws>/ref.json. Report per tile: bbox, cells,
resume/re-roll, and the reason (dependency hash changed in which inputs). Sum the re-rolling cells. Nothing under rf1/.
```
