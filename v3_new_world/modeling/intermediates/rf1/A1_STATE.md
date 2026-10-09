# Phase A1 — RF1 native extraction state (S1, 2026-09-16)

Script: `modeling/scripts/continent_extract_rf1.py` (v1.0 + S1 fixes). Diagnostics: `scripts/rf1_diag_lstd.py`, `diag/`.
RF2 comparison baseline (regenerated locally — originals were lost with a cloud container): `intermediates/rf2_baseline/`
via `scripts/rf2base_*.py` (verbatim logic copies; LP reproduced the lost overlay exactly: 14.6/6.3/98/0.6/4.4).

## Commands (reproducible)
    python3 scripts/continent_extract_rf1.py lp "../../Review/Lishan and Palantine V2 flat no grid.png" --lstd 8 --win 5 --erode 5 --lone 10000 --anno "../../Review/Lishan and Palantine V2 no grid - freshwater lakes, drainage.png"
    python3 scripts/continent_extract_rf1.py alturasia "../../Review/Altruëasia v2 flat no grid.png" --lstd 8 --win 5 --lone 30000

## Author rulings this session
- R-S1-1 lstd window native 5 px (+2x2 opening native); other kernels physical size (rr).
- R-S1-2 lone-peak class = range-density blobs below the sheet's natural size break.
- R-S1-3 LSTD per sheet: lowest T in 8..20 with coast/lake-edge stamp FP <= 0.1%.

## Bugs found and fixed (S1)
1. Glyph pin-holes: blue-grey stamp shading passes B-R>15 -> ~20k (LP) / ~10k (Alt.) tiny "water" specks -> LAND holes -> LAND_ER shredded glyphs (root cause of LP's ad-hoc ERODE=2 and of native-window range collapse). Fix: small non-flat water touching glyph zone -> land.
2. Glyph faces as lakes (Alt. 227 bogus 144-481 px lakes): small water bodies touching mountain classes within the erosion margin -> land.
3. Falls marks: Sil pit glyphs in the Riftlands are black too; falls now = two largest ELONGATED black marks outside the Riftlands, asserted adjacent. Located at native (4604,1560) = RF2 ref x2.
4. Riftlands disc holes + rim notch (Sil glyphs read as lone peaks): fill holes + convex hull of the drawn disc; Sil crater glyph positions exported (`sil` mask + stats sil_xy_area).
5. Sweep FP metric initially used T-dependent exclusion -> replaced with fixed RF2-feature exclusion.

## Pending author sign-off (hard gate) — see chat
Deviations to confirm: LONE_PX per sheet (LP 10,000; Alt. 30,000 = clean gap 30k-120k); LP ERODE unified to 5 (no LP special case needed after fix 1); LSTD criterion non-binding (FP ~0 at all T) -> T=8 sweep floor; passes LP 10 (RF2 98), Alt. 0 (RF2 79).

## Final A1 numbers (for gate)
| | RF2 baseline | RF1 |
|---|---|---|
| LP land % of frame | 44.83 | 45.25 (IoU 0.988) |
| LP ranges / lone / foot % | 14.6 (incl. lone) / – / 6.3 | 11.74 / 3.51 / 4.02 |
| LP lakes % / bodies / Carrand | 5.57 / 55 / 4.70 | 5.48 / 7 / 4.65 |
| LP Riftlands % / passes | 0.6 / 98 | 0.58 / 10 |
| LP Sil glyphs (x,y,px) | – | (5216,2932) (5074,3024) (5224,2806) (5375,3014) |
| Alt. land % of frame | 34.33 | 34.59 (IoU 0.989) |
| Alt. ranges / lone / foot % | 9.8 / – / 3.9 | 10.50 / 3.82 / 2.97 |
| Alt. lakes % / bodies / passes | 2.2 / – / 79 | 1.58 / 6 / 0 |

## R-S1-4 (author, 2026-09-17): passes reintroduced next to lone peaks
Pass flanks = any two mountain segments (RANGE or LONE, >= rr(10)^2 px). Each pass carries a flank type in
stats `pass_xy` [x, y, type]. Prior range-only outputs backed up in `_pre-rerun/*_rangeflank-passes.*`.
Numbered review maps: `_passes_rf1_<slug>.jpg` (scripts/rf1_pass_map.py).
| | range-range | range-lone | lone-lone | total |
|---|---|---|---|---|
| LP | 8 | 21 | 34 | 63 |
| Alturëasia | 0 | 1 | 2 | 3 |
Note: range-range fell 10 -> 8 because lone blobs now join the closing step, which absorbs two gaps into larger
closed regions. Detector limit is unchanged from RF2: only gaps <= rr(12)^2 px that a rr(12) closing seals
(~50 km on LP) count - wide drawn gaps between big ranges remain open plains, not passes.

## R-S1-5 (author, 2026-09-17): author-marked passes + pass geography spec
Source: `Review/Edited_passes_rf1_lp.jpg`, `Review/edited_passes_rf1_alturasia.png` — yellow parallel strokes drawn on
the half-res pass maps. Extraction: `scripts/rf1_manual_passes.py` (difference vs unedited map, yellow test, stroke
grouping; MERGE 60 half-res px) -> `<slug>_manual_passes.json` (native px: hull, axis, width, length).
Rasterised by `scripts/rf1_pass_masks.py` -> `<slug>_rf1_passes.npz` {pass_auto, pass_id (uint8), _meta} — a separate
file; the extraction npz is untouched. Review renders `_passes_all_rf1_<slug>.jpg` (M-numbers).
- LP: 7 corridors (M1-M7). Alturëasia: 8 (M1-M7 pairs + M8 junction).
- Alturëasia M8: strokes touch at a junction; auto-pairing mis-split it, so its three arms were hand-traced from the
  author's strokes. PROVISIONAL reading: one Y-shaped pass system (SW->E trunk bending between the two lone peaks,
  NW branch), saddle crest at the junction — awaiting author confirmation.
