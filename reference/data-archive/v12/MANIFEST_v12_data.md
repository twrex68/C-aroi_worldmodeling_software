# v12 Data Archive — Manifest

**Location:** `~/mnt/Cëaroi Worldbuilding/reference/data-archive/v12/`
**Purpose:** Large binary artifacts backing Cëaroi's v12 physical model. Not for human reading — intended to be loaded by a future AI session running follow-up analysis, map renders, or downstream layer regeneration. All files are stateful outputs of the L1→L9 pipeline as of the v12 cascade (2026-09-11).
**Grid:** 2625 rows × 5250 cols, 1° lat × 1° lon binning of the 200-mi hex grid. Row 0 = 90°N, col 0 = 0°E, west-to-east.

---

## File list, sizes, md5

| File | Bytes | md5 | Layer |
|---|---|---|---|
| `g9_land_v3fix9.npy` | 13,781,378 | 4d8bd5487b78f811d37c39a7025296d3 | L1 land mask |
| `g9_elev_v3fix9.npy` | 55,125,128 | 20098188676a0872c223bfc687cef72a | L3 elevation |
| `g9_masks_v3fix9.npz` | 124,096,924 | ba76ae0123eee3e38c78f5e8ac5cf99b | L1/L3 multi-mask |
| `l6_precip_v12.npz` | 635,470,184 | 4b2a9c9d65720575fd38ca461ec9c03d | L6 precipitation |
| `l7_koppen_v12.npz` | 671,213 | 022f2f8b74ba0a068c84540702a773da | L7 Köppen zones |
| `l8_hydro_v12.npz` | 248,128,236 | b0f17ea53b2c29b624f5e259fe6b32c0 | L8 hydrology |
| `l9_storm_v12.npz` | 399,684,578 | 8fdb68181c6f2bda0b5eda8b9ae8d860 | L9 storm cells |

Total: 1.47 GB.

---

## Schemas

### `g9_land_v3fix9.npy`
- **dtype:** uint8 (0/1)
- **shape:** (2625, 5250)
- **meaning:** 1 = land or inland lake (any solid surface + freshwater lake surface); 0 = ocean. Lakes count as land for orography purposes but as a moisture source for L6 (see `l6_lake_bodies.npz` in working/).
- **Read:** `land = np.load("g9_land_v3fix9.npy")`

### `g9_elev_v3fix9.npy`
- **dtype:** float32
- **shape:** (2625, 5250)
- **units:** feet above sea level
- **range:** Riftlands blight cells ~−800 ft ± 200 ft noise, four crater floors at −11088/−7392/−6600/−6336 ft, ocean −∞ (masked as NaN? — verify with np.isnan check on load), continental peaks up to ~27,600 ft.
- **Read:** `elev = np.load("g9_elev_v3fix9.npy")`

### `g9_masks_v3fix9.npz`
- **type:** npz archive, uncompressed
- **keys:**
  - `land` — uint8 (2625, 5250) — same as `g9_land_v3fix9.npy`
  - `ocean` — uint8 (2625, 5250) — 1 = ocean cell
  - `lake` — uint8 (2625, 5250) — 1 = freshwater lake surface cell
  - `mountain` — uint8 (2625, 5250) — 1 = mountain-classified cell (per L3 slope+elev threshold)
  - `coast_dist_km` — float32 (2625, 5250) — great-circle distance from every cell to nearest ocean coast in km
  - `dEdx`, `dEdy` — float32 (2625, 5250) — elevation gradient (ft/cell) in x (east) and y (south) directions; needed by L6 orographic term
- **Read:** `m = np.load("g9_masks_v3fix9.npz"); land = m["land"]; ...`

### `l6_precip_v12.npz`
- **type:** npz archive, uncompressed (large — 635 MB)
- **keys:**
  - `annual_mm` — float32 (2625, 5250) — annual precipitation in mm/yr
  - `monthly_mm` — float32 (12, 2625, 5250) — per-month precipitation in mm/month (index 0 = January)
  - `precip_conv` — float32 (2625, 5250) — convective component of annual precip (mm/yr)
  - `precip_orog` — float32 (2625, 5250) — orographic component (mm/yr)
  - `precip_lake_rad` — float32 (2625, 5250) — lake-radiator additive component (mm/yr)
  - `moisture_supply` — float32 (2625, 5250) — Lagrangian moisture supply integrated along backward wind trajectory
- **Canon values:** land-area annual mean 980.6 mm/yr (K_CONV=1.43e5 held; physics-repaired cascade coasted slightly above the earlier 954 mm target and was not re-tuned; LAKE_RAD_STRENGTH=0.30, PHI_SUB seasonally migrating, divergence sign-fix applied).
- **Read:** `p = np.load("l6_precip_v12.npz"); annual = p["annual_mm"]`

