# Calibration checks and refinement integration, 11 November 2026

Author: "proceed with the calibration checks and integrating the refinement feedback loop, keeping us on the shortest path to the 50m Lishan and Palantine test plate".

This round serves the existing integration plan's source-confidence and retained-stage/dependency interfaces. Source admission, authored-feature changes and a full terrain production run still need their existing evidence. The immediate implementation proof uses manufactured 50 m terrain, never an unqualified real terrain substitution.

## Preflight

Authoritative start: 420.41 execution seconds, 111,244,841 new bytes, one layout (106/107), terrain attempts 7/14; 624 owners recorded, all closed. Reserve up to 380 seconds and 80 MB for bounded selection, at most five calibration crops, independent checks and the required code tests. Leave the final layout for a meaningful review; no layout is planned initially. Use existing environments only, at most four CPUs, at most 4 GiB per owned job, and the 64 GiB free-disk floor. The complete Windows suite must use a four-CPU outer owner so nested venv launchers have eight process slots. Failures remain charged. No new source-provider round.

## Reuse and implementation boundary

Searches covered the current manifest/runner, source code catalogue and installed terrain, hydrology and climate producers. `cearoi_hydro_v3.bucket` already converts 16-phase climate into runoff. `cearoi_erosion_v7` already routes flow and evolves terrain with physical cell geometry, protection, mass accounting and a bit-exact default route. `cearoi_climate_loader_v1` already rejects stale frozen inputs. `c1_s12_medium_chain_v62` already owns an identity-gated slice invocation; `completion.py`, `checkpoint.py` and `safe_io.py` supply typed dependency identities and durable records. Extend this producer/runner line. Do not introduce a parallel orchestration framework or claim a global climate rebuild from a fixture.

The opt-in feedback route must bind terrain, authored controls, climate and hydrology identities, accept explicit physical parameters, preserve protected features, retain previous generations, and flag climate-dependent downstream results as stale after terrain changes. Existing default producer functions and the saved 25 m slice must remain bit-exact. Any new runoff response is an explicit diagnostic integration path until calibrated physical parameters and real-unit acceptance are qualified.

## Calibration protocol fixed before new residuals

Reuse the verified 97,154 screened GEDI shots. Keep `orbit % 5 == 0` as reserved validation, with no reassignment. Select at most one 10 km UTM cell per existing height stratum within the author's expanded New Guinea box, prioritizing independent development and validation orbits, then balanced shot counts. Exclude already-inspected 5 km windows and repeated selected cells. Selection may inspect location, height stratum and split membership, never DSM residuals. Catalogue the chosen cells before fetching new surface values.

Retain native Copernicus GLO-30 and WorldCover crops and derived 50 m diagnostic grids. Screen unknown/built/water footprint neighborhoods as before. Estimate a constant diagnostic offset using development observations only; freeze that estimate before calculating validation statistics. Report per-orbit and per-cover support, raw/corrected median, NMAD, absolute-error quantiles and coverage of a development-derived empirical interval. Cells with fewer than three development or two validation orbits remain support-limited diagnostics. These are explicit support screens, not scientific acceptance thresholds. Do not apply confidence weights, change the orbit split after results, or equate more shots on one orbit with independent validation. Datum, infill, imagery and vegetation-transfer limits remain explicit.


### Protocol amendment before new DSM residuals

The first spatial screen finds only two unseen 10 km cells with both split roles, containing eight shots total; three strata have none. Do not fetch those sparse crops merely to fit an offset. Use the original five windows as fixed development data, fit one robust constant offset per observed WorldCover class there, and select unseen reserved-orbit cells as geographic transfer tests. The split remains unchanged. Select by reserved orbit count, then combined orbit count and reserved stratum observations; no new residuals have been read. This tests transfer across locations and must report each validation orbit separately. It does not establish local calibration in every stratum. Minimum support screens and no-weight/admission limits stand.


The apparent support shortage in the first two selection reports is INVALIDATED by the saved integer-ID oracle: mixed uint64/int64 NumPy membership marked 86,576 rows as previously inspected, whereas exactly 1,608 match the retained IDs. Explicit uint64 membership agrees with the independent Python integer set at every row. The raw table and prior crop pairings are unchanged; the faulty selector reports remain evidence only. Correct the selector and return to the original colocated protocol before any new residual inspection. No new data has been fetched under either faulty proposal.


## Checked calibration result

The corrected, residual-blind selection retains five 10 km cells, 1,295 observations in total, including 446 reserved observations on four unique reserved orbits. All retain native GLO-30/WorldCover support and complete 200 by 200 diagnostic grids at 50 m. No new whole GEDI granules were fetched.

