# A2 lowland plains: global source roster, 9 November 2026

**Status: APPROVED by the author on 9 November 2026** ("Approve all", answering the approval question for the plains, fjord and alpine rosters). This releases discovery and acquisition attempts under the standing envelope; it is not qualification or terrain acceptance, and every per-source gate below still runs before an area joins the qualified bank. Category A2 of the author's own plains split (9 November law; `TERRAIN_CATEGORY_SPLITS_2026-11-09.md`). Approving this roster authorizes discovery and acquisition attempts only, under the standing envelope; every per-source gate (bare-earth lineage, native and effective support, datum, land cover, imagery, variety, no-copy) runs before any area joins the qualified bank, and any candidate may fail and be replaced. Structure follows the approved template `LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md`; provider detail is in `TERRAIN_REFERENCE_PROVIDER_SHEET_2026-11-09.md`; border codes are defined in the splits record, section 6.

## Signature (written before area selection, brief section 4.1)

Low local relief (typically under 30-50 m within 5 km), very gentle slopes (most cells under 2 degrees), broad interfluves with LOW drainage density and wide channel spacing, shallow open valleys rather than incised dendritic networks, and a substrate of till, loess, old marine or alluvial terraces. Distinguished from A1 (rolling, densely dendritic), A4 (high water table, wetland-dominated) and G (floodplain and delta corridors). Geomorphon expectation: flat and slope classes dominant, few hollows and spurs. The 43 undetermined D09 instances may resolve partly to A2; this roster serves whichever the author's subclass determination assigns.

## Coverage arithmetic

Per the 9 Nov sizing ruling, the bank is sized against the largest composition unit it serves (unit 1: 7,774 km2 is the only defined unit). Nine core areas at +-20 km (1,600 km2 each) give about 14,400 km2 gross before exclusion cuts; the border-context windows are +-26 km. If a future A2 composition unit exceeds about half the net usable bank, the reserve is promoted and further areas added toward 15.

## The roster (core areas, priority order)

| # | id | region | centre (approx) | half-width | provider / lineage | DTM/DSM | native | CRS / datum | licence | access risk |
|---|----|--------|------------------|-----------|--------------------|---------|--------|-------------|---------|-------------|
| 1 | illinois_grand_prairie | central Illinois till plain (N. America) | 40.15 N 88.60 W | 20 km | US3DEP-L | DTM lidar | 1 m | NAD83 UTM16 / NAVD88 | public domain | low: proven provider; lock raster IDs |
| 2 | texas_blackland | Texas Blackland Prairie (N. America) | 31.95 N 96.85 W | 20 km | US3DEP-L | DTM lidar | 1 m | NAD83 UTM14 / NAVD88 | public domain | low |
| 3 | beauce | Beauce loess plateau plain (Europe, France) | 48.25 N 1.70 E | 20 km | IGNFR (LiDAR HD MNT; RGE ALTI fallback) | DTM lidar | 0.5-1 m | Lambert-93 / NGF-IGN69 | Etalab 2.0 | low-moderate |
| 4 | norfolk_till_plateau | central Norfolk till plateau (Europe, UK) | 52.65 N 1.00 E | 20 km | EAUK | DTM lidar | 1 m | BNG / ODN | OGL v3 | low-moderate |
| 5 | wielkopolska_plain | Wielkopolska morainic plain (Europe, Poland) | 52.20 N 17.30 E | 20 km | GUGIK NMT | DTM lidar | 1 m | PL-1992 / PL-EVRF2007-NH | free reuse | moderate: WCS failed r1 |
| 6 | uruguay_litoral | western Uruguay litoral plains (S. America) | 33.05 S 57.95 W | 20 km | URUY national MDT | photogrammetric DTM | about 2.5 m | SIRGAS-ROU98 / EGM2008 | Uruguay open data | moderate: delivery quality pending |
| 7 | darling_downs_plain | Darling Downs black-soil plain (Australia) | 27.55 S 151.35 E | 20 km | ELVIS (Queensland lidar) | DTM lidar | 1 m | GDA2020 MGA56 / AHD | CC BY 4.0 | moderate: pick covered tiles |
| 8 | tokachi_plain | Tokachi terraced plain (Asia, Japan) | 42.85 N 143.25 E | 20 km | GSI (DEM5A where present, else 5B) | DTM laser or photogrammetric | 5 m | JGD2011 / T.P. | GSI terms | moderate-high: failed r1; product code per tile |
| 9 | manawatu_terraces | Manawatu inland terraces (Oceania, NZ) | 40.25 S 175.65 E | 20 km | LINZ | DTM lidar | 1 m | NZTM2000 / NZVD2016 | CC BY 4.0 | low-moderate |

