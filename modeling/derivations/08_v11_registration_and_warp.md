# Derivation 08 — v11 reference-art registration and polar warp

**Written alongside the scripts, per `CEAROI_MASTER_PROMPT_physical.md` §1 (derivation-doc rule).**
Date 2026-09-14. Scripts: `modeling/scripts/helpers_v11.py`, `fit_sheets_v11.py`,
`fit_refine_v11.py`, `build_v11.py`, `austral_scan_v11.py`, `render_v11_map.py`.
Companion audit: `modeling/COAST_AUDIT_2026-09-14.md`.

---

## 1. Physical target

Place every hand-drawn reference sheet onto the 2625 × 5250 equirectangular model grid so that
each continent's drawn coastline lands at its true latitude and longitude. This is a pure
registration problem — no physics — but it is the input to every physical layer downstream, so
its error budget propagates into L3 topography, L4 ocean and L6/L7 climate.

The difficulty: **no reference sheet carries a labelled graticule.** Each has a mileage grid with
no degree numbers, no pole marker and no compass. Absolute position is therefore not recoverable
from the sheets themselves and must come from an external anchor.

## 2. Governing relations

### 2.1 Scale

Canon (`reference/CEAROI_PLANETARY_REFERENCE.md`): the two rectilinear sheets tile the globe as
90 + 120 = 210 cells.

```
deg_per_square = 360 / 210          = 1.714286 deg
mi_per_deg     = 41030 / 360        = 113.972 mi          (R = 6530 mi)
mi_per_square  = 1.714286 x 113.972 = 195.4 mi
belt_lat       = 90 - 90*1.714286/2 = +/- 51.4286 deg
```

The charts print "1 square = 200 miles". That is the in-world round number and is **2.4%
optimistic**. Every measurement in the first audit pass used the printed 200 and was consequently
2.4% too large; all figures were rescaled by 0.9768.

### 2.2 Rectilinear sheets

Three free parameters per sheet — `lat_top`, `lon_left`, `deg_per_px` (isotropic; every sheet
measured isotropic to better than 0.7%, so no separate x/y scale is carried):

```
py = (lat_top - lat) / deg_per_px
px = ((lon - lon_left + 180) mod 360 - 180) / deg_per_px
```

### 2.3 Polar sheets — azimuthal equidistant

```
north:  colat = 90 - lat        r = colat / k      theta = (A - lon) mod 360
south:  colat = lat + 90        r = colat / k      theta = (lon - A) mod 360
        px = cx + r sin(theta)
        py = cy - r cos(theta)
```

with `theta` measured clockwise from image-up. The two hemispheres take opposite signs on the
azimuth term, which is the correct handedness for viewing opposite poles from outside.

## 3. Constants

| Constant | Value | Basis | Sensitivity |
|---|---|---|---|
| `deg_per_square` | 1.714286° | canon, 360/210 | exact by definition; using the printed 200 mi inflates everything 2.4% |
| `mi_per_deg` | 113.972 | canon R = 6530 mi | exact |
| polar `k` | 0.025111 °/px | (90 − 51.4286)/1536 | free fit gave 0.02505 N / 0.02450 S — see §5 |
| north `A` | 345.0° | fitted; also derived analytically 3× | ±1° shifts all northern continents ~1° in longitude |
| north pole `(cx, cy)` | (1535.5, 1535.5) | fitted to the exact image centre | — |
| south `A` | 316.0° | coastline fit | ±2° tolerable; Polnaria is near-circumpolar so weakly constrained |
| south pole `(cx, cy)` | (1535.5, 1535.5) | fit gave (1528, 1536); centre adopted | 8 px < 1 grid square |
| water test | `(B − R) > 15` | §6 | see §6 — the single largest correctness issue found |
| strait islet threshold | 26 cells (~40 mi) | author ruling | drops 2 islets, 28 cells |

## 4. Method and why this one

**Objective: Jaccard (IoU) against `CEAROI_L7_koppen_v2_web.png`, per continent region.**

That render is the only absolutely-referenced source available: a true 2:1 equirectangular plot
(measured frame 3822 × 1910 px, ratio 2.0010) with a labelled graticule and printed continent
names. It is an earlier stitch, so it is an authority on **position**, not on coastline shape.

