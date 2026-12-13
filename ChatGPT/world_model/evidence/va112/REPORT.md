# Independent native terrain readback

The first build supplied three 385 × 385 elevation arrays at native 50 m spacing. Each 148,225-cell surface drains strictly along the steepest available D8 direction to its three declared outlets. An independent scan of all eight neighbors and accumulation in elevation order reproduced the saved receiver behavior. The readback verified each published array's SHA-256 before measurement. The arrays use manufactured local geography.

## First build observations

| Measure | Canyon mesa | Sharp alpine | Hill to plain |
| --- | ---: | ---: | ---: |
| Cells draining to three declared outlets | 148,225 | 148,225 | 148,225 |
| Cells where saved process area differs from final D8 area | 148,155 | 148,178 | 148,168 |
| Initial drainage cut deeper than 20 m, cells | 963 | 1,699 | 132 |
| Initial drainage cut deeper than 100 m, cells | 73 | 329 | 0 |
| Maximum initial cut, m | 200.87 | 776.46 | 61.96 |
| East foreland slope p90 at x ≥ 4 km, degrees | 7.89 | 6.65 | 3.48 |

The canyon and alpine outlet totals on the exported multi-receiver area field are 0.03845 and 4.65745 km². The final D8 independently accounts for all 370.5625 km² in each fixture. The process area comes from before the last incision, material mapping and bank grading, so it is unsuitable for use with the saved D8 receivers. The total reaching explicit outlets during the last incision also exposes an earlier loss to interior stops. The code accepts area conservation at both declared and interior terminals. The first substep responsible for the interior stops has yet to be isolated.

All five synthetic summits per family keep their pre-erosion values through the incision and pre-material stages. The canyon's material mapping then changes those values and maps the three originally specified 110, 113 and 116 m roots to 99.52, 102.48 and 105.44 m. The final saved fixed-height array is constructed from the final surface, so readback of that field alone cannot establish that it matches an independent intended control. The alpine and hill roots preserve the raw values exactly.

At the central outlet, all families retain 43–45 m of flanking relief and a 185–235 m half-relief width at x = 4 km in the nominal plain. The r1 canyon's central floor falls just 0.24 m between x = −2 and 4 km. The comparable alpine floor falls 0.29 m from x = 0 to 4 km. Between families, 97.31–98.11% of cells reach the same basin labels. The r1 image shows shared nearly straight east–west slots, abrupt transitions to the plain and repeated shallow drainage scars. The canyon shows layered walls but has broad bare caps and repeated ledges. The alpine has ridges alongside smooth triangular faces and scalloped pockets. The hill interfluves have weak resolved relief and share the same marked slots. Compared with the retained Boulder 50 m plates, the foreland mouths stay steep and confined while the smaller hillside forms lack a continuous hierarchy.

This job verifies the saved elevations and local raw drainage. The r1 build covers one size and performs no repeated or resumed build, independently generated chart overlap or tile join. The observed landforms fail the internal F3 appearance review.

- [Independent readback](F:/LP-terrain/ChatGPT/world_model/evidence/va112/audit_r1/out/AUDIT.json)
- [Gated worker receipt](F:/LP-terrain/ChatGPT/world_model/evidence/va112/audit_r1_owner.result.json)
- [First saved surface inspection](F:/LP-terrain/ChatGPT/world_model/evidence/tf111/view_r1/out/TERRAIN-INSPECTION.png)
- [Boulder reference sheet](F:/LP-terrain/ChatGPT/world_model/evidence/ar108/view_r1/out/BOULDER-TERRAIN-REFERENCE.png)

## Grown alpine fixture

The next build starts from low relief and grows the upland while running incision and curvature erosion. Its saved source snapshots and elevation array match the published SHA-256 identities. The independent readback reproduces the synthetic plane heights at all 385 fixed contact cells exactly. All 148,225 cells reach the contact by strict raw D8. Independently computed D8 and multiple-receiver contributing areas reproduce both saved arrays. Each accounts for 370.5625 km² under the first-contact stopping rule. The raw receiver raster also contains 384 links along the contact. The area arrays stop at contact, so a consumer needs that boundary rule to interpret them with the raw receiver raster.

One contact cell receives 369.6025 km² of D8 area. Every other contact receives exactly its own 2,500 m². This leaves no distributed exits across the manufactured contact and invalidates a claimed demonstration of a natural foreland handoff. The result records a 1,253.57 m veto of proposed erosion under the one-step drainage guard. The startup cut reaches 6.768 m and sampled uplift grading reaches 2.824 m. The final adjustment is at most 0.10 μm. The producer retains sampled uplift grades.

The same physical light on the saved pre-material and final arrays shows parallel fingers already present before bank relaxation. The growth has organized relief throughout the upland, and the abrupt cuts seen in the first alpine fixture have disappeared. The front retains dense, similarly oriented, stepped marks in both lights. It remains an internal diagnostic.

