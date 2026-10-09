# Cëaroi v3 — L3 High-Detail Extraction & Build: Handoff

**Purpose:** get the flat continent maps extracted accurately at the **highest feasible native
resolution** as the baseline data layer, then build per-continent high-detail elevation, stitch to
the world map, and add bathymetry. This document is the next-session starting point.

**Core principle (learned the hard way this session):** *the detail lives in the data, not the
render.* Reference-grade relief (SRTM-style dendritic valleys) cannot be recovered by styling a
coarse array. Each continent must be extracted and built in its **own native 4K–8K frame**, kept at
that resolution, and only downsampled for whole-planet views.

---

## 0. Where things stand now (inputs that already exist)

On the device under `v3_new_world/modeling/`:

- **Per-continent masks** in `../../../../masks/` (cloud) and `intermediates/` — currently extracted
  at **RF2 (~4096 px; Ela Tarëm 8192)**: `<slug>_{land,ranges,foot,lakes,pass}.npy`, plus LP
  `lp_{rift,drain,falls}.npy`. Slugs: `lp, kethara, maris, sironia, kal_torith, karas_guran,
  kal_ushar, arisca_ulthwain, alturasia, ela_tarem`.
- **Registration** (author-corrected): `intermediates/registration_all.json` (per-continent world
  bbox cols/rows + lon/lat + world_comp) and `intermediates/rotate_fits.json` (reflect + rotation +
  IoU). These are geometric and reusable.
- **Composite**: `scripts/composite_v3flat.py` (RED arg: 8→1024, 2→4096, 1→8192) →
  `global_feature_{W}.npy` (0 ocean/1 land/2 foothill/3 range/4 lake/5 Riftlands) + `global_land_{W}.npy`.
- **Per-continent elevation build**: `scripts/l3_continent.py` — seed → piedmont-apron flow → cliffs
  → ridged dissection → **hydraulic (droplet) erosion**. Proven on LP (`cont_elev_lp.npy`).
- **Render styles**: `scripts/l3_styles.py` (3 style studies, full-res PIL output).
- **Source art**: `Review/*flat no grid.png` (flat versions, ~8192 px), the annotated LP freshwater
  sheet, and the world map `Cëaroi New World Map no grid.png` (8192×3848).
- Canon numbers: `CEAROI_V3_CONSTANTS.md`, build method `CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md`.

---

## 1. Step one — re-extract every continent at FULL native resolution (the new baseline)

The current masks are RF2 (half native). Re-extract at **RF1 (native 8192)** so coastlines,
mountain stamps, lakes and rivers carry full source detail. This is the accuracy baseline everything
else iterates from.

For each continent's `*flat no grid.png`:

1. **De-grid check** — test each sheet for a periodic lattice; inpaint if present (flat sheets are
   already grid-free, but verify).
2. **Land / ocean** — `ocean = (B − R) > 15` (blue water; keeps grey mountain glyphs as land — never
   B−G). Coastline is canon at cell scale; keep rias, fjord inlets, small islands; drop sub-cell
   islets only in strait corridors (author ruling). No min-blob filter that deletes archipelagos.
3. **Mountains** — detect from **full-resolution local brightness contrast** (local std), never after
   downscaling. Block-average to a density field. Classes from the sheet's own density distribution:
   dense contiguous = **range**, scattered = **foothills/roughland**, lone glyph = **lone peak**.
4. **Passes** — through-gaps flanked by two substantial range segments = passes; ambiguous gaps get
   **asked, not assumed**.
5. **Lakes / freshwater** — enclosed water not connected to open sea = freshwater (see LP special
   below). Keep the extent from the **actual drawn water**, never from annotation fills.
6. **Verify each extraction visually before compositing** — this is a hard gate (see Lessons doc:
   silent extraction was the original failure). Show the overlay on the source art; author confirms.
7. **Keep the native-res mask arrays** as the core data. Save per continent.

### 1a. Lishan-Palantine freshwater — the one special case (author-locked rules)

- The two black **falls marks** cut **one channel**. Sever the water at that single channel only;
  everything still connected on the **SW / down-left** side (Carrand Sea + all great lakes joined to
  it) is **one freshwater system**; the **NE / up-right** side past the falls is **sea**.
  Implementation that works: dilate the two falls marks into a local barrier across that neck,
  remove from the water mask, then apply the normal enclosed-water test — the Carrand system loses
  its only sea outlet and reads as freshwater. (Falls at ~x2300,y779 on the RF2 frame; re-locate at
  native res as the two largest pure-black non-mountain components.)
- **All other water:** normal rule — enclosed = freshwater, sea-connected = salt.
- **Exception:** the western lake joined to the Carrand by the drawn **yellow line** drains into the
  Carrand system along that line (not to nearest coast).