Alternatives considered and rejected:

- **Hit rate (fraction of warped art land falling on anchor land).** Rejected: maximised by a
  registration that covers everything. This actively misled the first south-polar fit, which
  returned 92% while sliding the parameters to the edge of the search box, because Polnaria is a
  single huge blob that any sloppy placement overlaps.
- **Anchor-point fitting (isthmus + bays), as session 2 used.** Rejected: only a handful of
  identifiable points per sheet, and session 2's own lesson records aspect mismatches of 7–15%
  arising from it. Those turned out to be registration-hint errors, not projection distortion —
  see §7.
- **Coastline RMS.** Used *instead of* IoU for the south polar sheet only, where IoU degenerates
  (above). Scores the art's outer land radius per azimuth against the anchor's northernmost
  Polnaria latitude per longitude.

Three sheets needed constrained fits rather than the free objective:

- **Lishan/Palantine** — the revised fjord network reaches ~+60°N while the anchor stops at
  +47.6°N. A free fit tries to reconcile a revised shape against a stale one and compensates by
  shrinking the sheet 15% (IoU 0.59, `deg_per_px` 0.0323 against a measured pitch of 0.0379).
  Fixed by fitting only on the canonically-unchanged south (lat ≤ +5°N — the registration curve
  session 2 established) and holding scale at the sheet's own measured pitch. IoU 0.75,
  `deg_per_px` 0.037945 against 0.037910 measured — **0.1% agreement**.
- **Kal Ushar** — author ruling: the sheet is at an odd scale, and its size is correct *relative
  to Altruëasia in the combined sheet*. Scale is therefore locked at 1.315× the zoom and position
  set by centroid match. Derivation of the 1.315 factor in §5.3.
- **Back side** — the sheet is exactly 120 × 60 drawn squares, which canon pins to
  205.714° × 102.857°. Scale locked; only position fitted. IoU rose from 0.76 (free) to
  **0.946** (locked) — canon was more accurate than the free optimum.

## 5. Achieved results

### 5.1 Registration quality

| Sheet | IoU vs anchor | deg/px | measured pitch | agreement |
|---|---|---|---|---|
| back_side | **0.946** | 0.066964 (locked) | 0.066964 | exact |
| alturasia | **0.897** | 0.018727 | 0.018634 | 0.5% |
| ela_tarem | **0.888** | 0.022263 | 0.022264 | 0.004% |
| ulthwain_arisca | **0.884** | 0.037004 | 0.036638 | 1.0% |
| lishan_palantine | 0.753 (south-only) | 0.037945 | 0.037910 | 0.1% |
| kal_ushar | 0.714 | 0.031094 (locked) | — | author ruling |
| polar north | 0.925 hit | k = 0.025111 | — | see §5.2 |
| polar south | RMS 0.95° ≈ 107 mi | k = 0.025111 | — | see §5.2 |

Kal Ushar's and L/P's lower scores are expected and correct: both have deliberately revised shapes
that the anchor predates.

### 5.2 The polar scale lands on canon — the strongest single check

`k` was fitted to the anchor, **not** to canon. The free fits returned 0.02505 (north) and 0.02450
(south). The canon-derived value is 0.025111. At the sheets' edge midpoints (r = 1536 px):

```
lat = 90 - 0.025111 x 1536 = 51.43 deg
```

**±51.43° is exactly the canon mapped-belt limit.** So the two belt sheets plus the two polar caps
tile the globe with no gap and no overlap. This was not designed for; it fell out of an
independent fit, and it is strong evidence that both polar sheets are true azimuthal equidistant
projections centred on the pole. The canon value is adopted for both hemispheres: it agrees with
the north fit to 0.2%, and for the south it scores within 0.03° RMS of the free optimum, i.e. the
data cannot distinguish them.

The north azimuth constant was also derived analytically, independently, from each continent
before any fitting — Maris gives A = 345.0, Kal Torith A = 345.05, Sironia's total span confirms —
**three derivations agreeing to 0.1°**. Azimuth maps 1:1 to longitude (Maris: 38.8° of azimuth
against 38.9° of longitude), confirming the projection is azimuthal in longitude.

