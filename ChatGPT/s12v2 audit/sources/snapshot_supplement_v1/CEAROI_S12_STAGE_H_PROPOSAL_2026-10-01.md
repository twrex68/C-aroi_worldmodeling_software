# Stage H — the Farhold world-island sheets: PROPOSAL for the author's correction (Agent K, 2026-10-01)

**Status: a proposal, nothing decided.** R85-1 (ADQ-78 a): each world island's interior is "delivered as a plate for
correction before heights are produced" — **no heights were produced**. The zones are drawn geometrically on the 1-km
outline, the canyons and rivers are schematic lines, and every elevation is a proposed band. Nothing was written under
`rf1/` or the archive and no existing script was edited. The scripts are in `agent_K/` (k01–k12) and the numbers, sources
and commands are in `agent_K/NOTES.md`. A rerun is bit-exact: `hashes_run1.txt` checks OK.

**Plates** (copied to `Review/overlays and ai output/S12_world_islands_H/`):

| plate | content |
|---|---|
| `stageH_overview_farhold_world_islands.png` | The five bodies on the world art, the R45-2 track at 041.9° with the ±750 km tolerance, the along- and cross-track positions, the proposed ages, the clipped edges and the sheet edges, the per-body frames and the group frame, and the identification table. |
| `stageH_overview_track_to_LP.png` | The whole track: Titha out to the 14-member LP Farhold limb at 1,152–5,004 km. |
| `stageH_art_findings.png` | Five zooms at the art's own pixel: Titha's seam line, the W-ISL-03/04 neck, the two straight clipped coasts and the R16 red dot. |
| `stageH_W-ISL-01_titha_layout.png` | Titha: native frame, zones, cliffs, the reef, rivers, the two summit candidates, and the Big Island and Réunion at the same scale. |
| `stageH_W-ISL-05_mon_alar_layout.png` | Mon Alar (volcanic plateau), beside Iceland and the Big Island at the same scale. |
| `stageH_W-ISL-02_layout.png` | W-ISL-02 (old eroded shield), beside Kauai and Réunion. |
| `stageH_W-ISL-03_layout.png` | W-ISL-03/04: one body, two old shields and an isthmus, beside Kauai and Réunion. |
| `stageH_W-ISL-06_layout.png` | W-ISL-06 (older shield), beside Réunion and Kauai. |

---

## 0. What was read, and the prior work found (master prompt §3a)

**Rulings read:**
- R15-5: the 6,500 m hotspot peak; do not elaborate without asking.
- R16-4: the annotated map and the red dot.
- R42-2: HS-01.
- R45-2/3/5/6: the track, the islands, Titha authored, area from the area-preserving measure.
- R85-1, R86-1 (the 2× feather), R96 (island cliffs 20%), R98.
- R100-3 / R101-2/3 (the island contract) and R104-7 (22.5% kept plain).
- R105-2 (the small-cell case), R106-2/4 (the seam rule; long water-facing cliffs graded 5% / 10%).
- The architecture's §G, §H and §I.

**Code read:**
- `c1_world_stitch_v1`, `c1_l8_world_islands_v1`.
- `cearoi_s12_sheet_geom_v1`, `cearoi_native_geom_v1`.
- `l3_shoreline_feather_v4` / `cearoi_shore_feather_v4` (headers).
- `l3_uplift_field_v21` (the family table), `cearoi_operators_v1.op_cone`.
- `c1_bathymetry_stageb_v7` (the Farhold swell), `c1_farhold_track_v3`.
- `l3_mountain_lem_v34` (ISO_MIN, SC_STEP_KM), `c1_s12_rollout_v4.sh`.

**Prior work that bears on Stage H** — what it is, its date, how it could be used, and whether it conflicts:

| prior work | what / when | proposed use | conflict? |
|---|---|---|---|
| Stage A anchors `dem_anchors_20260924_v1` (+ `etopo2022_windows_20260924_v1`) | ETOPO 2022 statistics, 2026-09-24 (R85-1, ADQ-81). Already tags `hawaii_big_island` = "volcanic young shield (Titha)", `reunion` = "volcanic older shield", `kauai` = "volcanic old eroded shield" and `iceland` = "volcanic plateau (Mon Alar)", at scales of 0.5, 1.0, 1.5 and 2.0 km. | Adopt as the Stage D gate targets for the island sheets. The 1.0 km row matches ADQ-77's 1.0 km/px exactly. | None. |
| Stage C family 18 "volcanic" (`l3_uplift_field_v21`) | Uplift 0.1 + 0.9 p, acc 10 km², D × 0.8, K × 0.5 ("young"), since v8. | Titha's shield. | The older shields need a weaker-rock, older setting (K × 1.5–3, like the dissected family's K × 3). That is a new family entry or a `--family-carve` override, decided by the integrator. |
| `cearoi_operators_v1.op_cone` | S8 era. A fluted cone with mild radial channels and a debris apron; profile (1 − t)^1.4. | The shield's start prior or envelope. This is R45-5's "young radial drainage" (impl 6). | None. |
| `c1_l8_world_islands_v1` → `l8_world_islands_20260923_v1` | L8 pass 1 on the 64-km stitch. | Retired by Stage H's native routing (architecture §H). | Its P, runoff and Q figures go stale once Stage H heights exist (§3b). |
| Bed v7 Farhold swell | 1,300 m, σ 900 km along the 041.9° line from Titha. | Stage I and the marine annex. Note that volcanic islands have narrow shelves, unlike the bed's 120 km base shelf. | A marine-annex item, not Stage H. |
| `island_inventory_20260926_v1/v2`, "World-only islands (stage H)" | Six rows with the R45 sq-mi figures, status "delivered in stage H". | Update after the author answers ADQ-139/146. | Its areas are the 64-km raster's (§1, F-6). |
| `_s11_patchers/lake_and_island_probe_v1.py` | An S11 read-only crop of the world islands on the art. | A record only; superseded by k03/k04. | None. |

---

## 1. The bodies: identification (the world art at 8.06 km/px; spherical areas, R = 10,512.07 km)

**Six ids, five bodies.** On the art, W-ISL-03 and W-ISL-04 are one connected body (finding F-1).