- Red/yellow/black annotations are used only to **locate/classify**, never to define extent.

### 1b. Riftlands (author-locked)

Dry sunken basin, floor **−250 m** (arid salt-flat, gently undulating), rim scarp, **Num Ri** on the
N/E rim, four **Sil** crater-canyons at canon depths (Eterna −3630, Noxa −2500, Inferma −2260,
Arctinis −2180 m; widths are sub-grid — markers now, true widths at the highest-res pass). It is
**not water** — render as arid land, with at most a few salt lakes/spring-swamp pockets in the
lowest spots. In elevation it is land below sea level: carry a land mask so bathymetry never touches it.

---

## 2. Step two — per-continent high-detail elevation (in native frame)

Run `l3_continent.py <slug>` per continent. Pipeline order (author-specified):

1. **Plains** rise gently inland (`90 + 240·(1−e^(−D2coast/450km))`).
2. **Cluster-density crests** — range-density field → crest height; regional ceiling by author
   ordering: northern shields (Maris/Sironia/Kal Torith) + LP north of 55°N → **2,950 m** dissected
   band; Arisca/Ulthwain (B6 active rift) → **4,640 m**; all other collision → up to **8,424 m**
   (LOCKED ceiling). Magnitude scales with drawn stamp density/size.
3. **Natural flow** — isotropic grassfire piedmont aprons connect massifs, roughlands and isolated
   peaks so terrain grades naturally (no isolated bumps on flat plain). **Do this before carving.**
4. **Cliffs** — steep coasts where hinterland is high or by stochastic variation; gentle elsewhere.
5. **Detail carve** — ridged-multifractal dissection **plus hydraulic (droplet) erosion** for
   genuine dendritic valleys. *This is the step that needs tuning to reach reference quality*
   (current output is granular, not yet clean dendritic — see §4).

Keep `cont_elev_<slug>.npy` at native res. Ship a derivation doc + `_meta` string per the project rules.

---

## 3. Step three — stitch, then bathymetry

1. **Stitch** each `cont_elev_<slug>.npy` onto the world grid via the saved registration
   (reflect + rotation + area-scale + bbox placement — same transform as `composite_v3flat.py`).
   Keep continent arrays at native detail; assemble a global elevation at the **highest feasible
   resolution** (8192 global is the practical ceiling for one array in 7 GB; per-continent renders
   use the native arrays for full detail).
2. **Bathymetry** on the global grid, filling ocean between the stitched continents (use the
   spherical-geometry/bathymetry skill): spherical KD-tree distance-to-coast (never raster EDT),
   power-law shelf ramp → slope → abyssal floor (area-mean **3,760–3,870 m**; floor ~5,150 m to hit
   that mean over this near-shore-heavy geography), **3 trenches** −12,000/−11,800/−11,500 m at arc
   margins, coherent connected mid-ocean ridge system (latitude-scaled, irregular — never sine),
   hotspot **seamount chains**, **fracture-zone** lineations, natural shallow-warm **Libera Sea**
   (feathered, not a box), submarine **Sill** + Northern Sea Wall bars, tropical reef shelves.
3. **Merge Polnaria** (prebuilt `polnaria_elev_hires`, capped ~3,200 m).

---

## 4. Step four — the erosion tuning that still needs to land

Hydraulic droplet erosion is implemented and is the right mechanism, but currently reads *granular*
rather than clean dendritic. To close the gap to the references:

- Start droplets from a **rougher fractal base** (more high-frequency ridged content) so they have
  channels to follow.
- **Wider erosion brush** (radius 2–3) for coherent valley floors instead of pitting.
- **More droplets / a few passes**, and erode the **piedmont flanks**, not just the peaks.
- Consider a light **stream-power pass** (fill → D8 → accumulation → incise) after droplets to sharpen
  trunk valleys into continuous dendritic networks.
- Then render (blend of the four references: naturalistic hypsometry + strong crisp hillshade +
  drainage overlay + cartographic frame). Full-resolution raster output — never a low-DPI matplotlib
  figure (that was throwing detail away).

**Recommended sequence:** perfect the erosion/style on **LP first**, get author sign-off, *then* run
the 10-continent rollout (~2 min each) so compute isn't spent at settings that change.

---

## 5. Data-handling notes

- Native 8K arrays are ~126 MB (float32) — over the 20 MB device single-file transfer cap. Persist
  by **tiling** (float16 strips) or a compressed `.npz`; keep the working copies in the cloud during
  iteration and commit finals in tiles.
- Backup-before-overwrite (`_pre-rerun/`), `_meta` strings on every npz, derivation docs alongside
  any empirical script, no inherited fields across versions — all per the master prompt.
- Climate layers (L4+) run at 256×120 and downsample from the global assembly; the high-detail
  arrays are for rendering and L8 hydrology.