### `l7_koppen_v12.npz`
- **type:** npz archive
- **keys:**
  - `koppen` — uint8 (2625, 5250) — Köppen class code per cell
  - `code_map` — object array of strings — index i → Köppen class name (e.g. "BWh", "Cfa", "Dfb"); use to decode `koppen`
- **Read:** `k = np.load("l7_koppen_v12.npz", allow_pickle=True); zones = k["koppen"]; names = k["code_map"]`

### `l8_hydro_v12.npz`
- **type:** npz archive, uncompressed
- **keys:**
  - `flow_dir` — uint8 (2625, 5250) — D8 flow direction code (1=E, 2=SE, 4=S, 8=SW, 16=W, 32=NW, 64=N, 128=NE, 0=sink)
  - `flow_accum` — int32 (2625, 5250) — upstream cell count per cell
  - `river_class` — uint8 (2625, 5250) — 0=none, 1=stream, 2=river, 3=major river (thresholds on flow_accum × precip)
  - `basin_id` — int32 (2625, 5250) — drainage basin ID per cell; 0 = ocean, negative = endorheic basin, positive = exorheic
  - `is_endorheic` — bool (2625, 5250) — True if cell drains to a closed basin (never reaches ocean)
- **Read:** `h = np.load("l8_hydro_v12.npz"); rivers = h["river_class"]; basins = h["basin_id"]`

### `l9_storm_v12.npz`
- **type:** npz archive, uncompressed
- **keys:**
  - `monsoon_domain` — uint8 (2625, 5250) — 0=no monsoon, 1=summer-wet, 2=winter-wet; based on Köppen seasonality
  - `convective_intensity` — float32 (2625, 5250) — annual mean daily convective potential (proxy for thunderstorm frequency)
  - `tc_track_density` — float32 (2625, 5250) — annual tropical cyclone track density; **note: TC verdict is "rare, weak" globally due to slow-spin planet (Ω=0.855× Earth, β=0.518× Earth) — most values are near zero; a few equatorial ocean basins reach modest densities.
  - `storm_season_start`, `storm_season_end` — uint8 (2625, 5250) — month codes (1-12) for peak convective season
- **Read:** `s = np.load("l9_storm_v12.npz"); monsoon = s["monsoon_domain"]`

---

## Regeneration recipes

If any file is lost or a downstream layer needs a re-run, the source scripts are in `working/` (not archived here — those live in the project source tree). Order:

1. **L1 masks** (`g9_land_v3fix9.npy`, `g9_masks_v3fix9.npz`) — from `working/l1_extract_v3fix9.py`, consuming the marked map sheets in `working/sheets/`.
2. **L3 elevation** (`g9_elev_v3fix9.npy`) — from `working/l3_topo_v3fix9.py`, consuming L1 masks + tectonic canon (peak height ceiling from illiriac §3 of `CEAROI_WORLD_REFERENCE.md`).
3. **L6 precip** — `working/l6_precip_build_v10.py` + `working/step2_l6_v11.py` + `working/step1b_lake_bodies_v11.py`. Requires helpers `land_c`, `dist_km_coast`, `dEdx`, `dEdy` regenerated from L3 elev — SAVE the helper script version as `helpers_build_v11.py` in working/ per master-prompt §1 reproducibility rule. Constants: K_CONV=1.43e5, LAKE_RAD_STRENGTH=0.30, PHI_SUB seasonally migrating, divergence sign-fix applied to +lat_rad differentiation.
4. **L7 Köppen** — `working/l7_koppen_v12.py`, consuming L6 monthly_mm + L3 elev-adjusted temperatures.
5. **L8 hydro** — `working/l8_hydro_v12.py`, D8 routing over L3 elev with lake-basin flat treatment.
6. **L9 storm** — `working/l9_storm_v12.py`, consuming L6 monthly_mm + L7 zones + L4 SSTs.

---

## Version history

- **v3fix9** for L1/L3 files: post-hygiene pass, post-Riftlands-restore (−800 ft blight, 4 crater depths from canon). Predecessor was v3fix8; v3fix9 differs only in Alturëasia 4-lake package + Riftlands elevations.
- **v12** for L6-L9: physics-repaired vs v11 (which had divergence sign-bug and stationary PHI_SUB). Karas Guran +12.9% precip vs v11 due to helper-script drift on orographic term — flagged in `CEAROI_MASTER_PROMPT.md` §1 as origin of the reproducibility rule.

## Consumer notes

Future AI sessions that need to answer questions from this data should prefer loading only the keys they need (npz mmap works: `np.load(path, mmap_mode="r")`). All arrays are 2625×5250 in the same grid, so co-registered lookup by `(row, col)` works across every file. Row/col to lat/lon: `lat = 90 - row * (180/2625)`, `lon = col * (360/5250)`.
