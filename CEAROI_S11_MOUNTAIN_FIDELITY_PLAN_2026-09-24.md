# Mountain fidelity plan: fine detail at continent scale on every sheet and world island (2026-09-24)

**Authority:** the author, 2026-09-24, on the three newest references (`us-topography-map`, `Detailed Topography Map of
Asia`, `shaded-relief-map-of-europe`) and the rest of the folder: *"Note how their is fine detail in mountain ranges
even at a continent scale. What we have our blobs with the occasional random large valley, or noise carving. We need
to replicate the level of fine detail seen in these maps on our topo base before it is final and locked. The plains
and foothills … are starting to look good, although we still have lakes that are composites of straight lines … the
mountains are the feature that has the lowest fidelity … build a plan to bring this level of detail to EACH continent
map and world island."*

This is the §3a/§2 step: diagnosis measured, prior work analysed, method forks and questions posed. **Nothing is
adopted; no production generation was made.** Probe plates are in `Review/overlays and ai output/S11_mountain_plan/`
(with a provenance sidecar); the probe scripts are in `scripts/_s11_patchers/`.

---

## 1. Diagnosis, measured

### 1.1 Why the mountains are blobs (the mechanism)

`l3_heights_v13_v1.py` l.259–276: a range's height is `base + (envelope − base) × skirt_lift(d)` where `d` is the
**distance to the stamp edge** (`distance_transform_edt` of the range mask), raised to 0.55 and feathered at the skirt.
That is, by construction, a smooth dome whose crest is the stamp's medial axis and whose flanks are radial ramps. Lone
mountains are the same with a summit profile. Then v14 added a slope fabric (S1 comb) and ten engine steps at the R24
"moderate" magnitude: on a dome with no uplift, stream-power erosion can only *lower* it, and ten steps at K 4–6e-6
cut valleys of 7 m mean / 24 m p90 (derivation 25). The engine (`cearoi_erosion_v4`) has **no uplift term**; nothing
in the chain ever built the ridge–valley organisation that a real range has.

### 1.2 The gap against the references, at matched km/px

Hillshade brightness is a proxy for slope, so its texture measures the *scale structure* of the visible relief
independent of colour. High-passed (> 60 km removed) brightness RMS and its share by wavelength band, reference maps
at their native pixels vs our windows as fixed-light hillshade with no exaggeration
(`S11_mountain_plan/mountain_texture_matched_scale.png`, `texture_report.json`):

| surface | km/px | HP texture RMS | share 4–10 km | 10–25 km | 25–60 km |
|---|---|---|---|---|---|
| Europe relief, Alps | 1.8 | 0.120 | 0.43 | 0.32 | 0.18 |
| Europe relief, Scandes | 1.8 | 0.109 | 0.41 | 0.36 | 0.17 |
| Europe relief, Carpathians/Balkans | 1.8 | 0.112 | 0.35 | 0.33 | 0.21 |
| US map, Rockies | 3.1 | 0.096 | 0.10 | 0.43 | 0.37 |
| **LP mountain window, v16 base** | 2.04 | **0.011** | 0.31 | 0.13 | 0.30 |
| LP mountain window, pilot C2 | 2.04 | 0.022 | 0.44 | 0.24 | 0.17 |
| **ET mountain window, v14 base** | 1.76 | **0.020** | 0.43 | 0.07 | 0.19 |
| ET mountain window, pilot C2 | 1.76 | 0.035 | 0.53 | 0.18 | 0.09 |