| id | name | centroid (art) | area km² (art, B<180) [range B<160–B<200] | sq mi | stitch cells / km² (64 km raster) | R45 / gazetteer figure | Δ | extent N-S × E-W | coast (1-km contour) | from Titha: dist, bearing | along / cross, km: 041.9° circle | along / cross, km: v3's fitted circle (39.5°) | on the principal limb? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **W-ISL-01** | **Titha** | 5.371°S, 13.317°E | **1,056,997** [1,043,179–1,065,773] | 408,109 | 237 / 978,703 | ~378,000 sq mi (R45-5) | +8.0% | 1,810 × 1,116 km | 5,655 km | 0 | +8 / −10 | +9 / −108 | yes (the active end) |
| **W-ISL-06** | (unnamed; UNLEDGERED-B) | 3.291°S, 16.900°E | **68,518** [66,900–69,878] | 26,455 | 13 / 53,878 | ~20,800 sq mi (R45-3) | +27.2% | 362 × 298 km | 1,117 km | 763 km, 059° | +730 / +224 | +719 / +157 | **yes** |
| **W-ISL-03 + 04** | (unnamed; the R45-3 "pair") | 2.078°S, 8.502°E | **124,194** [120,824–126,592] | 47,951 | 22 (11 + 11) / 91,263 | 2 × ~18,000 sq mi (gazetteer) | +33% | 611 × 379 km | 1,773 km | 1,078 km, 305° | −134 / −1,070 | −88 / −1,172 | no (1,070–1,170 km off) |
| **W-ISL-02** | (unnamed) | 9.251°S, 8.716°E | **325,806** [320,681–329,907] | 125,794 | 73 / 299,099 | ~120,000 sq mi (gazetteer) | +4.8% | 555 × 748 km | 2,472 km | 1,092 km, 230° | **−1,081** / −153 | −1,074 / −296 | no (v3's counter-limb, SW of the plume) |
| **W-ISL-05** | **Mon Alar** | 2.637°N, 12.902°E | **881,594** [871,682–888,134] | 340,385 | 192 / 796,154 | ~307,000 sq mi (R45-3) | +10.9% | 957 × 1,546 km | 4,685 km | 1,485 km, 357° | +1,054 / −1,047 | +1,098 / −1,098 | no (~1,050–1,100 km off) |

**Findings, from the plates `stageH_art_findings.png` and the overview:**

- **F-1 — W-ISL-03 and 04 are one island on the art.** They are one 8-connected component at both B < 160 and B < 180. The
  two lobes are joined by a neck about 112 km wide at 2.02°S. The 64-km raster split the body into two 11-cell
  components, which R45-3 recorded as "two distinct drawn bodies 345 km apart … one stamp used twice". The author's
  "W-ISL-04 and 03 are the same" therefore reads literally (ADQ-139).

- **F-2 — two coasts are clipped by the edges of insets pasted into the world art. They are not drawn coasts.**
  - W-ISL-02's south coast is dead straight along 10.722°S for 325 km (41 art px) and has no coast stroke. This is the
    Arisca-Ulthwain inset's north edge (the AU refit sheet's top edge is at 10.70°S). The AU partition draws only ocean
    beyond it.
  - W-ISL-06's east coast is dead straight along 17.600°E for 249 km (31 px) and has no stroke. This is the LP inset's
    edge. The LP refit sheet's own west edge is at 17.289°E, and LP's partition v17c draws ocean on 17.29–17.60°E there.
  - These two cuts are assembly artifacts, not geography (ADQ-140).

- **F-3 — Titha's north lobe is joined across a faint line.** The lobe is 191,063 km², 18% of Titha. A 1-px pale line
  (blue 130–180) runs from the west inlet (13.5°E, 2.9°S) to the east notch (14.3°E, 2.45°S), across the join.
  - Identical faint arcs run inside the main body where brush blobs overlap. The line therefore reads as a remnant of
    overlapping brush strokes, not water.
  - At 1 km (landness ≥ 0.5) the lobe is attached.
  - Either reading changes Titha's area by 18% (ADQ-141).

- **F-4 — the author's red dot.** On the R16 annotated map the red dot's centroid, measured from its 1,791 red pixels,
  is 5.210°S, 13.174°E. R16-4's registration gave "≈ 4.7°S, 13.5°E", an approximate reading; a correction of that
  record is the integrator's to propose. The dot sits at 0.52 of the island's N–S extent (lobe included), beside the
  "hotspot island" label. R45-5 later put the peak in the "southern center" (ADQ-142).

- **F-5 — the track geometry.**
  - Only W-ISL-06 sits on the principal limb: +730 km along, cross-track 157–224 km.
  - W-ISL-02 is farhold_track v3's counter-limb, 1,074–1,081 km to the SW. Under the stationary-plume reading of R45-2
    that is *upstream* of the plume.
  - W-ISL-03/04 and Mon Alar lie about 1,050–1,170 km off the line.
  - farhold_track v3 predates W-ISL-05 and W-ISL-06 (R45-3 entered them later). It recorded 03/04's cross-track
    (768 / 798 km) at the rejection iteration, about a fit they had dragged. About a fixed circle the figures are
    980–1,260 km.
  - So "age by position on the track" (R85-1) ranks only W-ISL-06 geometrically (ADQ-143).
  - Context: the oldest end of the LP limb carries LP-ISL-010, a mountain-stamped "mid mountain island" (R101-3). This
    is consistent with R45-2's caveat (size against age only −0.364): age-decay must not be applied rigidly.

- **F-6 — areas: the art is larger than the stitch by 5–36%.**
  - The world-only islands came from `_world_land_red8` directly (64-km cells), which loses coast cells on small
    bodies. This is the opposite of the continent sheets' ANY-rule inflation.
  - The R45 sq-mi figures are the stitch's cell areas: Titha's 237 cells = 377,879 sq mi.
  - Per R45-6, area should be quoted from an area-preserving measure, which here is the art at its own pixel. This is a
    §3b canon item (see §7).

- **F-7 — the annotated map's two red lines through the group are naming-region boundaries (R16-4), not geology.**

---

## 2. The native sheets (ADQ-77 a: 1.0 km/px)

### 2.1 The projection

| option | metric over the frames | what it costs in code | verdict |
|---|---|---|---|
| **A. Local equirectangular.** Rows uniform in latitude (Δlat = 1 km / 183.4703 km per degree = 0.0054505°); columns uniform in longitude with Δlon = 1 km at the frame's centre latitude. | N-S step exactly 1 km. E-W step cos φ / cos φc: 0.9868–1.0039 km on Titha, 0.18–1.32% anisotropy per body, 1.85% on the group frame. Cell areas are exact per cell. | **Nothing new.** It is the ten sheets' own affine path (`NativeTransform`): kernel mode 0, the stitch's exact inverse, and every adapter producer unchanged (k12, below). | **Recommended** |
| B. Oblique azimuthal-equidistant, centred on the body | Radial scale exact; tangential c / sin c − 1 = 0.02–0.22% per body, 0.58% on the group frame. | A new frame kind in the adapter: `geom_grid` / `geom_rows` / `latlon` / `area`, a new **kernel mode 2** in the numba kernels (`l3_drainage_integrity_v4._step_m`) and a new inverse in the stitch. Nine producers read the adapter. The Polnaria azeq path is south-pole-centred only (lat = r/ppd − 90), so it cannot be reused for an oblique centre. | Rejected: no measurable gain at 2.6°N–9.3°S. |
| C. Oblique Lambert azimuthal equal-area | Area exact; distances within ~0.5%. | Same as B. | Rejected, for the same reason. |