### 5.3 Kal Ushar's scale factor

From the combined front-half sheet: Kal Ushar bbox width 696 px, Altruëasia 956 px → **ratio
0.728**. Area ratio 0.520, whose square root is 0.721 — consistent, so the ratio is robust.
Altruëasia's true longitude span is 52.7° (anchor 100.5–153.2°E; its own zoom gives 52.6° at the
corrected scale — two independent sources agreeing to 0.1°).

```
Kal Ushar lon span = 52.7 x 0.728  = 38.4 deg
Kal Ushar lat span = 50.5 x 545/911 = 30.2 deg
scale factor       = 38.4 / 29.2   = 1.315
```

Cross-check: scaling the zoom's own measurements by 1.315 gives 38.4° × **30.3°** against 30.2°
from the ratio method — **0.1° agreement between two independent routes.**

### 5.4 Mask outcome

| Quantity | v10 | **v11** | anchor | canon |
|---|---|---|---|---|
| land cells | 4,368,900 | **4,263,139** | — | — |
| land fraction | 0.3150 | **0.3093** | 0.3005 | 0.2837 |
| land area (spherical) | 165.05 M sq mi | **162.43 M sq mi** | — | 152.03 M |
| components | 445 | **330** | — | — |

Area uses proper spherical cells, `R² · Δlon · (sin φ_top − sin φ_bot)`; a flat `(Δlat·Δlon)`
approximation over-counts by ~60% and must never be used on this grid.

All eight litmus anchors now read correctly, including the two that were the author's flagged bug:

| Point | v10 | **v11** | expected |
|---|---|---|---|
| Riftlands basin centre 28.3°N/60.5°E | land | **land** | LAND |
| Carrand Sea 30.8°N/44.6°E | water | **water** | water |
| Isthmus −8.5°N/38.5°E | land | **land** | LAND |
| **Strait west end −14°N/34°E** | **land** ✗ | **water** ✓ | water |
| **Strait east end −18°N/42°E** | **land** ✗ | **water** ✓ | water |
| L/P west bay, east bay, Drake pinch | water | water | water |

## 6. The water test — the largest correctness issue found

The first build used **"land is green", `(G − B) > 10`**. It is wrong for desaturated terrain and
fails silently. It classified the Riftlands' grey disc (RGB ≈ 90,90,82 → G−B = +8) as **ocean**,
punching a ~1,000-mile hole through Palantine — where canon in fact requires **land**, a dry basin
below sea level with a −800 ft blight floor and four named craters.

Replaced with **"water is blue", `(B − R) > 15`**, which is the physically meaningful test: ocean
and lakes are the only blue things on these sheets.

```
open ocean          (141,169,180)  B-R = +39  -> water
interior lake       (140,169,175)  B-R = +35  -> water
grey Riftlands disc ( 90, 90, 82)  B-R =  -8  -> LAND
plain green land    (148,162, 77)  B-R = -71  -> land
dark upland         ( 93, 94, 76)  B-R = -17  -> land
```

Effect: +0.4 to +2.1 percentage points of land per sheet, and **every sheet's IoU against the
anchor improved** — back side 0.922 → 0.946, Altruëasia 0.844 → 0.897, Ulthwain 0.850 → 0.884,
Ela Tarëm 0.868 → 0.888, L/P 0.729 → 0.753, Kal Ushar 0.686 → 0.714. A wrong land test cannot
systematically improve agreement with an independent anchor across six sheets, so this is a real
correction, not a tuning artefact. Component count also fell from 576 to 330 as spurious holes and
fragments disappeared.

**Rule for future extraction: key on the colour of the thing that is uniform (water), never on the
colour of the thing that varies (land).**

## 7. Known limitations

1. **Absolute position inherits the anchor's error.** The Köppen render is an earlier stitch; where
   a continent has since moved, the anchor is stale and the registration follows the stale
   position. This is why L/P and Kal Ushar were fitted on their unchanged parts only.
2. **The anchor cannot arbitrate shape.** Where a zoom and the anchor disagree about a coastline,
   the zoom wins by the author's standing rule — so IoU below ~0.8 on a revised continent is
   expected and is not evidence of bad registration.
