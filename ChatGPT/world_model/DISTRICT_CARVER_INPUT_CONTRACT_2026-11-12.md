# District carver input contract: A1 rolling dendritic plains, 12 November 2026

Integration status: the v1/v2 study below is preserved as historical evidence. Its incomplete-window and gap-spanning measurements are not qualified under manifest v6. The [qualified descriptor integration](DESCRIPTOR_INTEGRATION_2026-11-12.md) records the repaired extractor, compliant remeasurement, exact receipt reconciliation and remaining carver gates. The original study code and documents are preserved locally by `descriptor_integration_checkpoint_20261112/CLAUDE_SNAPSHOT.json`; the exploratory v1/v2 workers are not the current measurement entry point.

Author reply to the 12 November audit question "Should the carver input contract for the rolling-plains bank be the next build?": **"Yes, carver next"**. This is task 1 of that audit's correction plan (`ChatGPT/terrain_progress_audit_20261112/REPORT.md`, section G1). It answers TA-025: no district-carver consumer, design or input contract existed.

**Status: PROPOSED design with pre-registered measurement rules.** Under it, nothing is generated or fitted, and no bank is qualified. No source, mask, manifest, approval record or ledger was changed. Sections 1 to 6 were written before the Earth measurement ran; section 7 records the result.

## 1. Purpose and boundary

A district carver generates new terrain for a district category. It reads that category's example bank and does not copy example patches. Under the 12 November author correction, a qualified example needs a testable meaning: the example must yield the measurements the carver conditions on. They must be stable at the example's own support, and they must differ from at least one other category.

This contract defines:

- what the carver reads;
- how each quantity is measured;
- the pre-registered pass/fail rules for the A1 bank.

The code is world-independent ([district_descriptors.py](district_descriptors.py)). It reads height grids, masks and transforms, and never reads a world profile. The LP manifest only names the bank.

## 2. What a carver consumes

Per category bank:

1. **Descriptor vectors, one per example** (section 3). The bank envelope for each descriptor is the range of example values, widened by that descriptor's median split-half difference. The carver samples or interpolates target vectors inside this envelope, so no single example is reproduced.
2. **Natural-neighbor transitions.** These are the manifest's declared `natural_neighbors` and, where saved, the role rasters (core versus context, as for Southland, Cordoba and Guadalete). They set what the district grades into, and over what width. They are measured in a later step; this contract only reserves the slot.
3. **Use limits.** These come from the manifest's `remaining_checks` and `use_limits`: vertical accuracy, datum, and mixed-landscape cautions. Until a source's uncertainty is bound, its descriptors have equal weight.

Per generated district, the authored controls are fixed obligations, not inputs to be fitted (2 November joining rule):

- the district polygon;
- authored and prescribed drainage, outlets and identified features;
- neighboring district classes;
- the deviation fraction for non-Earth borders (9 November instruction, default 0).

## 3. Descriptor set (analysis spacing 50 m)

All descriptors are measured on exact 2 x 2 block means of the 25 m sources. That gives the 11 November 50 m land target, the spacing the carver will output.

| Descriptor | Unit | Measured as | What it conditions in generation | Role |
|---|---|---|---|---|
| `slope_p50_deg`, `slope_p90_deg` | degrees | Median and 90th percentile of the central-difference slope, on mask cells whose 3 x 3 neighbors are all in the mask | Hillslope steepness distribution | Core |
| `relief_1km_m`, `relief_4km_m` | m | Median over complete in-mask 1 km and 4 km blocks of (max - min) | Relief envelope at valley and interfluve scales | Core |
| `spectral_beta` | dimensionless | Slope of the mean log radial power spectrum over 150 m to 2.4 km wavelengths. Uses complete in-mask 4.8 km tiles, plane-detrended and Hann-windowed | Multiscale roughness of the noise and detail layer | Core |
| `drainage_density_0p1_km_per_km2`, `drainage_density_1_km_per_km2` | km per km2 | Channel length / mask area. Channels are cells with D8 contributing area at least 0.1 km2 or 1 km2. Routing uses an epsilon priority-flood over the whole valid frame, so catchments are not cut at the mask | Valley-network density: channel spacing at two initiation thresholds | Core |
| `hypsometric_4km` | 0 to 1 | Median over 4 km blocks of (mean - min)/(max - min) | Interfluve shape: convex uplands versus incised valleys | Diagnostic |
| `depression_fraction` | fraction | Mask cells raised more than 0.5 m by depression filling | Closed basins and playas; rolling dendritic plains should be low | Diagnostic |
| `laplacian_iqr_per_km` | 1/km | Interquartile range of the 5-point Laplacian | Curvature texture | Diagnostic |
| `anisotropy`, `gradient_axis_deg` | 0 to 1, degrees | Structure-tensor eigenvalue ratio of gradients, after removing a 2 km Gaussian regional surface | Directional grain; dendritic plains should be weakly oriented | Diagnostic |
| `slope_area_theta`, `slope_area_ks` | dimensionless, m^(2 theta) | Log-binned median channel slope against area, for areas of at least 1 km2 | River-profile concavity and steepness | Diagnostic |

