# GEDI Papua calibration intake, 11 November 2026

The author completed the customized Earthdata download after replacing the initial default full-granule download. Scope is the existing approved Mamberamo frame only: west 137.707374, south -2.894350, east 138.292697, north -2.305710; 2021; GEDI02_A.003. This prepares independent calibration evidence under the existing approved confidence policy. It does not admit sources, apply weights, fit terrain or change footprints.

## Preflight and reuse

REUSE CHECK: the source intake scripts and code inventory contain no GEDI/HDF5 reader. Use a bounded scratch format adapter, existing ArcGIS Python/h5py, and the unchanged owned_process_v3 owner. No installation, authentication extraction or provider request. Preserve original downloads. Read only the 31 customized files (38,492,848 bytes), check dataset identity, actual coordinates, dates, fields, shapes, fills and exact integer shot IDs, and retain hashes and extracted observations. Read source bytes to establish custody, not the separate full granules.

Authoritative starting allowance: 596.59 owned seconds, 903,691,683 output bytes, one layout (106/107), attempts 7/14. Reserve at most 45 seconds, two CPUs, 1 GiB memory and 100 MB outputs for intake, with the existing 64 GiB disk floor. No layout or terrain attempt. Any subsequent residual diagnostic must have its own bounded owner and explicit unresolved datum/support limitations.

The author-created default folder contains eight files totaling 9,794,292,494 bytes; its execution time is unknown and its completeness is unverified. The customized folder adds 38,492,848 bytes. These external downloads must be separately reconciled in retention accounting, distinguished from measured Codex-owned outputs. They do not enlarge the numerical/output allowance. No deletion or full-granule copy is authorized by this intake. This bounded read-only recovery diagnoses the completed download; it does not release further acquisition. The external download exceeds the remaining source-output allowance and must be visible at close, not concealed by counting only the smaller subset.

## Reference definitions