| Orientation check | Upland | Transition | Foreland |
| --- | ---: | ---: | ---: |
| Due-east links on D8 paths with ≥1 km² upstream area | 27.56% | 72.52% | 84.27% |
| Fine-residual slope weight within 7.5° of grid axes or diagonals, uplift field | 33.06% | 31.94% | 29.54% |
| Same fine-residual measure, final elevation | 40.29% | 45.44% | 45.45% |

The fine residual subtracts a Gaussian field with 150 m sigma from each array, then measures slope azimuth on the native grid. In the foreland, approximately 37.4% of fine-residual slope weight lies within 7.5° of the north–south gradient direction, corresponding to east–west relief marks. The input surface gives 6.5% and the uplift field 5.3%. That final concentration is already present before bank relaxation. The structure develops during the growth and routing stages, with the eastward foreland grade giving it a preferred physical direction. The diagnostic cannot isolate the individual effects of grid geometry, routing, incision and growth.

- [Independent contact and orientation readback](F:/LP-terrain/ChatGPT/world_model/evidence/va112/growth_r1/out/GROWTH_AUDIT.json)
- [Matched pre-material and final relief](F:/LP-terrain/ChatGPT/world_model/evidence/va112/growth_r1/out/sharp_alpine-6400-stages.png)
- [Gated worker receipt](F:/LP-terrain/ChatGPT/world_model/evidence/va112/growth_r1_owner.result.json)

## Corrected erosion time step

The second grown alpine build removes the previous 1,253.57 m veto on proposed erosion. The audit reproduces the saved raw and first-contact D8 semantics, both the D8 and multiple-receiver area fields, and all 385 plane controls. The two area methods still send all non-contact runoff to the southeast corner at (9,600, −9,600) m. That one outlet receives 369.6025 km² including itself. Each of the remaining 384 contact cells retains its own 2,500 m² of runoff only.

The final drainage grade raises 79 cells by at most 1.039 μm and reports zero cuts. The startup grade cuts as deeply as 6.768 m. The complete record of 240 uplift grades has zero raises and 86,827 cut-cell events, with a per-event maximum of 2.017 m. That maximum does not bound cumulative change to a pixel. Final heights are up to 960.87 m lower than the saved pre-material heights after bank relaxation, with more than 1 m of change at 70,161 cells. A small final drainage grade therefore describes that one operation.

The curvature-stage comparison shows that the deeply repetitive transition fingers survive the time-step correction. Final bank relaxation increases grid-aligned slope weight in the 150 m residual from 43.28% to 51.17% in the upland, and from 40.99% to 49.87% in the transition. The foreland remains near 37.1%. The fraction of due-east links on D8 paths with at least 1 km² of upstream area decreases to 17.02%, 46.29% and 70.77% from upland to foreland. A less regular link orientation has not corrected the corner capture or established connected alpine troughs and interfluves of the expected form.

The saved stages locate outlet collapse before final bank relaxation. In the initial and startup-graded surfaces, the penultimate column stands about 0.150 m above its adjacent contact cells, and each of the 385 contacts receives land runoff. After the growth and erosion steps, the penultimate column lies a median 3.710 m and as much as 13.160 m below the adjacent fixed contact. Only two native cells offer any downhill step across the contact. Both lead to the southeast corner, a result that holds for both D8 and multiple-receiver routing. The intended receiving interface therefore fails through a physical grade inversion during growth. The unchanged outlet count after bank relaxation supports this diagnosis.

- [Independent second build readback](F:/LP-terrain/ChatGPT/world_model/evidence/va112/growth_r2/out/GROWTH_AUDIT.json)
- [Second build before and after bank relaxation](F:/LP-terrain/ChatGPT/world_model/evidence/va112/growth_r2/out/sharp_alpine-6400-stages.png)
- [Receiving contact by saved stage](F:/LP-terrain/ChatGPT/world_model/evidence/va112/handoff_r1/out/HANDOFF.json)
- [Gated worker receipt](F:/LP-terrain/ChatGPT/world_model/evidence/va112/growth_r2_owner.result.json)

## Continuous-bank three-family build

The audit independently rebuilt the sampled 70 m control neighborhoods for the 21 main and arm centerlines from the pinned geometry records. Each saved terrain exactly preserves all 5,818 interior datum controls and 385 formed receiving heights. All 148,225 cells in each family have strict steepest D8 drainage to the receiving interface. Each area field accounts for all 370.5625 km². All 385 contact cells receive land runoff, and the adjacent ground is at least 0.423 m higher than its contact. These measurements resolve the corner capture found in the growth specimens.

