# REFRESHER — Geology & Tectonics

Compact load-in reference. Companion narrative: `02_geology_and_tectonics_NARRATIVE.md`.
Sources: `CEAROI_L2_TECTONICS.md`, `CEAROI_L3_TOPOGRAPHY.md`, `CEAROI_WORLD_REFERENCE.md` §2, `working/g9_elev_shelf.log`.

## Method
- **Landmasses-first / back-derived.** Continents & chains drawn first; plates reconstructed to explain them. Chains with no active boundary = eroded ancient orogenies.
- Scale: 1 grid square = 195.4 mi (legend "200"); 1° lat = 114.01 mi. Position/existence canon; sub-grid detail is licence.

## Nine plates
Lishan (cont, NW-west) · Palantine (cont, NW-east + Riftlands) · Boreal (ocean, N, subducts S) · Median (ocean, central) · Ostral (ocean, E, mostly off-map, subducts W under Kethara) · Kethara (cont, E) · Santhoman (cont, S-west) · Meridian (cont, S-east arm) · Austral (ocean, S, subducts N, runs to S polar continent).
- Names: Kethara/Santhoman from lore peoples; Lishan/Palantine replaced placeholders "Northwest"/"Karo"; "Karo" survives as Karo Region within Palantine.

## Ten boundaries (B#, type, chain)
- **B1 Lishan–Palantine Suture** — cont. collision — NW interior spine; **non-volcanic**; Carrand Sea in trapped basin.
- **B2 Riftlands Ring** — closed-basin collision — arc round the dark circle (see below).
- **B3 Ostral Trench** — W-dipping subduction — Kethara east-coast cordillera (Andean).
- **B4 Median Ridge** — spreading — central ocean spine.
- **B5 Austral Trench** — N-dipping subduction — S continent south-coast range.
- **B6 Meridian Suture** — cont. collision — E–W range, Meridian onto Santhoman.
- **B7 Boreal Trench** — S-dipping subduction — northern coastal uplift + volcanics.
- **B8 Cëaran Transform** — offsets Median Ridge at equator.
- **B9 Sundering Transform** — Lishan/Santhoman differential motion.
- **B10 Kethara Trench** — E-dipping subduction — Kethara west-margin range.
- **Rule:** volcanoes on subduction chains (B3/B5/B7/B10), NOT sutures (B1/B2/B6).

## Riftlands Ring (key synthesis)
Dark circle = **relict ocean basin** (trapped old oceanic crust, ~1,000 mi, ringed by dead subduction, like Black Sea). **Remnant shard** (1–3 mi impact) fell into it; **Silence blight** spread through it; mountain ring **contains** the blight → hard circular edge. Ertu Empire holds the ring = holds the only ways in.
- Basin = sunken plain below sea level, rim scarp, Num Ri range on N/E rim. Four craters (depth canon, widths ~5–8.5 mi): Sil Eterna 2.10 mi, Sil Noxa 1.40, Sil Inferma 1.25, Sil Arctinis 1.20.

## Ancient orogenies (eroded, rounded, non-volcanic, craton candidates)
NW highland (~25–30°N) · S continent highland (30–38°S) · Kethara interior plateau behind B3 (~22–32°S). Craton = kimberlite/greenstone-gold/BIF hosts, and where deepest-tier illiriac is exhumed.

## Relief (canon set — current g9 build, area-weighted, internally consistent)
- **Land 152.07 M sq mi = 28.4%** (2.64× Earth). Regions: equatorial (≤51.43°) 129.46 (mean 742 ft), N polar 7.34 (mean 1,008 ft), S polar 15.27 (mean 4,687 ft) M sq mi.
- Land mean 1,151 ft; **median 411 ft (area-weighted)**; p25/p75/p99 104/1,268/8,690; **below 500 ft 54.9%**; above 10,000 ft 0.35%.
- **Highest modelled 22,540 ft (build achieved 22,553).** Ocean mean −11,807 ft; deepest trench −31,190 ft; abyssal plain ~−20,600 ft (target −21,000).
- Mountain belts 25.94 M sq mi drawn footprint (17% of land, broad g6 mask); steep-crest core (g9) 3.64 M sq mi. Upland class 9.36 M sq mi.
- Continental shelf <200 m: **63.75 M sq mi** (6× Earth); ice cap 15.16–15.27 M sq mi.
- High pass country ~2.2% of land (566,000 sq mi); pass/plain/mtn elevation 3,362 / 852 / 7,387 ft.
- *Superseded (g6-era, do not reuse): 148.33 M sq mi / 27.66%, mean 1,668, median 666, below-500 43.5%.*

## Peak-height chain (SETTLED)
- Ceilings: **gravity-only 25,128 ft; illiriac ×1.10 → 27,641 ft** (both under Everest 29,032).
- Modelled max **22,540 ft** (5,101 ft headroom).
- **Superseded (don't reuse):** 17,700 (early cap, too low); 21,222 (pre-polar-rebuild max); 25,199 (stale variant of 25,128).

## Illiriac rock (see illirium doc)
1.10× peak ceiling; steeper slopes, taller cliffs, standing canyon walls, sharper fjords → landscape reads **more angular/freshly-cut** than Earth of same age. No elevation figure changes from this beyond the ceiling.

## Landmarks
Carrand Sea (~1.52 M sq mi fresh, Lishan-Palantine collision basin, drains N via mile-wide falls + Caspian-scale lakes) · S ice sheet (15.25 M sq mi, crest 11,481 ft, inside circumpolar current) · N shields (3 glaciated landmasses 51–79°N) · The Sill (submarine ridge, crest ~1,400 ft deep, gates N overturning) · fjords N&S · rias.

## Open items
1. **Tectonics-tab gravity: 1.215 g or retired 1.263 g?** If 1.263 → gravity ceiling ~26,100 ft, illiriac ~28,710. Only open number on physical planet.
2. **Land-fraction reconciliation — RESOLVED.** L2 predicted 23.5% → L3 measured 29.8% → **canon = current g9 build 28.4% (152.07 M sq mi)**. The g6-era 27.66% (148.33) set is superseded. The "54.9% below-500 vs 892 ft median" contradiction was a reporting bug (unweighted median beside area-weighted below-500), fixed at source in `g9_elev.py`; area-weighted median is 411 ft, consistent. Residue: ~2.50 M sq mi coastal land spuriously <0 ft (1.6%), left in place (removing it regenerates terrain + invalidates ocean solution); does not affect below-500.
3. Minerals/metallurgy layer unbuilt (illiriac ore concentration, currency/trade).
4. Rain-shadow, deltas, alluvial fans, flood basalts, hotspot calderas not yet expressed (await hydrology+).
