# Cëaroi S9 audit: readiness for L3–L9, habitability, flat overlays and globe

**2026-09-22 · Codex audit and proposal · no production or canon changes**

**Recommendation: repair and verify the model handoff before running the proposed climate experiment.** The approved native terrain is a substantial, reusable foundation. The immediate S9 sequence—run the port, test the ridge for warmth, then port winds and the thermal chain—cannot yet answer the author's question. There are reproducible implementation defects, missing passage contracts, old calibration targets embedded in the proposed source chain, and a mismatch between what the ocean equation models and the steering mechanism being tested.

This does **not** establish that Cëaroi is too arid, that the authored ridge is badly placed, or that the approved heights should change. There is no validated current-map climate result from which to draw those conclusions. Nor does this audit require a research-grade GCM: the aim remains a defensible, internally consistent worldbuilding model with useful maps and honest uncertainty.

The review began with the [S9 session record][session], reconciled it with the ruling chain and active plans, inventoried the project, and examined the current and historical model dependencies. R47's explicit **“re point the chain, do not run yet”** still governs the held solve. Its later session-record next-step list is not new author authorization. No production solver was run in this audit.

## Authority and scope

The author clarified in this conversation:

- **620 Earth days; provisional 24° obliquity** remain the baseline.
- **Retain R14 and the regional goals.** Global mean about 13.9°C and 0.5–3% true desert are design goals, not numerical values to force into a calculation. Comfortable temperate land and rainforest remain desired outcomes.
- **Use both climate classes and seasonal comfort measures:** heat/cold, humidity, reliable freshwater and growing season. The author accepted this scorecard scope during the audit; specific numerical comfort thresholds remain to be defined openly.

These clarifications are recorded here for the integrator; root canon and ruling files were not edited. [R14][r14] controls the climate objectives; R40 controls terrain approval; R43–R47 control the recent marine decisions. The [high-detail build plan][detailplan] supplies the native-detail → physics → consumption architecture and 16 seasonal phases. Older specifications of L9 as “biomes” must yield to the current L9 **storms/hazards** track; biological biomes belong to the later track.

**Coverage:** 6,494 reachable files, 128.51 GB of listed content, and 2,052 text files searched across all top-level project areas. Backup archive member lists were inventoried. Detailed review concentrated on the governing documents, recent bathymetry/wind/ocean scripts and arrays, legacy climate/hydrology/storm code, and the delivery architecture. This is a whole-project inventory and text scan with a targeted deep audit, **not** a claim to have opened every raster or verified every byte of 128 GB. Nine third-party package directories were inaccessible, and one long-path third-party reference JPG could not be statted. The evidence records these limits. No project-science file was identified as inaccessible.

Evidence: [inventory][inventory], [measured probes][evidence], [supplementary probes and source hashes][supplement], [audit script][probe], [supplement script][probe2]. Fourteen reviewed scripts were also preserved as small text snapshots beside the evidence. The probes used Python 3.12.14, NumPy 2.3.5 and Pillow; they did not require importing or running production scripts. SciPy was unavailable in the audit runtime, so no full sparse solve or historical production suite was rerun.

## What stands up

The R25/R32 repair work, protected drainage/bed rules, boundary contracts, versioned freezes and R40 approval of all eleven height sheets are significant progress. This audit does not reopen those approvals or claim to have rerun their complete gate suites. The ET correction and Sil craters have explicit provenance and current generations.

Independent array checks confirm that **bed v5's land mask matches the world stitch**, its area-weighted mean ocean depth on the modeled frame is **3,833.999995 m**, and its deepest bed cell is **−12,000 m**. The authored depth constraints are therefore realized numerically. Fitting these explicitly authored geometry constraints is legitimate; it is different from silently forcing climate outputs to old derived figures.

S9 correctly invalidated the old map-derived climate, retained superseded generations, recorded the absence of 2-D wind forcing, and removed the obsolete R_CHAN brake. The marine proofs are useful component evidence. The remaining issue is carrying those contracts into the actual consuming models and distinguishing measured gates from declarations.

## Findings

Priority **P1** means resolve before interpreting a production climate or habitability comparison. **P2** means resolve before declaring the corresponding layer or final artifact complete. “Confirmed” denotes source/data evidence or a reproduced counterexample; “method limit” denotes a conclusion the current method cannot establish.

### F01 · P1 · The ocean port changes island drag and drops important diagnostics

