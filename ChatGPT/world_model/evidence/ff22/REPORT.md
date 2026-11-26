# Corprey shelf face correction

**22 November 2026, D-80.** Adding a surveyed bed elevation at each end of the 250 m face reduced RMSE from 0.477 to 0.168 m on both the 6 and 12 km fixtures. The largest absolute error fell from 2.412 to 0.420 m. Both fixtures cover the same shelf cell and reproduce its fields bit for bit. [Saved tile identities](build_r1/out/JOINS.json) · [Independent readback](check_r1/out/VERIFY.json)

## Cause and bounded change

The original rule used the nearest strip-center height beyond the two outer controls. On the left the bed stayed at -14.455 m through the final 24.5 m across the face. H14187 measured -12.043 m at the end. Adjacent sonar samples show a continuous rise toward that end, also visible 2, 5 and 10 m inland. The right end had a smaller error of 0.134 m. Between the five strip centers, the baseline already had a maximum error of 0.420 m. Heights are relative to the pilot shore. [Diagnosis and neighboring soundings](diagnose_r1/out/DIAGNOSIS.json)

The correction interpolates from each outer strip center to its surveyed end bin. It tapers linearly from zero at 200 m along the outlet to the full correction at the 250 m face. The original five controls and centerline are preserved. The disabled setting reproduced both original fixture inputs exactly. The enabled setting modified 2,499 supported bed bins per fixture. [Construction](build.py)

## Error against H14187

Values apply separately to each fixture. Maximum error is absolute. The 242-sample check excludes every face sample sharing a sonar pixel with any of the seven fitted controls. The two fixture sizes use the same survey footprint.

| Comparison | Samples | Original RMSE | Corrected RMSE | Original maximum | Corrected maximum |
|---|---:|---:|---:|---:|---:|
| Whole supported face | 249 | 0.477 m | 0.168 m | 2.412 m | 0.420 m |
| Face samples outside the fit | 242 | 0.458 m | 0.170 m | 2.320 m | 0.420 m |
| Left edge of face | 25 | 1.408 m | 0.053 m | 2.412 m | 0.119 m |
| Right edge of face | 25 | 0.076 m | 0.021 m | 0.134 m | 0.048 m |
| Tapered area inside the shelf cell | 2,499 | 1.923 m | 1.797 m | 4.432 m | 4.431 m |

The largest remaining face error lies at +111.50 m across the outlet between original controls. The modeled bed there is 0.420 m shallower than sonar. The tapered area's larger residual limits what the face test establishes about the shelf interior. [Measurements](check_r1/out/VERIFY.json)

## Native controls and coverage

Readback matched the 199 missing wet bins to the original survey coordinates and verified 37,300 supported wet bins on each fixture. The face still has one gap at +139.50 m across the outlet. All six downhill steps, their native heights and the registered Kunis terminal reproduced over 17.255882 km. The 6 and 12 km fixtures respectively have 4,412 and 22,168 marine stage samples at bit-exact positive zero. The 116 and 137 m centerline handoffs retain SHOALS-minus-selected residuals of -0.098 and -0.173 m. [Readback](check_r1/out/VERIFY.json)

Three owned short-test jobs completed in 5.570 seconds. The round used the retained survey and produced two bounded tiles. Attempt 27 and final sea polygons remain held. Wider shelf construction and production morphology qualification remain open. [Round accounting](checkpoint/CHECKPOINT.json)
