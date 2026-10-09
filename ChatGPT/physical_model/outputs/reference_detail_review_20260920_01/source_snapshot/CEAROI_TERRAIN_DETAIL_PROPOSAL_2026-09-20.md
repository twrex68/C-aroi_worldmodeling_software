# Cëaroi terrain-detail & erosion proposal — rev 1, 2026-09-20

**Status: PROPOSAL (R14-5), awaiting author approval.** Supersedes the erosion
approach piloted in `erosion_lp_pilot_20260920_v1` (declined R28: it smoothed
instead of creating; measured high-pass texture loss 0.66–0.84× across classes).
The v13 base topography and everything upstream STAND (author-confirmed) — this
governs the detail/erosion stage only, and the tool architecture it commits to
is required to serve the later bathymetric layer (author directive, this date).

---

## 1. Reference style analysis (all six images, `Review/3rd party Reference images/`)

### 1.1 The original three (R28 set)

- **Alabama-rivers relief:** branching (dendritic) valley trees carved INTO
  uplands at every scale; uplands are *dissected plateaus* — ridges are what
  remains between valleys; escarpments feathered by tributary heads.
- **Island topo sheet:** ridge–spur–ravine articulation — main ridgelines
  throwing alternating spurs and V-ravines down each flank; sharp crests;
  crenulated foot contours; smooth lowlands by contrast.
- **US 3-D relief:** the same at continental scale, plus: even LOW-relief
  plains carry fine dendritic veining; mountains are defined as much by their
  valleys as by their peaks.

### 1.2 The three added 2026-09-20

- **Washington (Outlook style):** the most instructive reference.
  1. *Alpine dendritic fabric*: Olympics/Cascades flanks carry dense radial
     spur-gully texture — every slope articulated at fine (2–8 px at our
     scale) wavelength.
  2. *Province contrast*: heavily dissected mountains sit against the Columbia
     Plateau, which is nearly SMOOTH on top but cut by sparse, deep, discrete
     canyon systems (coulees). Two entirely different erosion signatures on
     one map, controlled by substrate.
  3. *Flat-floored depositional valleys* (Puget lowland, Yakima) between
     sharply textured uplands — smoothness is *earned by deposition*, placed
     where sediment goes, not applied globally.
  4. *Volcanic cones* (Rainier et al.) as a distinct class: smooth radial
     flutes, not dendritic fabric — texture treatment follows feature type.
- **Oregon:** confirms province logic and adds one more signature:
  *basin-and-range* — long LINEAR fault-block ridges (steep scarp face, gentle
  back slope) rising from playa-smooth basin floors. Sparse drama against
  smooth fill. Also: deep canyon dissection (Hells Canyon style) where rivers
  cross uplands.
- **Ridge-and-valley sheet (AVIF):** long parallel ridges with fine
  *herringbone* spur combing perpendicular to every ridgeline; broad smooth
  valley floors between; the fine slope-combing is what makes ridges read as
  mountains at map scale.

### 1.3 The style contract distilled

Every reference derives its realism from the SAME five ingredients:

| # | Ingredient | Where it appears |
|---|---|---|
| S1 | **Slope fabric**: fine ravine/spur combing perpendicular to every significant slope, 2–8 px wavelength | all six |
| S2 | **Dendritic valley trees** at a coarser scale, dissecting massifs and plateaus, with feathered heads | all six |
| S3 | **Province differentiation**: dense alpine fabric vs smooth-topped canyon-cut plateau vs veined plains vs linear scarp+smooth basin vs fluted cones | WA, OR especially |
| S4 | **Flat depositional floors** — smoothness placed by sediment routing, contrasting sharp interfluves | WA, OR, island |
| S5 | **Ridgeline coherence**: crests remain connected spines with spurs off the sides, not blob fields | island, AVIF, WA |

And one negative ingredient: **nowhere is there global smoothing.** Softness
exists only as depositional floors (S4) and cone flutes (S3).

---

## 2. Findings: why the declined pilot could not reach this