**Confirmed bug.** In the [ported island loop][port-island], `(i,j)` indexes **land**, while `(ii,jj)` is the neighboring wet cell. The coefficients use `r_field[i,j]`. Land elevations become the 100 m minimum depth in the earlier depth conversion, giving island boundaries very large artificial drag. The [original loop][old-island] instead evaluates drag on the wet-side ring.

Reproducing the port's resampling and depth conversion on the current bed gives 28,070 shoreline faces before the significant-island size filter. The median land-side/wet-side drag ratio is **32.37**, the 90th percentile **40.36**, and the maximum **55.25**. These are coefficient ratios, **not measured transport errors**; no solve was performed.

The wind-circulation discretization also changed. The old tangent/sign expression deserves its own verification; blindly copying it back is not enough. Require a rectangular-island fixture with uniform and latitude-varying stress, wet-side coefficients, contour orientation, and a periodic-seam case. Compare assembled operators on the same synthetic geometry before attributing changes to the new map.

The port reports the global range of ψ, but drops the old residual diagnostic and does not implement named ACC/gyre sections. `south_psi` is computed but unused. A ψ range alone does not provide the named transports promised in S9. Add finite/residual checks, physically defined transport sections, boundary and island circulation residuals, and resolution sensitivity appropriate to the decision. [Output block][port-output].

### F02 · P1 · Minith's authored passage exists in a report, not in the ocean operator

**Confirmed integration gap.** Bed v5 explicitly delegates Minith to a face contract: 100 km full section, 60 km passable, −500 m floor, with shallow shoulders/rocks. The gate script says the solver consumes that contract. The [ocean run][port-input] reads bed and winds NPZs; it never loads or applies the face contract.

A point probe near the recorded throat on the solver grid is **wet, about 1,050 m deep**. This audit does not claim the passage is closed: the problem is that a raster opening is not the authored hydraulic section. The 9×9 neighborhood and exact sample are in the evidence.

Make named passages first-class inputs to the consuming grid: edge widths, sill depths, connected water-body IDs, and exchange/heat transport. Test Minith at every consuming resolution, including conservation across the contracted faces. PASS-NORTH needs the same treatment once its provisional alternatives are defined. A successful P1 component proof does not establish that L4 consumes it.

### F03 · P1 · Trench tails can replace distant shelves with abyssal depth

**Confirmed formula defect.** The [trench operator][trench] computes a Gaussian addition, then applies:

```python
depth = where(wet & (add > 0), maximum(depth, 4250 + add), depth)
```

It approaches **4,250 m**, rather than the pre-existing bed, as distance increases. A 100 m shelf 600 km from an axis becomes **4,250.000629 m** in the counterexample; at 1,000 km the positive tail still produces **4,250 m**. Subsequent shelf shaping and global mean adjustment can conceal this intermediate destruction without making the operator correct.

Use an explicit influence region and a profile that returns continuously to the pre-existing local bed; preserve authored shelves, straits and basin features outside that region. Verify the far-field identity, cross-sections, footprint and target depth before re-tuning the global mean. Revalidate any marine geometry altered by the correction.

The final coastal-depth diagnostic is included in the evidence, but is **not** treated as proof that every deep coastal cell is wrong: real active margins can be steep. The small counterexample independently establishes the defect.

### F04 · P1 · “Nine numerical gates green” substantially overstates what was tested

**Confirmed validation gap.** [Gates 3, 5, 6, 7 and 9][gates] contain unconditional `pass: True`. Passage consumption is untested; sediment is explicitly absent; reference character and physical consequences are mainly prose. Gate 4 checks deepest cells inside broad geographic boxes, not arc–trench pairing or complete axes. Gate 1's “land bytes identical” checks elevations on the supplied mask, not equality of the masks themselves—although this audit independently confirmed that current masks match.

The seam gate accepts an average first/last-column difference below 400 m. The current reported mean is about 358 m and maximum about 2,241 m. Adjacent columns need not be identical, but this test cannot distinguish a legitimate gradient from a seam defect. Compare periodic derivatives and local neighborhood continuity, including wet-only and polar joins. Tripling the raster before connected-component counting also does not directly report unique spherical components or area-weighted ocean shares.

Replace the aggregate claim with **pass / fail / deferred / not applicable**, each tied to a measurable requirement. Structural stage B may legitimately defer sediment and detailed marine character, but those cannot count as passed final marine gates. Gate 10 remains pending author appearance review; this audit supplies no substitute approval.

