# Terrain detail v17: the architecture (2026-09-24, R84; Opus-level execution)

**Purpose.** Bring reference-grade fine detail at continent scale to every continent sheet and world island
(R84-1), feather the lake shores and sea coasts organically without massive change (R84-3, R84-4), and hand a single
coherent topography to the stitch, L8, pass 3, the maps and the globe. **Diagnosis and proofs:**
`CEAROI_S11_MOUNTAIN_FIDELITY_PLAN_2026-09-24.md`. **Rules that bind every stage:** master prompt §1 (pre-flight before
wide compute, show intermediaries, subagents produce and never ratify), §2 (ask, do not decide), §3d / R73-1
(every producer tracked, one run at a time, new versions never in-place edits, null regression for every new code
path, preservation routine per block), R32-3 (exceptional geography stays exceptional), the S11 handoff's reflexes.

**Execution level (R84-2).** The integrator (this session) designs, builds and validates every producer, its null
regression and its gates, and judges every plate against the references. Sheet rollouts run as sequential tracked
chains (`c1_pass2_*_chain_v1.ps1` pattern; one tracked run at a time). Opus-level subagents are used only for
parallelisable read-only work — DEM statistics per family (Stage A), per-sheet plate review notes, island-layout
proposals (Stage H) — each returning cited numbers for spot-check; nothing below Opus touches this track; no
subagent writes a generation, a ruling or canon.

---

## 0. Data contract (the surfaces, named; audit §8)

| surface | generation | consumers | rule |
|---|---|---|---|
| approved heights v14/v16 | unchanged | history, null regressions | never modified |
| **partition v17** (feathered shores; classes, lake ids, ports, sills) | `partition_20260924_v17` per sheet | everything below | the ONLY partition after Stage G; per-body area within tolerance; sealed lakes stay sealed |
| **heights v17** (mountain stage + plains stage) | `heights_v17_<date>_vN` per sheet | L8 stage B, stitch v2, maps, globe, query | protections bit-exact; caps zero exceedance; block-mean report |
| lake beds | `lake_bed_20260924_v1` per sheet | render only | separate field; routing keeps level surfaces |
| routing-conditioned surface | inside each L8 product | L8 only | as today |
| cosmetic render fabric | computed at render time, never persisted | renderer | sub-native-pixel only |

Stable feature ids: every range (owner id), lone, lake body, drawn lake island, drawn coast island and world island
carries its id from the partition/ranges/gazetteer into every stage's report (audit G28).

---

## A. Calibration anchors (Stage 0; needs ADQ-81)

**Producer:** `c1_dem_anchors_v1.py` (+ derivation 45). **Input:** ETOPO 2022 (30″ or 15″) or author-supplied DEM
tiles. **Method:** for ten Earth windows (Alps, Southern Alps NZ, Zagros, Basin and Range, Colorado Plateau,
Appalachian Valley-and-Ridge, Scandes/Norway coast, Tibetan interior, Iceland, Hawaii/Réunion), resample to each of
our sheet scales (0.44–2.10 km/px, area-weighted), and record per family: band relief RMS (2–6 / 6–15 / 15–40 km),
crest-to-valley relief at 10 and 30 km, drainage density at the 40 km² threshold, divide continuity, the hypsometric
integral, and the *mean-elevation deficit* of a dissected range against its convex hull (the ADQ-80 number).
**Output:** `rf1/dem_anchors_20260924_v1/anchors.json` — the target table every later gate reads.
**Fallback if ADQ-81 declines:** the JPEG-derived texture shares (plan §1.2) as visual targets only; band relief
targets then come from the LP pilot's author sign-off.

## B. Engine v5 (`cearoi_erosion_v5.py`)