1. Its two blur components (global Gaussian denudation, diffusion) removed
   high-pass energy everywhere (measured 0.66–0.84×) — the exact opposite of
   S1/S2. 2. Its stream-power incision on the deliberately smooth v13 base had
   no heterogeneity to nucleate branching: convergence produced a few large
   stems, not trees. 3. Its authored crest scaling shrank peaks without adding
   structure (violating S5's "eroded, not shrunk"). 4. At 1:1, v13's own fine
   texture is a nearest-neighbor noise-grid artifact (kron 4×4 weave) —
   invisible at map scale, wrong up close; the detail stage must REPLACE it,
   which conveniently retires the artifact. 5. Review plates at 4–6×
   downsampling cannot carry S1-scale evidence — the author cannot judge what
   he cannot see (R28 addendum): **all detail-stage review plates include 1:1
   and ×2-upscaled hillshade crops henceforth.**

---

## 3. Goals of the final topography stages (what "L3 done" means)

The end state the detail stage must deliver, before the stitch and Phase D:

- **G1 — Reference-class realism at 1:1:** the five style ingredients present
  and judged by the author against the six references, per province.
- **G2 — Canon preserved exactly:** authored feature positions/extents (R7
  stamps, R22 classes), calibrated heights (R20 envelopes, R22 tiers, ±3%
  R23), lake surfaces and realized channels (R21/R25-4), rift full basin
  (R16-2/ADQ-9), cliffs/plateaus (R23), margins (F02) — protected classes
  remain bit-exact through every detail pass, gated as today.
- **G3 — R24 magnitudes honored:** ~8–12% crest lowering (per-feature,
  non-uniform, stable-seeded), dendritic valleys at stamp scale, deposition
  plains at range feet — with the crest reduction reading as dissection.
- **G4 — Hydrological soundness for L8:** every carved valley drains downhill
  to a water body or recorded sink; realized channels stay the trunk network;
  no new endorheic artifacts beyond recorded ones (extends invariants V8–V11).
- **G5 — Downstream contracts intact:** manifest-only inputs, masks not
  `elev<0`, per-sheet reports with seeds/hashes, generation immutability —
  the S7-06 regime carries through unchanged.
- **G6 — Stitch-ready:** texture statistics consistent across sheet borders
  (same operators, same per-province parameters, stable seeds keyed by sheet +
  feature so the world composite has no seams in character).
- **G7 — Every operator reusable for bathymetry** (§5).

---

## 4. Proposed detail/erosion pipeline (v2)

### 4.1 Architecture: field operators, composed per province

Small library of mask-scoped operators (each: stable seeds, protection
bitmask respected, physical units, publish-gated):

- **OP-NOISE** — proper multi-octave smooth noise (bilinear/spline
  interpolation; retires the kron weave). Products: erodibility fields K(x,y)
  (±50%), micro-relief seeds (metres).
- **OP-CARVE** — the v2 erosion engine's incision/routing core (compiled,
  proven) run incision-dominant: seeded K-field + micro-relief nucleation,
  epoch alternation (hard incision → whisper diffusion → incision), K/D ratio
  tuned per province for target drainage density. Produces S2 valley trees +
  S4 deposition floors (capacity routing as-built).
- **OP-FABRIC** — slope combing (S1): dense fine-scale incision pass at high
  drainage density on slope cells (slope > threshold), oriented by the true
  gradient — cheap variant of OP-CARVE at small amplitude (tens of metres),
  giving every flank its herringbone.
- **OP-RIDGE** — ridgeline extraction + spur seeding (S5): identify crest
  spines of range components (skeleton of the upper relief band), protect the
  spine at low amplitude, seed OP-FABRIC ravines perpendicular to it so spurs
  organize off coherent crests; apply the R24 per-feature crest draw as
  dissection depth around the spine rather than uniform scaling.
- **OP-FLOOR** — depositional flats (S4): valley-floor fill from the sediment
  budget (already in the engine), plus lake-margin and basin flats.
- **OP-CONE** — radial-fluted cone texture for the volcano class (hotspot
  island R15-5, Sil-adjacent features as ruled): smooth flutes, no dendrites.

### 4.2 Province mapping (S3) — treatment classes → operator recipes

