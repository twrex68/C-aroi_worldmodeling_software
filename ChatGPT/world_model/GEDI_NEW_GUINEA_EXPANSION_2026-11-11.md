# Expanded New Guinea GEDI intake, 11 November 2026

Author: "I requested a larger data set from new guinea with coast, mountain, and more features. same options". Bounds supplied as southwest latitude/longitude **-4.89435, 132.70737**, northeast **-1.30571, 138.29269**; author says download complete. This releases examination of the expanded GEDI calibration footprint, not relocation of existing terrain masks, source admission or fitting.

The first directory count caught an active download at 139 files/658,912,305 bytes. The completed count is 209 files/980,075,799 bytes. Author explicitly approved **"Approve 250 MB increase"** after being shown the 855,151,677-byte remaining allowance. This adds 250,000,000 bytes only. No additional compute or layouts; starting compute 579.81 seconds, one layout (106/107), attempts 7/14. All seven prior GEDI owners are closed.

## Preflight and reuse

REUSE CHECK: extend the bounded `gedi_intake_20261111.py` HDF5 adapter as a streamed second version. Reuse existing ArcGIS h5py, the existing owner and verified prior shot IDs. Do not copy the 980 MB originals or expand every waveform/RH array into a combined table. Hash/read the existing files in place; retain a small manifest, counters, exact missingness and a reduced table of conservatively screened observations. This preserves provenance within the remaining output allowance.

Intake reservation: at most 60 seconds, two CPUs, 2 GiB memory, 30 MB output, with the existing 64 GiB free-disk floor. Independent verification may use a separate bounded owner. The process-local ArcGIS/Windows DLL path is required by the diagnosed first-round launch issue. No installation, provider request, raster acquisition or credentials. Confirm the file set, lengths and modification times stay unchanged during intake.

Use the same 2021 GEDI02_A.003 release and field definitions in the previous intake record. Root quality flags remain preliminary. A conservative quality/power/night/sensitivity screen is an observation-selection rule, not proof of land cover or a qualified ground return. Preserve ground elevations in the EGM2008 tide-free comparison convention; the DEMNAS tide convention remains unresolved.

Report geographic and elevation support, exact overlap with the original shots, missing requested fields and out-of-bounds/date observations. Do not infer a coast or mountain district from elevation alone. Our current DEMNAS comparison grid covers only the earlier Mamberamo frame; observations outside it require matching source elevations and land-cover checks. Existing held-out assignments must remain unchanged. No new confidence weights, terrain composition or source admission.

## Verified result

All **209 customized files** read successfully and stayed unchanged during intake and independent verification. They contain **9,435,853 unique 2021 shots**, all inside the author's expanded bounds. Every one of the earlier 192,769 observations is present; there are **9,243,084 additional observations**, all outside the original geographic comparison frame. No raw files were copied.

The sequential physical-range and quality screen leaves 3,807,186 physically plausible observations, 1,805,054 after release-3 quality, 1,324,810 after removing degraded periods, 1,068,047 after the elevation-bias flag, 781,579 power-beam observations, 434,512 nighttime observations and **97,154** after the stricter selected-algorithm sensitivity screen. These span **69 orbits**. Land cover, water and built exclusions have not been applied outside the old frame, so they are screened observations, not accepted land references.

| Estimated ground elevation, EGM2008 tide-free | Screened observations |
|---|---:|
| Below 0 m | 316 |
| 0-50 m | 36,756 |
| 50-250 m | 27,114 |
| 250-1,000 m | 24,282 |
| 1,000-2,000 m | 4,904 |
| 2,000-3,000 m | 2,684 |
| 3,000-4,000 m | 1,080 |
| 4,000 m or above | 18 |

The screened range is -5.75 to 4,235.66 m. This supplies much wider elevation support than the initial frame. Low elevations are not automatically coastal land: water, mangroves and other lowland settings still require identification. Height alone also cannot identify a mountain district or distinguish vegetation classes. Missing optional `selected_mode` values remain explicitly reported; no required height/geoid/quality field is missing. The streamed table preserves all available fields for screened rows and RH98, with the full original RH arrays remaining in the source HDF5 files.

**94,673 screened observations lie outside the original geographic frame.** Inside it there are 2,481 before the prior raster/land-cover exclusions. Independent shot matching confirms that the original comparison still has exactly 2,011 strict paired observations and 14 preassigned holdout observations. Expanding the geographic request did not add observations in that original frame or repair its sparse holdout. Its measured +15.7873 m median difference is unchanged and is not applied to the expanded region.

Independent verification rehashed all 980,075,799 source bytes, counted 9,435,853 raw shots in 1,670 beam groups, compared 4,731 field arrays, and checked all 97,154 retained observations bit-for-bit against their original HDF5 values. It independently checked ground-height conversion and preservation of the original strict/holdout IDs. Both jobs completed without errors. Production code remains unchanged; the repository CI will check the integration separately.

Evidence: `evidence/LP_R04_20261025/gedi_expansion_intake_20261111/out/REPORT.json` and `screened_shots.npz`; independent readback at `gedi_expansion_verify_20261111/out/REPORT.json`. Originals remain in `C:/Users/Zakalwe/Downloads/GEDI02_A_003-20261111_234822` and are hash-bound by the manifest. Preserve that folder until separately approved archival/cleanup; the reduced table does not replace every original observation and RH metric.

## Continuation boundary

Next work is to identify representative coastal/lowland, intermediate and high-elevation subsets and obtain matching fine source elevations and land cover there. The broad GEDI request establishes potential calibration observations, not additional DEMNAS coverage or a new qualified terrain-bank example. No source is admitted; the existing A1 area, masks, four northern DEMNAS gaps and sparse original holdout remain unchanged. Extra V3 outlier/geolocation fields and the source datum/support questions still need resolution before confidence weights are calibrated.

The author's 250 MB approval covers this completed batch and bounded verification; it does not fund an unrestricted download of fine DEMNAS for the entire approximately six-degree-wide rectangle. No further acquisition was started in this round. New footprint-specific source costs can be measured against the remaining allowance before a further run.

## Verified close

**11 November - expanded New Guinea GEDI checkpoint.** Author supplied the broader calibration box (SW -4.89435, 132.70737; NE -1.30571, 138.29269) and approved 250 MB additional storage. All 209 files, 980,075,799 bytes, are verified in place: 9,435,853 unique 2021 shots, including every prior shot. The conservative screen retains 97,154 observations on 69 orbits; 94,673 lie outside the existing geographic comparison frame. Estimated heights extend to 4,235.66 m, but coastal/mountain/vegetation classes and matching fine DEMs are not yet qualified. No new observations occur in the original frame; its 2,011 strict paired shots and 14 holdout shots are unchanged. Both owners are closed; 555.47 owned seconds remain, one layout (106/107), attempts 7/14. A1 admission stays 6,920.196875 km2. Record and remaining storage: ChatGPT/world_model/GEDI_NEW_GUINEA_EXPANSION_2026-11-11.md. No new source admission, weights, composition, fitting, source-mask moves or stereo production.

Wall-clock spent: 217.67 seconds from first owner to close; later Git/CI excluded.
Compute and disk consumed: 24.337155 owned seconds; 987,373,112 new bytes, including 980,075,799 author-downloaded bytes. Author download time unknown.
Files added: 236 inventoried paths; zero raw-file copies, layouts or terrain attempts. Remaining output allowance: 117,778,565 bytes; retention since audit: 46,686,400,559 bytes, below 50 GB.
Product value: verified calibration observations across a much wider elevation/geographic range, with unchanged original holdout and missing matching source coverage made explicit.
