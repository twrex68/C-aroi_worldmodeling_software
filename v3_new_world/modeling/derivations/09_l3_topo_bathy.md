# L3 — Topography & Bathymetry (v3-flat)

Script: `modeling/scripts/l3_build_v3flat.py` · Render: `l3_render.py` · Output: `l3_elevation_hires.npy` (481×1024), `l3_elevation.npy` (256×120), `l3_land_mask_hires.npy`, `l3_lake_mask_hires.npy`, `l3_topo_bathy.json`. Written 2026-09-17.

## Physical target
A continuous elevation field (m, positive up) over the world grid, derived from the confirmed flat-art composite (`global_feature_hires.npy`), honouring the locked relief ceiling and bands, canon bathymetry targets, and the author's regional ordering (Option A). Not a first-principles crust model — a defensible translation of the drawn terrain into heights and depths.

## Land elevation
- **Plains baseline**: `plain = 90 + 240·(1−exp(−D2SEA/450km))` — ~90 m at coast rising to a ~330 m interior plateau. Gentle, no per-cell noise.
- **Range crests**: `crest = plain + (CEIL−plain)·dens·edge_t`, where `dens` = Gaussian-smoothed range density normalised to its 92nd percentile (massif strength; stamp-size ⇒ magnitude), and `edge_t = clip(0.10 + edge_dist/3.0, 0, 1)` tapers the crest toward the massif edge. Spine-high, flanks descending naturally into the plains (chosen over a high-floor taper that produced a hollow-middle bimodal hypsometry); avoids ruled-ribbon artifacts.
- **Regional ceiling `CEIL` (Option A, author-locked ordering)**: northern shields (Maris, Sironia, Kal Torith) and LP north of 55°N → **2,950 m** (dissected upland); Arisca/Ulthwain (B6 active rift) → **4,640 m** (rift-flank, not suture-tall); all other collision terrain → **8,424 m** (major crest reachable at dense cores). Ceiling enforced by `min(elev, CEIL)` after texture/cones so nothing exceeds its band.
- **Foothills**: `plain + (1680−plain)·f`, moderate.
- **Relief texture**: coherent multi-scale noise, amplitude ∝ local relief only (`(elev−plain)/1000`), never applied to plains.
- **Passes**: raised to high cols — `plain + 0.40·(local_crest − plain)` (plain < pass < flanking crest). *Open ambiguity: the constants line reads "pass < plain < mountain"; the detailed build text and airship lore describe a high col above the flanking land. Built as a high col; flagged for author ruling.*
- **L2 specials**: 5 arc stratovolcano cones (~3.5 km, snapped to nearest land) at the L2 arc centroids; Arisca/Ulthwain capped as rift-flank (above). Hotspots carried lightly.
- **Riftlands**: sunken basin floor −250 m; rim scarp (plain+300 on the 2-cell dilation ring); Num Ri kept as the N/E-rim ranges; four Sil craters carved toward canon depths (Eterna −3,630, Noxa −2,500, Inferma −2,260, Arctinis −2,180 m) near the basin centroid. *Crater width is sub-grid at 481×1024 (drawn oversized in canon); placed as markers, true widths deferred to the L3 hi-res re-extract.*
- **Polnaria**: merged from the prebuilt `polnaria_elev_hires.npy` (capped ~3,200 m).
- **Lakes**: carried as positive local water surfaces (freshwater at altitude), not ocean depth.

## Bathymetry
- **Distance metric**: great-circle km via cKDTree over (x,y,z) unit-sphere coords — **not** raster `distance_transform_edt` (which overcounts longitude by 1/cos φ and paints phantom polar depth/ridges).
- **Profile**: shelf `Db·(D2LAND/Ws)^p` for `D2LAND ≤ Ws`, then `Db + (Ab−Db)·(1−exp(−(D2LAND−Ws)/Ls))`. Constants: `Ws=210 km`, `Db=190 m`, `p=1.20`, `Ls=80 km` (steep continental slope), `Ab=5,150 m` (abyssal-plain floor).
- **Ab basis**: `Ab` is the deep-plain floor, not the target mean. Area-weighted ocean mean lands **3,836 m** (canon 3,760–3,870) because the enclosed-sea-/island-rich geography (median D2LAND 749 km) and the ridge/shelf-sea shallowing pull the mean below the floor. Shelf (<200 m) fraction is **16.5%** — higher than Earth's ~8%, a habitability-positive consequence of the many semi-enclosed seas (more warm shallow shelf); accepted per the habitability-bias rule.
- **Trenches**: 3 Gaussian troughs at arc margins → −12,000 / −11,800 / −11,500 m (ocean cells only). Achieved deepest 11,800 m (the −12,000 centre lands just off a cell centre; within 1.7%).
- **Ridges**: 2 coherent swells (lat ≈ +15, −30) with meandering centre-lines (sinusoid + coherent noise), Gaussian σ≈4.2°, restricted to ridge cells (`D2LAND>1.5·Ws & ridge>150`) so the swell never floors the whole ocean.
- **Libera Sea**: feathered weight `w = clip(1−(LON−40)/20,0,1)·exp(−((LAT−3)/26)²)`, depth pulled toward a D2LAND-varying shelf target (`90 + 620·clip(D2LAND/320)`). Smooth shelf sea, no box.
- **Sill + Northern Sea Wall**: submarine bars (Gaussian, capped shallow) at ~60°N/100°E and ~58°N/150°E — bathymetry only.
- **Reef shelves**: |lat|<24°, D2LAND<90 km capped to −10…−70 m.

## Achieved results
land mean **509.6 m** · land max **8,424.0 m** (= ceiling, held) · ocean mean **3,836.5 m** · deepest **11,800 m** · land >3 km **4.17%** (Earth-like) · land area ≈ canon 28.56%. Hypsometry: <300 m 76% · 300–1,000 m 13% · 1,000–2,000 m ~4% · 2,000–3,500 m ~3% · >3,500 m ~4.5%.

## Known limitations / improvement priority
1. Ranges are density-massif fields, not medial-axis skeletons — reads as rugged highland, not always linear ridge lines. Medial-axis crest extraction is the top refinement (needs the hi-res re-extract).
2. Sil crater widths sub-grid; pass elevation convention flagged for author ruling.
3. Trench −12,000 reaches 11,800 (cell quantisation); exact depth would need a snapped centre cell.
4. Ab=5,150 m abyssal floor is deep vs Earth (~4,000–4,200) — a consequence of hitting the canon mean over this near-shore-heavy geography; revisit if canon mean-depth target changes.

## Sensitivity
Raising `edge_t` floor 0.45→higher lifts thin-range crests (land mean and >3 km fraction both rise; 0.45 gave mean 741 m / 7.8%). `Ab` sets ocean mean linearly (~+0.75 m mean per +1 m Ab after shallowing). `Ls` smaller ⇒ steeper slope ⇒ higher mean. All three refit together against the canon hypsometry targets.