The full mask and four halves are measured for every example: west, east, south and north. Each half pair splits the pooled mask at its median easting or northing, so each half is about half the example's area: roughly 550 to 1,030 km2. A descriptor that is stable between halves is therefore stable at or below the 1,000 km2 lower size bound.

## 4. Pre-registered rules

These rules are fixed before the Earth run, in code constants and here.

- **Split-half difference:** the absolute difference between the halves, divided by max(|full value|, floor). Floors: slope 0.2 deg; relief 2 m; beta 0.2; drainage density 0.05; depression fraction 0.01; Laplacian IQR 0.5/km; anisotropy 0.05; hypsometric 0.05; theta 0.1.
- **Stable in an example:** both the west/east and south/north differences are at most **0.25**.
- **Bank-usable descriptor:** stable in at least **6 of the 8** A1 examples.
- **Stability PASS:** all seven core descriptors are bank-usable.
- **Separable descriptor, per comparison sample:** the sample's value lies outside the A1 envelope. The envelope is the minimum to maximum of the eight examples, widened on both sides by the median over examples of each example's larger split-half absolute difference.
- **Separability PASS:** at least one comparison sample of another approved category has **2 or more** separable core descriptors.
- **Primary measurement:** the manifest's representative mask, which is the author-confirmed study-window support, with context included. Core-only results are also reported where roles exist: Southland 322 km2, Cordoba 857 km2 and Guadalete 377 km2. Those results are secondary, because those cores are below 1,000 km2.

**Comparison samples.** Both are retained raw 25 m windows from the 10 November district collection, used whole without masks. Neither is qualified, and that is a stated limitation.

- `texas_blackland` (A2 lowland plains, USGS). It shares a provider with five A1 examples, which removes a provider confound.
- `la_mancha` (A3 dry highland plains, IGN/CNIG). It shares a provider with the two Spanish A1 examples.

**If the result fails:**

- **Core descriptors unstable:** the 1,000-5,000 km2 band, or the descriptor choice, does not support a carver. Report this to the author before any further collection.
- **No separation:** A1 is not yet distinguishable from neighboring plains categories at these descriptors. The category split or the descriptor set needs revision.

## 5. How descriptors condition generation (design for task 2, not built)

This is a proposed minimal carver for a bounded LP-E024 area on the existing unit-1 50 m control grid.

1. **Fix the authored controls.** These are the outlet, prescribed drainage directions, district polygon and neighbor classes. Authored features are never altered without the author's review (2 November rule).
2. **Draw a target vector** inside the A1 envelope, for example as a convex combination of two to four examples. Neighbor-district targets come from their own banks, blended across the transition width.
3. **Grow a channel network** to the target drainage densities at 0.1 and 1 km2, honoring the authored drainage, in the manner of hydrology-first generation (Génevaux et al. 2013). Set long profiles from `slope_area_theta`/`ks` between the authored outlet heights.
4. **Fill interfluves.** Use hillslope profiles matched to the slope distribution and relief envelope, plus multiscale detail with spectral exponent `spectral_beta`.
5. **Relax briefly.** Run a short stream-power and diffusion relaxation, reusing the existing fitter and hydrology code under the bound runner (Cordonnier et al. 2016 uplift/erosion framing). Re-route the result.
6. **Accept only if** the output descriptors fall inside the bank envelope, the authored hydrology is preserved, and the novelty check (section 6) passes. Otherwise record the failure; never widen the envelope to pass.

## 6. Novelty check (proposed)

No generated 5 km patch may match an example patch. For every 5 km detrended generated patch, take the maximum normalized cross-correlation against all example frames at 50 m, over the eight rotations and reflections. It must stay below a threshold calibrated on unrelated Earth pairs within the bank, for example their 99th percentile. That threshold is not yet measured.

## 7. Measured result