- Detector passes kept alongside (R-S1-4) pending author confirmation of whether cyan/white (lone-flanked) auto passes stay.
- Run in the cloud container 2026-09-17 (local VM failed to start); pure numpy/cv2.

**Pass geography spec for B1 (author's words, binding):** the ground between the mountains is a raised SADDLE —
higher than the land on either side (the approaches along the route), lower and less rough than the mountains it
sits between. B1 implementation targets: saddle crest along the corridor where it crosses the mountain axis; crest
height between approach plain and flank crest (value/fraction = B1 empirical constant -> ASK before sweep); corridor
dissection amplitude reduced relative to flanks; corridor applies to both author-marked and detector passes.

## GATE PASSED — 2026-09-17 (author: "Accepted")
Accepted as shown: RF1 extraction of LP + Alturëasia; per-sheet lone break (LP 10,000 / Alt. 30,000 px); LSTD 8 both
sheets; detector passes (all flank types) kept alongside author corridors; Alturëasia M8 Y-junction reading.
Next: B1 (LP elevation + erosion) — pre-flight posted before any sweep.

# ---- B1 (LP elevation) state, 2026-09-17 ----
Canonical output: `intermediates/rf1/cont_elev_lp_rf1.npy` (+ `_meta.json`). Derivation: `derivations/11_continent_elevation.md`.
Rulings: R-B1-1 lone peaks scale by drawn size (1,680-4,640 m) · R-B1-2 saddle = approach + 0.35 x (flank - approach)
· R-B1-3 Sil depths by drawn size · R-B1-4 stream-power + light droplets (droplet-only does not bite at 2.15 km/px)
· R-B1-5 erosion varies: 70% A_crit 400 / 25% 120 / 5% 40 km2 by an erosion-expectation score (proxy for L6/L8).
Author decision: Sil widths -> 4-8 km (NOT YET APPLIED); dendritic maturity -> logged as debt, revisit after L6/L8.
Sweeps run (all values reported): droplet density x brush (6) · stream-power K (4) · seed noise amp x wavelength (8)
· A_crit x diffusion (6). Tiles kept in b1/ and b1/_pre-rerun/.
Pre-shape-term base kept at b1/_pre-rerun/lp_base_pre_erosion_plateau-crests.npy (plateau crests, land mean 903 m).

## 2026-09-17 second B1 pass (author asks applied)
R-B1-3b Sil widths 8/6/5/4 km (canon width, not drawn size) · R-B1-6 ridge-and-ravine grain amp 1,200 m
(compared 0/600/1,200) · R-B1-7 fjordland smoothing: crest exponent 1.8, crest-seed mask eroded 9 px, foothill band
x0.55, apron 350 m, minor chains capped 1,500 m, erosion score +0.25 north of 55N.
Result: LP land mean 554 m, 75.2% below 500 m, max 8,424 m. Fjordland mean 587 -> 346 m, below 500 m 54 -> 74%,
above 1,500 m 3.1 -> 0.7%, peaks still 2,950 m. Canonical: intermediates/rf1/cont_elev_lp_rf1.npy.
Prior versions preserved in b1/_pre-rerun/ (v2 plateau crests, v2 no-ridge base, v3).

# ---- S2: A2 + A3 + B2 (2026-09-17) ----
**A2 all ten sheets extracted at RF1.** Script unchanged (continent_extract_rf1.py) + `--lone-auto`: the lone-peak
cut is now derived per sheet as 3x the mode of the blob log-area distribution (one glyph), clamped to the 25th-60th
percentile of blob areas and to 2,000-150,000 px. Reproduces the author-set values (LP 9,939 vs 10,000; Alturasia
34,263 vs 30,000); LP and Alturasia stay pinned to the signed-off numbers. Detector-pass files written for the eight
sheets without author corridors.
**A3 registration re-verified at RF1** (`scripts/a3_registration_check.py`, transforms reused not refitted; the check
reproduces composite_v3flat.place()). Mean IoU 0.751 now vs 0.814 at the RF2 fit - the gap is RF1 coastal detail the
world sheet cannot resolve. Outlier: **Sironia 0.457 vs 0.736**; diagnosed (not refitted) in `_a3_sironia_diag.jpg`:
main body overlaps, but the sheet's NE arm sits ~20-30 deg clockwise of the world sheet's arm - consistent with the
45 deg rotation being a little off, or the close-up including an island the world component excludes. OPEN ITEM.
**B2 all ten elevations built** via `scripts/b2_rollout.sh` (resumable driver; base -> regions -> 8 stream-power
passes -> droplet texture -> ceiling clamp -> review render). Canonical outputs `intermediates/rf1/cont_elev_<slug>_rf1.npy`.
Physical-scale fix: seed-noise and ridge wavelengths and the saddle blend are now specified in km and converted per
sheet (the sheets run 0.57-2.15 km/px); LP was rebuilt so all ten share the same texture scale.
R-B1-7 generalised to every coast poleward of 55 deg (author ruling), plus the poleward-of-55 2,950 m band.

| continent | mean m | <500 m | >3 km | max m | crest p99.9 |
|---|---|---|---|---|---|
| lp | 571 | 73.6% | 4.7% | 8,138 | 7,658 |
| kethara | 474 | 78.3% | 3.0% | 8,126 | 7,918 |
| maris | 211 | 89.1% | 0.0% | 2,854 | 1,901 |
| sironia | 164 | 95.0% | 0.0% | 2,616 | 1,704 |
| kal_torith | 187 | 93.9% | 0.0% | 2,069 | 1,850 |
| kal_ushar | 792 | 64.9% | 7.5% | 7,974 | 7,805 |
| karas_guran | 700 | 75.9% | 7.5% | 7,953 | 7,665 |
| arisca_ulthwain | 448 | 78.9% | 1.7% | 4,598 | 4,390 |
| alturasia | 582 | 73.9% | 4.3% | 7,785 | 7,393 |
| ela_tarem | 442 | 89.1% | 3.6% | 8,159 | 7,991 |

Operational lessons (add to the master prompt next update):
- **Stale numba cache after a workspace restart causes segfaults**, not bad data: clear `scripts/__pycache__` and rerun.
- Saves must be atomic (tmp + rename): a device_bash timeout mid-`np.save` truncated one 268 MB state file.
- A stream-power chunk must exit before the closing metrics pass; the metrics allocation is what OOMs at 8K.
- Budget ~100 s per device_bash call so the state save completes inside the 180 s ceiling.

## R-B1-7b (author 2026-09-17): high-latitude smoothing applies to MINOR chains only
The major drawn massifs (top 20% by area) keep the normal crest profile and their band ceiling, so a shield is low
country with real mountains in it. Rebuilt on the author's instruction: **maris, sironia, kal_torith only**.
| shield | mean m | <500 m | max m | crest p99.9 | before (crest p99.9) |
|---|---|---|---|---|---|
| maris | 270 | 82.7% | 2,845 | 2,546 | 1,901 |
| sironia | 180 | 93.2% | 2,616 | 2,172 | 1,704 |
| kal_torith | 222 | 90.8% | 2,916 | 2,633 | 1,850 |
OPEN: the other seven sheets' high-latitude fringes (LP north, Kethara north, the southern tips of Karas Guran,
Ela Tarem, Alturasia, Arisca & Ulthwain, Kal Ushar) still carry the pre-R-B1-7b rule and should be rebuilt for
consistency before Phase C stitches them into one world. Previous versions in b1/_pre-rerun/<slug>_prev_v1/.
Also note: stage a now builds the crest seed in 1024-row bands (the full-frame exponent/ceiling planes do not fit
beside the masks at 8K in 3.9 GB).