`erode()` gains `uplift` (per-cell m/yr, applied to unprotected cells before each step), `ceiling` (per-cell cap
enforced after each step; `None` = off), `stop` (a callback returning True when the per-range crest growth over the
last N steps is below a tolerance = balance reached), and returns the per-step crest/mean/at-ceiling record.
**Null regression:** `uplift=None, ceiling=None` reproduces v4 bit-for-bit on the v14 LP pilot inputs (10 steps).
**Fixtures:** a synthetic block under uniform uplift reaches the analytic steady-state slope S = U/(K A^m) on its
trunk within 2%; the ceiling holds bit-exactly; protected cells never move.

**The balance regime (the v5/v6 proof finding).** The engine's incision is implicit, z_c ← (z_c + a z_r)/(1 + a) with
a = K A^m dt / dist; a cell relaxes toward its receiver at rate a per step. The v14 table (K 4–6e-6, A in km²) gives
a ≈ 0.002 for a 4 km² cell at dt 1e5: divides never balance, the range rises as a block. A steady-state landscape
needs a ≈ 0.5–5 across the range, i.e. **K of order 1e-3–1e-2 in these units**; the relief then scales with U/K and
is set to the envelope by U (or by the per-range rescale, exact for n = 1). Stage A's anchors and the LP pilot fix
K_family and U_family; the v14 table stays what it was: a texture pass.

**Valley spacing (the v6/v7 proof finding).** In the balance regime the flanks dissect down to the grid scale: the
proof windows show parallel rills at 2–3 px spacing (a comb), where the references show branching trees with
5–15 km valley spacing and feathered heads. Spacing is set by the competition between incision and the sub-grid
hillslope processes, so engine v5 also gains **`acc_crit_km2`** (a channel-initiation area: stream power acts only
where the accumulation exceeds it; below it the cell is hillslope and only diffuses) and a **diffusivity D
calibrated per family** to Stage A's spacing (of order 10–50 km² and 0.05–0.5 m²/yr at our cell sizes; candidates
judged on the LP/ET pilot plates). This is the S2 "feathered heads" ingredient of the style contract.

## C. The uplift-field builder (`l3_uplift_field_v1.py`)

**Inputs:** partition v17 (classes 4 range / 5 lone / 6 hill; 10 rift), `ranges_*` (owner → per-range envelope from
the v13 report; R22 lone tiers), v13 heights (the crest prior), districts v10 + `district_targets_v2` (family per
instance), OP-STRUCT (theta, coherence, `uplift_blk_m` scarps), the protection set.
**Output per sheet:** `U` (m/yr), `K` (per cell), `z_start` (the low start: local base + 0.12 × dome + 5 m noise
inside ranges; heights of record elsewhere), `ceiling` (per range/lone), `family` raster, a per-range table.
**Family recipes (the design; every number a candidate judged on plates against Stage A):**

