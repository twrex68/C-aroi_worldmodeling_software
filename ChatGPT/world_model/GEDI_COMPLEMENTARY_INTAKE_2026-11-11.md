# Complementary GEDI intake, 11 November 2026

The author completed the Georgia and Nebraska GEDI02_A V003 downloads and answered "approved" to 60 additional owned processing seconds for coordinates, dates, required fields, duplicate observations and usable orbit coverage. The prior 3.54 seconds becomes 63.54 seconds. Storage remains 214,324,369 bytes before reconciling these 21,970,314 author-downloaded bytes and validation evidence. No new layouts or terrain attempts are authorized. This approval is distinct from the pending 240-second Spanish suite request and pending Spanish source-mask confirmations.

## Preflight and reuse

REUSE CHECK: inspected the code inventory, GEDI intake and verification scripts, and previous intake records. Extend `gedi_intake_20261111_r2.py` as r3 to accept per-batch configuration rather than its fixed New Guinea frame and prior-shot comparison. Extend `verify_gedi_expansion_20261111.py` as r2 to check all saved observations in both batches. Reuse the existing ArcGIS h5py interpreter, process-local DLL path, `owned_process_v3.py`, approval ledger and converged byte-inventory close recipe. No new dependencies or production pipeline changes.

Use at most 25 seconds for intake and 25 seconds for separate raw readback, each with two CPUs, 2 GiB memory, 30 MB outputs and the existing 64 GiB free-disk floor. Reserve the rest for a bounded correction if necessary. The earlier 209-file, 980 MB intake and independent readback used 24.34 owned seconds; these 32 files total 21.97 MB. Free disk before launch is 501,597,802,496 bytes. Read original files in place without duplicating them.

Expected Georgia bounds: west -82.6, south 32.4, east -82.4, north 32.6. Nebraska: west -96.6, south 40.4, east -96.4, north 40.6. Both requests use 2021. Preserve exact uint64 shot IDs and optional-field missingness. Retain all extracted observations, a broad quality screen and the existing conservative power/night/high-sensitivity screen separately. The conservative screen was designed for forest; it is not a universal acceptance rule for cropland. Holdout remains the predeclared orbit-number-modulo-five rule, with no residual-informed reassignment.

The field definitions and provisional quality limitations remain those in `GEDI_CALIBRATION_INTAKE_2026-11-11.md`. The calculated EGM2008 tide-free height is ellipsoidal lowest-mode height minus the supplied geoid. Matching USGS terrain, its vertical datum, land cover, footprint support and independent spatial validation are not checked by this intake. No source admission, correction, confidence weights or fitted model is implied.

## Verified intake result

All 32 files open, are spatially trimmed to their requested boxes, and contain only 2021 observations. Their 47,955 uint64 shot IDs are unique within and between batches. Separate raw readback rehashed every original and compared 3,781 field arrays against the saved observations. Source file hashes, sizes and timestamps are unchanged. No original files were copied.

| Batch | Raw shots | Quality-screened shots | Quality orbits | Development shots/orbits | Holdout shots/orbits |
|---|---:|---:|---:|---:|---:|
| Georgia | 23,633 | 3,563 | 6 | 2,274 / 5 | 1,289 / 1 |
| Nebraska | 24,322 | 5,826 | 7 | 4,232 / 5 | 1,594 / 2 |

Georgia's actual date coverage is 27 March through 25 October 2021; Nebraska's is 4 January through 31 December 2021. A full-year request does not mean every day has observations. Both actual coordinate extents are contained in the configured boxes; exact bounds and UTC times are saved in the reports.

The first intake correctly stopped on a missing required quality diagnostic. A separate field inventory found `elevation_bias_flag` missing in populated BEAM0101 groups: 2,936 Georgia observations across 11 files and 3,077 Nebraska observations across 14 files. All other requested fields are present. The cause is unverified; do not attribute it to a portal selection or provider defect without evidence.

The r4 reader retains these observations with an explicit false presence mask and uint8 255 sentinel, then excludes them from both quality screens. It does not fabricate a passing flag. After the earlier physical/release/degraded screens, this missingness removes 713 Georgia and 1,158 Nebraska observations. Unknown bias status cannot count as a clean ground measurement. The independent verifier checked both absence and exclusion against the original HDF5 groups. The failed r3 output and diagnostic remain retained.

The inherited conservative power-beam/night/sensitivity-above-0.98 screen leaves Georgia 417 shots (278 development on one orbit, 139 holdout on one orbit) and Nebraska 11 shots (5 development on one orbit, 6 holdout on one orbit). This stricter forest diagnostic is not the acceptance rule for open cropland; the broader quality-screen table is kept separately. Actual land-cover strata are not yet verified. Nebraska has two holdout orbits under the broader screen, but this alone does not establish sufficient spatial coverage or calibrated accuracy. Georgia still has only one holdout orbit under either screen.

## Evidence and next scientific step

Configuration: `evidence/LP_R04_20261025/gedi_batches_20261111_config.json`. Intake and exact observation tables: `gedi_batches_intake_r2_20261111/out/`. Independent check: `gedi_batches_verify_20261111/out/REPORT.json`. Field inventory: `gedi_batches_fields_20261111/out/REPORT.json`. These directories are beneath the same LP_R04 evidence root. Original Downloads paths and every source SHA-256 are bound in the intake reports. Preserve the originals; extracted columns do not replace all original waveform metrics.

Next, pair the quality-screened observations with the already retained USGS terrain and appropriate land cover, after resolving vertical-datum conventions and footprint support. Reassess usable observations and independent orbit/spatial support per class before requesting further data or fitting confidence weights. A targeted missing-field repair may recover additional observations, but no repeat download is required merely to use the verified subset. No numerical correction or weight has been fitted. A1 admission stays 7,254.796875 km2; the two Spanish source additions and the full-suite/publication decision remain pending.

Production code was not changed and the full production suite was not rerun. The two earlier suite timeouts remain unresolved; this intake approval does not replace the separate pending 240-second test allowance. Direct raw-readback validation is the check for this evidence-only change.

Lesson: report missing quality fields for every populated beam before interpreting a customized delivery as complete. Preserve missingness explicitly, exclude unknown diagnostics from screened results, and distinguish a reusable account configuration from proof that all requested beam fields arrived. Invoke the existing owner as a Python module, not as a standalone script.

Wall-clock spent: 274.98 seconds from first tracked owner to evidence close; preparation and later Git work excluded.
Compute and disk consumed: 8.064614 owned seconds plus 1 second conservatively charged for the pre-owner launch failure; 29,809,295 new bytes including 21,970,314 author-downloaded bytes. Author download time unknown.
Files added/accounted: 86 paths or versions; no layouts or terrain attempts. Remaining: 54.48 owned seconds and 184,515,074 output bytes.
Product value: two independently verified complementary calibration batches, with missing quality fields and validation-orbit limitations exposed before terrain correction.
