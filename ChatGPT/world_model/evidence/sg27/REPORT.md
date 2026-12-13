# Level interior plains: seven measured Earth references

The four bare-earth examples and the tree-screened Alföld, Pampas and Riverine Plain examples together supply **11,811.61 km²** of eligible land across four continents. The three surface models individually contribute 1,282, 1,787 and 1,519 km². With mapped trees removed, typical local relief over a 1 km window measures 1.94 m, 2.36 m and 1.75 m respectively. Leaving the trees in raises those measurements to 3.85 m, 4.56 m and 4.26 m. [Measured frames and land cover](measure_r2/out/SCALARS.json)

## Proposed lighter grade for numbers

Use a fully covered, dated and licensed elevation source with a known datum, attribution, confirmed landform role and confirmed exclusion mask. Prefer bare earth. For a surface model, exclude trees, built land, snow, water, wetlands, mangroves and missing cover. Check the canopy effect by repeating the measurement with mapped trees included. Measure relative slope, relief and roughness on complete 50 m cells. Exclude an entire measurement window or line if any contributing cell is ineligible. Record residual uncertainty from vegetation, survey dates and small works, including ditches and grading. Preserve the standing example count, individual areas, combined area and geographic distribution. Shape, organization, Earth seeds and raw patch transfer still require their own qualification. [Existing author ruling](../../obligations/records/AUTHOR_ANSWERS_2026-11-23.md)

For a typical class value we propose giving each tree-screened surface model half the influence of a bare-earth site. This is a source-confidence choice. The local vertical error of the three surface models is unknown. At half weight the seven-site mean of typical 1 km relief is **1.48 m**. At quarter weight it is 1.39 m, and at equal weight 1.59 m. The proposed class limits below include the observed full frames and their geographic halves, preserving the existing definition of a limit. [Independent check and weighting comparison](verify_r1/out/CHECK.json)

| Terrain measure | Registered limits | Proposed seven-site limits |
|---|---:|---:|
| Median local slope | 0.067–0.131° | 0.067–0.228° |
| 90th-percentile local slope | 0.209–0.546° | 0.209–0.705° |
| Median elevation difference inside 1 km windows | 0.817–2.002 m | 0.817–2.366 m |
| Roughness exponent (Hurst) | 0.192–0.578 | 0.192–0.607 |

The independent calculation recovered all four full-frame measurements on both masks for each of the three sites. All four geographic halves supplied every measure for each site. The approved four-site limits reproduce exactly from the archived ground-model measurements. The first measurement worker used the terrain interpreter, which lacks the local GIS library. The second used the project's existing GIS interpreter. The author reserves adoption of revised registered ranges. [Current registered profile](../../profiles/level_plain_registered_ranges_v1.json) · [Independent numerical readback](verify_r1/out/CHECK.json)
