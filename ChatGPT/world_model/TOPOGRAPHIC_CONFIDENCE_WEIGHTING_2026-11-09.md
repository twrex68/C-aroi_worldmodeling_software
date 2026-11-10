# Topographic confidence marking and source weighting, 9 November 2026

**Status: the author's ruling is recorded verbatim below; the marking scheme and the weight formula are PROPOSED implementation, awaiting the author's check.** Documents only; nothing is acquired or computed here.

## 1. The author's ruling (9 November, verbatim)

"for target terrain that is desirable due to geographic variation, accept fine grain satellite/photogrammetric that has vegetative cover, but mark the exact topographic confidence by the amount (so tundra gives close to bare rock, jungle has a higher variance), it is still useful data to use and include as long as its confidence is marked appropriately and thus its influence weighted against better sources."

## 2. What it changes

- It **generalizes** the two earlier same-day DSM rulings (fine DSM over unvegetated rock and ice with tundra counted as bare; tropical DSM plus analogue build for tropical huge and large islands). Fine satellite or photogrammetric surface models are now admissible **anywhere they add geographic variation a bank needs**, including vegetated ground, on two conditions: every cell carries a marked topographic confidence set by its vegetation, and every use of the data is weighted against better sources by that confidence.
- It does **not** replace bare earth: where a qualified lidar DTM exists for the terrain wanted, that remains the primary source. The ruling's purpose is variety ("desirable due to geographic variation"): filling continental gaps and under-represented forms.
- "Fine grain" is read as native support at or finer than the retained 25 m land target. Copernicus GLO-30 and AW3D30 (about 30 m) therefore do not qualify as fine sources; they stay discovery context (31 October) and may feed coarse organization records only, as already recorded for the tropical islands.
- Earlier roster text that says a DSM is admitted "only over rock and ice" is read through this ruling: the rock-and-ice cases simply sit in the highest DSM confidence tier.

## 3. Proposed confidence marking (per cell, per example)

Each DSM-route example carries, on the same grid as its elevations: a land-cover class, a canopy or vegetation height estimate, a bias correction (if applied), and a vertical standard uncertainty sigma. The tier is set by the vegetation amount, as the ruling asks.

| Tier | Ground cover | Typical vegetation height | Bias handling | Added vertical uncertainty from cover (sigma_cover, indicative) |
|---|---|---|---|---|
| T0 | qualified bare-earth lidar DTM (reference) | n/a | none | 0 (product sigma about 0.1-0.3 m) |
| T1 | bare rock, ice, sand, bare soil | 0 | none | about 0 (product sigma only) |
| T2 | tundra, short grass, steppe, fallow | under 0.5 m | none | about 0.3-0.5 m |
| T3 | shrub, heath, crops, savanna grass | 0.5-3 m | subtract mapped height where available | about 1-2 m |
| T4 | open woodland, sparse forest, plantations | 3-15 m, discontinuous | subtract canopy height estimate | about 3-5 m |
| T5 | closed temperate or boreal forest | 15-40 m | subtract canopy height estimate | about 5-8 m residual |
| T6 | closed tropical forest (jungle) | 25-50 m | subtract canopy height estimate | about 8-15 m residual |
| X | urban, built-up, water | n/a | masked (human works rule; water masks) | excluded |

sigma_total for a cell = sqrt(sigma_product^2 + sigma_cover^2 + sigma_correction^2). Product sigmas are taken from each product's own validation (for example EarthDEM and ArcticDEM strips about 1-2 m relative after co-registration, SPOT-5 HRS about 10 m at 90 percent, IfSAR about 3 m at 90 percent on gentle slopes) and stored per example, never assumed silently.

Per-example summary marks (for rosters and plates): the area share of each tier, the area-weighted mean sigma_total, and a one-letter grade (A: at least 80 percent T0-T2; B: at least 60 percent T0-T3; C: otherwise, with T5-T6 share stated).

Proposed cover and height inputs (register delta): ESA WorldCover 10 m (land-cover classes, CC BY 4.0), the ETH Global Canopy Height 10 m map (Lang et al. 2023, CC BY 4.0) or the Meta/WRI 1 m canopy height map (CC BY 4.0) where it covers, and GEDI L2A footprints as independent checks of canopy and ground heights. Seasonal cropland is classified from the imagery date of the DSM where known.