Reserve (promoted only if a core area fails discovery): 10, brandenburg_barnim, Barnim morainic plateau, Germany, 52.75 N 13.75 E, BBDGM 1 m DTM, ETRS89 UTM33 / DHHN2016 (register delta). Held as reserve because it is morphologically close to Wielkopolska (both Weichselian morainic plains about 250 km apart).

## Per-example records: signature fit, adjacency and burden

| id | why it expresses A2 | natural-border set (adjacency law) | land cover and human-works burden | imagery |
|---|---|---|---|---|
| illinois_grand_prairie | Wisconsinan till plain, minimal relief, poorly integrated original drainage | K1 end moraines; G Sangamon/Kaskaskia floodplains; A1 dissected margins | row crops; dense tile drains and ditches, road grid: exclusion cuts for ditches and embankments | S2 L2A, Landsat C2 |
| texas_blackland | low-relief vertisol prairie on Cretaceous marls, broad gentle swales | A1 Cross Timbers rolling country; G Brazos/Trinity floodplains; C1 Balcones-style escarpment to the west | cropland, towns; terraces and farm ponds | S2, Landsat |
| beauce | loess-covered limestone plateau, nearly flat, very few channels (karstic drainage) | A1 Perche rolling to the west; G Loire valley to the south; C1 valley-side scarps | open cropland; roads, villages | S2, Landsat |
| norfolk_till_plateau | Anglian till plateau with shallow broad valleys | A1 dissected valley sides; G Wensum/Yare valleys; A4 Broads and Fens margins | arable; airfields, villages | S2, Landsat |
| wielkopolska_plain | flat to gently undulating ground moraine, wide proglacial valleys | K1 moraines; G Warta pradolina; H lake districts to the north | arable; drainage ditches | S2, Landsat |
| uruguay_litoral | flat basaltic/sedimentary litoral plain toward the Uruguay River | A1 lomadas to the east; G Rio Uruguay floodplain; A4 margins | crops, forestry plantations | S2, Landsat |
| darling_downs_plain | black-soil alluvial-basaltic plain of very low gradient | A1 rolling downs; G Condamine floodplain; M-APP-UP Great Dividing Range uplands to the east | dryland cropping; contour banks: exclusion cuts | S2, Landsat |
| tokachi_plain | broad terraced fan-and-terrace plain, low local relief | D Hidaka piedmont fans; G Tokachi River; A1 terrace hills | fields, windbreak grid; towns | S2, Landsat |
| manawatu_terraces | uplifted marine and fluvial terraces, low relief | F3 dune coast to the west; G Manawatu River; M-COL-UP Ruahine/Tararua uplands | pasture; towns, drainage | S2, Landsat |

## Explicit gaps (recorded, not skipped)

Update, 9 November: under the author's confidence-weighted DSM ruling, gap-fill candidates and fallbacks for this category are proposed in `DSM_GAP_FILL_SUPPLEMENT_2026-11-09.md` (approved 9 November); the gaps below are filled by those additions where EarthDEM public strips, GSI or another route in `TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md` succeeds, and stand otherwise.

- **Africa:** no open bare-earth lidar or DTM lineage known for African lowland plains (continental products are surface models; GLO-30 is discovery only).
- **Eastern European and Central Asian steppe lowlands:** no open fine DTM known.
- **Canadian prairies:** HRDEM lidar coverage of a suitable low-relief prairie footprint not confirmed; omitted rather than guessed.

Spread achieved: six regions (North America, Europe, South America, Australia, Asia, Oceania), above the four-region floor. Europe carries three areas in three countries with distinct substrates (loess plateau, Anglian till, Weichselian moraine).

## Cross-category flags

- uruguay_litoral lies about 130 km west of the A1 anchor uruguay_lomadas (33.25 S 56.50 W); footprints do not overlap; flagged for the regional-proximity rule.
- tokachi_plain lies about 65 km east of the A1 candidate hokkaido_rolling (43.3 N 142.5 E); windows do not overlap at these half-widths.

## Register delta

BBDGM (Brandenburg DGM1) if the reserve is promoted. All core providers are already in the register.

## Order of execution on approval

1. Discovery round: provider metadata, native support, datum and land-cover records per area; GSI and GUGIK protocol work first (both failed round 1); lock 3DEP raster IDs per area.
2. Acquisition of footprints with border windows, charged to the output allowance; failures retained.
3. Per-source qualification with exclusion masks and confirm plates to the author before any composition.