## A3 resolved (author ruling 2026-09-18): Sironia = world components A + B + D
The registration was never wrong - the TARGET was. composite_v3flat.py picks one world component by max overlap with
the saved bbox, which under-selects a continent drawn as several landmasses. With Sironia matched against the union
A(157 cells) + B(36) + D(4) = 197 cells, the saved 45 deg rotation scores **IoU 0.828** - the best angle in the full
360 deg sweep, up from 0.457. Nothing was refitted.
Re-checked every continent with a union rule (all components at least half inside the saved bbox): mean IoU
**0.794** (was 0.751). Per continent: kal_ushar 0.909, alturasia 0.876, ela_tarem 0.857, sironia 0.828,
arisca_ulthwain 0.819, karas_guran 0.770, maris 0.763, kal_torith 0.763, lp 0.701, kethara 0.654.
Component lists saved to `intermediates/registration_components.json` (new file; the author-corrected
registration_all.json is untouched). **Phase C must place each continent onto its component union, not one blob.**

---

## 2026-09-18 — R-B1-7c, R-B1-8 (superseded), R-B1-9, and the dissection-normalisation bug

**R-B1-7c — polar rule is a taper, not a switch.** Author: "leave it as a tapering rule strongest closest to
the poles and diminishing back." `FJW = smoothstep(|lat|; 50° → 80°)` replaces the binary `|lat|>55` test
everywhere it was used: band ceiling `CEILV − FJW·(CEILV − 2950)`, crest exponent `0.55 + FJW·minor·1.25`,
foothill band `1680·(1 − FJW·0.45)`, apron cap `CAP − FJW·(CAP − 350)`, minor-chain ceiling blending to
1500 m, crest-seed erosion where `FJW > 0.5`. Same taper added to `l3_erosion_regions.py`.

