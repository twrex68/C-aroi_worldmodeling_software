# D02 structural qualification and bounded valley correction

**25 November S0 annotation.** D-97 identifies the station 5064 face as eastern hinterland. The frontal-thrust fit stops at this pilot. The reference and fitted dimensions below cannot qualify a hinterland operator. Parent elevations and coarse sink labels describe the historical fixture. [Decisions D-91 and D-97](../../AUTHOR_DECISION_LOG_2026-11-15.md)

**21 November 2026, D-63.** The three mapped reaches support 30 visible width/incision comparisons out of 36 section spans. Zero qualify as clean structural calibration sections. On saved Cëaroi fixtures, reducing the uplift at the southern valley floor narrowed and deepened the prototype at both scales. Its section and the northern section both fall outside the upstream areas feeding their named seam crossings. **Attempt 27 is held.** A real rerun with these straight axes would leave the placement problem unresolved. [Qualification matrix](references_r1/out/QUALIFICATION.json) · [Axis traces](axis_r1/out/AXIS.json) · [Independent fixture readback](verify_r1/out/VERIFY.json)

## What the mapped sections can support

Six transects per reach were evaluated at 2 km and 4 km full spans. The independent checks reproduced all 1,458 original 50 m elevation samples from their four contributing 25 m DEM cells. Each water, works and geology check used those same contributor footprints. The width statistic uses the half-depth banks, and incision uses the lower of the two shoulder medians.

| Mapped reach | Measurable at 2 km | Measurable at 4 km | Visible median width / incision at 2 km | At 4 km | Clean structural spans |
|---|---:|---:|---:|---:|---:|
| Collegats, Pallars | 6/6 | 6/6 | 442 / 355 m | 342 / 274 m | 0/12 |
| Chéran, Bauges | 6/6 | 6/6 | 619 / 248 m | 1,176 / 470 m | 0/12 |
| Rakaia Gorge, Canterbury | 2/6 | 4/6 | 278 / 124 m | 983 / 121 m | 0/12 |