**Under the pre-registered rules: stability FAILS, separability PASSES (against A3 only).** No rule, floor or threshold was changed after the run.

The evidence is in [DESCRIPTORS.json](evidence/LP_R04_20261025/cdc12/bank_r1/out/DESCRIPTORS.json) (sha256 `95b6e124...e521`). The run read manifest v5's eight A1 examples and verified 12 input identities by sha256.

### Bank stability

Bank stability is the number of the 8 examples in which each descriptor is split-half stable. A descriptor needs 6 to be bank-usable.

| Core descriptor | Stable examples | Bank-usable |
|---|---:|---|
| drainage_density 0.1 km2 | 8 | yes |
| drainage_density 1 km2 | 8 | yes |
| slope_p90_deg | 3 | no |
| slope_p50_deg | 2 | no |
| relief_1km_m | 2 | no |
| spectral_beta | 1 | no (unmeasurable in 7) |
| relief_4km_m | 0 | no (unmeasurable in 5) |

Diagnostic descriptors: depression fraction 5/8, all others 1/8 or fewer.

### What the failure shows

1. **The instability is directional, not noise.** Every failing core descriptor fails in one pair of halves only. The pattern is mostly west/east (Nebraska, Kansas, Iowa, Uruguay, Cordoba, Guadalete) and south/north for Southland. The other pair agrees within 0.00 to 0.25, and mostly within 0.13. That is a spatial gradient across the window, not sampling noise from too small an area.
2. **The mixed context is the main cause where roles exist.** Cordoba's representative window is stable in 2/7 core descriptors. Its 854 km2 core alone is stable in all 6 measurable core descriptors. Southland's representative window includes structural hills: relief_1km is 151 m and relief_4km 408 m, against 19 to 47 m and 45 to 113 m elsewhere. That widens the A1 envelope so far that it absorbs neighboring categories.
3. **The evidence does not show that 1,000 km2 is too small.** Several examples are stable or nearly so at about half their area: Georgia (1,230 km2, 5/5 measurable), Cordoba core (854 km2, 6/6), Kansas (2,058 km2, 5/7) and Uruguay (1,134 km2, 4/5). The failing cases fail by gradient, not by scatter.
4. **There is a measurement design defect.** The 4 km relief, hypsometry and spectral descriptors require complete in-mask 4 to 4.8 km windows. The historical US masks and the Uruguay mask are fragmented by exclusion cuts. Nebraska measures 1,474 km2 but contains zero complete 4 km blocks. These descriptors were unmeasurable, not unstable.
5. **Drainage density is the one robust carver input.** It is stable in every example, with differences of at most 0.21. Its A1 range is 1.39 to 2.39 km/km2 at 0.1 km2 and 0.39 to 0.79 at 1 km2.

### Separability

- **A3 La Mancha separates** on 4 core descriptors: lower relief at 1 and 4 km, and higher drainage density. It also has a higher depression fraction (0.040 against at most 0.009).
- **A2 Texas Blackland separates on none.** Its values lie just below the A1 minima, or inside the envelope that Southland widened. At these descriptors and with mixed-context masks, A1 is not distinguishable from the lowland-plains category.

### Consequence (the pre-registered fail branch)

The author should decide before further collection. Per section 4, the descriptor choice, and here specifically the measurement support, must change. The size band itself is not shown to be wrong.

A v2 would need its own pre-registration and the author's go. The proposed changes are:

1. Measure district descriptors on **core roles only**, with context measured separately as transition descriptors (section 2, item 2). The four US masks and Uruguay need core/context roles first.
2. Replace complete-window descriptors with **moving-window** forms valid on fragmented masks (relief and spectra over any in-mask neighborhood above a coverage fraction).
3. Keep drainage density as is.
4. Re-test separability against A2 on core-only values.

### Resources

All runs went through `owned_process_v3`, with receipts in `evidence/LP_R04_20261025/cdc12/`:

| Run | Seconds | Output |
|---|---:|---|
| Focused tests (9 tests, exit 0) | 9.07 | none |
| Comparison window copies | 0.82 + 0.72 | 34.6 MB |
| Bank measurement | 26.16 | 91 KB |
| **Total** | **36.77** | **34.7 MB** |

- The run is within the existing allowance (2,279.25 s at the Uruguay checkpoint, so 2,242.48 s remain if no other work intervened).
- No layout, terrain attempt, download or source change was used.
- The shared ledger `repair25_approved_cycle_20261101.json` was **not** edited. Claude is advisory; the integrator should add these four receipts.

