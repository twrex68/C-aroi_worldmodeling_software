# Author ruling R92 (2026-09-25, S12): ADQ-98 GO — the FULL-SHEET build, everything in

Recorded by the integrator (S12, Opus). Chain: … R90 → R91 → **R92**.

## The author, verbatim

> *"adq 98 go"*

Then, after the integrator proposed running only the mountain groups in tiles:
> *"build full sheet, include plains uplifts, cliffs, carving, and all"*

## R92-1 — ADQ-98: the full-sheet pilot on LP and Ela Tarëm, at the calibrated setting, with R91 applied

- The setting is the ADQ-96 calibration:
  - alpine base D 0.3 m²/yr, himalayan ×2.7, Andean ×2.3;
  - channel-initiation area by type; lones free;
  - kalp 1.25e-3, u0 6e-4, dt 1e5, max 600 steps.
- The R91 circle margins are included (Stage C v6).

## R92-2 — The build is the WHOLE SHEET with every stage, not the mountains alone

The integrator reads "plains uplifts, cliffs, carving and all" as the architecture's full sheet pipeline, producing a
heights v17 candidate per sheet.

**Stage C v6** (`l3_uplift_field_v6.py`) builds the uplift fields, with the R91 margins as foothills and hinterland.

It also changes how lones carve. Lones now take their family's channel-initiation area instead of R90-1's 0 ("incise
freely"):
- **The problem.** On the high-latitude native cells (LP north: 0.93 km E-W × 2.25 km N-S), acc 0 combed every lone
  into east-west stripes. The first full-build window test showed it; scratch probe 4 measured comb 0.40.
- **With the family area**, drainage is radial and isotropic (comb 1.06–1.12).
- **No mesa tops.** The driver's linear rescale to the record summit leaves a single summit, with a top-3% share of
  0.001.
- This is a candidate implementation value, judged on the plates like every other.

Two further implementation fixes came out of the window tests:
- **Enclosed holes continue the range.** Some small land holes (margin or plain class, up to 1,000 km²) have a ring that
  touches only mountain-stage ground. These are the brush spacing inside a range: open ground inside the circles, and
  often a small plain core. They now:
  - take 0.85 × the range's smoothed uplift and erodibility, plus the range's carving and ceiling;
  - join the Stage D domain.

  This follows R91's "informed by surrounding terrain". Held at plain height, or given foothill uplift, they had become
  square pits that the drainage converged on. Larger enclosed basins keep their plain treatment.
- **Isotropic grid for the mountain stage (Stage D v6).** Each tile runs on a grid resampled east-west to its
  north-south cell length, whenever the native aspect is 1.25:1 or more. The channel network combs east-west on the
  2.4:1 native cells, ranges included, and the physical resolution is the coarser axis anyway.

**Stage D v6** (`l3_mountain_lem_v6.py`), the mountain landscape evolution on the full native sheet:
- The LEM domain is the range, lone, hill and margin cells.
- Every other cell is held as the mountains' base level. The plains belong to Stage F, under ADQ-70/71.
- Holding the plains fixed makes separate mountain groups drain independently. So the groups run in tiles that
  checkpoint and resume, and that is exact, not an approximation.
- Hill components are rescaled to their authored (record) height (R19), instead of being pressed flat against the
  hill cap.

**Stage E v1** (`l3_glacial_v1.py`), the glacial pass under ADQ-83 (a):
- Ice sources:
  - the R33-1 glacial overlay;
  - the fjord and old-glaciated families;
  - a snowline proxy: L8 peak snow-water equivalent ≥ 1,000 mm. This proxy is provisional until climate pass 3.
- The landforms:
  - U-troughs;
  - overdeepened trunks, with tributaries left hanging;
  - cirques at the trough heads;
  - fjord-coast troughs that reach the coast.
- Arêtes are below the native pixel (about 2 km) and are not drawn.
- The closed basins the pass creates are filled in to their sills. Each is listed as a **trough-lake candidate for the
  author's word**, because new water bodies are the drawing's call (R84-4). None is added to the partition.

**Stage F v1** (`l3_plains_stage_v1.py`), the "plains uplift and carving" (the S11 carve pilot's pipeline on the whole
sheet):
- **pre-relief** — the plains' uplift — at B = 3 (ADQ-55), a = 1;
- three-scale dendritic **dissection**, with the mountains' rivers routed across the plains;
- **fans** at the mountain exits;
- valley **floors**;
- looping **meanders** with oxbows;
- **soft 25 m block-mean conservation** (ADQ-70);
- plains re-detailed from v13 (ADQ-71), outside the rim band and the Stage G feather band;
- the **Riftlands floor** released and carved (ADQ-72);
- **deltas** at the large mouths (L8 river class ≥ 4). The shoreline is not moved; the land is graded to a delta plain
  with seeded distributaries;
- **lake beds** as a separate render field (R82-4).

The micro scale, fabric and ridge steps of the pilot's mountain sub-stage are retired, per the architecture (§F).

**Cliffs (R23-3)** stay as authored:
- The cliff arcs are protected through every stage and gated bit-exact.
- The report measures their share of the coastline (target 3–5%) and their drop (target 100–300 m).

**Plates.** `plates_sheet_build_v1.py` produces:
- the overview;
- 1:1 crops at the pilot and sweep windows, the densest glacial ground, the largest delta, the densest cliff coast and
  the promoted ET ranges, each beside the family's Earth window at the same km/px and light, or beside the style
  poster;
- long profiles of the three largest rivers.

**Generations** (all per sheet):
- `uplift_field_20260925_v7_<slug>` (Stage C v7)
- `mountain_lem_20260925_v2_<slug>` (driver v7)
- `glacial_20260925_v2_<slug>`
- `heights_v17_20260925_v2_<slug>`
- `plates_v17_20260925_v2_<slug>`

The chain is `c1_s12_chain_l2_v1.sh`.

The first sheet run (chain L: C v6 / driver v6, LP only) is kept as a superseded record. The integrator's plate review
found two faults:
- the R91 foothill band combed into parallel east-west channels (the fix is Stage C v7: noise on the planar ramps,
  start roughness, a foothill channel area of 12 km²);
- one Riftlands hill cell broke the ceiling gate (the fix is driver v7).