| Height-selection window | Development / reserved shots | Raw reserved p95 absolute error, m | Offset-corrected reserved p95, m | Coverage of development-derived 95 percent interval |
|---|---:|---:|---:|---:|
| Southern coastal candidate | 5 / 8 | 19.14 | 9.43 | 87.5 percent |
| Lowland candidate | 547 / 116 | 25.35 | 12.53 | 98.3 percent |
| Hill candidate | 66 / 246 | 47.87 | 31.67 | 90.2 percent |
| Upland candidate | 226 / 11 | 50.87 | 29.05 | 90.9 percent |
| Highland candidate | 5 / 65 | 21.24 | 15.06 | 41.5 percent |

These names are height/position selection strata, not verified geomorphological classifications. Every window has one reserved orbit and only one or two development orbits. None meets the predeclared 3-development/2-validation-orbit diagnostic support screen. Of 1,295 shots, 1,283 have WorldCover tree-cover labels, seven grassland and five mangrove. This cannot establish all vegetation-confidence tiers. The highland interval transfers poorly despite a lower p95 error after fitting. Do not apply these offsets as production canopy corrections or derive confidence weights from them. Source datum/tide convention, temporal differences, imagery, product infill and footprint/geolocation effects remain unresolved.

The independent verifier first rejected the highland WorldCover neighborhood: that window crosses 138 degrees east, a three-degree product-tile edge. The first producer had only the eastern land-cover tile; negative NumPy indices wrapped into unrelated pixels. The corrected producer reuses retained data, fetches only the missing western WorldCover strip, mosaics native aligned cells, and asserts complete 3 by 3 index support before sampling. Elevation already had both sides. Failed reports remain preserved and superseded; the corrected per-source report is `evidence/LP_R04_20261025/feedback_calibration_crops_r2_20261111/out/REPORT.json`.

Independent verification covers every selected ID against the original table, source and pair hashes, native mosaic parts, 50 m extent/shape, manual bilinear interpolation, footprint exclusion, fixed split, development-only fit, per-orbit/per-cover validation statistics and interval coverage. It passed in `feedback_calibration_verify_r2_20261111/out/REPORT.json`. The reusable exact uint64 boundary is `world_model.gedi_calibration.shot_membership`; its high-integer regression and the independent whole-table set oracle guard against the diagnosed signed/unsigned aliasing failure. Original inputs are unchanged.

Attribution: derived elevation diagnostics use Copernicus DEM GLO-30 and ESA WorldCover 2021 v200, paired with the author's GEDI02_A.003 observations. Primary product and datum references remain in `EARTHDATA_PAIRING_2026-11-11.md`; these numerical checks do not resolve licensing, infill or scientific source qualification.

## Executable refinement step

`c1_s12_medium_chain_v63.py --refinement-feedback PROFILE --out OUTPUT [--resume]` extends the existing held chain. Its previous functions, stage selections and defaults are unchanged. The new identity-bound profile covers parent/new generation IDs, terrain/climate/hydrology, code closure, horizontal geometry, vertical datum, native climate support, authored masks/connections, seed and explicit physical parameters. The first slice is bounded to a complete square-metric land window of at most 65,536 cells at 50 m or finer. It is a diagnostic interface, not a production manifest replacement.

