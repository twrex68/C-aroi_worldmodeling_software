# LP valley relief investigation

**The two weak samples inherit very little cross-valley relief.** Neither falls within the earlier perturbation footprint at any of the 1,460 scored centers. Across five samples the last grading step removes just two of 4,448 sections from the count with both sides at least 1 m higher, both in Ertu B. This is a net count. A threshold alone understates changes in relief.

| Fixture | Centers inside prior variation | Median transverse range before → after grading, m | Fixed sections passing after erosion on 4× interpolation | With independent slopes | With slopes and interfluves |
|---|---:|---:|---:|---:|---:|
| Ertu A | 819/819 | 2.652 → 2.652 | 3.66% | 18.6–19.0% | 34.3–36.0% |
| Ertu B | 372/569 | 24.84 → 24.79 | 29.17% | 25.5–28.1% | 42.5–45.2% |
| R01 A | 0/1,131 | 0.083 → 0.069 | 0% | 2.8–3.4% | 6.8–7.3% |
| R01 B | 1,420/1,600 | 1.693 → 0.816 | 12.06% | 14.5–15.6% | 22.2–23.4% |
| Southern sea | 0/329 | 0.165 → 0.159 | 0% | 5.5–8.2% | 12.5–12.8% |

A and B identify different source subcatchments from s173a5 and s461a20. The first guide already has median ranges of 0.102 m in R01 A and 0.205 m at the southern coast. Grading contributes locally, especially in R01 B where it raises 692 centers by up to 22.21 m. Earlier relief coverage and subsequent grading both need attention.

## Normal lighting and continuity

**Visual quality is still insufficient.** The normal-light rasters show weak separation on low ground and regular bands in the higher samples in both the interpolated control and the intervention. At 4× the median absolute side-to-side color difference under the interfluve treatment is at most one 8-bit level per channel across all fixtures. The dark masks are unsupported geometry. They must be excluded from visual judgments.

In the migrating small-channel cohort, the share with at least 2 km of continuous two-sided definition reached 4.0–4.3% in R01 A, 5.8–6.1% at the coast and 27.4–32.8% across Ertu on the 4× interfluve runs. The corresponding interpolated controls were approximately zero in the weak samples and 0–4.5% in Ertu. Some runs gained definition while the number of qualifying channel samples dropped sharply. Changing membership, support holes and grid alignment limit the comparison.

[Normal-light rasters](visible_r1/out/) · [Continuity and lighting](visible_r1/out/check.csv) · [Regional stages](trace_r1/out/stages.csv) · [Erosion results](form_r1/out/results.csv) · [Method](METHOD.md)

## Decision

Retain the shared elevations and erosion settings. Next test continuous land coverage across adjoining catchments with the same terrain construction on both sides of the old variation boundary. Route level samples without dropping them. Check native-grid striping at each construction stage before deciding how to build the finer slopes. Preserve fixed water and river heights and compare under unchanged light. Do not promote the experimental amplitudes or the mesh.

The 40 new runs and 10 retained controls passed saved drainage, stage and mass checks. No authored geography conflict was detected in these bounded samples. The standing obligation warnings for unlocated rows and unresolved corridor extents remain. Generated terrain is nonbinding.

[Coverage audit](coverage_r1/out/support.csv) found 1,241 enclosed gaps in R01 A and 3,712 at the coast on the 4× grid. That subdivision omitted 346 and 876 equal-level midpoints respectively, with other gaps already implicit in the input footprint. After requiring a full gradient neighborhood, 91.6% and 80.0% of existing nodes remained available. Ertu A has no enclosed gaps, so gaps alone cannot explain all regular bands. Five supervised jobs used 44.66 worker seconds and 33,379,786 output bytes. See jobs.csv and identities.csv.
