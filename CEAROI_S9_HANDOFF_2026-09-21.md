# Cëaroi — handoff to session S9, written 2026-09-21 (end of S8)

For whoever picks this up next. Read `AGENTS.md` first, then
`CEAROI_CURRENT_STATE_MANIFEST.md` (the only current-build pointer; trust
it over any prose, including this file's). This supersedes
`CEAROI_S8_HANDOFF_2026-09-20.md` and the mid-session draft of this file.

## 0. The one-paragraph version

S8 ran from "OP-STRUCT not yet started" to **a stitched planet with proven
marine machinery**: the district-transition audit adopted with every DT
defect repaired at source (R32; districts v7, engine v4); the DT-01
contract regime closed end-to-end (576/576 pair contracts, instance
resolution v9/v10, freeze+loader gates); OP-STRUCT/OP-NOISE/drainage-graph
built and approved; the six A/B/C cases run twice (R36: **recipe A
carries**, with corrections); the LP re-pilot and the full **eleven-sheet
v14 rollout ALL GATES GREEN and author-approved** (R40) with the R38-2
tinted plate standard; the ET-61 river corrected to the author's red line
(R39); Sil craters cut at exact canon floors (v15); final rechecks green;
**the world stitched** (481×1024, 159,547 land cells, 0 conflicts/holes,
Titha peak datum, connectivity ledger). Then the marine chapter: **proofs
P1–P3 all green** (synthetic margin + slow-spreading ridge; Minith on the
authored controls), the Minith throat AUTHORED after the width finding
(R42-1: 100-km section, 2–10 m shoulders + rocks, 60 km passable, −500 m
floor — realized and gated in `p1_minith_v2`), and the **stage-A L2
registry anchored** (R42-2: Farhold hotspot = Titha+3; arcs Fain / Deep
Channel / Anasura; CB-01 Lishan-under-Palantine from R35-4). Also: rift
hard canyon (R35-1, the 1/3 rule), the island gazetteer authored round 1
(R41: 73 names, 52 groups), the LP glacial overlay (R33), Polnaria's
graticule-furniture partition fix (partition v4).

## 1. Current build (the manifest is authoritative)

- **World elevation:** `world_stitch_20260921_v1` (ocean flat pending
  bathymetry), assembled from **LP v15** (craters) + **ET
  heights_v14_20260921_v2** (corrected river) + nine v14 sheets; bases
  heights v13 (ET rebuilt `heights_v13_20260921_v5`; Polnaria v4).
- **Districts:** chain v10→v9→v8→v7 (all instance contracts RESOLVED;
  loader `cearoi_districts_loader_v1` is the only door, 8 fixtures).
- **Contracts:** `boundary_contracts_20260920_v4.json` — 576/576.
- **Freeze:** `detail_stage_freeze_20260921_v7.json` (loader-verified).
- **Marine:** `marine_proofs_20260921_v1/{p1_minith,p1_minith_v2,
  p2_margin,p3_ridge}`; `l2_marine_registry_v1.json` (stage-A anchors).
- **Islands:** `island_ledger_20260920_v1.json` +
  `island_gazetteer_authored_v1.json` (+ the author's CSV verbatim).
- **Rulings through R42.** Derivations 22–27.

## 2. What S9 starts with, in order

1. **Stage-A completion (author-paced):** trench locations for the three
   canonical depth targets (−12,000/−11,800/−11,500), spreading axes /
   transforms / crust map (the old tectonic docs disagree — reconcile
   with the author, never silently), arc-trench pairing for ARC-01..03,
   Farhold track direction, Northern Sill/Sea Wall dimensions
   (PASS-NORTH), Titha layout (R15-5). All anchors + open items are in
   `l2_marine_registry_v1.json`.
2. **Bathymetry production** under the R30 annex once stage-A geography
   lands: the proven P2/P3 machinery (marine CARVE/fabric/drape through
   the v4 kernels) + the coverage ledger + gates 1–10; the Minith and
   northern face contracts feed the coarse circulation grid.
3. **L4+ climate** on the stitched world — independent of bathymetry
   detail for a first pass (the L4 solver consumes the face contracts at
   passages); master prompt §6–7 governs layers/deliverables/seasonality.
4. **Author items open:** ADQ-6 remainder (W-PEN names, Carrand lobe
   confirm, drainage marks), ADQ-7 remainder (Titha layout, pairing),
   ADQ-8 (fertile plains, Phase D), island naming later rounds (unnamed
   chains/islands, R41), Sil-crater + world-stitch plate glances if not
   already given.

## 3. Lessons this session (reflexes for S9)

1. **Verify audits/counterexamples at source before adopting** — all 8 DT
   findings reproduced line-by-line; two pilot attempts REFUSED by their
   own gates were the machinery working, and each refusal is preserved.
2. **Gates must read the thing itself, not a proxy.** The course gate
   evolved pixel-walk → polyline-sampling → protected-bed carryover
   (realized meanders stray 20+ px from stored course lines; ET-61's
   polyline reads the pass WALLS). Channel cells ⊂ protect ⇒ V8/V10/V11
   carry over verbatim.
3. **The author's marks overrule measurements** (the "only measured pass"
   was the wrong pass — R39; the "narrowest" registered line sits in a
   325-km drawn strait — R42 authored the throat instead). Digitize marks
   to exact data immediately; record coordinate AXIS ORDER (the R16
   registration is (x,y) — a (y,x) read lands inland).
4. **Flat grayscale is retired for terrain review** (R38-2): hypsometric
   tint × hillshade; overviews carry provinces, texture is judged at 1:1;
   marine plates use the depth-ramp renderer (`render_bathy`).
5. **Resolution beats bypass**: the DT-01 terrain gate opened by FILLING
   instance contracts (v9/v10), never by skipping the loader.
6. **Sparse generations + loader chains** (v8 LP → v9 LP → v10 ten;
   heights v13 ET v5; v14 ET 20260921) keep corrections cheap without
   breaking immutability; every freeze supersession is a NEW file.
7. **Marine method:** route on a noise-textured surface or D8 walks
   straight lines; passage proofs need an explicit strait DOMAIN
   (connectivity alone follows any ocean detour); width gates measure
   transverse to the local thalweg; watch threshold interactions (a
   "bank" formula bottoming below the deep threshold classified the
   whole strait deep).
8. **This host:** author-opened image files lock republishing (publish
   under a new name, retire later); >10-min runs go through PowerShell
   Start-Process + progress log + a grep-waiter or Monitor (Bash tool
   caps at 600 s); backticks inside bash-quoted python strings get eaten
   by command substitution — write coordination files with the file
   tools; console displays mangle ë/’ but the stored UTF-8 is fine —
   check codepoints, not prints.

## 4. Where things live

`rf1/`: world_stitch_20260921_v1 (elev+owner+ledger+plates),
heights_v15_20260921_v1 (LP craters), heights_v14_* (detail sheets),
heights_v13_20260921_v5 (ET rebuild), marine_proofs_20260921_v1,
l2_marine_registry_v1.json, boundary_contracts_*_v4, opstruct_20260920_v1,
drainage_graph_20260920_v1 (+ 20260921_v2 ET), glacial_overlay_20260920_v1,
island_ledger/gazetteer files, detail_stage_freeze_20260921_v7,
final_rechecks_20260921_v1, authored_drainage_v2, lp_rift_canyon_*.
Detail cases + round 2: detail_cases_20260920_v1, detail_round2_20260920_v1.
Derivations 22–27 in `modeling/derivations/`. Review plates in
`Review/overlays and ai output/` (tinted `*_v14_plate.png`, marine
`marine_p*_plate.png`, gazetteer `*_island_gazetteer_plate.png` +
`lp_islands_*.png`, confirm plates for craters/river/canyon/stitch).
All prior generations preserved in place — the S7-06 guards refuse
overwrites; write NEW generations.

## 5. Backups

`backups/S8_2026-09-21/S8_docs_scripts_snapshot.zip` (2.1 MB, 62 items) —
root docs, rulings, prompts, scripts, derivations. The author's island
CSVs were FILE-LOCKED (open in Excel) at backup time and are excluded;
the round-1 CSV's verbatim copy is already preserved at
`rf1/island_gazetteer_author_round1_20260921.csv` (hashed in the ingest).
Data generations preserved in place under `rf1/`, immutable.