[NASA V3 user guide](https://lpdaac.usgs.gov/documents/2442/GEDI02_User_Guide_V3.pdf), sections 5-6: release-3 quality is preliminary, includes algorithm-2 sensitivity screening, and is not proof of a correct ground return. Dense forest calls for power-beam and preferably nighttime checks. Preserve separate selection counts rather than hiding losses.

[NASA V3 data dictionary](https://lpdaac.usgs.gov/documents/2439/gedi_l2a_v3_product_data_dictionary.html): lowest-mode heights are ellipsoidal; subtract the per-shot EGM2008 tide-free geoid for a tide-free orthometric comparison. DEMNAS's exact tide convention remains unresolved. RH metrics describe waveform energy heights; they are not direct canopy-density measurements. Keep uint64 shot identifiers unchanged. The requested subset does not include the additional V3 geolocation/outlier flags, so those checks cannot be claimed.

The corrected download is footprint data, not a substitute fine terrain grid. Existing four northern DEMNAS gaps and all source qualification holds remain.

## Bounded residual diagnostic preflight

The first two intake launches failed at HDF5 DLL loading; the worker needs a process-local PATH containing ArcGIS and Windows libraries, without unrelated application DLL directories. No system setting changed. The third read found `selected_mode` absent for BEAM0010 in 29 files. The fourth retained every shot, using an explicit presence mask and uint8 255 sentinel only for that optional diagnostic. Required height/geoid/quality fields remain mandatory; no missing ground value is synthesized. All 31 raw subset copies were hash-verified.

Reserve 45 seconds, two CPUs, 2 GiB memory and 20 MB for comparison of the extracted observations with the already retained DEMNAS and WorldCover arrays. Record raw quality losses, then strict power/night/high-sensitivity support. Compare cell and bilinear heights and retain a local 3-by-3 range/slope proxy to expose support sensitivity; this is not an exact laser-footprint convolution or an independent true-ground slope. Preassign orbit numbers divisible by five to holdout before measuring residuals. No fitting or weights. Orbit holdout alone does not establish spatial independence where tracks overlap, so future calibration also needs spatial-block checks.

## Verified results

All 31 customized HDF5 files open. They contain **192,769 unique uint64 shots across 31 orbits**, all within the requested bounds and 2021. All required height, location, geoid and release-3 quality fields are present. The optional selected-mode identifier is absent for 24,059 observations in coverage beam BEAM0010, across 29 files. These rows retain their actual data plus an explicit missing-field mask; they are not fabricated or silently discarded. The stricter forest comparison uses full-power beams, so this optional coverage-beam gap does not remove its observations.

Independent raw readback verified all 31 hashes, 235 nonempty beam groups, 4,436 available field arrays and every shot ID against the retained extracted arrays. A separate raster check verified all 192,769 row/column positions and all 2,011 strict observations using rasterio's sampler and SciPy interpolation. Both checks passed. Production code and its existing 292-test result are unchanged; these are two new evidence-verification jobs, not a rerun of that suite.

The initial comparison is **DEMNAS minus GEDI lowest-mode height after subtracting the EGM2008 geoid**. Sequential screening leaves 125,673 shots over complete DEMNAS 3-by-3 neighborhoods, 48,953 after physical-range/sensitivity checks, 16,125 after release-3 quality, 8,468 after the undegraded condition, 7,026 after removing the elevation-bias flag, and 6,937 after water/built/wetland exclusions. Of these, 5,323 are power-beam observations, 3,509 were acquired at night, and **2,011** also have selected-algorithm sensitivity above 0.98 and below 1.

| Strict comparison | Observations | Orbits | Median difference, m | 95th percentile absolute difference, m |
|---|---:|---:|---:|---:|
| All strict observations | 2,011 | 6 | +15.7873 | 29.7464 |
| Development orbits | 1,997 | 5 | +15.7584 | 29.4176 |
| Preassigned holdout | 14 | 1 | +30.3066 | 38.7856 |

All strict observations are WorldCover forest, occupying 35 five-kilometre spatial blocks. Median RH98 is 34.09 m. This is consistent with substantial surface-versus-ground differences in forest, but is not proof that the entire offset is vegetation: datum, geolocation, ground detection, temporal change and footprint support remain contributors. Cell sampling versus bilinear interpolation differs by up to 3.86 m at the 95th percentile. The strict sample's median difference rises from 14.38 m in the 0-5 degree surface-slope proxy bin to 20.71 m in the 30-90 degree bin, which contains only 49 shots.

The preassigned holdout is too small and differs markedly from the development set. Do not rearrange it after observing the outcome to manufacture agreement. No correction or uncertainty model was fitted. These observations do not calibrate nonforest vegetation tiers, other providers or other districts. Additional independent spatial/temporal validation, the missing V3 geolocation/outlier diagnostics and the DEMNAS datum/support checks remain required before numerical confidence weights can be used.

Evidence: `evidence/LP_R04_20261025/gedi_intake_r4_20261111/out/REPORT.json`, its hash-verified `raw/` files and `shots.npz`; `gedi_residual_20261111/out/REPORT.json` and `diagnostic.npz`; `gedi_verify_hdf_20261111/out/REPORT.json` and `gedi_verify_raster_20261111/out/REPORT.json`. Earlier failed launches and partial diagnostic outputs are preserved and charged. No layout or terrain attempt was used. A1 admission and all existing masks remain unchanged.

## Continuation

The completed subset is usable and needs no repeat download merely to restore the optional coverage-beam field. The next scientific need is representative independent validation, not more unfiltered whole orbits. Before new acquisition, reconcile the 9.83 GB of author-created Earthdata source files against the existing source-output envelope. The default full-orbit files have not been deleted, validated, copied into the project or used as calibration truth. The current record does not silently grant more allowance or release source admission.

Lesson: when a spatial footprint dataset is requested, require Customize Download with spatial and temporal trimming; verify actual coordinates, field presence and integer identity after delivery. A subset filename alone is insufficient. Record optional diagnostics separately from mandatory ground/quality fields, and retain missingness explicitly.

## Author storage decision and verified close

Author reply: **"Approve 10 GB increase"**. Added 10,000,000,000 bytes only; no additional compute, layouts or terrain scope. All source download files, the Earthdata installer and physical retained subset copies are counted. The original full granules remain unverified; their bytes and timestamps are inventoried without claiming content checksums. Author-run download time remains unknown.

**11 November - GEDI intake and diagnostic checkpoint.** The customized Papua download contains 192,769 unique 2021 shots from 31 orbits; all required ground/geoid/quality fields are present. The optional selected-mode field is missing for one coverage beam and explicitly marked. Strict forest screening retains 2,011 shots from six orbits, with DEMNAS minus GEDI median +15.7873 m. The preassigned holdout has only 14 shots; calibration and numerical weights remain unvalidated. Independent raw and raster checks passed. Author approved a one-time 10 GB output allowance increase to reconcile the completed Earthdata downloads. All seven new owners are closed; 579.81 owned seconds remain; one layout remains (106/107), attempts 7/14. A1 admission stays 6,920.196875 km2. Record and exact remaining storage: ChatGPT/world_model/GEDI_CALIBRATION_INTAKE_2026-11-11.md. No new admission, applied weights, composition, fitting, footprint moves or stereo production.

Wall-clock spent: 420.06 seconds from first owner to close; later Git/CI excluded.
Compute and disk consumed: 14.174533 owned seconds plus 2.6005630 conservatively charged import-diagnostic seconds; 10,048,540,006 new bytes including 9,972,182,542 author-created download/installer bytes. Author download time unknown.
Files added: 124 inventoried paths; zero layouts and zero terrain attempts. Remaining output allowance: 855,151,677 bytes; retention since last audit: 45,699,027,447 bytes, below 50 GB.
Product value: verified independent forest-ground observations and measured DEMNAS differences, with validation insufficiency exposed before any confidence weights are fitted.
