# Current LP terrain and water controls

The current table joins the author's four terrain markings, the detailed rift and fjord outlines, and the D-109 water and surrounding high-plain controls across 3,907 blocks. It covers all 105 district instances plus 723 blocks of native land outside their footprints. Its geographic columns reproduce the independently verified D-108 table. Each block now references the current registry, including the applicable lake or orange high-plain ruling. [Current block table](current_r1/out/BLOCK_BINDINGS.json) · [Independent geographic verification](../bd27/check_r2/out/CHECK_BLOCKS.json) · [Author review map](../bp27/REPORT.md)

## Inland waters

Each signed lake footprint receives its own water level. The binding entry point subtracts the original measured design depth from the new water level at the same native cell. The surrounding plain ring retains its R12 mean, 35 m above the lake. The northern edges of Osul and Wuran occur at native rows 1195 and 1375 respectively, and their centroids give the same north-to-south order.

| Lake | Shoreline ft | Water level m | Local plain mean m | Deepest design bed m |
|---|---:|---:|---:|---:|
| Osul | 2,800 | 853.440 | 888.440 | -446.560 |
| Wuran | 2,870 | 874.776 | 909.776 | -225.224 |
| Carrand | 3,000 | 914.400 | 949.400 | -585.600 |
| Saral | 4,200 | 1,280.160 | 1,315.160 | 480.160 |

Nine native requests exercised the district entry point. Four nested pairs reconstructed the per-cell levels and beds at the deepest signed point in each lake. A ninth request on orange upland verified that dry ground receives no named-lake level. The four footprints contain 1,296,128 signed water cells in total. The registry passed 13 real-raster tests. [Native water and bed readback](current_r1/out/CURRENT_READBACK.json) · [Registry checks](raster_r1/out/NATIVE_TESTS.json)

### Inland navigation

The existing guides can meet all four shorelines with continuous water surfaces, four flat intermediate pools and the established order of confluences. The controlling course runs from Osul through the two confluences to the approximately 400 m head of the sea falls. The 453.44 m difference over 644.81 km requires a maximum water-surface grade of at least **0.7032 m/km** on those guide lengths. A continuous profile attains that bound. The approved 1,717.72 km main course between Saral and Carrand averages **0.2129 m/km**. These calculations exclude the five-step fall from its head to sea level. The two intermediate junction levels in the calculation are examples, and the binding keeps them free until channel fitting.

Proving the powered round trip still requires continuous usable depth and width, seasonal currents and comparison with a reference vessel's draft and upstream speed. Keep the approved confluence geography, relative depths and course attachments. Fit the reaches before committing terrain heights. [Six reaches and independent gradient bound](grades_r1/out/GRADES.json)

## Surrounding land

Orange high plains occur in 189 blocks. The approximately **4,800 m** reference belongs to the orange regional upland near Saral. Saral itself is about **1,280 m** above sea level. From the raised bed outward and southward, fit the orange terrain to the normal elevation of the specific neighbouring foothill, canyon, hinterland, river valley, lowland, coastal or mountain terrain. The map assigns geography and local height constraints. The regional taper, resulting relief, banks and hydraulics await construction.

The unassigned parts of five old high-plain blocks total 4,004 native cells. Thirty-two other measured blocks exceed the rolling-plain reference. The map gives the author block addresses for both groups. Stippling identifies disagreement with a detailed rift or fjord outline. Physical routing of 15 basins and the remaining unbuilt operators continue as engineering work. Attempt 27 remains held for its scoped release.

[Author's original wording](RULING.md) · [Registry rows and criteria for later terrain tests](CURRENT_CARRY_OVER_LP.json)