| Measure | Canyon mesa | Sharp alpine | Hill to plain |
| --- | ---: | ---: | ---: |
| Contacts receiving over 1 km² | 22 | 22 | 20 |
| Largest first-contact area, km² | 64.76 | 78.96 | 64.74 |
| Cells raised in final hollow grade | 181 | 189 | 198 |
| Maximum hollow raise, m | 28.387 | 82.733 | 5.376 |
| Valley floor cells changing from the datum | 0 | 1 | 0 |
| Largest valley floor change, m | 0 | 0.01751 | 0 |

The saved `mfd_process_area_m2` field reproduces as native cell counts. Its name implies square metres and needs correction. This earlier proxy stops at the 26,324-cell preliminary floor mask or a local stop on the pre-F3 geometry. Its 4–10 dry stops consume 24.3–31.3% of dry supplied cell units. The final D8 area is separately correct in square metres.

The saved bank field and valley floor mask agree bit for bit across all three families. Each has the same three connected valley floor components. All 15 measured main trunk sections per family preserve the underlying plane exactly at 50 m on both sides of the center. The associated floor widths range from 600 to 1,750 m, with identical widths across families. Farther east at x = 6 km, the band less than 50 m above the datum spans 3.4–5.55 km in the alpine terrain and fills the sampled width for both other families. The floor shape has the same cross-axis planar datum and longitudinal decline in all three.

Both lights show much quieter receiving areas and remove the grid-oriented comb. Canyon walls have recurring parallel bands and smooth wide caps. Alpine flanks have broad undissected slopes and rounded bays. Hills retain the same core outline with subdued flanks. The 12.8 km view displays the central trunk and sections of the outer basins. The audit measures all three trunks on the full 19.2 km field. The three specimens provide distinct relief amplitudes but still lack the expected family-specific floor, subordinate valley, spur and interfluve structure. They remain development diagnostics.

- [Independent continuous-bank audit](F:/LP-terrain/ChatGPT/world_model/evidence/va112/continuous_r1/out/CONTINUOUS_AUDIT.json)
- [Continuous-bank actual terrain in two lights](F:/LP-terrain/ChatGPT/world_model/evidence/tf111/view_r4/out/TERRAIN-INSPECTION.png)
- [Gated worker receipt](F:/LP-terrain/ChatGPT/world_model/evidence/va112/continuous_r1_owner.result.json)

## Narrower continuous-bank terrain at two sizes

The audit independently reproduced all 2,438 protected heights on each 385 × 385 array and all 3,333 protected heights on each 641 × 641 array. This included independent reconstruction of the main and arm control mask and the family-specific bowl elevations. All 148,225 and 410,881 native cells have strict steepest D8 paths to the declared receiving frame. Each of its 385 and 641 contacts receives land runoff. The reproduced area and receipt fields account exactly for 370.5625 and 1,027.2025 km². The newly named process-area field also reproduces in native cell counts.

| Family | Sampled main floor widths, m | Worst valley floor raise at 19.2 / 32 km, m | Worst dry hollow or floor raise at 19.2 / 32 km, m |
| --- | ---: | ---: | ---: |
| Canyon mesa | 150–1,050 | 1.429 / 26.245 | 26.254 / 177.066 |
| Sharp alpine | 200–1,200 | 240.849 / 240.849 | 240.849 / 441.839 |
| Hill to plain | 150–600 | 5.177 / 13.708 | 11.518 / 57.018 |

At 15 positions across the three main trunks, the largest rise between a center cell and its 50 m north or south neighbor is 0.441 m in canyon mesa, 0.615 m in alpine and 0.142 m in hills. In the inland sections through x = 0, the lower of the two flanks at 1 km offset reaches up to 452.68, 594.08 and 96.44 m above the intended floor respectively. The three families now differ in trough width and flank relief. Their floors still appear relatively smooth and their long, mostly subparallel courses with recurring side bays dominate the full view. The canyon retains contour-like ledge bands around broad, lightly dissected caps. The alpine's visibly rougher slopes add resolved relief, with weak evidence of a connected crest, spur and subordinate trough hierarchy. The hills show subdued relief and a quiet foreland, but much of the family distinction comes from relief amplitude.

The complete stage-change inventory records 32/62 raised valley cells in canyon mesa, 59/109 in alpine and 8/32 in hills at the two sizes. At (500, −450) m, 18.33 m from the modeled center of alpine twig 22, the construction creates a break in floor coverage. The 345.38 m floor then rises to 586.23 m during drainage grading. The ideal sampled profile steps by at most 0.532 m. The formed ground has an 85.38 m jump and the final sampled profile still has a 51.80 m upstream step and a 2.07 m reverse step. The defect recurs at both sizes. The larger displayed alpine core also has 765 cells lifted more than 100 m, including the largest +441.84 m lift at (−4,300, 12,400) m. The strict final runoff checks do not establish plausible valley floors or natural interfluve drainage.

