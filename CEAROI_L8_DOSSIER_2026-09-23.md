# L8 hydrology: prior-work dossier and method proposal (S10 step 10, 2026-09-23)

**Authority:** the author, *"after this move on to layer 8"* (R73). This is the §3a search → analyse
→ report → wait step. **Nothing is built yet.** The four decisions are ADQ-41…44 (§5).

## 1. What exists

**Legacy L8** (`modeling/scripts/13_l8_hydrology.py`, `18_l8_hydrology_c.py` "Option C" (pysheds),
`20_named_basins.py`) was built on the OLD map (v3fix9/v12). Its reported outputs are all invalid
under R47:
- peak discharge 1.36 M m³/s ("Amazon-scale");
- 4.9% endorheic;
- 798 basins.

**Do not reuse (audit F12 plus this search):**

| item | defect |
|---|---|
| runoff `clip(1 − φ/(1+φ)^1.2, 0, 0.7)` | *rises* in the dry limit (0.437 / 0.607 / 0.700 at φ = 10 / 100 / 1000) |
| PET `100 + 45T + 10·max(0,T−20)^1.5` | ad hoc; annual T only; no derivation. Also Earth-empirical, while Cëaroi's day is 27.9 h and its star differs |
| whole-DEM priority fill | erases the Riftlands and every protected closed basin (R30 forbids filling marine depressions) |
| `discharge × 0.8` | its derivation (`14_discharge_lossaware.md`) was never written |
| divisor `3.15e7` s | assumes a 365-day year, but P is per 620-Ed year, so Q comes out about 1.7× too high |
| basins = `label(land & Q>0)` | connected land, not outlet catchments |
| endorheic by local-minimum / local-Q-max heuristics | not a water balance |
| cell area `R cosφ Δλ · R Δφ` | not the project's area-preserving invariant |
| pysheds in degrees, no longitude wrap | the seam-fix attempt "backfired" and was reverted |
| hi/lo seasonal flow | **never built** (instruction only) |

**Portable:**
- discharge-weighted accumulation (the right idea);
- river-class thresholds 5 / 50 / 500 / 5,000 / 50,000 m³/s;
- delta, floodplain and playa rules as provisional heuristics;
- the basin-registry schema.

The build instructions (`v3_new_world/CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md` §8, l.281) still
prescribe the rejected runoff and a 4.5% endorheic target. **That text is superseded by F12 and
§3b.** It should be marked when L8 lands.

**Environment:** pysheds, richdem and networkx are **not installed** (no installs without approval).
numba 0.67 is approved (R24) and sufficient for a purpose-built router with longitude wrap.

## 2. What the rulings already fix (no question needed)

- **Lakes:**
  - L3 holds the surfaces; **L8 carves the beds** (R11-1).
  - Every reviewed body is **interior freshwater**, sealed from the sea by a land sill (R12-1).
  - Levels are one per body: ring mean − 35 m (R12-2).
  - Channels carry the staircase, 30 m below the local plain and descending (R12-3).
  - The two LP fjords are open (R13).
  - Map-scale lakes are all GREAT lakes; ordinary lakes are created by hydrology (R15-1).
- **Undrawn great-lake drainage:** eroded along natural features **to the nearest coast**, crossing
  lake rings **only at legal ports**, never silently opening a sealed lake (R35-5). The author may
  mark drainage later; everything unmarked is inferred (R15-7, ADQ-6 open).
- **Channel shape:** drawn paths are **direction only**; courses meander in natural S-curves at
  sinuosity about 1.15–1.24 (R25-4, R26).
- **Authored courses kept exactly:**
  - ET-61 (R39; `authored_drainage_v2.json`, graph v2);
  - LP's four channels plus ten watercourses (`drainage_graph_20260920_v1/lp`);
  - the LP inland pit ("carried, never silently drained").
- **Riftlands:**
  - The corruption covers the full basin plus a ~1-mile seep (R16-2).
  - Water drains into **underground aquifers**, into rivers and lakes exposed by cracks and the Sil
    canyons, or pools into marsh or salt flats. The baseline is *"a few endorheic systems, and a
    few that kept low salinity by draining through the aquifers"* (R15-6).
  - The hard canyon walls sit at t = 1/3 (R35-1).
- **Lake identities:** the named lakes (R16-3). The KG D24 highland lake system drains to D17. The
  AU D07 lake corridor and the glacial lake regions come from R31.
- **Canon valid for L8** (`canon_final/CEAROI_L_P_HYDROLOGY_canon.md`):
  - Carrand + Wuran + Osul form one body.
  - Lake 4 drains east into the Carrand.
  - It is glacier-fed.
  - **Its outlet is over the falls at 41.5–44.3°N / 51.9–53.1°E, fresh to the SW and brackish to
    the NE.**