## 8. Version 2: pre-registration

Author reply: **"Yes, run v2"**. This section was written before the v2 code ran. The v1 result above stands unchanged, and v1 code and evidence are preserved.

### Changes from v1

1. **Support is the district core, not the mixed study window.**
   - Where role rasters exist (Cordoba, Guadalete, Southland), only cells with the core role are measured.
   - For the four US examples, the manifest declares `core_area_km2` equal to the example area, so the confirmed mask is the core.
   - Uruguay has no core assignment (`core_area_km2` null, and the manifest says "do not treat the full sample as pure A1 core"). It is **excluded from the v2 bank tally and envelope** and reported as information only.
   - Southland (311 km2 measured core) and Guadalete (356 km2) are below 1,000 km2. They are measured and counted, and flagged. Their representative landscapes remain the examples; the core is only where district descriptors are read.
2. **Moving-window relief and hypsometry** replace complete-block forms. Window centers are mask cells on a fixed stride whose square window is at least 75 percent in the mask. Max, min and mean use in-mask cells only.
   - 1 km windows: 21 x 21 cells at 50 m, stride 250 m.
   - 4 km windows: 81 x 81 cells, stride 1 km.
   - The value reported is the median over centers.
3. **A structure-function Hurst exponent replaces the spectral exponent.** `structure_hurst` is measured as follows:
   - each frame's core is detrended by a least-squares plane;
   - the RMS height increment is taken over in-mask cell pairs at lags of 100, 200, 400, 800 and 1,600 m, pooled along x and y;
   - `structure_hurst` is the log-log slope of RMS increment against lag. It is defined on any mask shape. For an isotropic self-affine surface, beta = 2H + 2.
4. **Drainage density and slope quantiles are unchanged.**

### v2 rules

- **Core descriptors (7):** `slope_p50_deg`, `slope_p90_deg`, `relief_1km_mw_m`, `relief_4km_mw_m`, `structure_hurst`, and drainage density at 0.1 and 1 km2.
- **Floors:** moving-window relief 2 m, Hurst 0.05, moving hypsometry 0.05. Others are as in v1.
- **Stability limit:** 0.25, as in v1.
- **Bank-usable:** stable in at least **6 of the 7** counted examples (v1 required 6 of 8; the fraction is held at 0.75 or more).
- **Stability PASS:** all seven core descriptors are bank-usable.
- **Separability:** the same rule as v1, against the same two raw windows (Texas Blackland A2, La Mancha A3) measured whole. PASS needs 2 or more separable core descriptors against at least one sample. A1-versus-A2 is reported separately, because it was the v1 gap.

### If v2 fails

- **If core descriptors remain unstable on cores:** the size band or the core-role definitions need the author's review before more collection.
- **If A2 remains inseparable:** the A1/A2 category boundary needs the author's review. A different descriptor would not be tried silently.

## 9. Version 2: measured result

**Under the pre-registered v2 rules: stability still FAILS (4 of 7 core descriptors bank-usable), and separability PASSES against A3 only.** Both fail branches of section 8 now apply, so both go to the author. No v3 is started.

The evidence is in [DESCRIPTORS_V2.json](evidence/LP_R04_20261025/cdc12/bank_v2_r1/out/DESCRIPTORS_V2.json) (sha256 `9e8331d0...035f`). Seven examples are counted, and Uruguay is reported for information only.

| Core descriptor | v1 stable (of 8) | v2 stable (of 7) | v2 bank-usable (6 needed) |
|---|---:|---:|---|
| structure_hurst (replaces spectral_beta) | 1 | **7** | yes |
| drainage_density 0.1 km2 | 8 | **7** | yes |
| drainage_density 1 km2 | 8 | **7** | yes |
| relief_1km (moving window) | 2 | 4 | no |
| relief_4km (moving window) | 0 | 4 | no |
| slope_p90_deg | 3 | 3 | no |
| slope_p50_deg | 2 | 2 | no |

Moving-window hypsometry is also stable in 7/7, as a diagnostic descriptor. Every core descriptor is now measurable in every example; in v1, 4 km and spectral descriptors were missing in 5 to 7 examples.

### What v2 shows