- **Collegats.** All 12 spans intersect mapped water and works, including within their floor-search bands. The official CAT11902 geological-site polygon touches six spans. The ICGC maps supply geological and fault context. The geosite does not cover every contributor in any span. [Spanish geological inventory](https://mapas.igme.es/gis/rest/services/BasesDatos/IGME_IELIG/MapServer/0) · [ICGC layers and exact sample counts](references_r1/out/QUALIFICATION.json)
- **Chéran.** The geopark locates the outer Bauges thrust at Pont de l'Abîme. The DREAL RHA0325 geosite polygon touches only the minus 250 m station, at both spans. All 12 spans intersect IGN water and works. The verified road response contains 752 features in the query window. The BRGM image service returned a rejection page, and both departmental archives exceeded the individual 18 MB caps. The retained geosite is a local extent. Front, foreland and hinterland roles across these full transects remain unresolved. [Geopark's field interpretation](https://geoparc.parcdesbauges.com/geosite/cluse-de-bange/) · [DREAL geosite inventory](https://www.auvergne-rhone-alpes.developpement-durable.gouv.fr/les-geosites-en-auvergne-rhone-alpes-a10155.html)
- **Rakaia.** GNS geology, ECan/LINZ water, buildings, NZTA carriageways and the retained Canterbury review masks separate a mixed bedrock gorge, terrace and river setting. All 12 spans intersect works and ten intersect mapped water. Four 2 km sections and two 4 km sections also fail the measurement geometry. Only the six measurable spans support visible-profile comparisons. [Per-station refusals and layer identities](references_r1/out/QUALIFICATION.json) · [Reproduced counts](sources_r1/out/SOURCE_CHECK.json)

Across the three reaches, the 30 accepted visible measurements describe DEM surface relief. Overlap with water or works, uncertain complete exclusion coverage and incomplete structural roles prevent using them to fix a clean D02 carver target. The D02 bank remains at zero qualified structural cores toward its usual seven-core minimum. The dated reference downloads used 8,412,535 bytes of provider responses, including partial and rejected bodies. [Exact intersections](references_r1/out/SAMPLE_OVERLAYS.json) · [Initial overlay requests](acquire_r1/out/ACQUISITION.json) · [Road recovery and failed sources](acquire_r2/out/ACQUISITION.json) · [Geosite polygons](acquire_r3/out/ACQUISITION.json)

## Why the northern axis fails

At chart (382, 234) the planned northern axis is 7,612 m behind the toe. At offsets of minus 400, zero and plus 400 m the saved elevations are 1,307.66, 1,222.41 and 1,181.65 m. The floor search therefore selects its plus 400 m edge. The lowest sample over the full 4 km profile is still farther along that slope, at the plus 2,000 m endpoint. C2 alone gives the same floor-search and full-profile minima. The 4 km lower shoulder is 128.41 m below the planned axis.

Tracing upstream inside D02 from the actual northern seam cell (393, 389) finds 1,429 cells contributing to that crossing. The nearest is **5,024 m** from the planned station. The greatest-contributing upstream branch is 4,193 m long on the saved fine terrain. A section placed 2 km along that branch has complete 2 km support but still meets the floor-search limit. Its 4 km span has two samples outside D02. The predeclared 4, 6 and 8 km upstream stations lack the full 500 m tangent support used to orient a section. The corresponding native branch is only 2,952 m long. Widening the search at the original station would measure a different slope. [Reproduced C2 and saved profiles, paths and support](axis_r1/out/AXIS.json)

The southern straight station at (2542, 227) does contain a measurable cross-section, but it is **7,018 m** from the closest D02 cell contributing to its named crossing. Its saved main branch extends 3,156 m. At 2 km along that branch, the 2 km cross-section has 40 of 41 required D02 samples and the 4 km cross-section has 60 of 81. This distinction limits the interpretation of the bounded correction below. [Southern cross-sections](axis_r1/out/AXIS.json)

## Bounded correction results

The fixture operator released a fraction of the structural uplift already present in the southern section. It used a fixed cosine profile of 475 m radius centered on the original measured floor offset of plus 100 m, tapered to zero along the front. Its only varied input was the fraction of uplift released. A descent check backed off cuts where needed. The two settings were 0.65 and 1.0. C2, the saved upper surface, fixed cells and the fixture rim set the limits. The northern axis was held as a negative control. This was a local shape experiment on a measured prototype section.

| Fraction released | 2 km width | 2 km incision | 4 km width | 4 km incision | Maximum lowering |
|---|---:|---:|---:|---:|---:|
| Original attempt 26 | 730.05 m | 9.77 m | 1,512.95 m | 31.09 m | 0 m |
| 0.65 | 506.42 m | 45.62 m | 668.35 m | 66.94 m | 35.85 m |
| 1.0 | 497.45 m | 64.92 m | 604.66 m | 86.24 m | 55.15 m |

The 51,198-cell and 77,400-cell crops per witness gave identical heights on their overlaps. Both active settings edited 5,145 southern cells. All northern bytes and null controls matched the saved terrain. Independent readback traced each crop in the unchanged attempt 26 surroundings. Every chart origin reached one of the same 43 sanctioned sinks, every required seam crossing and destination held, and no fixed height, fixture rim or C2 lower bound was violated. **18,506 cells, including eight native centers, changed to a different sanctioned destination** in each southern setting. The northern controls changed zero destinations. [Source and paired results](correct_r1/out/CORRECT.json) · [Independent saved-field verification](verify_r1/out/VERIFY.json)

At the southern station, even assigning the lowest permitted C2 floor and the full nominal 110 m structural uplift to the shoulders gives optimistic incision ceilings of 109.70 m at 2 km and 109.02 m at 4 km. The shallowest site medians are 123.84 and 121.25 m. Those medians are descriptive, with real variability between sections. For example, the 4 km Rakaia observations include a shallow section. They carry no registered pass/fail threshold. [Per-span headroom](correct_r1/out/CORRECT.json) · [Reference distributions](../fq21/measure_r1/out/MEASURES.json)

## Real rerun decision

Keep attempt 26 as the verified LP-E008/LP-E024 drainage pilot. The next viable D02 test needs a section on a mapped or physically connected transverse valley with complete two-bank support and a reference graded for the same terrain role. Establish that geometry before deciding whether the 110 m uplift budget needs revision. This round produced no new production form, real candidate, layout, registered range or source admission. Attempts remain 26/26 and layouts 205/165. [Last real pilot](../jn21/REPORT.md) · [Execution and storage charges](checkpoint/CHECKPOINT.json)
