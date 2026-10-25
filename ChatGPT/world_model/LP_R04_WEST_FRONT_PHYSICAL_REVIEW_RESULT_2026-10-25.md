# LP-R04 west-front physical review — saved-surface result, 25 October 2026 MDT

**State: read-only physical comparison and separate plates complete; author interpretation pending.** The author said **“proceed”** after the [verified west-front Stage D result](LP_R04_WEST_FRONT_STAGE_D_RESULT_2026-10-25.md). The [preflight](LP_R04_WEST_FRONT_PHYSICAL_REVIEW_PREFLIGHT_2026-10-25.md) and [evidence JSON](evidence/LP_R04_20261025/west_front_physical_v1.json), SHA-256 `d175d0e30cd9914ddd457619b7f203d2d785a5ec9456e826c71358b571ad5683`, bind the source, methods, coverage, measurements and plate hashes. No terrain, source, model, hydrology or GIS data changed.

## Matched front comparison

The saved LP front sample is a **280×280 km** north-up square centred on native y3392 x4200, 40.1172°N, 68.9831°E. Its southern-Himalayan Earth comparator is a square of the **same physical size** centred at 27.8°N, 85.5°E inside the already accepted cached NOAA ETOPO 2022 `himalaya_front` window. Both use **2.25 km/display pixel**, native Gaussian antialias and linear sampling, the same 0–6,500 m palette and illumination, and no vertical exaggeration. Every one of **15,376/15,376** display cells is covered on each side. The LP source R04 polygon occupies **9,836** display cells and meets the west, south and east frame edges; this is one front sample, not the complete range. The Earth's foreland-to-range rise runs south-to-north; LP's runs west-to-east. Neither image was rotated.

The comparison uses R88's relief-core rule: land at least 5 km from sea and at least 15 km from frame edge, then the upper half by 30 km local relief. There are 6,050 LP and 6,052 Earth relief-core cells. F5 difference-of-Gaussians band RMS and 30 km grey-closing hull deficits are divided by each sample's own median 30 km relief before their ratios are formed. This is **R88-style local evidence**, not a formal whole-R04 acceptance gate.

| Measure | LP | Earth | LP/Earth absolute | Relief-relative ratio | Reading |
|---|---:|---:|---:|---:|---|
| 2–6 km band | 60.2 m | 67.5 m | 0.89× | **0.55×** | Scale-limited: 2 km is finer than the 2.25 km display/native north–south step. |
| 6–15 km band | 195.7 m | 183.1 m | 1.07× | **0.65×** | Below R88's nominal 0.75 lower band bound for this local square. |
| 15–40 km band | 323.9 m | 278.2 m | 1.16× | **0.71×** | Below the nominal band bound. |
| 30 km hull | 480.5 m | 526.6 m | 0.91× | **0.56×** | Below R88's nominal 0.70 lower hull bound. |

The median 30 km relief is **2,642 m LP versus 1,616 m Earth**. The western and eastern 45 km strips of the LP square have median heights **1,193 → 3,557 m**; the southern and northern Earth strips have **76 → 5,053 m**. Those are physically different front profiles despite similar absolute band amplitudes. On the same LP square, the source/model-start band RMS values are only **4.8 / 14.7 / 39.4 m** at 2–6 / 6–15 / 15–40 km; the raw solver grows **137.7 / 448.3 / 742.1 m**, and the final fit has **60.2 / 195.7 / 323.9 m**. The fitted form is much quieter than raw, but no single cause or corrective parameter is established from this sequence. The numerical screen and plate require author judgment before another terrain launch or any code change.

## Plates and coverage review

- [LP-R04 model front v2](../../Review/overlays%20and%20ai%20output/LP_R04_west_front_review_20261025/LP_R04_west_front_model_v2.png), SHA-256 `440ee3427f2fe11eebfc7561920a774f4be7dc5b33c38af8c22b99c65bdc72c7`. It shows all 15,376 saved comparison cells, the source R04 boundary and its 9,836-cell count, world locator, physical scale, graticule and one question: **“Does this saved west-facing front have the intended grade and relief texture?”**
- [Earth southern-front v2](../../Review/overlays%20and%20ai%20output/LP_R04_west_front_review_20261025/LP_R04_west_front_earth_v2.png), SHA-256 `68cdfc75e1f1ef7ac8b98c9aeb75bed85af4a4be746b6707df353399b1d89b60`. It shows all 15,376 ETOPO comparison cells, an unobscured locator within the accepted window, physical scale, graticule and one question: **“Is this southern slice of the accepted ETOPO window the right front reference?”**

Both author-facing plates were inspected at original size for label separation and full frame coverage. The [model v1](../../Review/overlays%20and%20ai%20output/LP_R04_west_front_review_20261025/LP_R04_west_front_model_v1.png) remains a superseded layout record because it omitted the source R04 boundary/count; v2 adds only that overlay and legend. The [Earth v1](../../Review/overlays%20and%20ai%20output/LP_R04_west_front_review_20261025/LP_R04_west_front_earth_v1.png) is a rejected layout because its locator longitude label touched the coverage caption; v2 removes that redundant label. Each correction cost seconds and one additional PNG; the physical arrays, metrics, sources and approved P5 plates did not change. The author's earlier **“Don't crowd review images”** instruction governs these separate maps.

## LP-8 and acceptance boundary

The adjacent LP-8 raised-transition group is west of the 280 km front square and must not be presented as R04's eastern hinterland. Stage D's separate 3,727-cell LP-8 screen reports **20.15% within 5 m of its effective ceiling**; a read-only check against the *field peak* finds a 544-native-cell (~2,110 km²) near-peak component with final median **334 m**. Its centre and shape are inherited at model start (median 332 m) and persist after fitting. The component itself does not touch the saved crop edge, but its 20 km exterior collar does, so this is **not** a complete LP-8 landform assessment. No LP-8 plate is offered as a resolved high-plain example in this front review. It remains a G2 flag for a later wider source-backed review before any next terrain launch.

The current front image and local R88-style ratios do not justify declaring the model suitable or changing its equations yet. The author should first confirm this specific Earth southern-front subwindow and judge whether the saved west-facing profile is intended. If the front should be closer to Earth's relative roughness or gradient, inspect source controls and the installed fit on an exact wider context before any retune; a new model version and bounded requalification would then be required. Deep/core and eastern hinterland fields are still unbuilt. No full LP sheet or GIS release is authorized by this result.

**REUSE CHECK:** the preflight names the reused model/metric/render/reference assets; no new installed code was made.

**§7 wall-clock spent:** approximately 13:16–13:29 MDT for source-method review, matched samples, renders and evidence; exact start not captured.
**§7 compute and disk consumed:** saved-data metrics in fractions of a second after imports, four PNG renders in seconds; four PNGs total ~3.22 MB plus one small evidence JSON; zero terrain computation.
**§7 files added:** this result, the preflight, one evidence JSON and four PNGs (two author-facing, one superseded, one rejected); the existing decision queue and Stage D result may be updated.
**§7 product value:** the first LP-R04 west-front image and matched natural reference are reviewable at true ground scale, and the low relief-relative ratios and separate LP-8 limitation are explicit before any wider terrain spend.
