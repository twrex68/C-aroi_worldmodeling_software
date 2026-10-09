# Stage I — the assembly (stitch v2): a PROPOSAL with working prototypes

**Agent N, S12, 2026-10-01.** Scratch only. Nothing is tracked, no generation was written under `rf1/`, and no project
file was edited. The plates are in `Review/overlays and ai output/S12_stitch_v2/` (the folder was created for this, as
instructed). The scripts, arrays and numbers are in `<scratchpad>/agent_N/`, and `NOTES.md` there logs every number
and command. **This is a proposal. The author decides everything authored (§4, batch ADQ-164…174), and nothing here
ratifies anything.**

## 0. The findings that change the plan

1. **The polar rules are ALREADY in the eleven candidates.** v13 multiplied every height by the R8-1 / R15-4 taper
   (Polnaria ×0.80), and Stage C v4+ multiplies every range ceiling by the same factor. Measured on all eleven sheets,
   ceiling ÷ taper gives back the v13 envelopes exactly, and no range cell sits more than 1 m above its ceiling.
   Polnaria's top is 3,336.88 m, which is exactly 0.80 × 4,171.1 m. The audit (Polnaria row, l.1073) and handoff 26b
   (l.999) say "the 20% is applied at the stitch, not here". **Applying it again would compound to 0.64** (R8-1: "the
   two would compound"). **Proposed: the stitch applies nothing and verifies (ADQ-164).**
2. **No two sheets draw the same ground anywhere.** Measured at the native resolution on every pair whose frames
   overlap, the shared land is 0 km². The closest approach between two sources' land is 34 km (LP and W-ISL-06).
   - The frames do overlap: 46,518 world cells are fully covered by two or more frames. That overlap is always one
     sheet's *blank ocean* over a neighbour's land.
   - So ownership is unique by construction, and the "feathered blend" never fires. It stays in as a guard with a
     gate (ADQ-173).
   - Precedence reduces to one rule: **a source's sea never deletes another source's land** (R5-4's "silence is not a
     deletion", R10-3, R107-2).
3. **The land total closes.** The stitched native measure is **155.2888 M sq mi = 28.9635%**. R108-2's canon is
   155.292, so the difference is −0.0021%. All of it is the Farhold group's rolled surface (0.9382) against its
   Stage H outline (0.941). Nothing is double-counted, because nothing overlaps.
4. **Four clip seams.** These are straight coasts where a sheet's own frame edge cuts land, and neither the world art
   nor the overlapping sheet continues it. They total 464 km:
   - Arisca-Ulthwain's top edge: 130.5 km and 75.9 km;
   - LP's bottom edge: 115.3 km;
   - Karas Guran's left edge: 142.0 km.

   These are the same artifact class as R107-2's two Farhold coasts (ADQ-169).
5. **The world frame cuts Kal Torith.** Its tip reaches 85.10°N, so 3,795 km² of drawn land lies north of +84.375°.
   R6-4 calls that latitude band ocean "for now" (ADQ-168).
6. **R6-3's world-wins cells.** There are 603 cells (≤ 0.167 M sq mi) where the world art shows land and Polnaria
   draws sea. All of them fringe Polnaria's own body, and the biggest is a 68,769 km² bay at 83.2°S 252°E. R6-3 says
   they are land, while R10-3, R44-5 and R108-2 say the drawn sheet is the truth (ADQ-167).
7. **Bed v7 cannot be joined as it is.** It is a 65 km bed built on stitch v1's dilated mask:
   - at 2 km it calls 1.2–10.6% of the window sea pixels "land";
   - its coastal depths run from positive to more than 500 m within 6 km of the 2 km coast.

   So the bathymetry has to be re-derived on stitch v2's coast (ADQ-170).
8. **A negative-drift flag (§2c) for the author.** The S12 surfaces put **4.09% of land above 10,000 ft** (canon v3:
   1.21%). The mean rises 1,849 → 2,058 ft, the median falls 1,054 → 868 ft, and land below 500 ft falls 33.2% → 26.3%.
   The stitch does not cause any of this; it reproduces the native sheets exactly. This is the first world-level
   measure of the S12 rebuild (§3.6).

---

## 1. Survey (§3a): the prior work, the rulings and the state

### 1.1 Prior work, analysed (what / when / use / conflict)

| item | what it is and its method | when / chain | proposed use | conflict |
|---|---|---|---|---|
| `scripts/c1_world_stitch_v1.py` → `rf1/world_stitch_20260921_v1` | Per world cell: the inverse affine (azeq for Polnaria) into each sheet. It takes the mean of the native land in a window of ±0.5 × the N-S cell size on both axes, and the cell is land if ANY native land is present. Ownership goes **first-come in a fixed order**, and a second claim is counted as a "conflict" and skipped. The world-only islands come from `_world_land_red8` with the plains formula, and Titha's high cell is forced to 6,500. The ledger has the lake levels, the ports, Minith and the Riftlands. | S9, 2026-09-21; R40-2; heights v14/v15, partitions v3/v4 | **Method reference only** (re-pointed, not rerun): the inverse sampling, the ANY mask (R45-6 a) and the ledger's shape carry over. | Its E-W window uses the N-S size (the physics-mask script notes the dilution). Its per-cell Python loops are slow. Its world-only islands are now all in the Farhold group. It forces 6,500 m into the *mean* field. Its gates were conflicts 0, holes 0, 159,547 land cells and 655 fringe cells left ocean. |
| `scripts/c1_physics_mask_v1.py` → `rf1/physics_mask_20260922_v1` | Area-weighted dry / lake / ocean fractions from the native rf1 masks (rx per latitude). Polnaria and the world islands go in BINARY. South cap 0.99022, north cap 0. | S10, 2026-09-22; audit F10 (D03 / D04) | **Adopt the method as the physics mask v2** (ADQ-29's option (c) field beside the ANY mask). The v2 prototype bins *forward* (exact areas) and resolves Polnaria and Farhold by fraction too. | Its own open item: "the off-grid cap's ELEVATION pattern is still not consumed". v2 carries the cap's area, mean 452 m and max 3,337 m. |
| `rf1/bathymetry_20260922_v7` (bed v7; manifest "SELECTED", R56-1 visual pass) | 481×1024 structural bed: shelf, slope, rise, abyssal, the three canon trenches, the Farhold swell, the Sea Walls, and the Minith passage contract (`passage_contracts_applied.json`: -11.09, 60.2; sill 500 m; 60 km). | S10, 2026-09-22; built on stitch v1 (provenance c8c00b9f…) | **Mine its recipe and parameters** for bed v8 on stitch v2's coast. Keep the contract file as is. | Its land mask is v1's (dilated). At 2 km its coast does not match the S12 coasts (§3.2). |
| `rf1/polnaria_world_20260919_v3` | Polnaria on the world frame with the R6-3 union and the R10-2 fill. | S6–S8 | A record only. The v2 prototype samples the native S12 Polnaria directly. | Its `final_land` includes the R6-3 cells, which the native S12 partition does not (ADQ-167). |
| `rf1/c1/_world_land_red8.npy` | The world art thresholded at 481×1024 (65 km). | S5 | The R5-4 / R6-3 checks only. | Its resolution is 65 km, so it has nothing to say at 2 km (§3.4). |
| `scripts/cearoi_s12_sheet_geom_v2.py` | The S12 geometry adapter: AffineSheet / AzeqSheet / LatLonSheet (Farhold). | S12, 2026-10-01 (Agent K) | **Adopt.** The prototype's forward map reproduces it (dlat ≤ 1.3e-10°, area ≤ 1.1e-9 relative). An inverse (lat/lon → native) is the one method it lacks. | — |
| `scripts/cearoi_render_v1.py` | The house hypso ramp, hillshade and DEPTH ramp. | R38-2 | **Adopt** for the plates. The prototype adds the true per-row E-W spacing to the hillshade. | — |
| `rf1/land_area_canon_20261001_v1` (`c1_land_area_canon_v1`) | The R108-2 native per-cell land measure. | 2026-10-01 | The **gate target** (155.292 M sq mi). | It sums the sheets independently, which is exact *because* nothing overlaps (§0.2). |

### 1.2 The rules that govern assembly (verbatim, with the file)

- **R5-4** (`AUTHOR_RULINGS_2026-09-18_R5.md`):
  - "The continent sheets govern the shape of every coastline they draw. Where both drawings show the same landmass,
    the detail sheet's coast is canon and the world outline yields."
  - "A landmass drawn on the world map over blank ocean on the detail sheet survives. New islands on empty ocean win."
  - "Detail-sheet precedence therefore applies to **contested** coast, never to **uncontested** world-only land."
- **R6** (`AUTHOR_RULINGS_2026-09-18_R6.md`):
  - R6-1: "Then reduce elevation by 20%, Polnaria only, for ice-cap erosion." and "The ice cap itself must emerge from
    the later layers."
  - R6-2: "Nothing beyond 84.375°S is discarded; it is off-grid, not absent."
  - R6-3: "Where Polnaria's map shows water and the world map shows land, the world map wins. Those cells are land."
  - R6-4: "Everything poleward of +84.375° is ocean, for now."
- **R8-1** (`AUTHOR_RULINGS_2026-09-18_R8.md`):
  - "flatten_pct(lat) = clip( 15 * (lat - 55) / (84.9 - 55), 0, 15 ) for northern land"
  - "Polnaria does not also take the progressive decay; the two would compound."
- **R10** (`AUTHOR_RULINGS_2026-09-18_R10.md`):
  - R10-2, for the polar world-wins cells: "fill with derivation 11's plains formula,
    90 + 240(1 − e^(−D2coast/450 km))".
  - R10-3: "where Polnaria's detail map changes its own coastline, the detail map wins. Where it collides with another
    landmass, identify which." and "Measured: there are no collisions."
- **R15** (`AUTHOR_RULINGS_2026-09-19_R15.md`):
  - R15-3, Minith: "Fixed as an open maritime connection … 40 miles wide at its narrowest, broadening to nearly 200
    miles at each mouth. It deepens eastward into the Kunis".
  - R15-4: "peak flattening decays from 15 % at 75°S to 0 at 60°S (same form as R8's northern rule). Polnaria keeps its
    separate uniform 20 % (R6-1)".
  - R15-5: "The authored 6,500 m island peak is a hotspot volcano."
- **R42-1** (`AUTHOR_RULINGS_2026-09-21_R42.md`):
  - The throat: "a section of the channel 100km long … narrow the channel to 60 km of passable water by ship, the
    shoulder banks are an average of 2m-10m depth, the throat drops to ~500m".
  - "the drawn surface strait (~325 km at the narrowest) is artistic width; the authored passage is this throat
    contract."
- **ADQ-29 / R45-6** (`AUTHOR_DECISION_QUEUE.md` l.51; `AUTHOR_RULINGS_2026-09-21_R45.md`): option (a). "The land mask
  keeps its generous coastline (the ANY rule); area is quoted from the area-preserving measurement whenever area is
  quoted." The other options were (b) a majority rule and (c) "a separate fractional land-area field beside the mask".
- **R44-4 / R44-5** (`AUTHOR_RULINGS_2026-09-21_R44.md`):
  - "mainland 141.48 + islands of the ten sheets 8.46 + Polnaria 4.33 + world-only islands 0.86 = 155.13 M sq mi =
    28.9%".
  - ADQ-28 (a): "the drawn Polnaria sheet is the truth".
- **R108-2** (`AUTHOR_RULINGS_2026-10-01_R108.md`): "the native per-cell measure … gives 155.29 M sq mi = 28.96% of the
  planet", with lakes 3.42 and Farhold 0.941.
- **R107-2** (`AUTHOR_RULINGS_2026-10-01_R107.md`): "At the stitch the world island takes precedence on its own body
  where the completion enters an inset sheet's blank ocean (R5-4)."
- **R107-7**: "no sea cliff higher than 1,100 m" (a world constant, already applied per sheet by R108-1).
- **R107-10**: one Farhold group frame.
- **R109** (`AUTHOR_RULINGS_2026-10-01_R109.md`): "Reefs are realized as bathymetry in the marine stage; Stage H carries
  them as a feature record." Rule A is "coldest-season sea surface is ≥ 18 °C", plus the river-mouth exclusion.
  R109-1 makes Titha's V a bay with a narrow inlet.
- **R40-2** (`AUTHOR_RULINGS_2026-09-21_R40.md`): the Sil craters "Eterna −3630 m / 8 km, Noxa −2500 / 6, Inferma
  −2260 / 5, Arctinis −2180 / 4".
- **R50-3 / R51-5** (`AUTHOR_RULINGS_2026-09-22_R51.md`): "a tiled pyramid at 259.4 px/deg (93,368 x 43,766 equivalent,
  ~707 m/px) … physics stays on the coarse plane and is downscaled; a 32,768 x 15,360 (~2 km/px) intermediate is
  produced for flat overlays and the globe."
- **R104** (`AUTHOR_RULINGS_2026-09-27_R104.md` l.125): "that's fine wait until stich", with "No per-sheet 8k render is
  made: the full-resolution renders come with the world map after the stitch (S11 §4, ADQ-57)."

### 1.3 ADQ-57: its current state

`AUTHOR_DECISION_QUEUE.md` l.86 has it **open**, with three parts:

- (a) the size, 32,768×15,360 (~2 km/px), as the "~30k" map;
- (b) the style: the house palette, or one of `ChatGPT/map_style_synthesis_20260923/` ("Living Atlas", "Sculpted Copper
  & Teal", "Prismatic Survey");
- (c) the continent image set: 11 LAEA images at 4–6K, the world at 8192, and 4 showcase regions.

R51-5 already *accepted* 32,768×15,360 as the intermediate. R82 notes that "ADQ-57a (32,768 × 15,360) still awaits a
word". The S11 handoff §4 holds the content list: rivers by L8 class, lakes, and labels from the gazetteer and the
marine registry. It also gives the memory note: "Tile the composite".

### 1.4 The bathymetry state

The manifest's "SELECTED bathymetry" is **bed v7** (`rf1/bathymetry_20260922_v7`):
- ocean mean 3,834 m and deepest −12,000 m, both held exactly;
- the R56-1 visual pass;
- built on stitch v1's 481×1024 mask.

No bed exists on the S12 coasts. **Stitch v1 was land-only (ocean 0), and so is the v2 prototype.** v2 carries the sea
fractions and the ledger, and §2.7 and ADQ-170 propose how the bed joins.

### 1.5 Where the sheets overlap, and how v1 resolved it

- **Frames.** 14 pairs of frames overlap: 50,486 world cells touched, 46,518 fully covered by two or more. They are all
  in water for at least one of the two sheets (s01, s04).
- **v1's resolution.** v1 resolved overlap by **first-come order with a conflict counter**, and found 0 conflicts. It
  did not resolve it by an area-preserving owner. The area-preserving step lived only in physics mask v1, which
  *summed* the sheets' fractions.
- **v2's measurement.** At the native resolution (s02), every pair shares **0 km² of land**. What overlaps is one
  sheet's land against another sheet's *in-frame sea*:
  - Polnaria's azeq disc covers the south of Alturasia, Arisca-Ulthwain, Ela Tarëm and Karas Guran (2.4 / 2.7 / 2.6 /
    0.18 M km² of their land falls on Polnaria's sea);
  - Kal Ushar's frame covers Kal Torith and Maris land;
  - Kethara's frame covers Karas Guran's north;
  - the LP and Arisca-Ulthwain frames overlap in a 0.34° strip (-11.05 to -10.71) at the Minith junction;
  - the Farhold frame overlaps both LP and AU.

  These are blank oceans, not contested drawings.

---

## 2. Design

### 2.1 The output grids

**(i) The physics grid: 481 × 1024**, the existing world frame (`world_latlon`, row 0 at +84.375°, 64.4 × 64.5 km).
- **Sampling: forward area-binning.** Every native cell centre of every source is mapped exactly to lat/lon and given
  its true spherical area. It is then accumulated into the world cell that contains it (prototype `s01_bin65.py`). This
  is the "area-weighted mean of the native land cells in the metrically matched footprint" made exact: the footprint is
  every native cell whose centre falls in the world cell.
- **Fractions.** Each source's fractions are taken against the native area it binned into the cell where its frame
  covers the whole cell. Elsewhere they are taken against the cell's analytic area, because a frame edge cuts the cell
  and the uncovered part is ocean. This removes the ±4% centre-binning granularity: the interior frame-cover ratio was
  p1 0.958 / p99 1.038, and f_land then has max 1.019 in 1 cell.
- **Layers:**
  - `elev_mean`: the area-weighted land mean, with lake surfaces included (the R44 convention);
  - `elev_dry_mean`;
  - `zmax` (the **summit layer**) and `zmin` (the **floor layer**);
  - `f_dry`, `f_lake`, `f_land`, `f_sea`: the area-preserving fields, which are ADQ-29 (c) beside the mask;
  - `land_any`: the geometry mask, R45-6 (a) kept;
  - `land_major`: for comparison only;
  - `owner`;
  - plus a **caps record**: south, Polnaria, 3,310,668 km² of land (fraction 0.99024), mean 452 m, max 3,337 m; north,
    Kal Torith, 3,795 km², pending ADQ-168.

**(ii) The map raster: 32,768 × 15,360** (R51-5; ADQ-57a to confirm). Its pixels are square in degrees,
0.010986328° = 2.016 km N-S, and it covers ±84.375°.
- **Sampling: inverse map plus a footprint-matched anti-alias** (`n_fine.py`). Each fine cell centre goes into each
  source's native frame.
  - The source is low-passed by a Gaussian whose variance matches the fine cell's footprint in native pixels, taken from
    the inverse Jacobian, per 256-row latitude band. Where the native cell is the coarser one, there is no filter.
  - The filtered L, z·L, lake and 1 are then bilinear-sampled. This gives f_land = F(L)/F(1) and z = F(zL)/F(L).
  - This handles both regimes. Maris is 0.14–0.64 km, so about 14 native cells fall in one fine cell. Arisca-Ulthwain is
    2.4 km and LP 2.25 km, both coarser than the 2.016 km raster, so forward binning alone would leave holes there.
- **Summit / floor layers:** the max / min of native land z inside the footprint box.
- **Land on the map** = f_land ≥ 0.5. f_land itself is kept.
- **Storage:** row tiles (512 rows) or 2,048² tiles, never the whole raster in memory (S11 §4).
- **Later:** the tiled pyramid at 259.4 px/deg (R51-5) is the same sampler at a finer D. It is deferred.

**Each grid is built from the native sheets, never from the other grid.** A consistency gate ties them (§3.2):
- the windows give |f_land| p99 ≤ 0.016 and |z| p50 ≤ 1.04 m, p95 ≤ 13.2 m against the 65 km cells;
- the full raster, 8×8 block-averaged against the exact 1/8 overview, gives |f_land| p99 0.012 and |z| p50 0.82 m, p95 20.4 m (§3.3).

**The datums.** Titha's 6,500 m and the Sil floors stay *exact in the summit / floor layers*. The mean fields stay
honest:
- Titha's 65 km cell mean is 4,716 m;
- Eterna's 65 km cell mean is −359 m, with its floor at −3,630 m.

Every datum is also a **feature record** in the ledger (lat, lon, value, source cell). v1 instead *wrote* 6,500 into
the mean cell, and ADQ-172 asks which behaviour to keep. Heights v15's craters are in the LP candidate:
- −3,630.0 (Eterna);
- −2,498.5 (canon Noxa −2,500; 1.5 m shallow, the integrity pass's 3 m pit-fill);
- −2,260.0 (Inferma);
- −2,180.0 (Arctinis).

### 2.2 Overlaps between sheets: precedence, blend and the seam measure

**Rules, in order:**
1. **A source's land is never removed by another source's sea or frame** (R5-4, R10-3, R107-2). Inside the Farhold
   frame, the `foreign` cells cast no vote.
2. **Where two sources both draw land** — none do today — the blend is
   z = Σ f_s z_s / Σ f_s, weighted by land fraction, with owner = argmax f_s. At 2 km this feathers over the width of
   the overlap itself. A distance feather (ADQ-173) applies only if a future partition ever makes two lands touch.
3. **World-art land with no source land:**
   - standalone components survive under R5-4 (0 today);
   - fringe components are registration fringe and stay ocean, as in v1 (253 components, 913 cells);
   - Polnaria's R6-3 cells wait on ADQ-167.

**The seam measures:**
- owner-boundary land pairs at 2 km, with their |Δz| distribution against the same-owner 4-neighbour |Δz| reference;
- the clip seams: land of the owner beside a pixel outside the owner's frame, given as native length;
- the 65↔2 km consistency gate;
- the off-grid cuts at ±84.375.

### 2.3 The polar rules, applied once

They are **already applied once**, upstream (§0.1, s05), so the stitch **applies no factor** and gates instead:
- range cells must be ≤ ceiling (0 exceedances);
- ceiling ÷ taper must equal the v13 envelope;
- a profile plate per release.

If the author rules that the stitch should apply a factor anyway (ADQ-164 b or c), it is one multiplicative layer at
the stitch. It needs no sheet re-run, but it would no longer reproduce the native sheets. Three properties are
structural:
- Polnaria never takes the progressive decay (R8-1);
- the south cap keeps its native data (R6-2);
- north of +84.375 the grid has no rows.

### 2.4 The world-only islands

The Farhold group (F81) is a source like the sheets, with its frame and its `foreign` mask. **All six of v1's standalone
islands are now in it**, and v2 finds 0 standalone world-only components outside it.

Two measured notes go to the next Stage H refresh (ADQ-174):
- the group's `foreign` mask misses 60,885 km² of LP land and 11,721 km² of AU land inside its frame;
- R107-2's completions do enter the inset sheets' blank ocean (Farhold land in AU's frame: 9,825 km²; in LP's frame:
  21,415 km²). They survive under rule 1.

### 2.5 The connectivity ledger v2 (topology as data, the v1 rule)

The prototype is `s09_ledger.json`. It carries:
- **46 lake bodies**, each with:
  - its area;
  - its level, with a measured spread of 0.000 m (R12 holds);
  - its sea contact, 0 cells on every body (I5);
  - its centroid and name;
- **ports from the L8 stage B re-route.** v1's ports came from the S9 drainage graphs and are stale;
- **the Minith contract**, carried verbatim from bed v7's file, with the 2 km drawn gap along 60.2°E (397.1 km). R42-1
  is the passage, and L4 consumes the contract;
- **Titha's V-inlet bay** (R109-1): sea at the native resolution and at 2 km, and connected to the main sea at both;
- **the Sil craters and the Riftlands**: 1,906,644 km² of land below 0 m, an interior depression, NOT ocean (R16-2);
- **LP's fjord water**: 103,620 km²;
- **the 65 km sea pockets.** The ANY mask encloses 201 pockets (1.39 M km²; the largest is 333,269 km² at 67°N 265.6°E,
  on Kethara). The majority mask encloses 33. The fraction field keeps all water connected (1 component). Each pocket
  needs a passage record for L4 (ADQ-171);
- **the clip seams, the off-grid caps and the Farhold `foreign` gap.**

### 2.6 The gates (any red = refused, generation set aside)

| gate | rule | prototype |
|---|---|---|
| coverage holes | every land cell has a height | **0** |
| ownership conflicts | land from ≥ 2 sources | **0** (65 km), **0 px** (four 2 km windows and the full 2 km raster) |
| Titha's summit | summit layer = 6,500.0 exactly at the R107-4 site | **6,500.0** at -7.672, 13.585 (native); 65 km cell (262, 38) |
| Sil floors | floor layer = canon (±3 m) | **−3,630 / −2,498.5 / −2,260 / −2,180** |
| R5-4 / R10 / R107-2 precedence | no source land lost; standalone world-only = source; fringe left ocean | 0 lost; 0 standalone; 913 fringe cells |
| R6-3 | per ADQ-167 | 603 cells reported, not applied |
| seam steps | owner-boundary land pairs, their |Δz| p99 ≤ the same-owner p99 | **0 pairs** in the windows and the full raster (no seam exists) |
| clip seams | listed with native lengths (record or fix per ADQ-169) | 4 seams, 463.7 km |
| land total | vs R108-2 155.292 M sq mi, ±0.05% | **155.2888 (−0.0021%)** |
| polar rules | range z ≤ ceiling; ceiling ÷ taper = envelope | **0 / exact on 11 sheets** |
| 2 km ↔ coarse consistency | |f_land| p99 ≤ 0.02; |z| p95 ≤ 15 m vs 65 km and ≤ 25 m vs 16 km (proposed from the measurements) | W1–W4 vs 65 km: 0.016 / 13.2 m max; full raster vs 1/8: 0.012 / 20.4 m |
| lakes | one level, 0 sea contact | 46 / 46 |
| provenance | PROVENANCE.json per generation (R73-1) | (prototype: n/a) |

### 2.7 How the bathymetry joins (proposed, ADQ-170)

The stitch stays **land plus fractions plus ledger** and draws no bathymetry. The marine stage re-derives **bed v8 on
stitch v2's coast**:
- bed v7's recipe and parameters: shelf break 140 m at 120 km, exponent 1.7, slope to 3,200 m over 160 km, rise 520 km,
  abyssal 4,250 m;
- the canon trenches (R45-1), the Farhold swell, the Sea Walls and the Minith contract;
- distance to the coast measured at the 2 km raster, so the shelf follows the S12 coasts, and the far field at 8–16 km;
- the R109 reefs as bathymetry;
- held to the ocean mean of 3,834 m and the deepest point of −12,000 m.

The map composes land and bed. Until bed v8 exists, the map uses a flat house sea, and bed v7 appears only as context
(as on these plates).

---

## 3. Prototype results

### 3.1 The 65 km physics grid, in full (`s04_stitch65.py` → `stitch65_v2proto.npz`)

**Land by source**, in M sq mi (native, lakes included):

| source | land | note |
|---|---:|---|
| Alturasia | 17.2532 | |
| Arisca-Ulthwain | 23.2281 | |
| Ela Tarëm | 19.7457 | |
| Kal Torith | 3.5429 | 3,795 km² of it north of +84.375° |
| Kal Ushar | 7.4602 | |
| Karas Guran | 22.3695 | |
| Kethara | 15.4517 | |
| LP | 37.1527 | |
| Maris | 1.6804 | |
| Sironia | 2.1479 | |
| Polnaria | 4.3182 | 3.311 M km² of it off-grid south |
| Farhold group | 0.9382 | |
| **total** | **155.2888 = 28.9635%** | dry 151.834; lakes and channels 3.455 |

**Masks:**
- **ANY mask:** 157,615 cells and 166.32 M sq mi on-grid. v1 had 159,547 cells, so 376 gained and 2,308 lost. The
  losses are the S12 feather and the corrected E-W window.
- **Majority mask:** 145,526 cells, 153.78 M sq mi.

**Heights:**
- **v2 − v1 on the shared land cells:** p50 −10.6 m, p10 −132.9, p90 +448.5. The area-weighted land mean is 628.8 m.
- **Extremes:** `elev_mean` runs from −676.8 (the Riftlands) to 7,676.4 m. `zmax` reaches 8,424.0 (Kethara), and
  `zmin` −3,630.

**Plate:** the overview (§3.4) shows this grid's content at 16 km.

### 3.2 The 2 km windows (`s06_windows.py`; plates `stitch_v2_proto_W{1..4}_*_{relief,seams}.png`)

| window | size (px) | s | land from 2+ sources | owner-boundary pairs | clip seams | vs 65 km: |f| p99, |z| p50 / p95 | bed v7 "land" on v2 sea |
|---|---|---:|---:|---:|---|---|---:|
| W1 Minith (LP / AU) | 3187×1821 | 8.8 | 0 | 0 | AU top, both runs | 0.016, 0.75 / 13.2 m | 10.6% |
| W2 Farhold / LP / AU | 1548×1867 | 5.4 | 0 | 0 | — | 0.012, 1.04 / 9.7 m | 5.0% |
| W3 Polnaria rim / KG | 5189×2674 | 30.5 | 0 | 0 | KG left | 0.001, 0.29 / 1.43 m | 1.2% |
| W4 north, Kal Torith | 5827×1855 | 45.9 | 0 | 0 | the world frame at 84.375 | 0.006, 0.51 / 8.8 m | 4.5% |

- **Same-owner 4-neighbour |Δz|**, p50 / p90 / p99 in m (the texture reference): W1 4.7 / 48.8 / 262.7; W2 16.7 /
  115.3 / 292.8; W3 1.1 / 9.0 / 32.0; W4 7.3 / 127.0 / 492.3.
- **W2 summit layer:** 6,500.0 (Titha).
- **Bed v7 at the 2 km coasts** (coastal sea pixels within 6 km): the depth p50 is −96 / −13 / −78 / −85 m, i.e. the
  bed sits above sea level. In W2, 19.0% of those pixels are deeper than 500 m.
- **What the plates show:** the clip seams in red, the frame edges dashed in each owner's colour, the overlap zones
  shaded, and the land in two or more frames (contested blank ocean) in yellow.

**A bug the plates caught, now fixed:** scipy's `map_coordinates(mode='constant')` returns cval without interpolating
for points less than 0. The first in-frame fine row therefore came out empty, and the Arisca-Ulthwain top-edge clip was
invisible. The sampler now uses `mode='nearest'`, and every window was rerun.

### 3.3 The full 2 km raster (`s08_full2km.py`; scratch memmaps, 10.6 GB)

**I measured the cost first.** Tile 0 (rows 0–511, the busiest polar band, five sources) took 40.8 s with peak RSS
around 6 GB. That projected about 30 min, so I ran the whole raster.

**The run:**
- 30 tiles of 512 × 32,768 px, 1,374 s in total (22.9 min, 28–76 s per tile). One process; free memory never fell
  below about 40 GB.
- 10.6 GB of float32 / uint8 memmaps in scratch.
- Sampling seconds by source: KG 129, KE 121, AL 98, SI 77, KT 75, PO 56, ET 51, LP 50, MA 36, AU 34, KU 28, FH 12.
  The rest of the time goes to the inverse maps and the I/O.

**Land:**
- 148,891,015 px of land (majority).
- On-grid land: **398,881,523 km² by fraction** and 398,881,846 by majority. The exact native binning gives
  398,881,594 km², so the differences are −71 km² (−1.8e-7) and +252 km².
- Lakes: 8,948,327 km² against 8,948,343 exact.
- With the caps, **155.2888 M sq mi**.

**Gates:**
- **Land from two or more sources: 0 px.**
- **Owner-boundary land pairs: 0**, including the joins across tiles.
- **Clip seams found:** Arisca-Ulthwain 104 px (-10.706°, 36.75–45.72°E), LP 58 px (-11.047°, 99.61–100.23°E) and
  Karas Guran 108 px (-64.20…-63.45°, 220.74–221.17°E). These are the same four as at the native resolution.
- **Against the exact 1/8 overview** (8×8 blocks):
  - |f_land| p50 0.000 and p99 0.0118. Among coastal cells the p99 is 0.187, which is the 16 km reference's own
    centre-binning granularity.
  - |z| p50 0.82 m, p95 20.4 m and p99 51.3 m (cells with f > 0.2).
- **zmax 8,424.0 m** (Kethara) and **zmin −3,630.0 m** (Eterna). The datums survive the full raster.

**Datum plate** `stitch_v2_proto_datum_layers.png` (from the full raster):

| datum | native | 2 km mean | 2 km floor / summit layer | 65 km mean | 65 km floor / summit |
|---|---:|---:|---:|---:|---:|
| Eterna | −3,630 | −3,450 | −3,630 | −359 | −3,630 |
| Noxa | −2,498.5 | −2,366 | −2,498 | −117 | −2,498 |
| Inferma | −2,260 | −2,172 | −2,260 | −473 | −2,260 |
| Arctinis | −2,180 | −1,964 | −2,180 | −289 | −2,180 |
| Titha | 6,500 | 6,422 | 6,500 | 4,716 | 6,500 |

The plate also shows that straight-line channel patterns are visible on the Riftlands floor. That is the LP candidate's
own surface, which I saw but did not investigate.

### 3.4 The whole world at 1/8 (`stitch_v2_proto_world_overview_1of8.png`, 4096×1920)

The overview is forward-binned (exact at 16 km). It shows:
- the owner-coloured coasts and the dashed sheet frames;
- the R6-3 cells, hatched magenta along Polnaria;
- markers for the clip seams, Titha, Eterna, Minith and Kal Torith's off-grid tip;
- bed v7 as context.

Binning cost 48 s.

### 3.5 The polar rules (`s05_polar.py`; plate `stitch_v2_proto_polar_profiles.png`)

The profiles show each sheet's 1° band maximum against a nominal 5,000 m crest under the rule, together with
Polnaria's ceiling and what a second ×0.80 would do. Numbers are in §0.1 and NOTES §1.

Other plates:
- `stitch_v2_proto_R6-3_polnaria_coast.png`: Polnaria at 2 km against the world-art outline and the R6-3 cells, at
  the 68,769 km² bay.
- `stitch_v2_proto_clip_seams_2km.png`: the four clip seams at 2 km, from the full raster.

### 3.6 The canon comparison (§3b) and the habitability read-out (§2b / 2c)

| figure | canon (source) | stitch v2 (native, area-weighted) | Δ |
|---|---|---|---|
| land | 155.292 M sq mi / 28.96% (R108-2) | 155.2888 / 28.9635% | −0.002% |
| land, the 65 km ANY mask | v1 167.766 (31.29%) | 166.32 on-grid | the mask is geometry; areas come from the fractions (R45-6) |
| lakes (incl. channels) | 3.42 (R108-2); canon_final 2.62 | 3.455 | +1% on R108-2 (channels counted) |
| land mean | 1,849 ft (canon_final/02 l.41, v3 build) | **2,058 ft (627 m)** | +11% |
| land median | 1,054 ft | **868 ft (264.5 m)** | −18% |
| below 500 ft | 33.2% | **26.3%** | −6.9 pt |
| above 10,000 ft | 1.21% | **4.09%** | ×3.4 |
| highest ground | 27,641 ft | 27,638 ft (8,424.0 m, Kethara) | = (the ceiling) |
| land below sea level | (Riftlands, R16-2) | 0.48% (1.91 M km²) | — |
| south cap land fraction | 0.99022 (physics mask v1) | 0.99024 | — |

**What it would be like to live there (§2b).** The stitch adds no new physical world; it is the eleven rolled sheets and
the Farhold group put on one globe.
- At the world level, **73% of land lies below 500 m.** These are the lowlands where people would choose to live:
  plains, valleys and coasts.
- **4.2% lies above 3,000 m.** This is alpine and nival ground: thin air, killing cold at night, glaciated where the
  climate allows. A person survives crossing it but would not winter there.
- **0.48% is the Riftlands floor below sea level.** It is the corrupted basin (R15-6), with dim light and marsh or salt
  flats. People could survive there and would not choose to.
- **The movable decisions this proposal surfaces:**
  - R6-3 (a 0.17 M sq mi strip of Antarctic-type coast: uninhabitable either way);
  - Kal Torith's tip at 85°N (polar, uninhabitable);
  - the four clip-cut islands (small, habitable tropical / temperate islands whose shape is a frame artifact);
  - the polar double application (Polnaria's rock, 2,670 against 3,337 m. Under the ice cap that L4/L6 grow, it matters
    for the ice-sheet flow and the albedo, not for settlement).

**Drift flag (§2c), negative, for a decision.** Land above 10,000 ft rises from 1.21% to 4.09% (+4.5 M sq mi of high
ground), and land below 500 ft falls from 33.2% to 26.3%. Both move away from habitable lowland.
- **Mechanism:** the S12 mountain stage grows every range to its ruled crest envelope (ADQ-75, crest = envelope) and
  every region to the R100 schedule. The v3 relief set came from the pre-S12 build. Nothing in the stitch changes it.
- **The lever, if the author wants one:** the S12 envelopes / region schedules (Stage C). That is not the stitch's
  business.
- **Proposed:** accept it as the consequence of the ruled S12 build, re-derive canon's relief set from these numbers,
  and let the pass-3 climate say what the high ground does to the Köppen split. **Waiting for the author** (ADQ-174 b).

---

## 4. Questions for the author, batch ADQ-164…174 (each with a recommendation)

| id | question | options | recommendation |
|---|---|---|---|
| **ADQ-164** | **Polnaria's 20% and the polar flattening.** The record says "applied at the stitch", but they are already in the candidates. v13 tapered every height, and Stage C v4+ tapers every range ceiling: Polnaria's top is 0.80 × 4,171.1 = 3,336.9 m, and ceiling ÷ taper = the v13 envelope on all eleven sheets. | (a) the stitch applies nothing and verifies (gates + profile plate); (b) apply the factors again at the stitch (Polnaria ×0.80 → max 2,670, mean 307 m; the north / south taper compounds the same way); (c) re-derive a taper-free reference to apply once at the stitch (re-runs Stage C/D: days) | **(a)**: the rule is satisfied once, and (b) compounds what R8-1 forbids. **Correct the audit and handoff lines** that say "at the stitch". |
| **ADQ-165** | **ADQ-57a: the map size.** | (a) 32,768 × 15,360 (2.016 km/px, ±84.375°, R51-5) as THE world map now, with the 259.4 px/deg pyramid later; (b) build the pyramid now as the map; (c) another size | **(a)**. The full raster is proven here (§3.3: 22.9 min, 10.6 GB, one process), and the same sampler serves the pyramid later. |
| **ADQ-166** | **ADQ-57b / c: style and image set.** | style: (a) the house palette first, the synthesis styles as alternates on one region; (b) pick a synthesis style now. Set: (a) 11 LAEA continent images at 4–6K, the world at 8,192, 4 showcase regions at 1–3 km/px, each with a JSON sidecar; (b) a different set | **style (a), set (a)**. Equirectangular stretches E-W 5.8× at 80°, so the continent set should be LAEA as S11 §4 says. |
| **ADQ-167** | **R6-3 at Polnaria.** 603 world-art land cells where Polnaria draws sea, all fringe of its own body. The largest is a 68,769 km² bay at 83.2°S 252°E. At most 0.167 M sq mi; the world art exists only at 65 km, so any fill is stair-stepped. | (a) apply R6-3 as ruled: land, R10-2 plains fill, coast synthesised from the 65 km art (+≤ 0.11% land; canon changes); (b) the drawn sheet is the truth (R10-3 "the detail map wins on its own coastline", R44-5, R108-2): sea; (c) apply it only to whole-component fills (the bay) | **(b)**. The S12 partitions, the R10-4 fit and R108-2's canon already read Polnaria as drawn. R6-3 dates from a 0.752-IoU projection; its 2,625 cells are now 603, all coast-shape disagreements. **(a) is the literal standing ruling**, so it needs the author's word either way. |
| **ADQ-168** | **Kal Torith's tip north of +84.375°**: 3,795 km² (to 85.10°N; max 780 m). | (a) carry it as an off-grid north-cap record (native data kept, counted in land as R108-2 already does, not on the equirectangular grid), like the south cap; (b) ocean (R6-4 literally; −0.0015 M sq mi) | **(a)**. R6-4 named *unpictured* terrain; this ground is pictured. |
| **ADQ-169** | **The four clip seams** (straight coasts at a sheet's own frame edge; sea beyond in the world art and in the overlapping sheet): AU top 130.5 km + 75.9 km, LP bottom 115.3 km, KG left 142.0 km | (a) record, not fix (R104-5); (b) complete them as R107-2 did: natural coast within 30% of the straight line, the islands' Stage C/D tiles re-run (four small islands); (c) another reading | **(b)**: the same artifact class the author already ruled on (R107-2), and cheap. (a) if "no more corrections" governs. |
| **ADQ-170** | **How bathymetry joins.** Bed v7 is 65 km and built on v1's dilated coast. At 2 km it calls 1–11% of the sea land and mis-sets the coastal depths. | (a) the stitch stays land-only; bed v8 is re-derived on stitch v2's coast in the marine stage (v7's recipe; 2 km coastal distance; R42-1, R45-1, R109 reefs), and the map shows a flat house sea until then; (b) an interim join: bed v7 bilinear + a 2 km shelf ramp over ~150 km; (c) a land-only map for good | **(a)**. (b) would be thrown away, and its blocky far field shows. |
| **ADQ-171** | **The physics-grid land rule.** The ANY mask (R45-6 a) encloses 201 sea pockets (1.39 M km²); majority encloses 33; the fraction field keeps all water connected. | (a) keep ANY for geometry, carry f_dry / f_lake / f_sea (ADQ-29 c) as the physics mask v2 and a pocket passage list in the ledger; (b) majority mask for physics; (c) ANY alone (v1) | **(a)**: no coastline moves, and L4 gets true areas and true connectivity. |
| **ADQ-172** | **Titha's datum on the physics grid.** The 65 km cell mean is 4,716 m; v1 wrote 6,500 into it. | (a) honest mean + exact 6,500 m summit layer + feature record; (b) v1's behaviour | **(a)**. Orographic precipitation reads the mean, and the summit stays exact where it matters. |
| **ADQ-173** | **The overlap blend width.** No two sources draw the same ground (0 km² native; closest 34 km). | (a) land-fraction-weighted blend as a guard, no width, gate = 0 px; (b) a 10–20 km cosine feather in reserve | **(a)**. |
| **ADQ-174** | **(a)** the Farhold `foreign` gap (72,605 km² of LP / AU land not marked); **(b)** the relief drift flag (§3.6) | (a): record now, re-derive `foreign` from the partitions at the next Stage H refresh; (b): accept, and re-derive canon's relief set from §3.6 at sign-off, or move the Stage C lever | **record (a); accept (b)**, pending the pass-3 Köppen read. |

---

## 5. The producer list for a tracked Stage I chain (`c1_stageI_chain_v1.sh <tag>`)

Each is a NEW script, run through `c1_tracked_run_v2.py`, one at a time, with a PROVENANCE file, with the sources
pinned by a JSON (the F80/F81 table plus each integrity generation's `--partition`), and with the gates of §2.6.

1. **`cearoi_s12_sheet_geom_v3.py`**: v2 plus an exact `inverse(lat, lon)` for the affine (wrap-aware), azeq and
   LatLon frames. Its null proof: forward bit-exact with v2 on all twelve, and the round trip ≤ 1e-9 px (prototype
   `n_common.Geo`, s00).
2. **`c1_world_stitch_v2.py`** → `rf1/world_stitch_<tag>_v2`: the 481×1024 grid (s01 + s04) and its layers, the caps
   record, the world-art check (R5-4 / R6-3 report) and the gates.
3. **`c1_physics_mask_v2.py`** → `rf1/physics_mask_<tag>_v2`: f_dry / f_lake / f_sea, cap fractions and the pocket
   passage list. This may merge into item 2.
4. **`c1_world_raster_2km_v1.py`** → `rf1/world_raster_2km_<tag>_v1`: the tiled 32,768×15,360 raster (n_fine + s08),
   with z, f_land, f_lake, owner, zmax and zmin.
5. **`c1_connectivity_ledger_v2.py`** → `rf1/connectivity_ledger_<tag>_v2`: s09, plus the ports from the L8 stage B
   re-route.
6. **`c1_stitch_rechecks_v2.py`**: the connectivity and Titha-datum rechecks, the 65↔2 km consistency, the polar
   verification (s05) and the canon / hypsometry table (s11).
7. **`plates_stitch_v2.py`**: the window, overview, polar, R6-3 and clip plates, the R21 anchor plates, and the
   continent-scale plates beside the US / Europe references.

**After them (the architecture §I order):**
- `c1_bathymetry_stageb_v8.py` (bed on stitch v2; ADQ-170);
- the L8 stage B re-route on every sheet and the group (route driver v16, pass-2 climate);
- the map renderer `c1_world_map_render_v1.py` (ADQ-57: tiles, house style, rivers, lakes, labels, LAEA continent
  images);
- the author's sheet sign-offs;
- the preservation routine and the registry refresh (`c1_generation_registry_v4.py`);
- then the deferred wind decisions and pass 3 (R83).

**Conditional:** if ADQ-169 (b), a clip-coast completion pass on the four islands (the R107-2 machinery) runs before
item 2.

## 6. Limits

- These are prototypes: scratch, untracked, not generations. The full 2 km raster is a scratch memmap.
- **The 2 km anti-alias** approximates the (rotated) footprint by an equal-area, axis-aligned Gaussian per 256-row band.
  The consistency against the exact binning is ≤ 13.2 m at p95, and rotated sheets (Maris 83°, Sironia 49°) may be very
  slightly over- or under-smoothed.
- **The world art** exists only at 65 km. R5-4 and R6-3 are therefore judged at that scale, and an R6-3 fill would need
  a coast synthesis.
- **The polar verification** covers the range ceilings (exact) and the v13 lineage (code read). The R100 / R102
  region targets carry no taper of their own; they are bounded by the tapered hill ceiling (record + 100 m). This was
  not measured separately.
- **No bathymetry was built.** On the plates, bed v7 is context only.
- **The hypsometry** is the rolled candidates'. The canon figures it is compared with are v3 and map-derived (§3b).
- **The connectivity ledger** has no ports. Those need the L8 stage B re-route.
- The palette validator of the dataviz skill needs node, which is not on this host. The profile plate uses that skill's
  documented validated slots 1–5 in their fixed order, with direct labels.

## 7. Files

Every file's sha256 is in `SHA256_MANIFEST.json`, written by `s14_manifest.py` over 165 files: the scratch folder plus
the plates.

- **Scripts:** `n_common.py`, `n_fine.py` and `s00`–`s14`.
- **Data:**
  - `bin65/`: the per-source 65 km bins;
  - `stitch65_v2proto.npz`: the physics grid;
  - `win2km/`: the four windows;
  - `full2km/`: the full 2 km raster, 10.6 GB memmaps;
  - `overview_4096.npz`;
  - `s0x_*.json`;
  - the bit-exact rerun copies `bin65_run1/`, `stitch65_run1.npz` and `W2_farhold_run1.npz`.
- **Plates** (`Review/overlays and ai output/S12_stitch_v2/`, 15):
  - `stitch_v2_proto_world_overview_1of8.png`;
  - the four windows: `stitch_v2_proto_W{1_minith,2_farhold,3_polnaria,4_north}_relief.png` and `_seams.png`;
  - `stitch_v2_proto_polar_profiles.png`;
  - `stitch_v2_proto_R6-3_polnaria_coast.png`;
  - `stitch_v2_proto_clip_seams_2km.png`;
  - `stitch_v2_proto_datum_layers.png`.

**Reproducibility:** s01 (all twelve bins), s04 and the W2 window were rerun and match the first run bit-exactly on
every array (the host-crash rule).

**Preservation:** the 10.6 GB `full2km/` memmaps are scratch. They are worth keeping only until a tracked
`c1_world_raster_2km_v1` replaces them. That is the author's call; nothing was deleted.