The step recomputes `cearoi_hydro_v3.bucket` from the pinned climate and parent heights and requires the supplied runoff to agree. `cearoi_erosion_v8` then uses spatial runoff divided by an explicit same-period reference to accumulate equivalent drainage area for channel incision and sediment transport. True geometric area still controls mass/volume and diffusion. This follows the discharge-versus-area distinction documented in the [Landlab stream-power implementation](https://landlab.readthedocs.io/en/latest/_modules/landlab/components/erosion_deposition/shared_stream_power.html); that source does not calibrate Cëaroi's coefficients. Nonzero geometric channel thresholds are refused in this first route rather than silently changing their meaning. No forcing delegates exactly to v7; uniform forcing at the reference reproduces its terrain exactly.

Protected float32 heights and receiving outlets stay exact; the previous generation is never overwritten. The resulting raw bed is rerouted, positive receiver edges must be downhill, and new pits are refused. Existing required-connection checks are retained; complete real-unit, all-branch hydrological acceptance remains a separate gate. If terrain changes, climate, hydrology, joins, morphology and export are explicitly invalidated. The step saves an immutable checkpoint containing arrays, full dependency material and pending work. A later generation must bind climate/hydrology to its actual new parent terrain. The code does not relabel old forcing or a geometric reroute as fresh climate or discharge.

The retained chain proof is `feedback_slice_r3_20261111/out/READBACK.json`: a manufactured 7 by 9 cell 50 m slope, 35 changed cells, 28 exactly protected cells, maximum lowering 0.010086 m, unchanged parent and 96 raw downhill receiver branches. This is not a Lishan/Palantine terrain plate. The final saved terrain SHA-256 is `03685feacd39ea5d59db1d6362cb92a3253dd3b485fb7b0e7e3f14d12407eb67`. The first proof and a snapshot of its runner are retained; the second refreshes the exact code pin after removing inherited prohibited punctuation from the runner's module documentation. Numerical behavior is unchanged.

Tests cover null/uniform equivalence, wet/dry response, independent true-area volume, invalid runoff/thresholds, exact controls, stale code/input/control/runoff refusal, output/spacing boundaries, abrupt process exit after blob publication, immutable recovery, live writer refusal, existing runner functions/hold and the actual chain route. The volume fixture deliberately exceeds the inherited 0.001 m km2 report rounding, so its oracle is meaningful. The complete local result is recorded below. Physical coefficients, real-unit climate regeneration and district morphology are not qualified by these tests.

## Shortest remaining path to the Lishan/Palantine test plate

1. Use the confirmed bare-earth bank and preserved real receiving-join slice as the first unit's base. Do not make another tropical-island provider/calibration round a prerequisite for a bare-earth A1 test. The present DSM result is a measured confidence limitation, not a reason to collect unrestricted new data.
2. Resolve the exact source-mask/area support needed by the chosen first unit. A1 still admits 6,920.196875 km2 against 7,774 km2 under single use: 853.803125 km2 short, with USGS at 92.72 percent. The held Uruguay addition remains unadmitted; the 23-bank collection is raw material, not qualification completion. A cropped engineering proof cannot be presented as the whole basin's terrain acceptance.
3. Bind a complete 50 m unit and receiving context to the established producer chain, actual authored controls and qualified district references. Calibrate the physical refinement parameters and map the applicable climate/hydrology forcing with its actual support recorded. The old 25 m manifests remain historical pinned proofs, not silently revised global products.
4. Run initial terrain, hydrology/climate, the now-executable refinement step and affected downstream recomputation. Check joins, all drainage branches, district organization, no-copy variety and GIS readback before using the remaining R117 context layout for the author. No whole-unit composition/fitting or new source admission was attempted in this round.

No new access request, provider acquisition round, resource increase or author plate is needed to retain this result. Earthdata remains requestable for a specific measured gap; the final layout is preserved for a useful real-unit review.


## Verified close

**11 November - calibration checked and diagnostic refinement step integrated.** The author released calibration checks and feedback integration toward the 50 m Lishan/Palantine test plate. Five corrected New Guinea windows independently verify 1,295 paired observations, 446 reserved; each window has only one reserved orbit, so no weights are qualified. The highland development-derived 95 percent interval covers only 41.54 percent of reserved observations. Signed/unsigned ID exclusion and a cross-tile WorldCover indexing error were diagnosed and corrected; failed evidence is retained. Runner v63 adds an opt-in, identity-bound step using hydrology v3 and runoff-aware erosion v8; it retains parent terrain, preserves protected features and invalidates affected downstream products. The 50 m manufactured proof passes, but physical calibration and a full real-unit climate/refinement cycle remain unverified. Local suite: 305 tests, zero skips. All 16 new owners are closed, failures charged; 269.17 execution seconds remain, one layout (106/107), attempts 7/14. A1 stays 6,920.196875 km2, short by 853.803125 km2; USGS 92.72 percent. Record and shortest remaining path: ChatGPT/world_model/CALIBRATION_REFINEMENT_INTEGRATION_2026-11-11.md. No source admission, real-unit composition/fitting, applied confidence weights or stereo production.

The final full local suite passed: 305 tests, zero skips. Both complete suite attempts passed; the second strengthens the independent volume fixture above inherited report rounding and checks the final runner documentation bytes. No additional terrain layout or terrain attempt was used. Git/CI publication follows this checkpoint.

Bookkeeping recovery: the first close hit a Windows file-replacement access error while updating the summary. No ledger or retention-state mutation had occurred. Its intermediate inventory and temporary output remain retained. This close reuses the original snapshots, charges all 16 closed owners once, and uses bounded replacement retries. The final runner receipt refreshes its pin after an inherited trailing space was removed; functions and arrays are unchanged.

Wall-clock spent: 1261.06 seconds from first owner to close; later Git/CI excluded.
Compute and disk consumed: 151.239922 owned seconds; 10,975,404 newly charged bytes; no allowance increase.
Files retained/accounted: 215 paths; zero raw GEDI copies, layouts or terrain attempts. Remaining output allowance: 100,269,437 bytes; retention since audit: 46,703,909,687 bytes, below 50 GB.
Product value: independently checked reserved-orbit calibration limitations and an executable identity-bound 50 m feedback step with durable recovery and explicit downstream invalidation. Full real-unit calibration, regeneration and terrain acceptance remain open.