### F05 · P1 · The proposed ridge test cannot yet establish northern warming

**Method limit and sequencing error.** In the [ported interior equation][port-operator], depth affects local drag `R_B/H`; the operator otherwise uses a local Cartesian Laplacian and planetary β. It does not represent topographic potential-vorticity steering (`f/H`) or the coupled stratified response. A ridge can change the result through drag, but this is not a validated test of the stated isobath-steering mechanism. Topographic vortex stretching is a distinct dynamical effect. [MIT ocean dynamics text](https://ocw.mit.edu/ans7870/textbooks/Wunsch/Edited/10.1-10.4.pdf).

The annual barotropic ψ output also contains no temperature or heat transport. “Run L4, test whether the ridge delivers warmth, then port the thermal chain” reverses the dependency. Testing the ridge before making even a coarse candidate geometry is circular.

Retain the Stommel solve as a wind-driven baseline if useful. Before using it to choose ridge or sill placement, establish a minimum adequate depth-aware method with an idealized ridge/sill test, or explicitly limit the experiment to friction sensitivity. Adding Munk viscosity alone does not supply the missing steering mechanism. Build a **coarse candidate ridge** for matched control/candidate experiments; reserve detailed geological production until the candidate survives a coupled heat and regional-climate comparison.

The older [scope decision][stopping] reasonably limits computational ambition, but its ±1.5°C northern coastal spread now matters: Sironia/Maris coastal improvement is the actual decision being tested. A change smaller than the experiment's numerical and parametric spread should be reported as unresolved. A fully converged GCM is unnecessary; decision-relevant uncertainty cannot be waived using planetary averages.

### F06 · P1 · The “trench can only dry a coast” rationale is unsupported

**Mistaken generalization.** R47 preserves the author's candidate choice and right to move the third trench. Its categorical drying explanation is integrator interpretation, not the author's verbatim physical requirement. Coastal upwelling depends on wind relative to shoreline orientation, offshore Ekman transport, stratification and local circulation; a deep trench does not by itself establish the sign of coastal rainfall change. [NOAA's upwelling explanation](https://oceanservice.noaa.gov/facts/upwelling.html).

The current wind is zonal. “Trades/calm” versus “onshore westerlies” along a broadly north–south west coast is insufficient to diagnose alongshore-stress-driven upwelling. Nor is the 11.5–12 km trench floor automatically the source of water reaching the surface.

Keep the R47 Karas Guran subtropical placement as the **authored candidate**, preserving its caveat. Replace “already dry, near-zero marginal cost” with a hypothesis tested using shoreline normals, seasonal 2-D stress, upper-ocean response, SST and moisture transport. Ensure the relocated trench also has a consistent tectonic margin and arc/plate relationship; climate preference alone cannot supply those.

### F07 · P1 · The legacy chain forces old climate outputs that its handoff calls emergent

**Confirmed source/document contradiction.** [EBM v20][ebm-fit] fits warm albedo and outgoing-radiation parameter A to **14.20°C and 0.31506 albedo**. The objective explicitly contains deviations from those values. The [legacy handoff][oldhandoff] and stopping document describe them as emergent. They are calibration targets in the source proposed for reuse.

[L6][rain-fit] likewise multiplies the entire precipitation field by `980.6 / modeled_land_mean`, restoring old canon's land-mean rainfall every run. This does not directly fix desert share, but it suppresses one important response to the new geography. Simply changing the temperature target to 13.9°C would preserve the methodological problem.

Separate physical inputs, Earth calibration, explicit scenario choices and derived outputs. Remove the silent old-map normalizations from the new baseline, or disclose them as deliberate scenario constraints requiring an author decision. Report pre/post-calibration values and budgets. Earth calibration itself needs enough independent diagnostics: fitting three parameters to only two scalar metrics does not uniquely identify the transport coefficient.

Planetary stability is useful, but repeatedly fitting global mean/albedo cannot independently prove their insensitivity or the stability of the coupled system. Report regional temperature, ice, rainfall and transport changes as well. Keep the author's 13.9°C and desert goals in the scorecard, not buried in fitting code.

### F08 · P1 · The chain needs an explicit data contract, not just new file paths

**Confirmed dependencies and unresolved provenance.** The port writes `psi_annual.npz` with key `psi` on 656×1312; [thermocline v20][thermo-input] expects `psi_full` on the old full grid and defaults to **l4_ocean_v13.npz**. [q_ocean][q-input] still has v17/v19 defaults. The legacy runner sets several overrides, including B_SEA=15, but standalone `sea_temperature_v20` defaults to 3.1 while q_ocean defaults to 15. Context lost during a port can silently change the model.

[make_chain][generator] already records this class of failure and rewrites internal version strings. Reuse that lesson, not the generator unchanged: its external whitelist deliberately retains old land/water classes, elevations, northern-basin masks and helpers. Those must be replaced too. Seed fields from an old map need an explicit initialization adapter and sensitivity check, never a silent long-lived fallback.

The [prior-work survey][survey] says h₀, g′ and B_sea “travel.” [thermo_constants][thermo-derive] instead derives h₀ from wind pumping, basin length and stratification, and g′ from temperature-dependent density. Their **methods** travel; 318 m and the old g′ profile do not. B_sea is an empirical model choice whose prior hydraulic/absorption agreement does not validate the new map. R_B/R_EDDY are model parameters, not immutable planetary constants.

The current EBM v20 and EBM-2D v20 source hashes differ from the source hashes recorded for the frozen v24 chain; ten other compared files match. Line-ending normalization does not explain the two mismatches. This proves a provenance mismatch, not which scientific change caused it. Do not label a current-source port an exact reproduction of frozen v24 without reconciling the differences.

Use one versioned input graph with explicit schemas, units, coordinates, phase times, water-body IDs, source hashes, producer/version and status. Reject stale or missing inputs instead of falling back. The old loop's acknowledged non-convergence remains a limitation to evaluate on the new graph, not an assurance inherited with the scripts.

### F09 · P1 · The wind field is prescribed; several “confirmations” are not independent

**Confirmed.** [S9 winds][winds] set the westerly center to **42.5°** in the Gaussian recipe. The `zonal_wind` function does not consume the computed Hadley width, radius, rotation or tilt. Re-evaluating that function reproduces the stored wind exactly. The 24.6° calm latitude is a zero of the selected Gaussian combination, not an independently derived consequence of the new map.

The Ωa scaling is a conditional approximation. Hadley-width theory also depends on thermal contrast, gravity and atmospheric depth; it cannot establish an invariant terminus from Ωa alone. [Williams, NOAA/GFDL, 2006](https://www.gfdl.noaa.gov/bibliography/related_files/gw0603.pdf). The author-approved planetary constants remain valid, while this derived circulation claim requires its assumptions to be stated.

The script declares tilt **21°**, and uses air density **1.40875 kg/m³**, versus the intended provisional **24°** and v3's **1.435 kg/m³**. Density alone lowers stress by about **1.83%**. Tilt is unused in wind construction: migration is separately fixed at ±13°. The unshifted “annual” wind differs from the mean of its four snapshots by as much as **4.27 m/s**. Four samples need not equal a physically integrated annual mean, but the current annual/seasonal relationship is undeclared.

The [S9 canon-validity audit][validity] also lists 616.5 Earth days and 21° as surviving constants. The author has now confirmed 620 Earth days and provisional 24° instead. Correct the shared constants record and all consumers together; declaring the planetary block unchanged did not resolve which version was authoritative.

Build a consistent seasonal forcing model using the current constants and explicit assumptions. Integrate stress over phases—mean of `|u|u`, not merely stress evaluated at mean wind. Porting the older 2-D L5 provides spatial structure but **not seasonal reversal**; its own handoff declares annual-only winds. Label prescribed belts as prescribed and validate them independently.

### F10 · P1 · Current geography needs a physics adapter and a current marine candidate

**Confirmed state mismatch.** [Bed v5][trench-sites] still places the third deep at **B10, Kethara west**. It predates [R47][r47], which moves that candidate to **Karas Guran west, −12° to −35°**. B7's northern protected province must remain deliberately spared. Running bed v5 can be an explicitly labeled historical control, but cannot realize the latest candidate without an updated generation.

Stage-A documentary reconciliation is not completion of all operational tectonic inputs. Spreading axes, transforms/crust-age treatment, local arc–trench pairing, PASS-NORTH dimensions and the authored Titha regional build remain work. The arc trench mask uses a global distance percentile to approximate “outboard,” rather than a local paired arc geometry. Ridges and marine stages after the structural bed are declared incomplete.

The author approved preserving the stitch while reporting area from the area-preserving measure. That scalar correction does not change the physics mask. The port's resampled full-sphere mask has **31.52% land**, versus the accepted reporting figure **28.9%**. Thermal capacity, evaporation and coastal exchange still see the former. Preserve approved visual geometry; propose a separate fraction-aware physics adapter using native dry-land, lake and ocean areas, with explicit topology for narrow features. Do not silently erode coastlines to hit a percentage.

The polar adapter inserts an all-land south cap at 500 m and an ocean north cap at −4,000 m. Its cited Polnaria report is checked for existence but not consumed; that report references older v12/partition-v2 inputs. A full south cap is about **32,674 km² larger** than even that report's off-grid land estimate, and it discards the actual polar elevation/coast pattern. Use approved native Polnaria and an explicitly provisional northern bed, with correct spherical bounds and joins.

Current world NPZs contain elevation/bed, land and owner, but no separate freshwater fraction or lake IDs. Treating lake surfaces as land is intentional for L3 and ocean exclusion; L6/L8 still require their freshwater identity. Re-derive hypsometry from area-weighted **native approved detail plus world-only islands and polar coverage**. Coarse-cell averages cannot reproduce native elevation percentiles or mountain-band areas.

### F11 · P2 · Calendar and classification conventions still disagree

**Confirmed.** The required axis is 16 phases. Legacy L6/L7 use 12 phases, then `round(620/30)=21` samples labeled as 30-Earth-day months. Summing their nominal durations yields **630 days**, a **1.61%** excess; the warmer half-year is 10 bins while the other half is 11. The [v3 constants document][constants-month] still says 30 **local** days, while the [build instructions][calendar] explicitly require 30 **Earth** days.

Store actual phase times and duration weights for the 620-day year. Derive the annual map and four display snapshots from the same seasonal solution. Compute fixed-duration temperature/rainfall windows deliberately—for example, twenty 30-day intervals plus a weighted 20-day remainder for totals, and appropriate cyclic windows for classification. Do not count a 38.75-Earth-day phase as a 30-day Köppen month. Keep the project's 360-Earth-day comparison rate distinct from 620-day totals and SI discharge rates.

The legacy L7's piecewise aridity-seasonality rule is preferable to a conflicting continuous shorthand in the build instructions; preserve the actual standard classification logic while fixing the time basis. Recompute class fractions with area weights and freshwater exclusions. Report BW separately from all B climates: the 0.5–3% goal is **true desert**, not steppe plus desert.

### F12 · P1 for reuse / P2 for delivery · Legacy L8 cannot supply trustworthy rivers unchanged

**Confirmed mathematical and labeling errors.** [Legacy hydrology][hydro] calls `clip(1 − φ/(1+φ)^1.2, 0, 0.7)` a Budyko–Fu runoff fraction. For PET/P of 10, 100 and 1,000 it returns **0.437, 0.607 and 0.700**: runoff rises in the very dry limit. For the usual zero-storage Fu balance, `Q/P = (1+φ^ω)^(1/ω) − φ`, which tends toward zero as φ becomes large for ω>1. [HESS formulation](https://hess.copernicus.org/articles/26/589/2022/hess-26-589-2022.html).

Other reuse problems: blanket depression filling would erase protected closed basins; “basins” are connected positive-discharge land, not outlet catchments; `discharge_lossaware = discharge * 0.8` is an unexplained universal loss; the annual-seconds divisor is about 365 days and requires an explicit precipitation basis. The script does use locally weighted accumulation—this audit does **not** accuse it of using one global runoff weight.

Adapt the already repaired metric terrain/routing infrastructure where appropriate. Use named lake ports, real endorheic exceptions, native-frame metrics and explicit boundary connections before conditioning the DEM. Build catchments from receiver/outlet IDs, route physically valid runoff, and close lake/storage and wet/dry-season water budgets. Include world-only islands and Titha. The renderer must consume these rivers; it must not independently invent an alternative drainage network or re-incise approved terrain.

### F13 · P2 · Storms and comfort diagnostics are still missing deliverables

**Confirmed scope gap.** [Legacy L9][storms] uses twelve months plus four aggregate seasons under an array length of 16; these are **not sixteen equal seasonal phases**. Its warm-water cyclone potential is a simple SST/latitude mask, with “SST” sourced from an air-temperature product. It does not fulfill the current plan's shear proxy, storm-track/monsoon treatment, tornado-favorable zones, polar behavior and declared interannual analogs.

Build the agreed L9 as a clearly labeled hazard climatology from the current ocean/atmosphere fields. Distinguish supported seasonal propensity from unmodeled event frequency/intensity. Add the plan's RH, cloudiness, snow, sea ice, frost, growing-season and diurnal-range diagnostics with explicit approximation limits. Seasonal phase means alone cannot establish daily extremes or exact frost-day counts.

Köppen C+D area is useful but not a complete measure of comfort: severe continental winter, hot humid summer, water shortage and storm exposure can be concealed inside broad classes. The author confirmed during this audit that both climate classes and seasonal comfort measures should be used. The scorecard below keeps these separate. It also keeps rainforest opportunity distinct from human thermal comfort; maximizing both involves regional trade-offs.

### F14 · P2 · The path from approved detail to flat overlays and globe is incomplete

**Confirmed implementation gap.** The [active architecture][planes] calls for native detail and an **8192×3848 detailed world**, a coarse physics plane, then one shared downscaler/query/render pipeline. The current stitch is **1024×481**. Upsampling it into the larger ocean solve does not restore the approved native terrain, although that native detail remains available.

The scan found no implemented `downscale.py`, `query_location_v3.py`, or current interactive globe application. Historical query/render code exists. The [old renderer][renderer] still points at old hires/sketch products and uses OpenCV-based terrain/hydrology processing, including additional carving; it cannot simply be revived as the R40 approved-terrain renderer. R10's scipy-port requirement for erosion must be respected.

Complete a shared adapter: fine-minus-coarse elevation corrections to avoid double lapse, conservative precipitation/runoff treatment, reclassification rather than bilinear interpolation of categorical Köppen codes, geographic vector rotation, and seam/pole checks. Treat downscaled climate as a parameterized estimate, not kilometer-scale resolved weather. All eleven flat sheets, world-only islands/Titha, map queries and globe readouts should consume the same versioned fields.

The final acceptance package must include detailed world/continent/region relief with L3–L9 overlays, legends and provenance; four seasonal views plus annual products; a 16-phase interactive globe with layers, coordinates, pins/distances, polar coverage and river vectors; and matching map/query/globe readings at known sites. The older Artifact/Three.js recipe is a delivery proposal, not an implemented artifact. Choose a currently available delivery method when building it.

### F15 · P2 · The sole current-build pointer has contradictory “current” states

**Confirmed governance defect.** The [manifest opening][manifest] still names v13 as current, S8 as the handoff and S6 as governing plan. Later rows retain v14 “awaiting sign-offs” despite R40 approval, alongside newer entries. A reader can obey “read the sole pointer” and still select the wrong generation.

Have the integrator produce a compact authoritative current-state table or machine-readable manifest with exactly one selected generation per product, explicit approved/candidate/superseded/deferred status, and dependency hashes. Keep history separately. Reconcile the open-question list against already recorded rulings instead of repeating stale questions. S9 bathymetry/wind/ocean methods also need the derivations and provenance required by the master prompt; the numbered derivation sequence currently stops at 27, the marine proofs.

This audit remains in ChatGPT/ under R14's integrator boundary. It proposes repairs and acceptance gates; it does not promote candidates, change canon or reopen settled naming/terrain decisions.

## Prior work: disposition rather than wholesale adoption

| Prior work and date | Useful contribution | Disposition for the new build |
|---|---|---|
| R25/R32 audits and S7–S8 repairs, Sep 18–21 | Metric geometry, protected classes/ports, boundary contracts, freezes and regression fixtures | Preserve approved results and reuse applicable tests; extend adapters without silently regenerating terrain. |
| Heights v14/v15 and world stitch, Sep 20–21 | Approved native relief and integrated geography | Carry native heights; distinguish coarse stitch from the still-needed detailed world and physics fractions. |
| Marine annex and P1–P3 proofs, Sep 20–21 | Authored throat, margins/ridge techniques, staged detailed seabed plan | Reuse component methods; prove actual consumption and finish structural/detail stages. |
| S9 bed/winds/port, Sep 21–22 | Current-map candidates, preserved generations and explicit debt | Repair F01–F10 before treating them as production climate inputs. |
| Legacy ocean/thermal chain v13–v26, Sep 13–15 | Island-rule structure, bounded transport solvers, budget diagnostics, Earth benchmarks and defect history | Selectively port after schema, calibration and provenance audit. Old outputs are comparisons, not targets. Non-convergence is acknowledged prior work. |
| Legacy L6/L7 v23–v26, Sep 15 | Directional moisture transport, orographic rainout, asymmetric monsoon, corrected rate basis and elevation lapse | Retain useful mechanisms, remove old mean-rainfall forcing, rebuild seasons and verify classification. |
| Legacy L8/L9 and query/render code | Candidate interfaces, routing/render concepts, historical failure examples | Do not reuse numerical products or formulas without repairs. Implement the current layer scope and shared consumption contract. |
| Old canon, archives, source art and reference collections | Intent, historical comparisons, appearance and physical analogs | Retain provenance; do not let older labels override later author decisions. Visual references do not independently validate physical outputs. |

## Recommended next sequence

1. **Reconcile authority and freeze the audited baseline.** Record the author's 620-day/24° clarification, R14 goals, current generations, R47 candidate geometry and “not run yet” status. Separate authored constants, empirical parameters, scenario levers, derived quantities and hypotheses. Keep visual R40 terrain fixed.
2. **Repair the handoff and its tests.** Correct island coefficients; verify contour forcing; consume passage contracts; define masks/fractions, lake identities and polar inputs; repair trench locality and implement the latest candidate in a new generation. Replace unconditional gates. Complete input schemas and producer hashes across the selected chain.
3. **Demonstrate model adequacy on small fixtures.** Constant-depth basin, island, spherical seam/pole, controlled ridge/sill and constrained strait. Verify mass/heat budgets, residuals, expected response and mesh sensitivity. This is the appropriate point to decide whether the existing ocean method needs a bounded extension.
4. **Prepare a complete current-map seasonal baseline.** Current-constant radiation/EBM, 2-D 16-phase winds, ocean/thermocline/heat chain and provisional L6/L7, without old-map target fitting. Define cold-start and iteration rules. Report regional as well as global stability and seed sensitivity. Honor the existing run hold until the author releases it; the audit itself does not release it.
5. **Run matched design experiments after that release.** No-ridge versus coarse R47 ridge; provisional PASS-NORTH alternatives; candidate trench comparisons if still needed. Use the same forcing, calibration and stopping rule. Measure regional heat delivery in PW, SST, seasonal air T/P, BW area and comfort measures. Run the already proposed 22°/24°/26° tilt comparison at a declared resolution/criterion, retaining 24° as provisional until the author's choice. Do not simultaneously change multiple unrelated levers and attribute the outcome to the ridge.
6. **Choose geometry and climate settings from the scorecard.** Report old/current/candidate deltas and uncertainty, including adverse regional effects. Preserve the north's cold-but-habitable requirement. Request the canon/data acceptance required by R47 only with that concrete package. Then finish detailed marine geometry and Titha, with visual approval and relevant downstream reruns.
7. **Finish native L8, L9 and the shared downscaler/query.** Correct runoff, preserve real closed basins and authored channels, route seasonal water, and supply honest hazard/comfort proxies. Recheck terrain–climate feedback where changed vegetation-independent surface, ice, lake or hydrology assumptions materially affect upstream fields; do not silently carve new terrain in rendering.
8. **Deliver the full artifact set and cross-check it.** Build the detailed world and eleven sheets, thematic/seasonal overlays and interactive globe from identical sources. Validate coordinates, categorical boundaries, vectors, poles/seams, native terrain preservation, feature coverage and map/query/globe agreement. Publish or promote only under the applicable author sign-offs.

The immediate executable work is therefore **a repair-and-validation package**, followed by a run-ready dependency graph and matched experimental design. A long production solve by itself would not resolve the identified gaps.

## Goal and release scorecard

Use area-weighted results per continent and named region as well as globally. Show baseline, candidate, delta and uncertainty; keep separate objectives visible rather than hiding trade-offs inside one weighted score. Numerical comfort thresholds below are to be specified openly, not inferred from an arbitrary Köppen class or quietly adopted as canon.

| Goal | Required evidence / acceptance question |
|---|---|
| Global climate intent | Global and land-only annual T; BW and BS separately; warm/cold desert; C subtypes and mild/severe D; tropical rainforest/savannah opportunity. Compare 13.9°C and 0.5–3% BW as design goals. |
| Comfortable habitation | Seasonal temperature and humidity, duration of heat/cold, available freshwater and drought season, growing season, snow/ice and hazard proxies. Report assumptions and limitations on daily extremes. |
| Libera | Relative shallowness, warm-season/cold-season SST, exchange and residence-time proxies, ice limits, physical opportunity for productive marine habitat. Warm water alone does not demonstrate biological productivity or giant-animal ecology. |
| Kunis and Minith | Kunis deeper than Libera; authored Minith section consumed by the model; signed water and heat exchange; seasonal temperatures and freshwater/salinity assumptions. |
| Jenti | Open western connection on the actual consuming grid, with flux connectivity and no unintended raster/contract barrier. |
| Northern fjordlands, Sironia and Maris | Cold but habitable/productive regional outcome; coastal air temperatures as well as SST, ice-free access, growing season and moisture. Compare the ridge's effect against model uncertainty. |
| LP–UA peninsula | Jungle-and-plains climatic opportunity from seasonal rainfall, temperature, dry-season length and water availability, without repainting the approved geography. |
| Riftlands | Preserve authored altered-basin exception and channels; distinguish natural climate/water balance from explicitly exceptional rules. |
| Titha and world-only islands | Implement the authored regional terrain and coastal character; include them in physics, hydrology, overlays, area statistics and queries. |
| Detailed flat maps | Native approved terrain, all L3–L9 overlays, annual/seasonal exports, readable legends/units, correct sheet transforms and source sidecars. |
| Globe | Full sphere with correct polar source data and seam; 16-phase layer controls; coordinates, river vectors, pins/distances; same answers as flat maps and query tool. |

## Verification and limits

The probes reproduced the stored wind recipe exactly, recomputed current bed statistics and mask agreement, duplicated the ocean port's preprocessing to inspect coefficients and Minith, demonstrated trench and runoff counterexamples, checked the seasonal arithmetic, and compared selected source hashes. These are targeted checks, not a completed physical simulation or validation of every historical claim.

The evidence distinguishes **confirmed defects**, **missing implementation**, **declared approximations** and **hypotheses requiring experiments**. It does not predict the direction or magnitude of the new climate. The conditional ridge/trench choices remain the author's choices; the audit corrects what can currently be claimed about them.

Only this report and audit evidence/scripts under ChatGPT/ were written. Shared source data, approved heights, production scripts, manifest, canon and rulings were left unchanged.

[session]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_S9_SESSION_RECORD_2026-09-22.md>
[r14]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-19_R14.md:8>
[r47]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-22_R47.md>
[detailplan]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/CEAROI_HIGH_DETAIL_BUILD_PLAN.md>
[planes]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/CEAROI_HIGH_DETAIL_BUILD_PLAN.md:46>
[inventory]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/s9_audit_20260922_01/inventory.csv>
[evidence]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/s9_audit_20260922_01/evidence.json>
[supplement]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/s9_audit_20260922_01/supplement.json>
[probe]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/scripts/audit_s9_20260922_v1.py>
[probe2]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/scripts/audit_s9_supplement_20260922_v1.py>
[port-island]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/c1_l4_ocean_repointed_v1.py:235>
[old-island]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/cearoi_model/scripts/l4_ocean_v20_islands.py:175>
[port-output]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/c1_l4_ocean_repointed_v1.py:254>
[port-input]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/c1_l4_ocean_repointed_v1.py:145>
[port-operator]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/c1_l4_ocean_repointed_v1.py:200>
[trench]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/c1_bathymetry_stageb_v5.py:308>
[trench-sites]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/c1_bathymetry_stageb_v5.py:272>
[gates]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/c1_bathymetry_gates_v1.py:100>
[stopping]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/cearoi_model/SCOPE_AND_STOPPING.md>
[ebm-fit]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/cearoi_model/scripts/ebm_v20.py:176>
[oldhandoff]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/cearoi_model/HANDOFF_2026-09-15.md>
[rain-fit]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/cearoi_model/scripts/l6_precip.py:358>
[thermo-input]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/cearoi_model/scripts/l4_thermocline_v20.py:72>
[q-input]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/cearoi_model/scripts/q_ocean_v20.py:94>
[generator]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/cearoi_model/scripts/make_chain.py:36>
[survey]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_PRIOR_WORK_SURVEY_2026-09-22.md>
[thermo-derive]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/cearoi_model/scripts/thermo_constants_v20.py:168>
[winds]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/c1_l5_winds_v1.py:49>
[constants-month]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/CEAROI_V3_CONSTANTS.md:112>
[calendar]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md:48>
[hydro]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/scripts/18_l8_hydrology_c.py:51>
[storms]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/modeling/scripts/14_l9_storms.py:22>
[renderer]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/render/core.py:58>
[manifest]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_CURRENT_STATE_MANIFEST.md:14>
[validity]: <C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_CANON_VALIDITY_AUDIT_2026-09-22.md:36>