**R-B1-8 — derived upland field. SUPERSEDED same day by R-B1-9; kept here for the record.** Upland intensity
from mountain-glyph density (110 km) plus proximity to the drawn chains (exp, 150 km). Measured on LP the
glyph-coverage populations separate cleanly — open plain p90 0.003 | lone-peak scatter p10–p90 0.15–0.42 |
range front 0.30–0.68 | range interior p10 0.51 — which is why a knee at 0.30 was defensible. The author
then drew the extent explicitly, so inference was dropped. The code is gone from
`l3_continent_rf1.py`; the measurement is preserved above because it is the evidence that the *drawn* extent
and a density reading of the same sheets agree.

**R-B1-9 — authored hill/badland/foothill extent.** Ten new sheets `Review/*hill extent.png` carry a second,
brown stamp type. `scripts/hill_extract_rf1.py` differences each against its extraction sheet, keeps brown
ink that was not brown before, and builds W (membership) and lift_m (300–900 m by density). Author rulings:
  R-B1-9a  extent = soft density field (rejected: footprint-only, hard-edged dilation, +range-piedmont term)
  R-B1-9b  height BY STAMP DENSITY, 300 m sparse → 900 m densest
  R-B1-9c  derived FOOT class kept; combined with the authored hills by maximum
  R-B1-9d  Ela Tarëm and Kal Ushar hill sheets registered to the extraction frame (area+centroid, IoU refine)