1. **The mask-robust forms fixed the measurement defect.** The Hurst exponent (0.44 to 0.67) and both drainage densities are stable in every core. With hypsometry, these four quantities can condition a carver now.
2. **Cores under about 400 km2 are unstable in both directions.** Guadalete (356 km2 core) fails relief_4km at 0.55 and 0.62. Southland (311 km2) fails slope_p50 at 0.22 and 0.90. That is the scatter expected when each half covers only 150 to 180 km2. It supports keeping a district core of roughly 1,000 km2, not shrinking it.
3. **The large US cores carry real one-directional gradients.** All three fail west/east only, while south/north agrees within 0.01 to 0.09:
   - Nebraska (1,474 km2): slope_p50 0.42, relief_1km 0.39, relief_4km 0.41;
   - Kansas (2,058 km2): slope_p50 0.37;
   - Iowa (1,959 km2): 0.24 to 0.26.

   These masks are confirmed as whole cores, so slope and relief vary systematically across one example. A carver should treat those two descriptors as a range or gradient within each example, not as one number. Changing the rule so they pass would be a post-hoc change, and it was not made.
4. **Two cores are fully stable on all 7 core descriptors:** Georgia (1,230 km2) and Cordoba (854 km2).
5. **A1 is still not separable from A2 Texas Blackland on any core descriptor.**
   - Texas sits just below the A1 minimum in slope (p90 2.45 against 3.11), 1 km relief (16.0 m against 21.1 m) and 4 km relief (35.0 m against 37.8 m), but inside each widened margin.
   - Its Hurst exponent and drainage densities fall inside the A1 range.
   - Uruguay's whole-mask values (slope p90 2.80, relief_1km 20.1 m), reported for information, lie between them.

   On this evidence, rolling dendritic plains and lowland plains overlap continuously at 50 m. That is a category-definition question for the author.
6. **A3 La Mancha remains separable** on 4 core descriptors: slope p90, relief at 1 and 4 km, and drainage density at 1 km2. It also separates on depression fraction, a diagnostic descriptor.

### Questions for the author (from the pre-registered fail branches)

1. **Within-example gradients:** should the carver take slope and relief as per-example ranges or gradients, with the bank envelope built from those ranges? Or should examples with a strong one-directional gradient be split into separate local examples?
2. **Small cores:** should Southland and Guadalete keep their confirmed small cores (311 and 356 km2), with their A1 descriptors flagged as low-support? Or should their cores be redrawn toward 1,000 km2?
3. **A1 and A2:** should the A1/A2 boundary be redefined? The evidence shows a continuum in slope and relief, with drainage texture and Hurst exponent shared. The alternatives are to merge them into one plains carver with a relief parameter, or to keep the split on authored grounds (setting, parent material) rather than morphology.

### v2 resources

All runs used `owned_process_v3`.

| Run | Seconds | Note |
|---|---:|---|
| Tests, first attempt | 0.21 | Failed: the output folder did not exist. Retained. |
| Tests, second attempt (12 tests passed) | 13.52 | |
| Bank measurement | 24.47 | |
| Two launches refused before the owner started | 2 | Wrong parent folder; output folder pre-created. Charged at 1 s each by project convention. |
| **v2 total** | **40.20** | |

- With v1, the cumulative total is **76.97 s** and about 34.8 MB. That leaves 2,202.28 s from the 2,279.25 s at the Uruguay checkpoint, if nothing else intervened.
- The shared ledger is not edited.

## 10. Author decision: per-example ranges (pre-registered derivation)

Author reply to question 1 of section 9: **"Use per-example ranges"**. Slope and relief are carried as a range within each example instead of one stable number. The scalar stability test therefore no longer applies to these four descriptors. That is the author's decision, not a rule change made after the fact to get a pass. Questions 2 (small cores) and 3 (A1/A2) remain open.

**Derivation, fixed before it runs.** It reads only the saved v2 measurements. No heights are re-read.

1. **Range descriptors:** `slope_p50_deg`, `slope_p90_deg`, `relief_1km_mw_m` and `relief_4km_mw_m`.
   - Each example's range is the minimum to maximum of its five v2 values: the full core and the west, east, south and north halves.
   - The bank envelope for each is the union of the example ranges, from the lowest minimum to the highest maximum.
2. **Scalar descriptors:** `structure_hurst`, both drainage densities and `hypsometric_4km_mw`.
   - These are stable in 7 of 7 examples and keep their v2 rule.
   - The envelope is the range of the example values, widened by the median split-half gap.