The two independently solved extents have bit-identical bank fields and valley masks in each shared 12.8 km display core. Maximum final elevation differences there are 1.458 mm for canyon, 2.046 mm for alpine and 0.270 mm for hills. At the small physical frame and its periphery, maximum final differences rise to 134.386, 129.417 and 14.304 m respectively. The two solves carry different perimeter and receiver extents. The result measures geometric stability over their shared interior. It does not test same-solve chart extraction or restart integrity.

- [Six saved fields, controls, runoff and fill inventories](F:/LP-terrain/ChatGPT/world_model/evidence/va112/continuous_r2/out/CONTINUOUS_AUDIT.json)
- [Alpine twig profiles](F:/LP-terrain/ChatGPT/world_model/evidence/va112/twig_r1/out/REACHES.json)
- [Full 25.6 km display cores under opposing lights](F:/LP-terrain/ChatGPT/world_model/evidence/tf111/view_r5/out/TERRAIN-INSPECTION.png)
- [Gated worker receipt](F:/LP-terrain/ChatGPT/world_model/evidence/va112/continuous_r2_owner.result.json)

## Corrected tributary floors and diagnostic exports

The final two-size build protects 2,957 and 4,091 heights per family. The recomputed control mask now includes the small tributaries. The control heights, 1,677,318 native cells with strict steepest-D8 descent, final areas and all receiving receipts pass independent readback. The run supplies 370.5625 and 1,027.2025 km² per independent solve. Every one of the 385 and 641 receiving contacts gets land runoff. In each specimen, the three connected floor components all contain declared reach samples. Across all six specimens, every one of 97,574 floor cells retains the intended height exactly. All nearest native samples of the 44 reaches within the smaller frame and 57 reaches within the larger frame are in the intended floor footprint.

Twig 22 now has all 42 sampled cells in the floor with no breaks. The original failure location (500, −450) m measures 345.381 m, exactly its intended datum at both sizes. The corresponding earlier saved floor measured 586.226 m. Its largest sampled upstream step is 0.560 m and its largest local reverse step is 0.098 m. Both changes already occur in the planned bowl profile on the rounded native samples. Twigs 18 and 55 also retain uninterrupted native floor coverage with exact intended heights. This verifies the constructed floor heights and raw downhill paths. A continuous longitudinal channel grade would need a separate check beyond these nearest-cell samples.

| Family | Sampled main floor widths, m | Worst dry hollow raise at 19.2 / 32 km, m | Worst raise within the displayed 25.6 km core, m |
| --- | ---: | ---: | ---: |
| Canyon mesa | 200–1,050 | 31.536 / 177.162 | 108.081 |
| Sharp alpine | 250–1,200 | 119.447 / 441.155 | 441.155 |
| Hill to plain | 150–650 | 11.187 / 56.890 | 38.130 |

The large alpine core still has 724 dry cells with fills greater than 100 m. The largest is at (−4,300, 12,400) m. The shared 12.8 km core has exact bank fields across both sizes, with maximum final differences of 0.760, 1.428 and 0.104 mm in the three families. The larger difference near the old physical frame remains an extent effect on different complete solves. The comparison retains familiar broad canyon caps, repeated ledges and similar alternating side bays. The alpine relief is more varied and the foreland quiet. The intricate organization of divides, spurs, troughs and their headwaters remains insufficient for the F3 comparison standard, particularly when viewed against the 50 m Boulder terrain. No author acceptance or production release follows from the numerical improvement.

Three diagnostic GeoTIFFs reproduce all 1,232,643 elevations at float64 and preserve all 12,273 fixed heights under the saved north-up, 50 m local transform. The three RGB rasters reproduce the expected physical lighting pixel for pixel, with exact source hashes. For each family, reassembly from GDAL blocks reproduces the entire solved terrain and two offset read windows agree on all 102,400 shared pixels. No interrupted constructor run was resumed for this export. The checks cover the exact `export_r1` files named in the readback. Any later re-rendered comparison image carries its own manifest.

The first shell invocation of the audit was blocked because the sandbox could not launch the installed Python interpreter. It stopped before the gate ran and before any owner started. The same project gate and owner succeeded using the approved runtime access. All recorded numerical and export audit jobs exited successfully.

- [Corrected six-field readback](F:/LP-terrain/ChatGPT/world_model/evidence/va112/continuous_r3/out/CONTINUOUS_AUDIT.json)
- [Corrected twig profiles](F:/LP-terrain/ChatGPT/world_model/evidence/va112/twig_r2/out/REACHES.json)
- [Independent TIFF and window readback](F:/LP-terrain/ChatGPT/world_model/evidence/va112/export_r1/out/RASTER_READBACK.json)
- [Original diagnostic export manifest](F:/LP-terrain/ChatGPT/world_model/evidence/tf111/export_r1/out/EXPORT.json)