Full treatment, constants and sensitivities: `derivations/12_hill_extent.md`. Per-sheet belt fractions are in
that doc's results table. Kal Ushar's hill sheet is a 1.7× zoom export (land IoU 0.31 raw, 0.979 registered)
— worth re-exporting at base framing when convenient.

**BUG (large) — the ridged dissection was a downshift, not a texture.** `nrm` was a min–max normalisation of
a heavy-tailed ridged field: `(1−|g|)²` reaches ~2.8 while the bulk sits near 0.15, so dividing by the tail
compressed everything. Measured on LP: `tex` had mean **−0.663**, p99 **−0.018**, std 0.157 — i.e. a uniform
−0.66·amp subtraction (up to −1,700 m in the highest country) carrying ±0.16 of actual grain. Effects: peaks
cut by ~1 km, the whole hypsometry pulled down, and the R-B1-8/9 upland lift cancelled at stage b. Replaced
with a p2–p98 stretch, de-meaned, so the dissection adds grain and moves no means. LP stage b land mean
584 → 834 m, max 8,285 → ceiling. **Every continent built before 2026-09-18 carries the bias and must be
rebuilt.**

**Roughness gain is not applied inside the drawn ranges.** `rough_gain = where(MTN, 1, 1+0.9·U)`. With the
gain applied everywhere, the (now zero-mean) dissection at 1.9× amplitude cut LP's highest peak from 8,285
to 7,302 m. The upland gain roughens the ground *between* the peaks, which is its purpose.

**Memory.** Stage b peaked at 3.71 GB of the VM's 3.9 GB once the upland plane was added, and was OOM-killed.
Freed: `damp`, `rough_gain`, `CEIL` (clamp now in place via `np.minimum(..., out=base)`), `rough`, `UP`, and
the two spare int32 component planes; final sea-zeroing is `base[~LAND] = 0` instead of an `np.where` copy.

**Backups.** LP's pre-taper outputs are in `b1/_pre-rerun/` as `*_v4-pretaper.*` (stageA, plain,
base_pre_erosion, eroded_state_b2, erosion_regions, cont_elev, base_stats, B1_acceptance).

### v5 rollout — all ten continents rebuilt, 2026-09-18 03:03

Build v5 = polar taper R-B1-7c + authored hill extent R-B1-9 + fixed dissection normalisation. Driver
`scripts/b2_all_v5.sh` → `scripts/b2_rollout_v5.sh` (per-step marker files `b1/.v5_<slug>.{backed,a,b,r,f}`).
Every v4 product is in `b1/_pre-rerun/` as `*_v4-pretaper.*`.

| sheet | v4 mean | v5 mean | v4 <500 m | v5 <500 m | v5 >3 km | belt | ceiling |
|---|---|---|---|---|---|---|---|
| lp | 571 | 806 | 73.6 | 63.6 | 5.71 | 15.8 | ok |
| alturasia | 582 | 769 | 73.9 | 65.9 | 6.08 | 15.1 | ok |
| kethara | 474 | 703 | 78.3 | 64.9 | 4.72 | 23.4 | ok |
| karas_guran | 700 | 907 | 75.9 | 68.7 | 9.24 | 14.7 | ok |
| ela_tarem | 442 | 618 | 89.1 | 76.2 | 4.47 | 14.4 | ok |
| arisca_ulthwain | 448 | 595 | 78.9 | 70.7 | 3.78 | 16.0 | ok |
| kal_ushar | 792 | 1096 | 64.9 | 52.3 | 9.64 | 39.9 | ok |
| kal_torith | 222 | 382 | 90.8 | 76.4 | 0.00 | 14.9 | ok |
| maris | 270 | 487 | 82.7 | 62.4 | 0.00 | 25.7 | ok |
| sironia | 180 | 395 | 93.2 | 69.3 | 0.00 | 37.3 | ok |

