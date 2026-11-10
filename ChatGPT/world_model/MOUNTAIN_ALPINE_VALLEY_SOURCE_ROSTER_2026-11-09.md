# Alpine family, mountain valley (M-ALP-MV): global source roster, 9 November 2026

**Status: APPROVED by the author on 9 November 2026** ("Approve all", answering the approval question for the plains, fjord and alpine rosters). This releases discovery and acquisition attempts under the standing envelope; it is not qualification or terrain acceptance, and every per-source gate below still runs before an area joins the qualified bank. The approval also accepts the alpine row of the mountain pairing table (glaciated massifs, mountain valley, uplands); the other rows remain proposals, and this roster is cut against the pairing table (`TERRAIN_CATEGORY_SPLITS_2026-11-09.md`, section 3). Approval authorizes discovery and acquisition attempts only; every per-source gate runs first. Template: `LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md`; providers: `TERRAIN_REFERENCE_PROVIDER_SHEET_2026-11-09.md`; border codes: splits record section 6.

## Signature

Major valleys inside alpine ranges: glacial troughs with flat aggraded floors (roughly 0.5-3 km wide), steep trough walls, tributary fans and debris cones building onto the floor, terraces, valley-step gorges and riegels, ribbon lakes, and an axial river grading between steps. Distinguished from A5 (broad basin floors, plains character), E1 (marine-flooded troughs) and M-ALP-GM (the massifs above). Valley-floor-to-wall proportions and fan spacing are the key measured signatures.

## Coverage arithmetic

Per-composition-unit sizing (9 Nov ruling). Valleys are long and narrow; each footprint is +-15 km (900 km2) centred on the floor, border window +-19.5 km taking in the walls and adjoining massifs. Nine areas give about 8,100 km2 gross, near the unit-1 scale; the bank should grow toward 15 before a large valley unit is composed.

## The roster

| # | id | region | centre (approx) | half-width | tectonic setting | provider / lineage | DTM/DSM | native | CRS / datum | licence | access risk |
|---|----|--------|------------------|-----------|------------------|--------------------|---------|--------|-------------|---------|-------------|
| 1 | upper_engadine | Upper Engadine (Europe, Switzerland) | 46.50 N 9.85 E | 15 km | Austroalpine/Penninic | SWISS | DTM lidar | 0.5-2 m | LV95 / LN02 | free OGD | low-moderate |
| 2 | upper_tarentaise | upper Isere (Tarentaise) valley (Europe, France) | 45.60 N 6.80 E | 15 km | internal Alpine zones | IGNFR (LiDAR HD MNT) | DTM lidar | 0.5-1 m | Lambert-93 / NGF-IGN69 | Etalab 2.0 | low-moderate; ski resorts excluded |
| 3 | zillertal | Zillertal (Europe, Austria) | 47.20 N 11.85 E | 15 km (clipped to Tirol) | Tauern window margin | TIRIS | DTM lidar | 0.5 m / 1 m | to confirm | free; licence to confirm | moderate |
| 4 | valle_de_tena | Valle de Tena (Europe, Spain) | 42.75 N 0.33 W | 15 km | Pyrenean collision | PNOA | DTM lidar | 2-5 m | ETRS89 UTM30 / REDNAP | CC BY 4.0 | moderate |
| 5 | sunndalen | Sunndalen trough (Europe, Norway) | 62.60 N 8.75 E | 15 km | Caledonian, glacially overdeepened | KARTV | DTM lidar | 1 m | EUREF89 UTM32 / NN2000 | CC BY 4.0 | low-moderate |
| 6 | sawtooth_valley | Sawtooth Valley and Stanley Basin (N. America) | 44.00 N 114.90 W | 15 km | Idaho batholith, normal-fault front | US3DEP-L | DTM lidar | 1 m | NAD83 UTM11 / NAVD88 | public domain | low-moderate |
| 7 | matanuska_valley | upper Matanuska valley (N. America, Alaska) | 61.70 N 148.60 W | 15 km | accretionary margin | US3DEP-L where present, else US3DEP-IFSAR | DTM lidar / IfSAR | 1-5 m | NAD83 / NAVD88 (to confirm) | public domain | moderate |
| 8 | matukituki | Matukituki valley (Oceania, NZ) | 44.55 S 168.80 E | 15 km | Otago schist, glaciated | LINZ (Otago lidar) | DTM lidar | 1 m | NZTM2000 / NZVD2016 | CC BY 4.0 | high: coverage not confirmed |
| 9 | bow_valley | Bow Valley front ranges (N. America, Canada) | 51.20 N 115.65 W | 15 km | fold-thrust belt | HRDEM (lidar tiles only) | DTM lidar | 1-2 m | NAD83(CSRS) / CGVD2013 | OGL Canada | high: coverage not confirmed; towns excluded |