3. **Low-support flag.** The envelope is reported both with and without the two question-2 cores, Southland (311 km2) and Guadalete (356 km2), pending question 2. A both-direction split-half scatter may inflate their ranges. Cordoba's core (854 km2) is also below 1,000 km2 but stays in both variants, because it was stable in both directions.
4. **Comparison samples.** For each range descriptor, the derivation records whether the full-window value lies outside the union envelope, and in how many example ranges it falls. Separability is reported under the v2 rule unchanged: 2 or more core descriptors outside the envelope.
5. **What the carver conditions on.** The per-generated-district target is drawn as follows:
   - each scalar is taken from inside its envelope;
   - each range descriptor gets a target interval inside the union. The value may vary across the district within that interval, with the direction of variation free or set by authored controls.

### Result of the section 10 derivation

The evidence is in [BANK_ENVELOPE.json](evidence/LP_R04_20261025/cdc12/envelope_r1/out/BANK_ENVELOPE.json) (sha256 `1b20670d...e59c`). The owned run took 0.42 s and read only `DESCRIPTORS_V2.json`.

The A1 envelope below uses all 7 counted examples. The bracketed values drop Southland and Guadalete.

| Descriptor | Kind | A1 envelope | Texas (A2) | La Mancha (A3) |
|---|---|---|---:|---:|
| slope_p50_deg | range | 1.09 to 3.46 (3.40) | 1.03 below | 0.59 below |
| slope_p90_deg | range | 3.07 to 9.27 (7.98) | 2.45 below | 1.93 below |
| relief_1km_mw_m | range | 17.4 to 53.3 (19.6 to 53.3) | 16.0 below | 8.5 below |
| relief_4km_mw_m | range | 36.5 to 175.3 (119.0) | 35.0 below | 23.8 below |
| structure_hurst | scalar | 0.43 to 0.68 (0.62) | 0.60 inside | 0.68 inside (outside without the two small cores) |
| drainage density 0.1 km2 | scalar | 1.76 to 2.59 (2.20) | 2.13 inside | 2.56 inside (outside without the two small cores) |
| drainage density 1 km2 | scalar | 0.60 to 0.84 (0.83) | 0.78 inside | 0.87 outside |
| hypsometric_4km_mw | scalar | 0.29 to 0.66 (0.36 to 0.62) | 0.50 inside | 0.42 inside |

**Texas (A2)** lies outside the A1 envelope on 4 core descriptors, and inside no single example's range. The margins are small: it sits 4 percent below the A1 minimum for relief_4km, 6 percent for slope_p50, 8 percent for relief_1km and 20 percent for slope_p90. **La Mancha (A3)** lies outside on 5 core descriptors with all seven examples, and on 7 without Southland and Guadalete.

The slope and relief union is not widened by split-half margins, as fixed in section 10. That is why A2 now separates where v2 did not.

**Caution:** the A1/A2 separation is narrow and rests on one raw, unmasked A2 window. It answers question 3 provisionally at best. Masked A2 examples are needed before the category boundary is treated as measured.

## 11. Status after manifest v6 (PR #48)

- **Source-use qualification and carver readiness are separate.** Manifest v6 qualifies the eight A1 landscapes for `relative_landform_comparison` only. This contract's carver is not ready; there is no carver code and no generated terrain.
- **v6 compliance.** Four measurement choices here may fall outside v6's complete-eligible-stencil use: drainage routing over ineligible heights, 75 percent moving-window coverage, endpoint-only structure pairs, and role values without v6's boundary-uncertainty bands. See `ChatGPT/terrain_progress_audit_20261112/CARVER_AUDIT_AND_ARCHITECTURE_2026-11-12.md` section 7.
- **Corrected cumulative spend:** 77.374472 s (75.374472 owned plus 2 pre-owner refusals) and 34,811,174 bytes. Against Codex's post-PR #48 balance of 2,106.60 s, 2,029.23 s remain. The remaining-balance figures in sections 7 and 9 used the older baseline and are superseded.

## Limits

- The sources are 25 m. Analysis at 50 m is the target spacing, not native resolution.
- The comparison windows are raw: no exclusions, and roads, water and urban areas are included.
- Catchments are truncated at source-frame edges. Drainage density near frame edges is a lower bound.
- Halves split along cardinal axes only. Geologic grain could correlate with one axis.
- Kansas pools two non-overlapping frames in one projection.
- Local vertical accuracy is not bound.
- These descriptors are not calibration, erosion constants, or proof of representative morphology.

## Literature reused

From the author's reference register:

- Génevaux et al. 2013, hydrology-based terrain;
- Cordonnier et al. 2016, uplift and erosion;
- Guérin et al. 2017, sketch- and example-based synthesis;
- Galin et al. 2019, the review of terrain generation;
- GRASS geomorphons, a later descriptor candidate.