Land mean is up 147–304 m everywhere and the share below 500 m is down 7–24 points. Most of that is the
dissection fix (the old code subtracted 0.66 × amplitude from every cell it touched); the rest is the
authored hill lift. The share above 3 km rises 0–2 points and only on sheets whose ceiling is 8,424 m —
the drawn crests now reach the ceiling canon gives them instead of being shaved by up to 1.7 km. **This is
an upstream correction: every L4–L9 product predates it and must be re-run, not patched** (master prompt §6).

**Two-session incident, 2026-09-18 01:30–02:30.** A second session was driving the same rollout from this
tree (`b2_rollout_v5.sh` 01:30, `b2_all_v5.sh` 02:12) and had finished six continents before this one
noticed. Consequences and what was done:
- It rewrote `l3_continent_rf1.py` at 02:14 for memory (CEIL to (H,1), in-place `nrm` and amplitude build).
  The rewrite is term-for-term equivalent to what it replaced — checked — but it left `CEIL[sl_[0]]` where
  `sl_` is already the row slice, which `TypeError`s in stage a. Every continent it had not yet built would
  have failed. Fixed 02:28; a note is in `b1/.v5_OWNER.txt`.
- This session's own first driver used `mv` to clear v4 products. **`mv` inside the connected folder
  silently degrades to copy-without-unlink** because the VM has no delete permission, so the v4 files stayed
  in place, `b2_rollout.sh`'s `[ ! -f ]` guards skipped stage a/b/regions, and alturasia got eight
  stream-power passes on its stale base. Nothing was lost (v4 backed up, counters reset, alturasia rebuilt
  from stage a) but **never clear a file by moving it on this mount** — re-run the producing script instead.
- `scripts/b2_rebuild_v5.sh` is retired to a stub. One driver only: `b2_all_v5.sh`.

**Render SIGFPE.** `l3_b1_render.py` raised SIGFPE on its first invocation after finalize on alturasia and
maris, and succeeded on an immediate identical re-run both times. Cause not established (suspect the numba
teardown in the preceding step, same family as the segfaults after a workspace restart). `b2_rollout_v5.sh`
now retries the render once. Worth a proper diagnosis before Phase C runs it over the stitched world.

---

## Handoff

The next-session starting point is the project doc **`claude/CEAROI_L3_B2_HANDOFF.md`** (written
2026-09-18, end of S3). It supersedes `CEAROI_L3_EXTRACTION_HANDOFF.md` §1–2 and §4, and covers: what
build v5 is and where every product lives; the script order and the exact parameters used; the rulings
R-B1-7c and R-B1-9a–d; the dissection-normalisation bug and why it makes every pre-v5 product stale;
the environment gotchas (no delete permission so `mv` copies without unlinking, the 180 s call ceiling,
the 3.9 GB / 2-core limit, the stale-numba segfault, the render SIGFPE, one-driver-per-tree); the Phase C
plan; and the debt list. Read it with `CEAROI_BUILD_SCOREBOARD.md` for the full ruling set.

---

## Session S4 — 2026-09-17 — build v6 (pit fill, integrity, per-sheet crops)

Picked up from `CEAROI_L3_B2_HANDOFF.md`. Tree state matched the handoff exactly; all ten v5
elevations present, all `.v5_*.f` markers set, Phase C not started.

### The render SIGFPE (handoff §5.5) — closed, not our bug

Full diagnosis in `derivations/13_render_sigfpe.md`. A process that has **imported OpenCV 5.0.0**
intermittently takes a hardware SIGFPE in ordinary numpy float math on this VM; the import alone is
sufficient, OpenCV need never be called. 0 faults in 3×40 s without cv2, 1 in 3×40 s with cv2
imported but unused, 5/5 runs with cv2 in the loop. `cv2.setNumThreads(0)` does not help. Not
data-dependent (480 hillshades on the real crops ran clean), not the driver's `| head -8`, not
import-time BLAS. Contention roughly triples the rate; a plain bash busy-loop in the same window
died with "stack smashing detected", which no shell loop can do to itself. **Sixteen scripts import
cv2, not just the renderer** — the erosion steps are exposed too and only look safe because they are
resumable. Mitigation: keep and extend the retry, one heavy job at a time on this VM, atomic saves.

