# Local hypsometric comparator, 17 November 2026

Author D-36: "Yes, implement the hypsometric comparator and run the proposed checks on existing local data under the existing limits. Keep the terrain form and registered ranges unchanged, and report the results."

The comparator is implemented in `district_descriptors.hypsometric_comparison`. It measures observed local height distributions without estimating unsupported valley floors. Analytical checks and retained-data measurements pass. It is a descriptive comparator, not an acceptance gate or a validated replacement for the old floor-based calibration. No terrain is accepted by this work.

## Method and implementation contract

For every completely supported window, normalize heights as u=(z-min)/(max-min). The mean of u is the hypsometric integral (HI), equivalently the elevation-relief ratio. Report its 10th/50th/90th window percentiles, the mean fraction of samples at or above each of 21 fixed normalized levels, and relief in metres. Every window has equal weight within its source; sources are reported separately, never pooled in proportion to their sample counts. The curve is sampled at increments of 0.05, not represented as an exact continuous area integral. A small mean-curve absolute distance is also reported without a pass threshold.

Scientific basis: [Pike and Wilson (1971)](https://pubs.usgs.gov/publication/70227441) establish the equivalence of HI and elevation-relief ratio. [Perez-Pena et al. (2009)](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2008JF001092) use regular square analysis grids, including kilometre scales, and demonstrate scale dependence. Their catchment/tectonic interpretations are not adopted here. Local plane removal is our explicitly separate sensitivity diagnostic, not a replacement height datum or an inference of landscape age.

Reuse check: extend the existing descriptor module, which already computes moving-window HI internally; reuse `reference_use._comparison_support`, `qualify_reference_use.read_frame`, qualified source identities/role exclusions and the existing owned-process supervisor. Do not create a second descriptor framework or change the four referee algorithms. The original `FrameMeasure`, conditioning ranges, v5 spherical referee, terrain constructor, adapter and producer are unchanged.

Primary window: 1 km between outer sample centres, with a 50 m lattice including both boundaries (21 by 21 samples). Sensitivity windows: 0.5 and 2 km. Sample centres are about 1 km apart in physical coordinates, snapped to native centres; origins are fixed at (0,0) and (500,500) m. The second origin is a sensitivity run, not another independent sample. Quarter-frame subsets expose spatial variability. No confidence intervals assume independent overlapping windows.

For generated spherical terrain, use the existing registered meridian step and row-dependent parallel steps. Each window has its declared width on its centre parallel. Bilinear sampling supplies a common 50 m lattice. Require every native cell in the enclosing interpolation rectangle, including interior cells between lattice points, to be eligible. Outside the frame remains unknown. Earth data use the retained projected metric grids and exact qualified 25-to-50 m block means. Native phase differs between Earth and generated samples; this is not a claim of equal effective source detail or exact continuous area weighting.

Raw and plane-removed results are reported side by side. A centred least-squares plane is subtracted separately within each window. Flat windows have no normalized curve or HI; numerical flatness uses only a floating-point roundoff bound, not an invented physical relief threshold. The dimensional relief accompanies every summary so tiny amplitude is not disguised by normalization.

## Retained inputs and observations

Inputs are the same five first retained source frames used by sm17. This does not include Kansas's second frame or silently count it as another example. Use reviewed core support: US sources retain their qualified unpartitioned core masks; Cordoba uses role 1 and the established uncertain-boundary exclusion. These populations differ from the historical filled landscape-context crop, so this is a new comparison, not a corrected numerical continuation of that crop.

Generated data are the saved heights from attempt 22, with the existing measurement mask and baseline below 340 m. The high block is excluded using the existing ri16 diagnostic boundary. This is the older floors-follow form, not v151's unretained level-channel fixture or an unrun real level-channel candidate. The saved blob and all input identities are verified before and after.

Primary origin, 1 km windows:

| Retained population | Complete windows | Raw HI median | Plane-removed HI median | Sampled relief median, m |
| --- | ---: | ---: | ---: | ---: |
| Nebraska | 357 | 0.52523 | 0.50290 | 23.473 |
| Kansas, first frame | 1,406 | 0.59175 | 0.55987 | 21.210 |
| Georgia | 359 | 0.44523 | 0.45620 | 20.804 |
| Cordoba, reviewed core | 671 | 0.42665 | 0.43085 | 51.250 |
| Iowa | 191 | 0.51757 | 0.45008 | 26.089 |
| Attempt 22, plain | 23,808 | 0.44591 | 0.49829 | 17.527 |

The companion sampled relief is not a replacement execution of the registered referee: the latter has its own centre stride and native-knot/clipped-boundary extrema. Its saved result and registered limits remain unchanged.

Interpretation:

- Attempt 22's raw median is close to Georgia's, but their whole distributions differ: raw HI p10/p90 are 0.321/0.678 for attempt 22 and 0.253/0.571 for Georgia. A median match is not a shape match.
- The real examples do not share one HI signature. Kansas has a distinctly higher raw median; Cordoba is lower and much taller. An envelope spanning all five would conceal this heterogeneity. No pooled natural-plains cutoff is justified by these observations.
- Plane removal shifts attempt 22 from 0.44591 to 0.49829. Mean-curve distance to Nebraska changes from 0.04563 raw to 0.00989 after plane removal; distance to Georgia changes from 0.04462 to 0.05098. Detrending changes the comparison, not the generated terrain. Fitted local slope also contains hillsides, so its values must not be labelled the previously measured whole-region fall.
- At 1 km, moving the origin changes attempt 22's median by 0.00059. Reference changes range from 0.00007 to 0.02775, largest for Iowa. Iowa's raw quarter-frame medians range from 0.423 to 0.545; the generated quarters range from 0.440 to 0.456. These are descriptive spatial differences, not error bars.
- At 2 km, Iowa has only 5 and 6 complete windows, Nebraska 35 and 25, Georgia 42 and 47. Those larger-scale results are sparse and support-selected. They are not bank-wide calibration targets. The primary 1 km comparison is observable in all five sources, with counts reported rather than filled gaps.

## Verification

Evidence directory: `evidence/hy17`.

- `tests_r1/out/REPORT.json`: 23 focused descriptor tests pass, zero skips, including six new methods. These verify direct curves, height inversion, offset/positive-scale invariance, permutation blindness, plane/flat cases, excluded NaN/extreme-value invariance, independent complete-window counts, transposition and noninteger metric interpolation.
- `probe_r1/out/ANALYTICAL.json`: the 1 km manufactured broad upland gives HI 0.81431; its inverted narrow ridge gives 0.18569. Slope magnitudes, relief and squared increments are unchanged by inversion. The same distinction holds at 0.5 and 2 km. Added tilts of 0, 0.9, 4.6 and 12 m/km change raw HI; plane-removed HI agrees within 1e-12. Permuting samples preserves raw hypsometry, confirming its spatial limitation.
- `probe_r1/out/REPORT.json` and six source reports: 36 measurements, all excluded-value poison checks pass, input hashes unchanged. The initial four-position oracle includes no valid Georgia window; it verifies refusals there, not positive Georgia statistics. This coverage gap is explicitly closed by the independent full-primary verification below.
- `verify_r1/out/VERIFY.json`: independent direct mask slices reproduce all 36 support counts. SciPy interpolation and general least-squares fits independently reproduce all 12 primary-origin/population sets of raw and plane-removed quantiles and curves. All eligible primary windows are included, including Georgia. HI-quantile tolerance is 1e-10, relief tolerance 1e-9 m. Curve steps use explicit roundoff ambiguity bands at thresholds; no physical uncertainty is fabricated.
- `tests_r2/out/TESTS.json`: 484 tests, zero failures/errors/skips; Clarabel imported. All 10,967 source identities and the complete file set match before/after, SHA256 `01c4f3bf629a03f47e63bb57db23ee4b6d19ac272b5bbbc1e60006f7b2644840`. Suite time 165.184679 seconds, whole owned job 173.245757 seconds. This is the modified checkout based on df3582958, not a committed publication attestation. No commit or publication is performed.

There were no numerical retries or discarded variants in the measurement/verification work. Exploratory administrative reads included nonexistent-path and broad-output diagnostics; two documentation/accounting patches were refused for mismatched context and reapplied. These launched no numerical worker and their wall time was not metered as owned computation. Previous sm17 failures and calibration limitations remain preserved.

## Scientific disposition and next use

Retain local hypsometry as an observable, tested descriptor of height distribution. Do not promote it into a terrain acceptance range or change the selected form to optimize it. It passes the controlled shape-discrimination test, but source heterogeneity, the effect of plane removal and Iowa's placement sensitivity prevent a universal scalar calibration claim.

It cannot recover valley spacing, network connectivity, channel winding, the historical floor-referenced ranges, or the basis of the 0.65/1.5 ratios. Existing exact-control/drainage checks and the registered slope/relief/Hurst ranges remain required. Shape adequacy and visual acceptance remain open; the next evidence must concern the intended district's organization as well as its height distribution. No new terrain attempt or layout is released by this diagnostic.

Resource plan: focused tests expected 10-20 seconds, capped at 120; retained measurement and independent verification expected 30-180 seconds each, capped at 600; complete suite expected 150-240 seconds, capped at 600. Each job uses the existing owned worker, at most four CPUs, one numerical thread, 4 GiB private commitment, 10 MB output and a 64 GiB free-disk floor. Attempts remain 22/22; layouts remain 198/158, retaining the historical overrun.

Wall-clock spent: non-owner reading/editing time was not metered; owned receipts record execution time.
Compute and disk consumed: four closed owners used 219.436587 test seconds (12.214760 focused, 22.755872 retained measurement, 11.220198 independent verification, 173.245757 full suite); largest reported peak was 967,315,456 bytes, all jobs below their limits and all descendants stopped. Exact retained bytes and once-only reconciliation are in `evidence/hy17/checkpoint/CHECKPOINT.json`. Non-test balance remains 0.83 seconds; the separate prior audit remains explicitly uncharged.
Files added: this record, hy17 configuration, measurement/verifier workers, receipts and closure inventory; existing descriptor/tests and live status documents extended.
Product value: a usable comparison of the retained plain's height distribution against real districts, with its spatial and scale limits exposed, without altering terrain or acceptance requirements.