- **Canon NOT valid:** the ~4.5% endorheic figure, river and basin figures, and freshwater
  2.62 M sq mi. The physics mask measures 3.341; that difference is a §3b item.
- **Delivery (§7):** annual plus four seasonal snapshots (hi/lo flow), a global sheet, continent
  crops, a 2×2 seasonal panel, and front/back hemispheres over hypsometric tint plus hillshade.
- **Acceptance** (catalogue M-tests plus F12): wet/dry limits of the runoff law, non-negative Q,
  closed water budgets per basin and per lake, no invented outlet through a protected basin, and
  world-only islands plus Titha included.

**Found in the data, not yet in any ruling:** the LP drainage graph has **no Carrand → sea edge**.
Lake 1 has only an inflow port, although canon requires the falls outlet (ADQ-44). The other nine
sheets have lakes but **zero ports or edges**; R35-5 fills those.

## 3. What the adopted climate gives L8

**Supplied** (on the 656×1312 climate grid, about 50 km):
- `P_rate_phases` (16 phases, mm per 360 Ed); the basis note says P_cearoi_year = rate × 620/360;
- `T_surface_phases` (16);
- `f_lake`;
- `elev`;
- the orbit calendar.

**Missing:**
- **evaporation / PET** (L6 carries precipitation only);
- **runoff**;
- **seasonal snow/ice** (declared held).

The world stitch is 481×1024 (about 64 km). It holds only `elev`, `land` and `owner`; its lakes and
ports live as data in the connectivity ledger. The **native** height sheets (v14 ×9, ET v14b,
LP v15) carry the real valleys, channels and lake rings.

## 4. Proposed method (recommendations, for the author's decision)

1. **Route on the native sheets** (ADQ-41), not the 64 km stitch, which cannot hold a valley.
   - The router is a purpose-built numba priority-flood plus D8 (with longitude wrap on the world
     grid).
   - It uses a **routing-conditioned copy** of the terrain, so approved heights are never
     re-incised.
   - Lake rings are crossed only at ports. Authored courses are burned as fixed receivers.
   - Protected basins are never filled.
   - World-only islands and Titha are routed on the stitch.
   - Climate forcing is interpolated from 50 km, with P and T lapse-adjusted to native elevation.
2. **A 16-phase water balance** (ADQ-42):
   - PET: Priestley–Taylor (α = 1.26) from the model's **own** absorbed radiation and T. It is
     energy-based, so it respects the star, the 27.9-h day and the 620-Ed year. Earth-empirical
     formulas (Thornthwaite, Hargreaves) do not.
   - A snow store (degree-phase melt) and a soil bucket give AET and runoff for every phase.
   - This makes **hi/lo flow** real, including glacier- and snowmelt-fed rivers such as the
     Carrand's.
   - The annual result is **benchmarked against correct Fu** (ω ≈ 2.6, Earth) and an Earth run of
     the same code, per the one-lever / Earth-anchor method.
3. **Closed basins decided by water balance** (ADQ-43).
   - Every non-protected depression is routed as a potential terminal lake.
   - It **spills** if its catchment runoff exceeds evaporation from its lake at the spill level.
   - Otherwise it is **endorheic**: a playa, salt flat or terminal lake. The endorheic fraction is
     then an **output**, compared with Earth's ~25% of land area and the old 4.5%, not a target.
   - Authored and canon lakes keep their rulings: interior freshwater, draining through ports.
     A great lake that the balance cannot sustain as a spilling lake is **flagged to the author**,
     never silently changed.
4. **Riftlands per R15-6:**
   - no filling;
   - terminal pools become marsh or salt flat;
   - Sil-canyon connections carry an explicit, reported "aquifer export" term;
   - the endorheic and low-salinity split is reported.
5. **Outputs** (one generation, via `c1_tracked_run_v1`):
   - fields: flow direction, accumulation, discharge (annual plus 16 phases), runoff, AET, snow;
   - lake levels and lake budgets;
   - catchment and outlet IDs; the endorheic mask; Strahler order and river class;
   - a basin registry;
   - 1:1 plates per the delivery list;
   - the §2b habitability read, a §3b canon table, and derivation 42.

## 5. Decisions (queued as ADQ-41…44)

| ADQ | question | recommendation |
|---|---|---|
| 41 | routing resolution | native sheets |
| 42 | water-balance method | 16-phase snow + soil bucket, Priestley–Taylor PET from the model's own radiation, Fu as the annual check |
| 43 | which depressions stay closed | decided by water balance (endorheic fraction as an output), rulings protected |
| 44 | Carrand outlet | add the canon falls outlet as a required edge |