| family (districts) | uplift shape | K | secondary structure | glacial |
|---|---|---|---|---|
| alpine D01 | crest prior^1.5, floor 0.15 | K_alp | measured fabric (coherence-weighted, ±0.12) | where flagged |
| himalayan D02 | front-loaded: max at the front, a high hinterland shelf at 0.6 | K_alp | fabric | where flagged |
| cordillera D03 | a single linear crest along the medial axis, asymmetric flanks (windward steeper: from the L5 winds) | K_alp | none | rarely |
| trellis D04 | crest prior × folded modulation (cosine along theta, wavelength from the district's structure record, amplitude 0.5) | K_alp × 0.7 (resistant ridges) | the fold itself | no |
| dissected uplands D05 | low, broad (prior^0.7, floor 0.4) | K_alp × 3 (old, weak) | none | no |
| basin-and-range D06 | block strips along theta (uplift on the horsts, none in the basins) | K_alp | the blocks | no |
| rift highlands D07 | the walls (uplift at the rift shoulders, tapering outward) | K_alp | none | no |
| plateau/escarpment D08 | flat-topped (prior clipped at 0.7, edges steep) | K_alp interior × 0.5, rim × 2 | the rim | no |
| fjord coast D15 | alpine | K_alp | fabric | yes (troughs to the sea) |
| rocky coastal mosaic D16 | low alpine (0.5 ×) | K_alp | none | no |
| lone mountains (R22 tiers) | the lone prior, one summit, tier cap | K_alp | none | if above snowline |
| hills (class 6) | 0.3 × the adjacent family | K_alp × 2 | none | no |
| volcanic (Titha, cones) | `op_cone` (authored), radial drainage earned by the LEM | K_alp × 0.5 (young) | none | no |

## D. The mountain stage driver (`l3_mountain_lem_v1.py`)

Per sheet, full native raster (drainage crosses any tiling), tracked:
1. load Stage C's fields; 2. run engine v5 from `z_start` under `U` with the `stop` criterion (balance) and a step
cap (300 × 1e5 yr); 3. per-range linear rescale so the crest p99 meets the envelope (exact for n = 1), then the
ceiling; 4. lone identity: one summit per lone, at its tier cap; 5. the glacial pass (Stage E); 6. restore protected
cells; 7. gates: protection bit-exact, ceiling zero exceedance, at-ceiling share < 5% per range (no mesa), band relief
per family within Stage A's band, network outlet-connected 1.0, divide continuity ≥ anchor, block-mean report
(ADQ-80), pits; 8. plates: R21 anchor sites + the six pilot windows, fixed light 1:1 and 4×, beside the reference
crops; long profiles and cross-sections. **Cost:** the v14 rate, 21.5 s per step per 62 Mpx: 150–300 steps → 1–2 h
per sheet, ≈ 15–25 h for eleven, sequential.

## E. The glacial pass (`l3_glacial_v1.py`; scope ADQ-83)

Where the district is flagged glacial or the crest lies above the local snowline (L8 SWE, re-read after pass 3):
valleys with accumulation above a threshold and floor above the equilibrium line take a parabolic (U) cross-section
(width from the trunk's accumulation), a flattened, over-deepened floor (closed basins become trough lakes: their
surfaces go to the lake field, their beds to `lake_bed`), cirque bowls at the heads, arêtes where two cirques meet
(a sharpened divide), and on fjord-coast districts the troughs run to the (frozen) coast. Hanging tributaries where
the trunk is over-deepened. All seeded; declared as landform geometry, not ice physics.

## F. The plains and floors stage (the carve pilot, v5 → sheet driver)

The pilot's pipeline on the whole sheet after Stage D, with the author's picks (ADQ-55 plains lever, ADQ-70
soft conservation for the *plains* only, ADQ-71 plains from v13, ADQ-72 floor release; fans; meanders; floors; lake
beds), plus deltas at class-4/5 mouths (R82-4). Its mountain sub-stage (micro scale + fabric) is retired; the S1 fabric
survives only as a render-time cosmetic below the native pixel.

## G. Shoreline feathering (`l3_shoreline_feather_v1.py`; R84-3, R84-4) — sea coasts AND lake shores

**What.** A seeded, mean-zero, multi-octave deformation of every drawn shoreline *below the drawn pen width*, to
replace the soft-brush lobes with organic detail, without moving any shore materially ("no massive changes").
**Method (reusing the R78 rim machinery, `l3_rift_organic_v6`):** a fold-free normal displacement u(s) along each
shoreline arc, spectrum exponent 0.55 (coastline-like), octaves from ~40 km down to one pixel, amplitude bounded so
that |u| ≤ A_max where **A_max = 0.25 world cell (≈ 2 km) RMS, ≤ 4 km peak** on continent sheets (1–2 px on LP, up
to 9 px on Maris) — an implementation value shown on plates with two alternatives (0.5× and 2×); on world-island
sheets (Stage H) the amplitude is relative to the 8-km world cell (the licensed elaboration below the drawn cell).
**Constraints (hard):** per-body area conserved within ±0.5%; the drawn lake islands (LP 11, Alturasia 9, Karas
Guran 7, Arisca 1, Kal Ushar 1; none in ET, Kethara, Maris, Kal Torith, Sironia) are shores too — feathered, never
removed, never merged, never added (R84-4: the drawing decides); sealed lakes never come within the R12 sill of the
sea; the authored Minith throat section, fjord mouths (R13), channel/river mouths, the Carrand falls outlet, cliff
arcs (R23-3), craters, the R78-2 rim band and world-only island seeds are held; no shoreline may cross a protected
channel bed; lake rings/ports are re-derived from the new outline. **Outputs:** partition v17 (classes, lake ids,
rings, ports, sills, island ids), the heights adjusted on the ±band only (land gained takes the local shore height
+ the plains formula; land lost becomes water at the body's level), a shoreline diff plate per sheet (1:1 crops of
the busiest coast, a great lake with islands, a fjord coast, the throat), and the per-body area ledger.
**Gates:** area ledger; I5 zero lake–sea contact; protected features bit-exact; the island count per lake unchanged;
compactness per lake body reported (the author's "lobeness" measure: target below the drawn value, above 0.15).
**Order:** Stage G runs FIRST on each sheet (the partition v17 is what Stages C–F consume), after a one-sheet pilot
(LP: the Carrand system with its 11 islands, the throat, the fjordland) for the author's amplitude pick.

## H. World islands (`l3_island_sheet_v1.py`; ADQ-77/78)

One native sheet per body (Titha, Mon Alar, W-ISL-02, 03, 04, 06) at the chosen km/px (assumption until answered:
1 km/px): coastline from the world art, feathered per Stage G at the world-cell amplitude; interior from the
authored layout (Titha: `op_cone` 6,500 m shield, the 500 m plateau, cliffed south tip, N/W plains, NW reef as
bathymetry) or the hotspot-age recipe (older shields with radial canyons; Mon Alar as a volcanic plateau), each
delivered as a plate + table for correction before any heights are produced; then Stages C–G; then their own L8
routing on the native sheet (retiring `c1_l8_world_islands_v1`'s stitch routing); gazetteer ids carried.

## I. Assembly

Stitch v2 (`c1_world_stitch_v2`: LP v16 lineage + heights v17 + partition v17 + the island sheets, area-preserving
land rule per ADQ-29's option kept), the connectivity and Titha-datum rechecks, the physics mask v2, L8 stage B
re-route on every sheet and island (route driver v16 on the pass-2 climate; repeated in pass 3), the R21 anchor
plates and the continent-scale plates beside the US/Europe references, the author's sheet sign-offs, the
preservation routine, the registry, then the deferred wind decisions and pass 3 (R83).

---

## Gates that stop the chain (any one red = refused, generation set aside)

protection bit-exact · ceilings zero exceedance · at-ceiling share < 5% per range · per-body shoreline area ±0.5% ·
lake–sea contact zero · drawn-island count per lake unchanged · outlet-connected 1.0 · band relief per family inside
the Stage-A band (or, without Stage A, inside the author-signed pilot band) · lone identity (one summit per lone) ·
the block-mean report written · PROVENANCE.json present.

## Order of work

G pilot (LP) → G rollout → A (if ADQ-81) → B → C → D pilot (LP, ET; the ADQ-55 amplitude candidates become K/U
candidates) → sign-off → E → F → D–F rollout (nine sheets, overnight batches) → H (after ADQ-77/78) → I.

## Open decisions the stages run under (assumptions until answered)

ADQ-75 envelope = crest height (assumed); ADQ-77 1 km/px (assumed); ADQ-78 hotspot-age recipe (plates for
correction); ADQ-80 block means fall, pass 3 consumes (assumed); ADQ-81 DEM download (needed for Stage A);
ADQ-82 native first; ADQ-83 glacial where flagged or above the snowline (assumed); the Stage G amplitude (a pilot
plate).