**Why A.** All five bodies lie within 11° of the equator. Here the equirectangular frame's only defect is a ≤ 1.85%
E-W/N-S step difference, and the E4 per-cell frame already handles that exactly. The driver's isotropic resample
(`ISO_MIN` = 1.25) never triggers. An azimuthal frame would buy 1–2% of isotropy at the price of a new geometry path
through every producer.

### 2.2 The frames (100 km margins on the art bbox; H and W rounded up to multiples of 16)

| frame | H × W | cells | φc | lat_n … lat_s | lon_w … lon_e | E-W step km |
|---|---|---|---|---|---|---|
| W-ISL-01 Titha | 2016 × 1312 | 2.64 M | −5.07° | 0.392 … −10.597 | 9.450 … 16.629 | 0.9868–1.0039 |
| W-ISL-05 Mon Alar | 1152 × 1744 | 2.01 M | +2.96° | 6.093 … −0.186 | 7.958 … 17.476 | 0.9957–1.0013 |
| W-ISL-02 | 752 × 944 | 0.71 M | −9.23° | −7.195 … −11.294 | 6.018 … 11.230 | 0.9935–1.0051 |
| W-ISL-03/04 | 816 × 576 | 0.47 M | −2.06° | 0.128 … −4.319 | 6.859 … 10.001 | 0.9978–1.0006 |
| W-ISL-06 | 560 × 496 | 0.28 M | −3.14° | −1.626 … −4.678 | 15.472 … 18.180 | 0.9982–1.0011 |
| **sum, option (a)** | | **6.11 M** | | | | |
| **GROUP, option (b)** | **3200 × 2224** | **7.12 M** | −2.59° | 6.093 … −11.349 | 6.024 … 18.158 | 0.9815–1.0000 |

**The frames overlap.** Titha's frame holds part of W-ISL-06 and W-ISL-02. Mon Alar's frame touches Titha's north. Under
option (a), each frame masks the other bodies' land as "foreign" (grey on the plates) and the stitch needs an ownership
rule. Option (b) has neither problem (ADQ-148).

**The margins.**
- 100 km holds the feather (≤ 8 km), Titha's NW reef and the volcanic shelf and slope.
- It also leaves 75–100 km of room for an ADQ-140 (b) completion beyond the two clips.
- At 2.0 km/px the frames would be 1/4 the cells; that is not proposed, because ADQ-77 is ruled.

### 2.3 The sheet-geometry adapter: a design note, not a code change

**The finding.** The existing **affine path of `cearoi_s12_sheet_geom_v1` already serves an island frame unchanged**
through a *synthetic* transform record:

```
source_shape = reduced_shape = [H, W]; reflect False; rotation_deg 0; crop_yxyx [0, H, 0, W]
scaled_shape = [H·Δlat/Δlat_w, W·Δlon/Δlon_w]   (floats; Δlat_w = 168.75/481, Δlon_w = 360/1024)
offset_yx    = [(84.375 − lat_n)/Δlat_w, lon_w/Δlon_w];  world_shape [481, 1024]
```

`k12_frame_adapter_check.py` builds the record for all six frames and checks `NativeTransform`:
- latitude matches the frame definition to 1.4 × 10⁻¹⁴°, longitude exactly;
- the Jacobian is diagonal;
- `step_km` gives exactly 1.000 km N-S and cos φ / cos φc E-W;
- `cell_area_km2` is the product of the two steps.

So `AffineSheet`'s arithmetic (`geom_grid`, `geom_rows`, `kernel_params` mode 0, `latlon`, `area_km2`) needs no new
formula. The proposed extension is a **new file** `cearoi_s12_sheet_geom_v2.py`, leaving v1 untouched:

1. **`LatLonSheet(AffineSheet)`.** It is built from a frame record
   `rf1/world_island_frames_<date>_v1/<slug>/frame.json`, holding lat_n, lon_w, Δlat, Δlon, H, W and the synthetic
   `candidate_transform`. It overrides only `__init__` (the record's path instead of `REFIT/<slug>/…`). `kind` stays
   `"affine"`.
2. **`sheet_geom(slug)`.** Slugs `w_isl_01_titha`, `w_isl_05_mon_alar`, `w_isl_02`, `w_isl_03`, `w_isl_06` (or
   `farhold_group` under option b) map to `LatLonSheet`. Polnaria stays `AzeqSheet`; the ten sheets stay `AffineSheet`.
3. **The null proof.** v2 equals v1 bit-exactly on the eleven sheets, because the dispatch is unchanged for them. Each
   island frame needs a fixture showing `latlon` and `step_at` against the frame formula, which k12 is a prototype of.
4. **Things outside the adapter that the rollout chain assumes**, which Stage H must supply or switch:
   - **Per-slug inputs:** a partition v17 (the 1-km outline → Stage G); Stage C's `--ranges` / `--ruled` / `--atlas` /
     `--regions` / `--island-contract` (the island layouts enter as regions and range entries, §4); the `SHEET_TAG`
     map in Stage C (e.g. `W1`…`W6`); the chain's `case "$slug"` table.
   - **The small-cell knife-edge.** The driver's case triggers when the sheet's *mean* step is below `SC_STEP_KM` = 1 km.
     Titha's centre step is 0.99994 km. Either keep the island slugs off `SMALL_CELL_SHEETS` (the flag absent means v30
     behaviour), or set Δlon so that the land-mean E-W step is ≥ 1.000 km. Either way it should be stated, not left to
     float rounding.
   - **R96 "island coasts" in Stage F (`--cliff-island 0.20`).** On an island sheet the island is the sheet's largest
     body, so a "not the mainland" rule would skip it. Stage H should pass the cliff arcs explicitly (the authored south
     tip of Titha, plus the 20% proposals), the same way the R23-3 aux arcs are passed, or Stage F must treat every body
     on these slugs as an island.
   - **Glacial scope (Stage E, ADQ-83 a).** This reads the L8 SWE. Titha's 6,500 m summit is far above any tropical
     snowline (ADQ-150 b).

### 2.4 One frame per body, or one Farhold frame (ADQ-148)

- (a), per body, is the architecture's text.
- (b), one group frame, is 7.12 M cells, about 16% more than (a)'s 6.11 M. It gives one Stage G–F chain, continuous
  ocean margins between the islands, no foreign-land masking, and one sheet in the stitch's loop.
- Under (b) each body keeps its own id, seeds, table and plate (the plates are crops).
- Compute is small either way: about 7 Mpx against LP's 62 Mpx, so Stage D runs in tens of minutes.

---

## 3. The coastline treatment

