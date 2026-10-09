# Cëaroi terrain-detail & erosion proposal — rev 2, 2026-09-20

**Status: APPROVED — R29 (2026-09-20): all four gating questions answered
(districts derive-and-correct; full A/B/C comparison; latitude/altitude climate
proxies only; bathymetry proofs during this phase). Implementation active from
step 2 (engine repairs).** Rev 2 integrates:
all **15 land + 8 bathymetric** references now in `Review/3rd party Reference
images/`; the ChatGPT review (`ChatGPT/CEAROI_TERRAIN_DETAIL_COMPARISON_2026-09-20.md`)
and its independent `CEAROI_REFERENCE_FIRST_DETAIL_PROPOSAL_2026-09-20.md`; the
author's district-variability and post-climate-feedback directives; and the
bathymetric reuse directive (R28 addendum). Rev 1's six-reference analysis is
superseded. The v13 base and all upstream canon stand.

**Engine findings F1/F2 from the ChatGPT review were INDEPENDENTLY REPRODUCED
by the integrator against the live module before adoption** (F1: the router is a
flood-parent tree, not steepest-descent D8 — the 3×3 counterexample picks the
diagonal; F2: deposition can raise a downstream cell 10.2 m above its donor with
a perfectly balanced budget — [30, 29, 0] → [30.4, 40.6, 0]). F3 (scalar
geometry in the pilot driver), F4 (no derived stability bound; the calibration
v5 explosion was this), and F5 (the rev-1 texture gate rewards noise) are
accepted as charged. All fixes are committed below.

---

## 1. The reference style contract (15 land + 8 bathymetric)

### 1.1 Land ingredients (S1–S8)

| # | Ingredient | Prime references |
|---|---|---|
| S1 | **Slope fabric** — fine spur/ravine combing perpendicular to every significant slope; stated in PHYSICAL units: ~3–15 km wavelength, amplitude tens-to-hundreds of m by province (F5 fix: metres first, pixels second; at LP spacing 2.25×1.84 km that is ~2–8 px) | Alps, WA, island sheet, AVIF |
| S2 | **Dendritic valley trees** — connected branching networks with feathered heads dissecting massifs and plateau edges; coherent remnants between | Alabama, WA, OR, Hells-Canyon corner |
| S3 | **Province differentiation** — the map-making ingredient: dense alpine fabric ≠ smooth-topped canyon-cut plateau ≠ veined quiet plain ≠ scarp-and-basin ≠ fluted cone. Within-state contrast (WI driftless vs glaciated) shows provinces need not follow big-feature boundaries | WA, OR, WI, TX |
| S4 | **Depositional flats** — smoothness *placed* by sediment routing (valley floors, basins, coastal plains), never global | WA, OR, GA |
| S5 | **Ridgeline coherence** — crests as connected spines with spurs; at Alps scale, whole-range ridge organization | Alps, island, AVIF |
| S6 | **Structural direction** — folded trellis ridges: long sinuous parallel ridges, longitudinal valleys, selective water gaps. Requires an explicit structural orientation field; terrain classes alone cannot express it (review F6 concurred) | Pennsylvania, AVIF |
| S7 | **Glacial/lake province** — lake-dotted moraine surfaces, kettle/kame texture, low-relief hummock; lake margins articulated | Minnesota, Wisconsin |
| S8 | **Quiet veining** — very low relief with COMPLETE fine drainage coverage at low amplitude; escarpment steps as province edges | Kansas, Texas, Georgia coastal plain |

Caveats adopted from the review: these are finished maps, not DEMs — colour,
lighting, exaggeration and compression mean numeric texture bands must come from
scaled DEM analogues or an approved candidate tile, never from image RMS. And
"no global smoothing" stands as the one prohibition.

### 1.2 Bathymetric ingredients (B1–B7), from the 8 new references