## 4. Proposed weighting against better sources

- **Default rule, revised 10 November: weight against natural variety, not against lidar alone.** When a statistic s (slope distribution, relief, drainage spacing, hypsometry and so on) is pooled across the examples of a category, example i contributes with weight w_i = 1 / (v_i + tau_s^2). Here v_i is the measurement variance of that statistic for that example: the per-cell sigma_total propagated to the statistic at its analysis scale, plus the square of any residual canopy bias. tau_s^2 is the natural between-example variance of the statistic within the category: how much real Earth examples of that terrain genuinely differ. It is estimated from the bank itself, anchored on the lidar members, whose v is near zero. This is the standard random-effects pooling rule.
  - Effect: where measurement error is small next to natural variety, a DSM example weighs almost as much as a lidar one; where error swamps variety, its weight falls. Illustration: if slope RMS varies naturally between examples with standard deviation 0.05 and a jungle DSM measures it with standard deviation 0.04, its weight is 0.0025 / (0.0025 + 0.0016) = 0.61 of a lidar example; with standard deviation 0.15 (fine texture under dense canopy) it falls to 0.10.
  - Why revised: the 9 November draft weighted each source by (sigma_ref / sigma_total)^2 against lidar's 0.1-0.3 m error. That gave tundra about 2-9 percent weight and jungle about 0.04 percent, which in practice excluded the vegetated data the author ruled "still useful data to use and include" (review of PR 9, finding 2, 10 November).
  - The per-cell ratio (sigma_ref / sigma_total)^2 remains useful in one place only: fusing two sources over the same footprint (for example a lidar patch inside an EarthDEM strip), where it decides which source each cell trusts. It is not used to weight examples against each other.
- **Scale dependence.** Vegetation error is large for fine texture (slope at 25 m) and much smaller for broad organization (valley spacing, hypsometry, drainage pattern at kilometre scales), because canopy noise partly averages out. sigma is therefore propagated to each statistic at its own analysis scale (aggregation reduces uncorrelated noise; spatially correlated canopy bias is reduced only by the bias correction), and weights are computed per statistic, not once per example. A jungle DSM may carry real weight for drainage organization and almost none for fine slope texture.
- **Floor and audit.** No DSM-route example is dropped for low weight alone (the ruling says it is "still useful data to use and include"); its effective weight is reported beside each pooled statistic, so the author can see how much each source shaped a module.
- **No-copy and adjacency laws apply unchanged.** Natural-border sets are recorded for DSM-route examples exactly as for lidar ones.

## 5. Fine DSM routes under this ruling

| Route | Support | Coverage | Access | Notes |
|---|---|---|---|---|
| EARTHDEM (public subset) | 2 m strips | patchy public coverage 60 N to 60 S | CC BY 4.0 | the main gap-fill route since TanDEM-X was withdrawn on 9 November (`TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md`); coverage checked per footprint |
| SPOT5HRS (self-built; install approved) | about 10-20 m | near-global archive | free non-commercial | install approved 9 Nov (`STEREO_PIPELINE_INSTALL_RUNBOOK_2026-11-09.md`); raw level 1A stereo confirmed free |
| ARCTICDEM / REMA | 2 m | Arctic / Antarctic | open, attribution | T1-T3 mostly |
| HMA8 (NASA High Mountain Asia) | 8 m | High Mountain Asia glacier and snow zones | open, Earthdata Login | T1-T2 |
| DEMNAS (Indonesia) | about 8 m | Indonesia | registration | T3-T6 |
| GSI DEM5B / DEM5C (Japan photogrammetric) | 5 m | Japan outside laser areas | GSI terms, registration | T3-T5 in forest; now admissible with marks |
| LMI IslandsDEM, NPI Svalbard, HRDEM northern mosaic | 2-5 m | Iceland, Svalbard, Arctic Canada | open or to confirm | T1-T2 mostly |

The companion `DSM_GAP_FILL_SUPPLEMENT_2026-11-09.md` lists the candidates this ruling makes possible, per category, with their expected tiers.