The reference renders carry vertical exaggeration (2–5×, unknown per map), so the RMS ratio overstates the gap by
that factor; even so, **our bases carry 5–10× less relief texture than the references and the pilot carve recovered
only a third of the distance.** The pilot's *distribution* across scales (C2) already resembles the Alps; its
*amplitude* does not, and its organisation is "one dome, a few valleys, fabric on top". The 10–25 km band, where the
references hold a third of their texture (the transverse-valley spacing of a real range), is where our base is
weakest (0.07–0.13). At whole-continent scale (`continent_scale_comparison.png`: LP and ET block-averaged to the US
map's ~3 km/px, no exaggeration) our ranges barely register at all.

### 1.3 What a real range has that the dome does not (the character to build)

From the three new references and the Alps/India/Himalaya/Norway/Appalachian sheets already in the folder:
1. **A continuous main divide** (crest line) with a branching hierarchy of spurs; peaks sit on it.
2. **Transverse valleys** cut 1–2 km deep into both flanks at a regular spacing (5–20 km at continent scale), each a
   dendritic tree; the range *edge* is a fringe of spur ends and valley mouths, never a smooth curve.
3. **Secondary sub-parallel ranges** inside broad massifs, separated by longitudinal valleys (structural control:
   the Carpathians, Zagros, the Rockies' front ranges).
4. **Plateaus** with quiet interiors and deeply incised edges (Tibet, the Colorado Plateau).
5. **Glacial sculpture** in high or cold ranges: U-troughs, lake-filled valleys, cirques, fjords (the Alps, the
   Scandes, the Rockies' high country).
6. **Foothill belts** where the dissection grades out into the plains (the pilot's plains recipe already meets this).

### 1.4 The lakes

`S11_mountain_plan/lake_outlines_vs_source.png`: the partition's lake edges track the drawn shorelines exactly, so the
extraction is not at fault. The drawn great lakes are soft-brush shapes: 4–12 gentle lobes and **no detail below the
lobe scale** (compactness 4πA/P² 0.61–0.78 for the smaller lakes; Earth's great lakes run 0.1–0.5 because their
shores carry bays, headlands, spits and islands at every scale). Sampled at continent scale, a lobed blob reads as a
polygon. R15-1 makes great-lake coastlines "accurate as drawn" at map scale and master prompt §3 licenses fractal
elaboration below the cell, so the fix is a **seeded fractal shoreline** on the drawn outline (normal-offset
displacement over 4–5 octaves from ~3% of the lake width down to one pixel, area conserved within ±3%, the drawn
outline as the mean, lake rings and ports respected), optionally with a few seeded islands and shoals per great lake.
The lake-bed field (pilot) then gives the render shelving shores. **ADQ-76.**

One note for the record: Ela Tarëm "lake 2" (the R75-3 author-sustained freshwater lake) is 77 px inside a mountain
stamp, where the extraction read the stamp's blue crevice shading as water (the partition docstring records that
failure mode). It is ruled, so it stays; it will render as a high tarn.

### 1.5 The world islands

`S11_mountain_plan/world_islands_on_world_art.png`: on the world map (8.06 km/px at the equator) Titha, Mon Alar,
W-ISL-02/03/04/06 are plain green shapes — **no stamps, no hills, no rivers, no interior at all**. Today they exist
only on the 65-km stitch as the plains formula plus Titha's peak datum. They have no native sheet, so "fine detail at
continent scale" needs one built for each. Their geology is ruled: all six are the Farhold hotspot group (R42-2,
R45-2/3), Titha the young active end, ageing NE along 041.9°. Titha's layout is authored (R45-5); the other five are
undrawn and unauthored. Mon Alar at ~307,000 sq mi is the world's second-largest standalone island — a hotspot body of
that size is an oceanic plateau (Iceland ×8, Kerguelen-class), not a single shield. **ADQ-77/78.**

---

## 2. Prior work (§3a): what exists, what it would be used for, where it conflicts

| what | when | use | conflict |
|---|---|---|---|
| `cearoi_erosion_v4` (Braun–Willett implicit stream power, sediment routing, nonlinear diffusion, per-cell K, exact per-cell frame; 21.5 s/step on LP) | S8, derivation 22 | **the engine of the plan**; needs an uplift term (a v5, or uplift applied between single steps) | none; R24's "moderate 8–12% crest lowering" was written for erosion without uplift and is superseded in practice by R28 ("magnitudes emerge from dissection") |
| `l3_heights_v13_v1` range domes + envelopes (R18/R20 calibration, R22 tiers, ADQ-14 envelopes) | S6–S7 | the crest **prior** (the dome's maximum is the stamp's medial axis) and the **crest caps** | none if the envelope is read as the crest height peaks reach; see ADQ-75 |
| `opstruct_20260920_v1` (ridge orientation tensor per 96-px block, coherence, `uplift_blk_m`) | S8, derivation 23 | the **structural direction** for secondary ridges and trellis; the scarp uplift steps | none |
| districts v10 + `district_targets_v2` (family per instance from class + climate) | S8/S11 | the per-province recipe (alpine / himalayan / cordillera / trellis / plateau / dissected / basin-range / …) | none |
| the S11 carve pilot v5 (plains pre-relief, runoff-weighted dissection, meanders, fans, floors, lake beds, gates) | S11 | **kept as the plains/foothills/floor stage**, run after the mountain stage | its mountain stage (micro scale + fabric on the dome) is what this plan replaces |
| `cearoi_operators_v1` (`op_fabric`, `op_ridge`, `op_carve`, `op_floor`, `op_cone`) | S8 | fabric and cone stay; `op_carve` is superseded by the LEM inside ranges | none |
| L8 p2d products (runoff, glacier steady state, `swe`) | S10 | runoff weights; the glacial mask (perennial SWE / glacier release) | the p2d climate is provisional (R83); the glacial mask is re-read after pass 3 |
| the legacy `modeling/render/terrain.py` (ridged multifractal + slope-aligned gullies + its own incision) | S3 (2026-09-16) | record only: its noise-relief approach is exactly the "noise carving" the author rejects; not revived (R10, cv2) | superseded |
| `guidelines/L3_topography_bathymetry.md`, the erosion proposal (2026-09-19), the terrain-detail proposal rev 2 (S1–S8 contract) | S5–S7 | the style contract stands (S1 fabric, S2 dendritic trees, S3 provinces, S5 ridgeline coherence, S6 structure) | the rev-2 pipeline never built S5/S6 at range scale; this plan does |

---

## 3. The method fork for mountains (ADQ-79; recommended: C)

**A. Procedural ridge network.** Skeletonise each range (medial axis of the stamp mask + structural direction),
grow a branching crest tree, place transverse valleys at a family-specific spacing, carve V/U cross-sections, add
spurs and fabric. *Fast (minutes per sheet), fully controllable, deterministic.* Tradeoff: the drainage is imposed,
not earned; flank texture tends to look "designed" (regular spacing, symmetric valleys); the reference character at
the finest scale (the feathered heads, the asymmetry of real basins) is the hardest to fake this way.

**B. Landscape evolution to steady state (uplift-to-envelope).** Run the engine *with uplift*: U(x) = U₀ × crest
prior (the v13 dome normalised per range) on mountain classes; each step z += U·dt, then implicit stream power +
sediment + diffusion; every N steps rescale U per range so the crest 99th percentile meets the envelope (a fixed
point); clamp at the authored cap at the end. The steady-state landscape of the stream-power law *is* the reference
character: sharp connected divides, transverse dendritic valleys, spur-and-ravine flanks, feathered heads, an
edge fringe. *Physical, produces every item in §1.3 except 3 and 5 by itself.* Tradeoff: cost (≈250 steps × 21.5 s on
LP ≈ 1.5 h; 15 h engine time for the eleven sheets, §6); the interior organisation is emergent, so a specific peak
placement needs a prior.

**C. Hybrid (recommended).** B with A's priors: the crest skeleton and the OP-STRUCT direction shape the uplift field
(uplift concentrated along the main divide, modulated by a ridge-parallel fabric at the family's secondary-ridge
spacing, trellis where the district says folded), plateaus as flat-topped uplift with an incised rim, then the LEM to
steady state, then a **glacial pass** where the L8 glacier field or the district's glacial flag says so (U-trough
widening, floor flattening, cirque bowls at valley heads above the snowline; lake-filled troughs feed the lake-bed
field), then the pilot's plains/foothill/floor stage, then the render fabric. The proof below is C without the
glacial pass.

**Why B/C answers the R28 demand and A does not:** R28 asked for erosion to *create* dendritic patterns. Dissection
of an uplifting block is how those patterns arise; no amount of carving on a static dome reproduces the hierarchy.

## 4. Proof on our data (the LP and Ela Tarëm mountain windows, 2,048 px, engine v4 + an uplift term)

Five runs in sequence, each kept (`S11_mountain_plan/lem_proof_v*_plate.png` + `_report.json`; scripts
`_s11_patchers/lem_proof_v1…v5.py`). Each is ~5 minutes per window at native resolution (1.5–1.7 s per step on
2,048²), so the full-sheet estimate in §6 stands. Band relief = RMS in the 2–6 / 6–15 / 15–40 km bands on mountain
cells, metres; base is the heights of record (LP 16 / 30 / 109, ET 15 / 34 / 129).

| run | construction | what it showed | lesson |
|---|---|---|---|
| v1 | dome start, free top, U₀ 1.2 mm/yr, 18-km cosine ridge modulation, 160 × 2e4 yr | crests ran to 10 km, block means +1.5 km; the modulation printed as parallel stripes | uplift must be balanced by erosion inside the run; a periodic modulation is a pattern, not a structure |
| v2 | dome start, **cap held every step**, U₀ 0.5, 300 × 2e4 | the dome interior (no drainage area) could not erode and filled to the cap: 50–54% of mountain cells at the ceiling (a mesa) | a dome cannot be dissected from the outside in a few Myr; the range has to be *grown* |
| v3 | **grown from a low start** (base + 0.12 × dome + noise), cap held, a fixed point raising U every 25 steps, 200 × 1e5 | at step 100 the bands were 79 / 208 / 307 (Alps order); by step 200 the fixed point had driven U to 4–5× the balance and the block filled to the cap (81% at ceiling) | never tune U against a clamped statistic |
| v4 | grown, **free run at a fixed U₀ 0.6 mm/yr, then a per-range linear rescale to the envelope** (exact for n = 1), 200 × 1e5 | crests at the envelope, at-cap share 1.6–3.9% (no mesa), bands **69 / 191 / 286 (LP), 59 / 185 / 269 (ET)** = 4–6× the base; mountain means −660 / −730 m; but the run had not reached balance (p99 still rising 9 → 16 km), so the uplift pattern printed through as whorls | the construction is right; K and U must put the balance *inside* the run |
| v5 | as v4 with **K ×4** (response time ∝ 1/K, relief ∝ U/K), modulation ±0.12, 300 × 1e5 | still not balanced: the free p99 reached 19.7 km at step 300 and 85% of mountain cells were at the (post-hoc) cap; after rescale the bands fell to 32 / 88 / 148 (LP) — the whole range had risen as a block | **the v14 erodibility table is three orders of magnitude below the balance regime**: with A in km², K 4–6e-6 gives a per-step relaxation a = K A^m dt / dist ≈ 0.002 for a 4 km² cell, so divides never balance; a steady state needs a ≈ 0.5–5, i.e. K of order 1e-3–1e-2 in these units (architecture §B) |
| v6 | **K ×1000 (the balance regime)**, 150 × 1e5 | **the physics balanced**: the mean fell while the crests levelled (LP p99 4.3 km, mean 0.8 km; ET 3.0 / 0.5 km), at-ceiling 1–3%; free-run bands 57 / 126 / 137 (LP), 48 / 100 / 111 (ET) before any rescale; **the ET window at 1:1 is a fully dissected mass — continuous divides, spur-and-ravine flanks, feathered edges, the Alps character**. The per-range rescale then failed on components whose free relief was near zero (scale ×5,000: the black patches on the plate) | the construction works in the balance regime; the rescale needs a guard (v7) and the free relief should sit near the envelope (K between the v5 and v6 regimes) so the rescale is mild |
| **v7** | **K ×250, guarded rescale** (clip 0.5–3; components with free relief < 10% of target left unscaled and flagged), 150 × 1e5 | **the decision plate.** Free relief already near the envelope (main-range rescale 1.05–1.43); at-ceiling 5.6–6.9%; bands **61 / 202 / 379 (LP), 56 / 194 / 313 (ET)** = 4× / 6–7× / 2.5–3.5× the base; crests at the envelope (p99 6,553 vs cap 6,943 LP; 5,462 vs 5,568 ET); mountain means −1,520 (LP) / −990 (ET) m; divides continuous (mean ridge component 68 / 54 px against 44 / 50 in v4); every outlet connected. Lone mountains were over-built by the free run and clipped at 0.5 then capped: flat-topped lones (the lone identity step in the architecture, §D.4) | the construction and the regime are settled; what remains is calibration (K, U, `acc_crit`, D per family against Stage A) and the lone/plateau recipes |

**What the sequence establishes.** (0) The decision crop `DECISION_et_mountain_base_vs_lem_v6_vs_alps.png`: the
dome becomes a dissected mass with continuous divides and feathered edges in one balanced run; what it still lacks
against the Alps is the **valley spacing** (the flanks dissect to the grid scale, a comb of 2–3 px rills, where the
Alps branch at 5–15 km) — the channel-initiation threshold and diffusivity that engine v5 adds (architecture §B).
(1) The engine can build reference-order relief at our resolution: the 6–15 km
band, where the base is weakest, reaches ~190 m in one run, and the crest cap and protections hold bit-exactly.
(2) The construction that works is *grow the range under uplift from a low surface, run to balance, rescale to the
envelope*, not *erode the dome*. (3) The parameters that matter are the balance ones (K, U₀, steps); they are what
Stage 0's DEM anchors and the LP pilot set, per family. (4) The mountain block means fall by 500–700 m on these
windows (ADQ-80). (5) The structural modulation must be weak or come from the district's measured fabric, not a
pattern; secondary ridges should be earned by the drainage where the uplift field is broad (a plateau-and-rim
recipe for the D08 family, a folded-uplift recipe only for the D04 trellis districts).

## 5. What must not change, and what will (the honest consequences)

- **Bit-exact:** coasts, lake rings and ports, authored courses and channel beds, craters, cliffs, the R78-2 band,
  the exception ledger's scope (R32-3).
- **Held:** the authored crest caps (R22 tiers, ADQ-14 envelopes) as the heights peaks reach; lone-mountain identity
  (a lone stays one summit; its tier cap holds).
- **Will change, by design:** everything *inside* a range below the crests — the valleys go 1–2 km deep where the
  envelope allows, the flanks become spur-and-ravine, the range edge becomes a fringe. The **mean elevation of
  mountain blocks falls** (a dissected range at the same crest height has less volume than a dome): tens to a few
  hundred metres at 64 km. The climate grid will see that. R83 already puts pass 3 (the full L4–L8 re-run on winds
  v10) *after* the carve, so pass 3 consumes the final topography; the R82-1 concern is met by ordering, not by
  conserving the dome's volume. **ADQ-80.**
- **R24's "8–12% crest lowering"** was written for erosion without uplift. Under uplift-to-envelope the crests sit
  *at* the envelope and the relief is created below them; the magnitude class becomes the valley depth (a family
  parameter, judged on plates). Recorded as superseding R24's number in practice, for the author's word. **ADQ-75.**

## 6. The plan, per sheet and island

**Stage 0 — calibration anchors (one day).** Real DEM statistics for the target bands per family (Alps, Southern
Alps, Zagros, Basin and Range, Colorado Plateau, Appalachians, Norway, Iceland, Hawaii, Réunion) from a public
DEM at 15–30 arc-seconds, so the per-family targets (valley depth, spacing, band relief) are measured numbers rather
than readings of exaggerated JPEGs. Needs a download (ADQ-81; ETOPO 2022 15" ≈ 1.5 GB or 30" ≈ 400 MB).

**Stage 1 — the mountain stage, pilot on LP + Ela Tarëm (2–3 sessions).** Engine v5 (uplift term; null regression =
v4), the uplift-field builder (crest prior × structural fabric × family recipe), the fixed point, the glacial pass,
gates (protection, caps, lone identity, block-mean report, band relief per family against the Stage-0 anchors,
network stats), plates at the R21 anchor sites and the six pilot windows beside the references. Author sign-off.

**Stage 2 — rollout to the nine sheets (2–3 overnight batches).** Engine time ≈ 15 h for 250 steps on all eleven
(the table below), plus the fixed-point overhead (×1.3) and the plains stage (minutes per sheet): **≈ 20–25 h wall,
sequential tracked runs, one sheet per run.** Polnaria on its azimuthal frame. Then the S11 carve pilot's stage
(plains pre-relief, dissection, meanders, fans, floors, lake shorelines, lake beds) on every sheet.

| sheet | shape | km/px | Mpx | mountain % of land | est. engine h (250 steps) |
|---|---|---|---|---|---|
| lp | 7572×8192 | 2.04 | 62 | 10.5 | 1.5 |
| ela_tarem | 8192×4914 | 1.76 | 40 | 11.0 | 1.0 |
| alturasia | 8192×8088 | 1.49 | 66 | 14.2 | 1.6 |
| arisca_ulthwain | 4722×8192 | 2.10 | 39 | 13.6 | 0.9 |
| kal_torith | 6790×8192 | 0.73 | 56 | 7.4 | 1.3 |
| kal_ushar | 5462×8192 | 1.24 | 45 | 12.2 | 1.1 |
| karas_guran | 8192×6768 | 1.78 | 55 | 13.8 | 1.3 |
| kethara | 8192×8156 | 1.77 | 67 | 9.3 | 1.6 |
| maris | 8192×8192 | 0.44 | 67 | 14.3 | 1.6 |
| sironia | 8192×8192 | 0.55 | 67 | 6.6 | 1.6 |
| polnaria | 8192×8192 | 1.23 | 67 | 12.0 | 1.6 |

**Stage 3 — the world islands (1–2 sessions after the layouts are answered).** A native sheet per body (Titha, Mon
Alar, W-ISL-02, 03, 04, 06) at a chosen km/px (ADQ-77): coastline from the world art, fractally elaborated below the
world cell (licensed, §3 / R5-4); interior from the authored layout (Titha, R45-5) or the hotspot-age recipe
(ADQ-78); the same mountain and plains stages; then their L8 routing on the native sheet (today they are routed on
the stitch). Titha's shield cone by `op_cone` at the authored 6,500 m, the 500 m plateau, the cliffed south tip, the
NW fringing reef as a bathymetry feature.

**Stage 4 — resolution (ADQ-82).** At 2.0–2.4 km/px (LP, Arisca) a 5–10 km valley spacing is 2.5–5 px: resolved but
tight; the references at 1.8 km/px show it at 3–5 px. Options: native only (the 707 m pyramid render adds cosmetic
fabric); or a **2× mountain refinement tier** for the four coarsest sheets (the range masks only, ~10–14% of land,
30 polishing steps at 2×: ~1 h per sheet).

**Stage 5 — stitch v2, the L8 re-route, sign-off, then the deferred wind decisions and pass 3 (R83).**

## 7. References requested (the author offered)

1. **A real DEM** (ADQ-81): permission to download ETOPO 2022 (NOAA, public; 15" ≈ 1.5 GB, or 30" ≈ 400 MB) — this
   turns "looks like the Alps" into per-family band-relief numbers and lets every plate carry a measured
   Earth comparison at our exact km/px. If no download: a GeoTIFF of any mountain DEM you can supply (SRTM 90 m or
   ETOPO tiles for the Alps, the Rockies, the Zagros, Norway).
2. **Top-down hillshade posters at 1–2 km/px** (if DEMs are declined) for the families the folder lacks at that
   scale: the Zagros (folded trellis), the Basin and Range (Nevada), the Colorado Plateau canyonlands, the Tibetan
   interior, Iceland and Réunion (hotspot islands, for Mon Alar and the older Farhold bodies), the Southern Alps of
   New Zealand (young, wet, glaciated), the Urals (old, low). The three new maps and the existing Alps/India/Himalaya
   sheets cover alpine, himalayan, plateau, cordillera and dissected uplands already.
3. **For the lakes:** any Earth great-lake shoreline you consider the right character (Superior, Ladoga, Baikal, the
   African rift lakes) — one image sets the shoreline fractal amplitude.

## 8. Questions (ADQ batch 5)

See `AUTHOR_DECISION_QUEUE.md` batch 5: ADQ-75 (envelope = crest height; R24's number superseded), ADQ-76 (lake
shorelines), ADQ-77 (island sheet resolution), ADQ-78 (island interiors), ADQ-79 (the method fork), ADQ-80 (mountain
block means and pass 3), ADQ-81 (the DEM download), ADQ-82 (the 2× mountain tier), ADQ-83 (glacial pass scope).