| Province (from `treat` + masks) | Recipe |
|---|---|
| Range/lone massifs | OP-RIDGE + OP-CARVE (dense) + OP-FABRIC; crest draws per R24 |
| Hills / rough country | OP-FABRIC at R19 amplitude (±100→±200 by ink density — replaces the kron noise with real ravine fabric) |
| Plains | OP-CARVE sparse + low-amplitude veining (US-reference style); OP-FLOOR along trunk valleys |
| Plateaus (R23 patches) | smooth top preserved + OP-CARVE deep sparse canyons from edges (Columbia-style); feathered escarpments |
| Rift | floor texture kept (protected); shoulders get scarp-and-basin treatment (Oregon SE style), rim stays raised |
| Coasts/cliff arcs | protected; OP-FABRIC feathering on unprotected slope faces above |
| Volcano/crater class | OP-CONE (Sil craters remain post-erosion per R8-3) |

### 4.3 Gates (extends the current suite)

- Crest band (R24, per-feature draws) — as today, distribution reported.
- Protected bit-exact — as today.
- **V12 texture-creation:** high-pass RMS must INCREASE on flank/plain/hill
  masks (the failed metric inverted into a requirement), with band limits so
  it lands near reference-measured texture ratios.
- **V13 drainage soundness (G4):** all carved-valley thalwegs route to
  water/recorded sinks; realized channels remain local minima of their
  corridors.
- **Plate standard:** overview + anchors as today PLUS 1:1 and ×2 hillshade
  crops per province and a reference-style shaded-relief rendering.

### 4.4 Process

Tile-first development (benchmark tile + one plateau/plains tile), 1:1
candidates to the author against the references BEFORE any full-sheet run;
then LP re-pilot through the gates; then the ten sheets. Costs: operators are
the proven compiled engine + cheap passes; expect pilot-scale runtimes
(~12–25 min/sheet), measured before the wide run as always.

---

## 5. Bathymetry reuse (author directive, this date)

The bathymetric layer (after the stitch; L2-constrained: Minith deepens east
to 1,000 m+ deeps per R15-3, shelf/trench/ridge per the build instructions and
the bathymetry-pitfalls skill) needs, in operator terms:

| Bathymetric need | Reused tool |
|---|---|
| Power-law shelf ramps from coast | metric/EDT distance fields (`cearoi_metric_v1`, `edt_km_coarse_safe`) + a ramp profile — no new machinery |
| Submarine canyons cutting shelf/slope (real ocean floors are dendritically canyoned) | **OP-CARVE unchanged**: outlets = abyssal sinks, K-field seeded at shelf-edge; the engine is sign/context-agnostic (any float field + outlet mask + protection) |
| Smooth abyssal plains (no mottled noise, per the hygiene rules) | OP-FLOOR / masked deposition smoothing — placed smoothness, exactly as on land |
| Mid-ocean ridges, coherent and latitude-scaled | OP-RIDGE inverted (build a spine + flank fabric) + OP-NOISE for segment offsets |
| Trenches, strait profiles (Minith) | authored-profile carving via the channel machinery (`cearoi_channels_v1` courses + graded profiles — a trench IS a broad graded channel) |
| Seamounts/hotspot tracks | stamp/cone tools (OP-CONE) |
| Naturally shaped shallow seas | OP-NOISE + OP-FABRIC at low amplitude on shelf masks |

**Architectural commitments that make this real (enforced now):**
1. Every operator takes `(field, masks, geometry, params, seed_keys)` — no
   land-specific assumption baked in (no `z>0` tests, no hardcoded class
   numbers inside operators; class→mask mapping lives in the per-stage driver).
2. Geometry always via `cearoi_native_geom_v1`/`cearoi_metric_v1` (world-grid
   spherical steps for bathymetry — supported already).
3. Protection is always the caller's bitmask (bathymetry will protect straits,
   authored deeps, coast-matching shelf tops).
4. Stable seeds namespaced `(seed, layer, sheet/region, feature, …)` so land
   and sea draws never collide.
5. Gates and 1:1 plate standards identical in form.

---

## 6. What is asked of the author

1. **Approve this direction** (one word) — implementation then starts at the
   tile stage with 1:1 candidates against your references.
2. At the tile review: judge S1 fabric wavelength/amplitude and S2 valley
   density per province — these are the look-controlling knobs and they are
   yours.
3. Nothing else re-opens: v13 base, calibrated heights, channels, lakes, rift,
   protections, R24 magnitudes all stand.
