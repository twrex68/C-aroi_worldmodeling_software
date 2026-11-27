# Absolute water levels for the northeastern LP lake and block 24/74

The rebuilt regional plain around the northeastern great lake averages **293.087753 m above sea level** across all 17,627 ring cells. R12-2 puts the lake at **258.087753 m**. The 55 classified channel cells in 24/74 lie between **0.342497 and 26.264925 m**. The lowest immediate dry shore of the lake clears its surface by 12.37 m. The independent terrain already supplied that clearance on all 1,083 shore cells. The shore adjustment changed zero ring heights. [Regional terrain](region_r1/out/REGIONAL_BASE.npz) · [55 absolute levels](region_r1/out/REGIONAL_STAGE.json) · [Independent readback](check_r2/out/CHECK.json)

| Construction term | Contribution to the area-weighted ring mean |
|---|---:|
| Great-circle distance to current native marine coast, Derivation 11 | 290.925028 m |
| R102 rise in LP-2 raised ridge and hill country | 1.731759 m |
| R123 mountain-interior floors | 0.430966 m |
| Mountain approach, ordinary-coast taper and lake-shore adjustment | 0.000000 m |

Derivation 11 sets the regional ordinary plain from its distance to the sea. The calibration proposal approved under R20 specifies the relation as 90 + 240 × (1 − exp(−distance in km / 450)) metres. The native marine faces put this ring 598.36 to 1,131.39 km inland by great circle. The constructor recomputes the height from those faces, reconstructs mapped summit support from stamp geometry, approved ranges and tiers, and applies the LP-2 rise and interior-floor rules. An independent search over a larger marine window reconstructed the complete ring series within 0.000046 m. No prior height raster or trial lake surface supplies the land datum. [Approved calibration](../../../../CEAROI_CALIBRATION_PROPOSAL_2026-09-19.md) · [Approval](../../../../AUTHOR_RULINGS_2026-09-19_R20.md) · [Placement and glacial controls](../rb28/REPORT.md)

The native regional field covers 209,815 dry cells in all 29 blocks of LP-E038 and LP-E061 and 678,885 neighbouring dry cells. The engineering placement uses ordinary lowland across these two lake districts. R23 leaves placement of optional raised continental plateaus to the builder. Here the ordinary placement follows the registered lake-rich and lake-margin forms. The 90 km ordinary-coast taper, stable feature-level scatter within the regional peak envelopes, 30 km fade of LP-2 at its edge and native regional mean treatment are implementation choices. Fine glacial relief, precise banks, beds and measured discharge remain in the 50 m work. [Model inputs and terms](region_r1/out/REGIONAL_STAGE.json)

| Checked water route | Course | Mean downstream fall |
|---|---:|---:|
| Northern marked outlet | 1,416.77 km | 0.182166 m/km |
| Southern marked outlet through 24/74 | 905.09 km | 0.285150 m/km |
| Drawn drainage network in the same system | 6,235 native wet cells | Minimum receiver drop 0.123209 m |

Every stored wet receiver descends to its existing marine outlet. The four stations on the eastern bank approach fall from 25.728808 to 24.015281 m. Five of the 87 dry faces bordering the 55 block cells have regional background below their local river stage, with the largest deficit 1.42 m. The bank handoff locates the affected dry cells and gives their required waterfront stage and an engineering target of 0.50 m clearance at each dry native bearing. The precise crossing and the intervening grade belong to the fine bank builder. [Absolute water and receivers](check_r2/out/CHANNEL_WATER.npz) · [Bank controls](check_r2/out/BANK_CONTROLS.json)

The independent Wisconsin lake-district check used its retained 3DEP bare-earth raster, mapped water polygons and a 500 m dry-ground exclusion. A robust plane fitted to 154 terrestrial 2 km samples gives 0.645 m/km across the central 50 km. The 65 km fit gives 0.645 m/km. The regional LP plain relation gives 0.043–0.141 m/km at the ring’s continental distances. These have different spatial supports. The reference supplies a scale comparison, with water classification and local works still limiting its use. Varying the inland rise by ±10% gives lake stages of 238.0 and 278.2 m. The primary production model carries the approved unmodified inland relation. [Reference measurements](reference_r2/out/REGIONAL_GRADE.json) · [Sensitivity](check_r2/out/CHECK.json)

The first reference worker lacked rasterio in the terrain interpreter. The repeat used the original installed GIS environment. The first independent check encoded an absent dry bearing with a nonfinite JSON value. The strict-JSON repeat preserves its native water class and emits the affected bank requirements. Both independent checks leave the regional data and its absolute stages unchanged.