### R-B1-10 — sub-sea-level pit fill (author ruling)

v5 carried 0.74–2.70% of each sheet's land below 0 m outside the rift mask, tail to −41,070 m on LP;
two populations (coastal incision at river mouths, and interior droplet gouges in a diagonal
fabric). Rule: estuary blobs (8-connected to ocean) → 0 m; rift-fed blobs → left alone; closed blobs
→ filled to their own boundary-ring minimum. Lakes excluded (measured zero sub-zero cells anyway).
Script `scripts/l3_pit_fill.py`, derivation `derivations/14_pit_fill.md`.

**Result: 0 sub-zero land outside rift on nine sheets; LP keeps 1,258 rift-fed cells by design.**
Land means move +0 to +1 m; every band figure unchanged to the tenth. Diff maps at
`b1/_B1_PITDIFF_<slug>.jpg`.

### R-S4-1 — per-sheet QC crop windows

The four 1:1 crops were hardcoded to LP's pixel coordinates and applied verbatim to all ten sheets,
so nine sheets' worth of `west_range_front` / `riftlands_sil` crops were landing on arbitrary
ground. `l3_b1_render.py` now derives each window from that sheet's own masks (range∩plain density,
pass corridors, rift/Sil/lakes, coastline indentation) and records the chosen centres in the
acceptance json. Old v5 crop jpgs left on disk under their old names.

### R-S4-2 — integrity sidecars

Given the machine behaviour above, every expensive array now carries `<path>.integrity.json` with a
SHA-256 and a stats block, verified on load. `scripts/l3_integrity.py`; 40 files stamped (2.87 GB):
all `*_rf1_masks.npz`, `*_rf1_hills.npz`, `*_rf1_passes.npz`, `cont_elev_*_rf1.npy`.

### Build v6 — what changed and where v5 went

`l3_b1_finalize.py` rewritten: ceiling clamp → pit fill → sea zero → `save_checked`. Its `_meta`
now names the build and quotes both land means, stating which mask each uses — v5's said "v1" and
quoted the lake-included mean while the acceptance stats quoted the lake-excluded one, which is how
LP was 769 m and 806 m at the same time. They now agree to 0.5 m on every sheet.

Driver `scripts/b2_finalize_v6.sh SLUG` (backup → finalize → render with 3 retries, per-attempt
logs). v5 preserved as `b1/_pre-rerun/cont_elev_<slug>_rf1_v5-prepitfill.{npy,json}` plus meta,
acceptance and relief. Sironia's render needed all three attempts — the SIGFPE lottery, handled.

New: `scripts/l3_b1_montage.py` (PIL-only, deliberately no cv2) — ten-sheet montage
`b1/_B1_RELIEF_ALL_v6.jpg`, v5/v6 before-after panels, and the pit diff maps.

### Build v6 acceptance, all ten

    sheet             mean m  <500m  500-1.5k  1.5-3k  >3km   max m   sub-zero outside rift
    kal_ushar           1097   52.3      25.5    12.6  9.64    8424   0
    karas_guran          908   68.7      15.1     6.9  9.24    8424   0
    lp                   807   63.6      22.0     8.7  5.71    8424   1258 (rift-fed, kept)
    alturasia            770   65.9      18.8     9.2  6.08    8424   0
    kethara              704   64.9      24.1     6.3  4.72    8424   0
    ela_tarem            619   76.2      15.2     4.2  4.47    8424   0
    arisca_ulthwain      596   70.7      16.2     9.3  3.78    4640   0
    maris                488   62.4      32.2     5.4  0.00    2950   0
    sironia              395   69.3      28.7     1.9  0.00    2950   0
    kal_torith           382   76.4      18.8     4.8  0.00    2950   0

### Carried forward

- **Debt:** the droplet pass still has a directional gouging bias; the fill removed only the part
  that crossed zero. Give it a floor and a direction audit before any future B2 rebuild.
- **Phase C must test land with the land mask, never `h > 0`** — estuary cells are land at exactly 0.
- Phase C still not started. Pre-flight owed before it runs.