## Per-example records

| id | why it expresses M-ALP-MV | natural-border set | land cover and burden | imagery |
|---|---|---|---|---|
| upper_engadine | high flat trough floor with a chain of ribbon lakes and side fans | M-ALP-GM Bernina; H valley lakes; D side fans | towns, railway, ski areas | S2 L2A, Landsat C2 |
| upper_tarentaise | deep trough with steps, gorges and big tributary cones | M-ALP-GM Vanoise; D cones; M-ALP-UP lower slopes | resorts, dams (exclusions) | S2, Landsat |
| zillertal | flat-floored trough with hanging side valleys (Grunde) | M-ALP-GM Zillertal Alps; M-ALP-UP Kitzbuhel-type slopes; G Inn floodplain | villages, ski areas | S2, Landsat |
| valle_de_tena | Pyrenean glacial valley with a reservoir and moraine dams | M-ALP-GM or M-COL-GM Pyrenean massifs; M-COL-FR flysch front; H reservoir | resorts, reservoir | S2, Landsat |
| sunndalen | overdeepened trough with 1,500 m walls reaching a fjord head | E1 Sunndalsfjord; E3 Trollheimen fjell; M-ALP-GM | farms, hydro, smelter town at the mouth (excluded) | S2, Landsat |
| sawtooth_valley | glacial valley at a fault-bounded range front with moraine-dammed lakes | M-ALP-GM Sawtooth Range; D fans; H moraine lakes | ranching, highway | S2, Landsat |
| matanuska_valley | glacier-fed valley with outwash terraces and a valley glacier head | M-ALP-GM Chugach and Talkeetna; K2 outwash; K3 glacier terminus | highway, sparse settlement | S2, Landsat |
| matukituki | braided glacial valley with hanging glaciers above | M-ALP-GM Aspiring massif; K2 braidplain; H Lake Wanaka | sheep stations, national park | S2, Landsat |
| bow_valley | broad glacial valley with fans between front ranges | M-ALP-GM main ranges; M-COL-FR foothills; D fans | towns, highway, railway | S2, Landsat |

## Explicit gaps

Update, 9 November: under the author's confidence-weighted DSM ruling, gap-fill candidates and fallbacks for this category are proposed in `DSM_GAP_FILL_SUPPLEMENT_2026-11-09.md` (approved 9 November); the gaps below are filled by those additions where EarthDEM public strips, GSI or another route in `TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md` succeeds, and stand otherwise.

- **South America, Asia, Africa:** no open bare-earth lineage for alpine valleys (Andean and Himalayan valleys belong to those families' banks).
- **Japan:** Kurobe and Azusa valleys are forested; GSI mountain products are not bare earth, so no Japanese member is proposed.
- High-risk members: matukituki, bow_valley. If both fail the bank keeps 7 areas (the floor) across Europe and North America only; the four-region floor (counting Alps, Pyrenees-Scandinavia, the North American Rockies and Alaska as orogenic regions) is then met but Oceania is lost.

Spread achieved (if the high-risk members pass): five orogenic regions (Alps, Pyrenees, Scandinavia, North American Rockies and Alaska, Southern Alps).

## Cross-category flags

- upper_tarentaise was moved from the Maurienne to keep its window clear of the M-ALP-GM ecrins window.
- matanuska_valley is about 80 km from chugach_east; zillertal is about 85 km from otztal_alps.
- sunndalen borders E1 and E3; its footprint is chosen away from the E roster footprints.

## Register delta

TIRIS (Tirol).

## Order of execution on approval

As the glaciated-massif roster; valley floors need careful human-works masks (towns, railways, dams) before statistics.