| # | Ingredient | Prime references |
|---|---|---|
| B1 | **Shelf** — broad smooth low-gradient terrace, sharp shelf break; fine low-amplitude features (ripple fields, cross-shelf channels) | Monterey chart, Gulf of Mexico, labeled 3-D shore |
| B2 | **Slope canyons** — dendritic submarine canyon systems of VARYING extent (few cross the whole shelf); tributary-fed, feeding fans | Monterey (canyon+tributaries), Gulf (DeSoto) |
| B3 | **Abyssal plains & fans** — the smoothest surfaces on the planet (turbidite fill), punctuated by seamounts/knolls; hummocky salt/slide provinces as local texture | Gulf (Sigsbee/Mississippi fan), SW Indian Ocean |
| B4 | **Ridge + transform fabric** — segmented linear spreading ridges offset by perpendicular fracture-zone scars: STRUCTURAL direction fields again (the S6 machinery, underwater) | Heezen-Tharp-style global, SW Indian Ocean |
| B5 | **Hotspot island-to-abyss continuity** — volcano flanks continue smoothly underwater with debris aprons; chains along tracks (directly: the R15-5 hotspot volcano, Titha) | Hawaii |
| B6 | **Trenches/escarpments** — deep linear asymmetric troughs and steep escarpments where L2 tectonics dictates | Gulf (Sigsbee escarpment), global sheets |
| B7 | **Polar basins** — ridge systems and shelf seas under ice (Polnaria's ocean) | Arctic floor sheet |

### 1.3 The unifying observation

Land S6 (trellis) and sea B4 (ridge+transform) need the same operator (linear
fabric driven by a structural direction field). Land S4 and sea B3 are the same
operator (sediment-placed smoothness). Land S2 and sea B2 are the same operator
(dendritic carving toward outlets). **Province recipes differ; the toolkit is
one.** This is the corrected form of rev 1's overstated "OP-CARVE unchanged"
claim, aligned with review F8: shared geometry/kernels/provenance, separate
process drivers, separate acceptance cases per environment.

---

## 2. Verified defect base (what must be fixed before any calibration)

From the ChatGPT review, verified or accepted, mapped to work items:

1. **F1 (verified):** rebuild receivers as true steepest-descent on the
   conditioned surface with physical neighbour lengths, after priority-flood
   conditioning; keep the flood tree only for fill. Add the 3×3 counterexample
   + a network-orientation fixture.
2. **F2 (verified):** deposition must respect donor elevations (cap against
   incoming donors or coupled floor-fill), with routing re-evaluated after
   deposition and a separate BED-CONNECTIVITY gate (a balanced budget does not
   prove downhill topology — new lesson, adopted).
3. **F3 (accepted):** engine accepts per-cell area and local step/diagonal
   lengths (the geometry library already computes them); drivers must never
   pass mid-sheet scalars (LP land-area error was 115.9 vs 96.2 Mkm²).
   Diffusion exchanges VOLUME across faces, divided by receiving-cell area.
4. **F4 (accepted):** derive diffusion substeps from spacing and the nonlinear
   flux derivative (or go implicit); convergence tests under timestep and grid
   refinement; no output clipping. Precedes any finer-resolution experiment.
5. **F5 (accepted):** the acceptance suite replaces "high-pass RMS must rise"
   with: physical wavelength-band relief (several bands), network connectivity
   and branching/spacing statistics, ridge continuity, directional bias,
   drainage-overlay inspection, quiet-control areas that must STAY quiet, and
   province-specific bounds taken from scaled DEM analogues. RMS demoted to a
   diagnostic. 1:1 fixed-light hillshade plates remain the visual gate.
6. **F7 (accepted):** the kron/block staircase exists in the approach field,
   plateau uplift and coarse-EDT upsampling too, not just the noise — the
   detail generation corrects each contribution explicitly (documented per
   patch), without regenerating the approved base's broad shape.
7. **Docs (accepted):** manifest single-pointer fix (done with this rev);
   derivation 20 corrections (routing claim, diffusion conservation, Kc/dep
   constants, declined-pilot status); lessons updates per review §6.

---

## 3. Goals of the final topography stages (G1–G9)

G1–G7 stand from rev 1 (reference-class realism at 1:1; canon/protections
bit-exact; R24 magnitudes as dissection; hydrological soundness; S7-06
provenance regime; cross-sheet consistency; bathymetry-serving operators), with
G1 now judged against the 23-image contract and G4 hardened by the new
bed-connectivity gate. Two goals added from the author's directives:

- **G8 — District-scale variable geography.** Each continent reads as a set of
  distinct geographic districts (province recipes + structural fields +
  parameter draws varying BY DISTRICT), the way Washington or Wisconsin carry
  several distinct terrain characters inside one frame. Districts are data (a
  district map raster + per-district recipe table persisted with the
  generation), so they can be reviewed on a plate, corrected by the author,
  and consumed later.
- **G9 — Post-climate fine-detail feedback (planned second pass).** After L8
  hydrology, L7 Köppen and L9 storms, a feedback pass adds TRUE district-level
  detail informed by climate (aridity-dependent drainage density, glacial
  landform families, storm-coast articulation). THIS run must therefore
  (a) persist its intermediates — drainage graphs, K/structure/direction
  fields, district map, recipes, seeds — so the later pass can locally re-run
  operators rather than starting from pixels; (b) stay conservative where
  climate would decide (see Q3 to the author): texture whose FAMILY depends on
  climate should not be irreversibly baked in against a future Köppen result.

---

## 4. The pipeline (rev 2)

Operator library as rev 1 (OP-NOISE / CARVE / FABRIC / RIDGE / FLOOR / CONE)
with rev-2 upgrades: OP-CARVE takes a drainage-graph input/output (inspectable
intermediates, per the review's integration row); a new **OP-STRUCT** supplies
structural direction fields (folded-ridge trellis on land, ridge+transform at
sea, fracture trends); OP-RIDGE consumes OP-STRUCT and demonstrates its
crest-vs-flank relation to the R24 band on a concrete example before rollout;
volcano cones get mild irregular radial drainage (review F6's correction of
rev 1's "no dendrites" absolutism).

**Implementation order (adopting the review's §5 with the district goal woven
in):**

1. Baseline hygiene: manifest pointer fixed (done); source/input hash set
   frozen for the detail generation.
2. Engine contract repairs (F1–F4) with the review's counterexamples as
   fixtures, plus scalar-vs-spatial K and outlet/protection semantics.
3. Detail inputs, no base rebuild: **district map v1** (derived from treatment
   classes + structure + authored notes; plate for author correction),
   structural orientation fields where justified, drainage graph extracted
   from v13, water nodes/ports (lake-ring crossing contract — review F8: legal
   connection ports through the 3-px seal so fine tributaries can reach
   lakes), protection core + transition masks, target physical bands, named
   crest sites.
4. **Bounded comparison** on identical frozen patches (count fixed in
   pre-flight): (A) corrected seeded incision, (B) graph-constrained
   dissection + gentle refinement (the reference-first design), (C) cheapest
   useful hybrid. Judged on the F5-fixed metric suite + 1:1 plates.
5. **Six land cases**, not one: mountain/spurs (Alps/WA); folded trellis (PA);
   plateau edge (WA/OR); quiet veined plain (KS); volcanic cone; large-lake /
   coastal margin (MN/WI + peninsula ref). LP where the family exists, another
   approved sheet where not; northern/polar geometry and one shared-boundary
   regression before world rollout.
6. Author review per the plate standard (fixed-light overview, 1:1, enlarged
   crop, drainage overlay, cross-section, low-frequency difference) —
   acceptance = appearance + protected topology + stage-correct bounds +
   crest distributions + bed connectivity + directional/artifact checks.
7. LP re-pilot through all gates → the remaining sheets → Sil (R8-3) →
   post-erosion drainage/partition rechecks → stitch.
8. **Underwater proofs during this phase** (if author confirms Q4): (i) a
   continental-margin case — shelf, canyon, fan (B1–B3) against the Monterey
   and Gulf references; (ii) a ridge/transform/abyssal case (B3–B4). Plus the
   Minith Strait profile as its own validated case (R15-3). Reconciled L2
   inputs; separate acceptance cases; longitude-wrap and world-grid geometry
   (the routing kernel gains a wrap option for world-grid use).

Resolution policy (review §5.9 adopted): native grids first — no
multiresolution tiling until a native-resolution candidate demonstrably cannot
carry a required feature width; the 100 m fantasy (≈555 GB/field) is not a
default. The G9 feedback pass is the natural place for selected-district
refinement tiles if ever needed.

---

## 5. What is asked of the author (Q1–Q4 posed with this rev)

1. **District definition** — how are districts drawn? (derive-and-correct on a
   plate is recommended; a drawn intent overlay is the alternative).
2. **Comparison scope** — run the full A/B/C on six cases, or a trimmed
   variant.
3. **Climate coupling now vs later** — how much climate-dependent texture may
   this run bake in before Köppen exists (latitude/altitude proxies vs
   climate-neutral families reserved for the G9 pass).
4. **Bathymetry proof timing** — during this phase vs after the stitch.

Approval of this rev + the four answers starts step 2 (engine repairs) at
once; nothing re-opens upstream canon.

---

## 6. Marine annex (R30, 2026-09-20)

`ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md` is ADOPTED as the
governing marine annex inside this plan (R30). Binding consequences for the
work this proposal schedules:

- **State contracts now, not later:** the shared operators keep bed elevation,
  water-surface elevation and water-body identity as separate fields; depth
  exists only inside water masks; marine depressions are REAL and are never
  priority-filled into a drainage surface (the engine's fill/route API grows an
  explicit basin-preserving mode + longitude wrap during the F1–F4 repairs, so
  the marine proofs P2/P3 exercise the same repaired kernels).
- **Materials: ** bedrock + nonnegative sediment thickness with material
  classes; the land K×0.75 / 45° / 8–12% numbers are land canon, not marine
  constants.
- **Passages:** Minith and the northern controls carry sill-depth / wetted-
  width / cross-section contracts at every consuming resolution.
- **P1–P3 proof scope** for the R29-authorized marine cases; the 25-family
  catalogue with core/conditional/later priorities and the coverage ledger
  govern later marine production; gates 1–10 of the annex apply.
- **R30-2 northern current-steering:** the northern seas are built so
  bathymetry steers warm inflow along the fjord coast (coastal trench route,
  isobath steering, sill gates, recirculation basins — the author's Norway /
  North Atlantic references), realizing the designed warm-water gating; L4
  verifies; BREF-09-format plates (currents + isobaths together) review it.