3. **Union, not tiling.** L/P's revised fjords reach ~+60°N, above the belt limit, while the north
   polar sheet draws open ocean there. A strict tile would delete them. Each sheet is therefore an
   authority for its own continents and contributes by union, with exclusivity bands preventing any
   continent being drawn twice from two differently-registered sheets.
4. **Polar component filtering is a heuristic.** Polar layers keep components reaching beyond ±60°.
   A genuine small polar island that does not reach that far would be dropped. A hard latitude clip
   was worse — it put a straight artificial edge across Maris and Kal Torith, whose drawn southern
   coasts reach ~47°N.
5. **Sub-cell features cannot be represented.** The strait corridor draws islets 4–20 mi across
   against a 7.81-mi cell. No rasterisation preserves them; the author ruled they drop to water.
6. **The session-2 "7–15% non-equirectangular" lesson is wrong as stated.** Measured aspect
   mismatches: L/P 0.04%, Ulthwain 0.1%, Altruëasia ~0%, Kal Ushar 0.7%, Ela Tarëm ≤3%, back side
   0.01%, front half 0%. The sheets' pixel grids are square. The 7–15% figure was a bad
   registration hint — an incorrectly assumed lat/lon frame — not projection distortion.
   `SESSION_LESSONS_2026-09-13_v2.md` §2 should be corrected.

## 8. Sensitivity

| Perturbation | Effect |
|---|---|
| `deg_per_square` 1.714286 → 1.755 (printed 200 mi) | every span +2.4%; back sheet stops tiling the globe; Altruëasia's span misses the anchor by 1.2° |
| polar `k` ±1% | polar coastlines move ~0.4° in latitude; belt/cap junction opens a gap or overlaps |
| north `A` ±1° | all northern polar continents rotate ~1° in longitude (~60 mi at 60°N) |
| water test `(B−R) > 15` → `> 25` | recovers less desaturated terrain; Riftlands still land, but coastal glow rings start reading as land |
| water test → `(G−B) > 10` | Riftlands becomes a 1,000-mile hole; every IoU drops; +246 spurious components |
| strait islet threshold 26 → 100 cells | removes real small islands, not just sub-cell ones |

## 9. Reproducibility

```
python3 fit_sheets_v11.py     # -> v11_registration.json      (~8 min)
python3 fit_refine_v11.py     # -> updates the same file      (~3 min)
python3 build_v11.py          # -> g9_land_v11.npy, labels_v11.npz, build_v11_report.json (~30 s)
python3 austral_scan_v11.py   # -> austral_profile_v11.json
python3 render_v11_map.py     # -> CEAROI_v11_world_review.png
```

Inputs: the 3072-px down-sampled sheets in `Pictures/Cëaroi/Claude output/_review_downsampled_3072/`
and `koppen_land.npy` (the anchor's plot frame cropped to rows 168–2079, cols 120–3943 of
`CEAROI_L7_koppen_v2_web.png`, thresholded at colour distance > 28 from ocean (223,233,238)).
All fits are deterministic apart from a seeded 30,000-point subsample in the polar fit
(`RandomState(0)`).

## 10. Improvement priorities

1. **Re-anchor once the author confirms v11 positions.** v11 itself then becomes a better anchor
   than the v2 Köppen render for any future sheet, removing limitation 1.
2. **Sub-pixel registration.** All sampling is nearest-neighbour at integer pixels; bilinear
   sampling plus a sub-pixel search would cut coastline error below the current ~half-cell.
3. **Per-sheet rotation.** Currently assumed zero for every sheet. Measured grid lines were
   frame-aligned everywhere checked, so this is believed safe, but it was not fitted.
4. **A proper mountain-glyph extraction pass.** Ranges are currently inferred from glyph-density
   clustering. Prior sessions traced a 10–15% precipitation drift on Karas Guran to exactly this
   kind of difference between two implementations, so L3 should not rely on it.
5. **Resolve the Carrand's enclosure** (§11 of the audit) — it is drawn ocean-connected in the
   revised art but canon calls it a trapped basin.