**The 1-km starting outline.**
- The art's blue channel becomes a continuous landness, (233 − B) / 147, which is 0 for ocean and 1 for the fill. It is
  sampled bilinearly at the frame's cells and land is taken at landness ≥ 0.5, the mid-stroke.
- The resulting 1-km areas are 1.4–3.5% under the 8-km B < 180 counts: the stroke is half-counted.
- To preserve the 8-km area exactly, the threshold would be 0.36. That is a one-number choice for the integrator.
  Proposed: keep 0.5 (the stroke is the line, not land) and report both.

**Stage G (R86-1, the 2× feather).** Proposed for all five bodies, with seeds from `cearoi_seeds_v1` keyed by the island
slug (the producer's own scheme):
- `l3_shoreline_feather_v4`, which equals v3 where there are no lakes;
- A_rms 4.03 km, A_peak 8.06 km, λmax 80 km;
- an octave floor of 4 px, which is 4 km on these frames;
- the area gate at ±0.5%.

The core already holds thin water and land:
- Titha's narrow NW inlet (the V at 13.5°E, 2.9°S) survives.
- The W-ISL-03/04 neck is 112 km wide, so it is not thin; nothing needs holding there.
- Titha's authored south-tip cliff arc is held, like an R23-3 aux arc.
- The two clipped coasts are held or replaced according to ADQ-140.

Alternatives for ADQ-149: 1× (A_rms 2.0 km), and the 2 px floor that feather v2 rejected because it read as a sawtooth.

**Cliffs: R96, 20% of every island coast, with R106-4 graded portions.**
- Proposed arcs are measured on the 1-km contour (8-connected, km per step) and placed on headlands, weighted toward the
  wet east side (L8 pass-2 P is highest on the E quadrant of all five; these are the trade-wind coasts).
- Arcs of 50–250 km get 5% graded patches; arcs of 250 km or more get 10%; arcs under 50 km stay as built.
- After the feather, the coastline lengthens and the shares are re-measured.

| body | coast km | cliff arcs (km) | share | graded patches |
|---|---|---|---|---|
| Titha | 5,655 | **397 authored (the south tip)** + 161 + 253 + 281 + 45 on the east plateau coast | 20.1% | 106 km |
| Mon Alar | 4,685 | 184, 157, 160, 252, 96, 104 | 20.3% | 64 km |
| W-ISL-02 | 2,472 | 126, 92, 55, 39, 100, 97 (the clip excluded) | 20.6% | 27 km |
| W-ISL-03/04 | 1,773 | 52, 73, 32, 86, 59, 68 | 20.9% | 19 km |
| W-ISL-06 | 1,117 | 102, 53, 77 (the clip excluded) | 20.8% | 13 km |

**Cliff heights:**
- Titha's south tip is "sheer cliffs on the plateau", so the drop is the plateau edge, about 450–650 m. That exceeds
  R23-3's 100–300 m; it is authored.
- Everything else is proposed at R23-3's 100–300 m, unless ADQ-145 (b) allows the old shields Nā Pali / Molokai-scale
  walls (~900 m).
- **§2a material flag:** sheer basalt walls of 500–900 m and cirque walls of 30–60° are material-limited quantities.
  Should illiriac rock strength (constants: 1.10× the gravity-only limit) change what stands?

---

## 4. The interior layouts

### 4.0 Earth analogues (in-repo ETOPO 2022 30″; NOAA NCEI doi:10.25921/fd45-gt74)

Measured by `k07_earth_analogues.py` on the main island:

| analogue | stage | age (literature) | area km² | max m (ETOPO / published) | mean m | uncut surface* | incision p90 / max* | coast cliffs ≥ 100 m / ≥ 300 m** | mean slope | Stage A @1 km: valley spacing, drainage density, HI |
|---|---|---|---|---|---|---|---|---|---|---|
| Hawaii Big Island | young, active shields | < 0.5 Ma (0.43 Ma oldest subaerial, Clague & Dalrymple 1987) | 10,452 | 4,113 / 4,207 | 1,191 | 0.938 | 18 / 563 m | 40.5% / 4.4% | 5.1° | 8.16 km, 0.061, 0.347 |
| Réunion | older shield (Piton des Neiges extinct ~20 ka; emerged ~2 Ma) | ~2–3 Ma | 2,580 | 2,903 / 3,069 | 853 | 0.632 | 564 / 1,288 m | 38.4% / 1.5% | 9.9° | 9.63 km, 0.052, 0.423 |
| Kauai | old eroded shield | 5.1 Ma | 1,463 | 1,484 / 1,598 | 384 | 0.545 | 358 / 809 m | 24.5% / 12.9% | 6.4° | 10.66 km, 0.047, 0.370 |
| Iceland | volcanic plateau (glacial) | 0–16 Ma | 103,636 | 1,982 / 2,110 | 497 | 0.577 | 172 / 1,034 m | 34.2% / 10.6% | 4.5° | 5.56 km, 0.090, 0.277; plateau share (slope < 2°, z ≥ 300 m) 0.274 |
| Ethiopian window | flood-basalt traps + rift | ~30 Ma traps | 248,639 (window) | 4,288 | 1,852 | 0.493 | 267 / 1,182 m | — | 4.1° | 4.99 km, 0.100, 0.362; plateau share 0.412 |

\* Grey closing with a 6 km disc: incision = closing − z; "uncut" = land ≥ 200 m with incision < 30 m. A plane is
invariant under closing, so the regional slope is not counted.
\** A coast cell with a rise of ≥ 100 m (≥ 300 m) within one 30″ cell, about 0.9 km.

**The age decay, scaled to Titha.** Hawaiian summits against age, with peaks as published:

| island | age | summit | ratio to the young peak | × 6,500 m |
|---|---|---|---|---|
| Hawaii | 0.4 Ma | 4,207 m | 1.0 | — |
| Maui | ~1.3 Ma | 3,055 m | 0.73 | ~4,700 m |
| Molokai | ~1.8 Ma | 1,512 m | 0.36 | — |
| Oahu | ~2.6 Ma | 1,220 m | 0.29 | ~1,890 m |
| Kauai | 5.1 Ma | 1,598 m | 0.38 | ~2,470 m |

- Subsidence is about 2.2–2.6 mm/yr near the plume (the Hilo tide gauge; drowned terraces at 1.9–2.4 mm/yr).
- Réunion's extinct Piton des Neiges (3,069 m) stands *above* the active Fournaise (2,632 m). A recently extinct shield
  keeps its height; erosion and subsidence take millions of years.
- The bands below sit inside this envelope and under R100-3's 3,000 m line.

**Scale.** These bodies are 6–100× the Earth analogues. Titha is about 100× the Big Island and about 10× Iceland. On
Earth, only oceanic plateaus reach that size: the Kerguelen Plateau is about 1.25 M km² (some sources ~2 M km²) and
mostly submerged.

**The physical reading proposed:**
- Each Farhold body is an **emergent plume-built plateau**: flood basalts carry the area.
- One or more **shields** stand on it and carry the relief. The age stage acts on the shields and on the plateau's
  dissection, not on the island's size.
- This is why Titha's authored "500 m plateau" (R45-5) is physically natural, and why the older bodies are drawn as
  broad planèze-and-canyon shields rather than Hawaiian-size cones.

### 4.1 W-ISL-01 Titha (authored R45-5 / R15-5) — plate `stageH_W-ISL-01_titha_layout.png`

| zone | km² | share | proposed band | basis |
|---|---|---|---|---|
| shield, young flanks (radius 90 km) | 25,420 | 2.4% | toe ~950–1,100 m → **summit 6,500 m** (the R15-5 datum, exact) | Mean flank 3.5°; 5–6° near the summit; a toe break at ~1,000 m ("rises sharply above moderate hills"). Mauna Loa's ring slopes are 6–7° (0–10 km), 4.6–5.7° (10–20 km) and 2.3–3.7° (20–30 km). |
| summit caldera (6 km) | 29 | 0.0% | rim 6,350–6,500 m, floor 100–200 m below | Moderately active, so a live summit and not a deep eroded caldera (R45-5 impl 6). Moku'āweoweo is ~5 × 3 km and ~180 m deep. |
| moderate hills on the plateau (an irregular ring to ~230 km) | 144,197 | 13.8% | 650–1,100 m (500 m + 150–600 m), local relief 150–400 m | R45-5 impl 3 (the R19 variance on the 500 m base). A ≥ 150 m margin reads as hill country at 1 km (R105/R106-1). |
| plateau, the 500 m base | 303,383 | 29.1% | 450–650 m (500 m ± 3% R23-1, ± 100 m R19); valleys 50–150 m deep | R45-5 impl 1 |
| plateau edge easing into the plains (~85 km) | 94,255 | 9.1% | 500 → 150 m, a dissected graded escarpment | R45-5 "eases into broad plains"; R106-2 |
| broad plains, tropical jungle (N / W) | 282,842 | 27.2% | 0–180 m (derivation 11: 90 + 240(1 − e^(−D/450))) | R45-5 impl 5 |
| north lobe: plains with a low central rise | 191,063 | 18.4% | 0–300 m, rise to ~350 m | if it is part of Titha (ADQ-141) |
| **total** (1-km pre-feather) | **1,041,190** | | Implied mean ≈ 430 m (an estimate from band midpoints) | |

**Placement:**
- **Summit (proposed):** 7.656°S, 13.579°E, the centroid of the main body's southern half ("Peak sits in the southern
  center").
- **Alternatives:** the R16 red dot (5.21°S, 13.17°E), or the main-body centroid (6.23°S, 13.28°E). See ADQ-142.
- **Plateau boundary:** a polyline 3.70°S 15.55°E → 4.5/14.3 → 5.1/13.2 → 5.8/12.5 → 6.6/12.2 → 7.6/12.15 → 8.4/12.35 →
  9.4°S 12.55°E. The plateau lies to its SE; the N/W plains lie beyond the graded edge.

**Coast:**
- **South tip (authored):** sheer cliffs (the 397 km arc), with two graded patches of ~20 km (R106-4).
- **East coast:** the plateau meets the sea; four proposed cliff arcs make up R96's 20%.
- **North / west:** beaches.
- **Black sand** is a material and render attribute, not terrain (for L10+ and the renderer).
- **Fringing reef** along about 657 km of the NW bay shore (the embayment between the north lobe and the main body's NW
  coast, 2.2–4.25°S, 11.0–13.75°E). It is bathymetry: a reef flat 0–2 m deep, 0.5–3 km wide. It goes to the marine
  annex and Stage I as a feature record.

**Drainage:**
- 20 shallow young radial gullies on the shield, and 13 radial plateau rivers from the shield toe.
- The N/W rivers cross the graded edge into the plains and meander to the coast.
- The S rivers end as waterfalls or hanging valleys at the cliffs, except at the graded patches, where they become
  graded canyons.
- 9 plains rivers run from the plateau edge, and 6 rivers drain the north lobe.

**Implementation:**
- Stage C family 18 (volcanic, K × 0.5) for the shield, with `op_cone` as its prior.
- The plateau and hills as regions (the R100 regions-file format, kinds "raised plateau" / "hill and valley").
- The plains as now.

**Wet side (L8 pass 2, mm/yr):** N 3,910, E 4,111, S 3,523, W 3,258.

### 4.2 W-ISL-06 — older shield, Réunion stage (nearest on the principal limb) — `stageH_W-ISL-06_layout.png`

| zone | km² | share | band |
|---|---|---|---|
| central eroded high (3.487°S, 16.780°E; r ≈ 32 km) | 3,076 | 4.6% | **summit 2,400–2,800 m** (0.37–0.43 of Titha; under R100-3's 3,000 m line) |
| 2 cirque amphitheatres (19 × 16, 19 × 17 km), on the wet E side | 487 | 0.7% | floors 400–900 m below the rims; walls 30–60° (the Réunion cirques; ETOPO incision max 1,288 m) |
| planèze, the uncut original shield surface | 39,819 | 60.0% | 150 m at the coast → ~1,700 m near the high, sloping 0.5–2° outward. Target: Réunion 0.632, capped at R100-3's 60%. |
| canyon country (10 primary + 14 secondary canyons) | 20,509 | 30.9% | 700–1,100 m deep near the high, 150–300 m at the mouths; the wet E side deeper |
| valley-mouth plains | 2,473 | 3.7% | 0–80 m |

Coast 1,117 km; cliffs 233 km (20.8%). The 249 km clipped east coast is excluded (ADQ-140). Wet side: E 4,649 mm/yr.

### 4.3 W-ISL-03/04 — two old shields joined by an isthmus, Kauai–Oahu stage — `stageH_W-ISL-03_layout.png`

| zone | km² | share | band |
|---|---|---|---|
| two central eroded highs: N (1.079°S, 8.706°E), S (3.052°S, 8.280°E) | 5,144 | 4.3% | **summits 1,500–1,900 m each** (0.23–0.29 of Titha; seeded difference between the two) |
| 2 cirques (15 × 14, 18 × 14 km) | 358 | 0.3% | floors 400–900 m below the rims |
| planèze | 65,286 | 54.5% | 150 → ~1,150 m (target: Kauai 0.545) |
| canyon country (16 primary + 24 secondary) | 38,808 | 32.4% | 500–900 m deep near the highs, 100–250 m at the mouths |
| valley-mouth plains | 3,961 | 3.3% | 0–80 m |
| isthmus plain (the saddle between the two shields; neck 112 km at 2.02°S) | 6,228 | 5.2% | 0–150 m (Maui's isthmus between West Maui and Haleakalā) |

Coast 1,773 km; cliffs 370 km (20.9%). Part of the straight, *stroked* east coast of the neck (8.94°E, ~170 km) carries a
cliff arc; that coast is drawn, not clipped.

### 4.4 W-ISL-02 — old eroded shield, Kauai stage (counter-limb) — `stageH_W-ISL-02_layout.png`

| zone | km² | share | band |
|---|---|---|---|
| central eroded high (9.427°S, 9.129°E; r ≈ 45 km) | 5,923 | 1.9% | **summit 1,900–2,300 m** (0.29–0.35 of Titha; Kauai's 0.38 is the upper envelope) |
| 3 cirques (19 × 15, 22 × 15, 26 × 20 km) | 895 | 0.3% | floors 400–900 m below the rims |
| planèze | 174,435 | 54.5% | 150 → ~1,400 m (Kauai 0.545) |
| canyon country (14 primary radial canyons of 217–408 km + 41 secondary) | 127,457 | 39.8% | 600–1,000 m deep near the high, 150–300 m at the mouths |
| valley-mouth plains | 11,356 | 3.5% | 0–80 m |

Coast 2,472 km; cliffs 510 km (20.6%). The 325 km clipped south coast is excluded (ADQ-140). The drawn bay between the
two northern lobes (8.2°E, 8.3°S) is a canyon mouth. Wet side: E 3,962 mm/yr; the drier S and W at ~2,820.

### 4.5 W-ISL-05 Mon Alar — an eroded volcanic plateau (the oldest) — `stageH_W-ISL-05_mon_alar_layout.png`

| zone | km² | share | band |
|---|---|---|---|
| 3 central volcanoes along the long axis (2.04°N 10.92°E; 2.56°N 12.52°E; 3.13°N 14.40°E; r ≈ 55 km) | 28,795 | 3.3% | **2,200–2,700 m** eroded summits (Iceland's central volcanoes; the Simien shield on the Ethiopian traps) |
| high plateau, the trap surface | 258,088 | 29.7% | **1,300–1,900 m** (R100-3's 2,000 m class; plateau max ≤ 2,000 m) |
| stepped benches | 217,335 | 25.0% | 600–1,300 m, 2–4 steps of 100–300 m (trap scarps; R99's caprock structure) |
| plateau margin: escarpment + gorges | 329,738 | 37.9% | 150–600 m; 7 major gorges 500–1,200 m deep (ETOPO Ethiopia incision max 1,182 m; Blue Nile ~1,500 m) |
| coastal / embayment lowlands | 35,384 | 4.1% | 0–150 m |
| **plateau cover (high + benches + massifs)** | | **58%** | inside R100-3's 30–60% |

- **Gorge mouths** at the 7 most embayed coast points, the drawn notches: 2.17°N 16.10°E; 5.39/13.95; 1.16/8.54;
  0.71/15.28; 5.42/15.02; 4.52/12.89; 0.45/13.89.
- **Band shapes:** the bands follow distance inland, perturbed by smooth noise and pulled inland along the gorges
  (escarpment re-entrants); thresholds are solved for the shares.
- **Dissection:** tropical (2.6°N, 4,400 mm/yr), so fluvial, not glacial. Iceland supplies the form and the Ethiopian
  traps the dissection.
- **Implied mean** ≈ 940 m (an estimate). Coast 4,685 km; cliffs 953 km (20.3%).

### 4.6 The island contract on these bodies (proposed reading for ADQ-146)

- R100-3 itself lists "Titha and the authored volcanic islands" as keeping their controls, shown separately with their
  effect on the percentages. R85-1's recipe is the authored control for all six ids.
- **Proposed:** the five bodies are **authored-recipe exceptions**.
  - Titha's 500 m plateau is authored.
  - Mon Alar's plateau is held inside the contract's numbers (max ≤ 2,000 m; cover 58%).
  - On the old shields, the planèze (54.5–60%) reads as the contract's "surviving plateau / remnant" share.
  - Their central highs are R85-1's "central eroded high": true volcanic summits, not the contract's "seeded hills".
- **Feature categories (proposed):** Titha busy (authored), Mon Alar busy, W-ISL-02 medium, W-ISL-03/04 medium,
  W-ISL-06 medium.
  - Effect on the inventory's 10/40/50 (386 eligible): it is computed without them; listed separately they would add
    1 busy and 3 medium.
- **R104-7 (22.5% kept plain)** does not apply: its own rule never picks authored exceptions.

---

## 5. Habitability read-out (§2b)

- **Titha — a tropical lowland-and-highland island at 5°S.**
  - The N/W plains (about 46% with the lobe, 0–180 m, ~3,300–3,900 mm/yr) are hot, wet jungle: habitable, fertile on
    volcanic soils, malarial-type lowland.
  - The 500 m plateau and the hills (650–1,100 m) are roughly 3–7 °C cooler (Earth lapse rate) and are where people
    would choose to live.
  - The NW bay, reef-sheltered, is the natural harbour and fishery.
  - The south tip, with sheer 450–650 m cliffs, has no landings.
  - The volcano is a hazard: lava, ash and lahars. A 6,500 m summit at 5°S stands well above the freezing level and
    would carry ice; Stage E's snowline rule decides (ADQ-150 b).
  - **Movable:** the north-lobe reading (18% of the land), the plateau boundary (how much is lowland jungle and how much
    is cool plateau), and the summit's position.
- **Mon Alar — an equatorial highland plateau.** At 1,300–1,900 m it is 8–12 °C cooler than the coast: an
  Ethiopian-highland climate, the most comfortable large land in the group. The gorges (500–1,200 m deep) are barriers
  to travel; the embayment lowlands are hot and wet. **Movable:** the plateau height class (2,000 m) and the reading
  (ADQ-147).
- **The old shields** (W-ISL-02, 03/04, 06).
  - The planèzes are broad, gently sloping uplands with weathered-basalt soils: good farmland.
  - The windward E sides are very wet and deeply cut; the leeward W and S are drier (W-ISL-02 S/W ~2,800 mm/yr).
  - Canyons and sea cliffs limit landings to the valley-mouth plains.
  - **Movable:** the age stage of each body (ADQ-143/144).
- **§2c:** nothing here drifts toward arid or inhospitable. The proposed highlands add temperate-feeling ground in the
  tropics, which is positive drift: noted, not "fixed".

---

## 6. Proposed author questions, ADQ-139 … ADQ-150 (for the integrator to file)

**ADQ-139 — W-ISL-03 / W-ISL-04 (R45-3's open confirm).** At the art's own pixel they are **one connected island**, the
lobes joined by a ~112 km neck at 2.02°S; the 64-km raster split it.
- **(a) — recommended.** One island, id W-ISL-03, with W-ISL-04 kept as the id of its southern lobe so the gazetteer
  ids stay stable (R100-3). This is what the art shows, and the author's "are the same" reads literally.
- **(b)** Two islands: cut a strait at the neck. This contradicts the art.
- **(c)** Keep the record as a "pair".

**ADQ-140 — the two clipped coasts.** W-ISL-02's south coast (10.72°S, 325 km) and W-ISL-06's east coast (17.60°E,
249 km) are straight, stroke-less edges of the AU and LP insets in the world art. Neither detail sheet draws the island
there.
- **(a)** Keep each line as the coast's position and read it as a giant flank-collapse headwall: a cliffed coast with
  R106-4 graded patches (Wailau, Molokai: a 40 km amphitheatre on a 61 km island). No land is invented. The cliffs grow
  by 325 / 249 km, putting W-ISL-02 at ~34% and W-ISL-06 at ~43% cliffed unless the other arcs shrink.
- **(b) — recommended.** Complete each coast in the island's own pen character, where the drawn coasts converge toward
  closure (≤ ~100 km beyond the cut, roughly +5–12% area), shown on a plate for the author's confirmation. W-ISL-06's
  completion lies inside the LP frame's blank ocean margin (17.29–17.6°E+); under R5-4 world-only land on blank ocean
  survives.
- **(c)** Round each coast off inside the cut (−2–4% area).
- **(d)** The author redraws the two coasts.
- **Reason for (b):** the cut is an assembly artifact, and the drawn shape plainly continues. The completion is offered
  as a plate, never applied silently. Inventing land is not licence (§3), so this is the author's word.

**ADQ-141 — Titha's north lobe** (191,063 km², 18% of Titha), joined across a faint 1-px line.
- **(a) — recommended.** Part of Titha. The line is a brush-overlap remnant, and identical remnants lie inside the main
  body.
- **(b)** A separate island across a narrow strait (1–5 km) along the line, with its own id and name.

**ADQ-142 — Titha's summit position.** R45-5 says "the southern center"; the R16 red dot sits at 0.52 of the N–S extent.
- **(a) — recommended.** 7.66°S, 13.58°E, the centroid of the main body's southern half; ~460 km NNW of the southern tip
  (9.98°S, ~14.6°E).
- **(b)** The red dot, 5.21°S, 13.17°E.
- **(c)** The main-body centroid, 6.23°S, 13.28°E.

**ADQ-143 — the age order** ("by position on the track", R85-1). Only W-ISL-06 lies on the principal limb.
- **(a) — recommended.** Age by great-circle distance from Titha: Titha active < W-ISL-06 (763 km, older shield) <
  W-ISL-03/04 (1,078) ≈ W-ISL-02 (1,092; old eroded shields) < Mon Alar (1,485; the oldest, an eroded plateau). This
  is the plume-spread reading: the plume reaches ~1,000 km sideways, as the Réunion plume feeds the Central Indian Ridge
  ~1,000 km away along the Rodrigues Ridge (10–7 Ma; Morgan 1978).
- **(b)** Strict along-track ages (R45-2's narrow stationary plume): only W-ISL-06 and Mon Alar are "older". W-ISL-02
  (−1,081 km) and W-ISL-03/04 (−134 km) would be upstream, so not this plume's track: an earlier pulse or unrelated
  volcanoes.
- **(c)** The author assigns.
- Recorded caveat: an age order here is a geological inference, not a measurement (R45-2).

**ADQ-144 — heights and forms by age** (bands in §4).
- **(a) — recommended.** As proposed:
  - Titha's shield radius 90 km (mean flank 3.5°).
  - W-ISL-06 summit 2,400–2,800 m (Réunion stage).
  - W-ISL-02 summit 1,900–2,300 m (Kauai stage).
  - W-ISL-03/04 summits 1,500–1,900 m each.
  - Mon Alar: plateau 1,300–1,900 m with central volcanoes at 2,200–2,700 m.
  - Planèze shares are those of the ETOPO analogue (Kauai 0.545; Réunion capped at 0.60).
- **(b)** Titha's shield "very broad": radius 140 km (mean 2.3°; Olympus-Mons-like aspect).
- **(c)** Scale every older summit up or down by a factor the author names.

**ADQ-145 — cliffs.**
- **(a) — recommended.**
  - R96's 20% on every world island, placed on the windward (E) headlands.
  - Titha's authored south tip (397 km), plus four east-coast plateau arcs.
  - Heights: the plateau edge (450–650 m) on Titha's south tip, R23-3's 100–300 m elsewhere.
  - R106-4 graded patches.
- **(b)** As (a), but the old shields' windward cliffs at Nā Pali / Molokai scale (500–900 m).
- **§2a:** do illiriac rock strengths change basalt cliff stability at these heights?

**ADQ-146 — the island contract (R100-3) and R104-7 on the world islands.**
- **(a) — recommended.** Authored-recipe exceptions (R85-1), as in §4.6.
  - Mon Alar's plateau is held inside the contract's numbers; the old shields' planèze is the contract's surviving
    plateau share.
  - Categories: Titha busy (authored), Mon Alar busy, the other three medium.
  - R104-7 is not applied.
- **(b)** Apply the contract in full: a 2,000 m plateau class, 30–60% plateau blocks, seeded hills. This conflicts with
  R85-1's shields.
- **(c)** Make one of the five (W-ISL-06) a "lower-detail" R104-7 island.

**ADQ-147 — what kind of plateau Mon Alar is.**
- **(a) — recommended.** An extinct plume-built trap plateau: stepped benches, three eroded central volcanoes, and deep
  fluvial gorges in the equatorial rain. Its oldest age and its distance from the vent fit this.
- **(b)** An Iceland-type plateau astride a spreading ridge, with an active rift zone. This needs the B4 Median Ridge /
  B8 Ceyaran Transform geometry, which is not built; canon puts B8 at the equator.
- **(c)** A low emergent oceanic plateau of the Kerguelen type: mostly ≤ 1,000 m with a few volcanic highs.

**ADQ-148 — the frames.**
- **(a)** One frame per body (the architecture's text; 6.11 M cells; overlapping frames that mask foreign land).
- **(b) — recommended.** One Farhold group frame, 3200 × 2224 = 7.12 M cells: one chain, continuous margins, no
  ownership overlaps, still per-body ids, plates and tables.
- Both use the local equirectangular projection at 1.0 km/px (§2.1). The adapter extension is §2.3.

**ADQ-149 — the Stage G feather on the world islands.**
- **(a) — recommended.** R86-1's 2×: A_rms 4.03 km, A_peak 8.06 km, λmax 80 km, octave floor 4 px (4 km); seeds keyed
  by the island slug; landness 0.5 for the starting outline.
- **(b)** 1× (A_rms 2.0 km), because the island outlines are single smooth brush shapes.
- **(c)** 2× with the start outline at landness 0.36, which preserves the 8-km area exactly.

**ADQ-150 — reefs and the summit.**
- **Reef:**
  - **(a) — recommended.** The authored fringing reef only: Titha's NW bay, ~657 km of shore.
  - **(a′)** Fringing reefs on the old shields' leeward (W) coasts too, as old tropical volcanic islands usually carry.
- **Summit:**
  - **(b) — recommended.** Titha's 6,500 m summit at 5°S follows ADQ-83 (a)'s snowline rule in Stage E: summit ice and
    small cirques if the L8 SWE says so.
  - **(b′)** Exclude Titha's cone: an active, hot summit.

---

## 7. Canon comparison (§3b), to be filed before anything is adopted

| figure | old value (source) | new (this measure) | Δ | what it moves |
|---|---|---|---|---|
| Titha area | ~378,000 sq mi = 237 stitch cells (R45-5) | 408,109 sq mi (1,056,997 km²; art at 8 km) | +8.0% | the gazetteer; L8 island totals; the canon land area (small) |
| Mon Alar area | ~307,000 sq mi = 192 cells (R45-3) | 340,385 sq mi | +10.9% | as above |
| W-ISL-06 area | ~20,800 sq mi = 13 cells (R45-3) | 26,455 sq mi | +27.2% | as above |
| W-ISL-03 + 04 | 2 × ~18,000 sq mi; 22 cells = 35,237 sq mi | 47,951 sq mi, one island | +33% / +36% | the pair record (ADQ-139) |
| W-ISL-02 area | ~120,000 sq mi (gazetteer); 73 cells = 115,483 sq mi | 125,794 sq mi | +4.8% / +8.9% | as above |
| L8 world islands (Titha P 3,718 mm/yr, Q 26,369 m³/s, …) | `l8_world_islands_20260923_v1` (stitch heights: the plains formula + one 6,500 m cell) | invalid once Stage H heights exist | — | re-route on the native sheets (architecture §H) |
| Island elevations on the world grid | the plains formula, 90–330 m, + the 6,500 m datum cell | implied means ≈ 430 m (Titha) and ≈ 940 m (Mon Alar), by estimate | — | pass-3 orographic precipitation on these islands |

Drift: areas up, highlands added, so the drift is toward habitable. Inform only (§2c). The area change is about
+92,000 sq mi, ≈ 0.06% of world land (155.13 M sq mi, R45-6).

## 8. What Stage I (stitch v2) will need from Stage H

1. **Per body (or the group frame):**
   - the final surface (heights v17 → integrity) and partition v17 on the native frame;
   - the **frame record** (the synthetic `candidate_transform.json`), so the stitch inverse-maps world cells exactly as
     for the ten sheets — no new sampling code (§2.3);
   - the PROVENANCE and the registry entries.
2. **Ownership codes** per body (replacing the stitch's 254), with the area-preserving land rule (R45-6 / ADQ-29). Quote
   the art-based areas.
3. **The Titha datum rule for the 64-km grid.** A metric-window mean puts ~2,000–3,000 m on the summit cell, not 6,500 m.
   - The datum lives exactly on the native sheet.
   - The world grid carries it as a **feature record** (R45-5 impl: "carried as a feature record on the world grid"),
     and the "Titha-datum recheck" gate is redefined accordingly. Stitch v1 wrote 6,500 m into the high cell.
4. **The answers to ADQ-139/140/141**, which change ids, outlines and areas. W-ISL-06's completion (if chosen) enters
   the LP frame's footprint, so Stage I needs the precedence rule there (R5-3 / R5-4: the LP sheet's blank margin
   against world-only land).
5. **Marine handoffs:** the NW bay reef as a bathymetry feature record; narrow volcanic shelves and steep slopes around
   the islands (bed v7's 120 km shelf model does not fit them); the island bases on the Farhold swell.
6. **L8 routing on the native sheets.** Mouths and discharges per island for the connectivity ledger; this retires
   `c1_l8_world_islands_v1`.
7. **The gates already in the architecture:** protections bit-exact; ceiling zero exceedance (8,424 m); area ±0.5% after
   the feather; outlet-connected 1.0; band relief per family against the Stage A volcanic rows at 1.0 km (Big Island /
   Réunion / Kauai / Iceland); R96 share ±2 pts; the R106-4 graded shares; the summit datum exact.

## 9. Implementation sketch, after the author corrects the plates (not started)

1. **`c1_world_island_frames_v1`** (new): the frame records for option (a) or (b), and the 1-km starting outline as the
   island's first partition (classes: land / ocean, plus the held features).
2. **Stage G:** `l3_shoreline_feather_v4` on the island slugs, through the adapter v2 (§2.3).
3. **`l3_island_sheet_v1`** (the architecture's name): writes the corrected layout as Stage C inputs.
   - The shields: volcanic range entries, family 18 young for Titha's shield; an "old volcanic" setting for the others.
   - `op_cone` priors and caldera.
   - Regions for Titha's plateau, hills and graded edge, and Mon Alar's benches and margin.
   - The canyon seeds as erodibility / uplift structure.
   - The explicit cliff arcs and graded patches.
   - The reef record.
4. **The rollout chain v4 per slug.** A new case entry; island slugs off the small-cell list.
5. **Cost:** about 7 M cells in total. Stage D runs in minutes to tens of minutes, the whole chain in about an hour per
   frame (tracked, one at a time).

**Sources (web, 2026-10-01):**
- [USGS PP 1350 (via mantleplumes.org Pacific ages)](https://www.mantleplumes.org/WebDocuments/PacificSeamountAges.pdf)
- [Watts 1989 / Hawaiian subsidence](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/JB094iB08p10473)
- [Kerguelen Plateau (Geoscience Australia)](https://www.ga.gov.au/scientific-topics/energy/province-sedimentary-basin-geology/petroleum/offshore-southern-australia/kerguelen-plateau)
- [Piton des Neiges](https://en.wikipedia.org/wiki/Piton_des_Neiges)
- [Piton de la Fournaise](https://en.wikipedia.org/wiki/Piton_de_la_Fournaise)
- [Geography of Iceland](https://en.wikipedia.org/wiki/Geography_of_Iceland)
- [Waimea Canyon State Park](https://en.wikipedia.org/wiki/Waimea_Canyon_State_Park)
- [Wailau landslide (USGS)](https://www.usgs.gov/publications/proximal-part-giant-submarine-wailau-landslide-molokai-hawaii)
- [Shield slopes (SDSU)](https://volcanoes.sdsu.edu/shieldvolc_page.html)
- [Ethiopian traps (Springer)](https://link.springer.com/chapter/10.1007/978-94-015-7805-9_3)
- [Bredow 2017 / the Rodrigues Ridge](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1002/2017GC006875)
