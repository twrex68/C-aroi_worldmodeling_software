# Cëaroi — Coast & Position Audit (2026-09-14, session 3)

**Status: FINDINGS ONLY. Nothing was modified.** `g9_land_v10.npy` and `labels_v10.npz` are untouched.

Method: all 25 Review-folder images down-sampled to 3072px on the user's machine, then read by nine
parallel subagents (one per continent group), each required to cite image filename + pixel coordinates
inline. Every report was checked at Opus level before entering this document. Numeric checks against
v10 were run directly on `labels_v10.npz` with numpy on the user's machine.

---

## 0. THREE STRUCTURAL BLOCKERS — ALL RESOLVED, see §6

> **Update, same session.** All three blockers below were resolved after the first pass:
> A by the author supplying `CEAROI_L7_koppen_v2_web.png` (a labelled equirectangular render) as an
> absolute anchor; B and the true grid scale by the author's ruling plus the canon figure in
> `reference/CEAROI_PLANETARY_REFERENCE.md`; C for the south pole by authorial go-ahead to warp.
> **§6 supersedes the per-continent numbers in §2 where the two differ** — §2's degrees were computed
> at 200 mi/square and are 2.4% too large. Sections 0–5 are kept as the record of how the numbers
> were derived. Read §6 for the current position.

These affected every number in this document as first written.

### Blocker A — no sheet carries an absolute coordinate reference — **RESOLVED (§6.1)**

**Every one of the reference sheets has an UNLABELED graticule.** The grid lines are a mileage grid,
not a lat/lon graticule: there are no printed degree numbers, no tick labels, no pole marker, no
compass rose, on any of the 25 images. Four independent subagents checked all four edges of their
sheets and found nothing.

Consequence: **absolute placement cannot be measured from the art.** Each subagent had to anchor its
sheet to v10's own stated bounds — which is circular, because v10 is the thing under audit. The grid
*pitch* is measured and trustworthy everywhere (so all sizes, spans, shapes and relative distances
below are solid); the *absolute lat/lon* attached to them is only as good as the anchor.

Where two independent sheets agree (Altruëasia's west edge, the L/P–Ulthwain strait longitude), the
finding is strong despite this. Where only one sheet speaks, treat the absolute number as provisional.

### Blocker B — grid-square size is ambiguous on the back-side sheet — **RESOLVED (§6.2)**

The back-side sheet is **exactly 120 × 60 grid squares**, filling the canvas to the pixel
(3072/25.60169 = 120.00; 1536/25.603448 = 59.99).

- At the canonical **1.755°/square (200 mi)** → the sheet covers **210.6° × 105.3°**. Not a hemisphere.
- At **1.5°/square (171 mi)** → the sheet covers **exactly 180° × 90°**. A clean hemisphere.

The 120×60 integer tiling is unlikely to be coincidence. Either the 200-mile convention does not
apply to this sheet, or the sheet deliberately overshoots a hemisphere by 17%. This changes every
back-side measurement by ~15%.

### Blocker C — the polar sheets are not drawn as azimuthal projections — **south RESOLVED, north OPEN (§6.5)**

Both the north-pole and the south-pole sheets carry **a plain square mileage grid** (51.5 px/sq and
51.2 px/sq), **not a polar graticule**. No concentric latitude circles. No radial longitude spokes.
No pole marker. Checked at native resolution across both full canvases.

Two consequences:

1. **Azimuth-to-longitude is completely unanchored.** There is no way to know which direction on
   either sheet is 0°E, or even which rotational sense increases longitude. This is what makes the
   939-mile Austral pinch unmeasurable (below).
2. **The radial scale does not behave.** Taking pole = image centre and applying 200 mi/square
   radially puts the north sheet's edges at ~37.7°N and its corners at ~16.0°N — far south of every
   polar landmass in v10 (46.8–87.2°N), and implausible for a sheet titled "north pole geo".

The south sheet is better behaved: its grid is exactly canvas-centred and the centre pixel is land,
consistent with the pole sitting inside Polnaria. But its azimuth is equally unanchored.

Separately, the north sheet's coastlines show **no radial foreshortening at all** — they look like
ordinary uniform-scale hand-drawn coastlines. That is circumstantial evidence the sheet may be a flat
regional sheet *of a polar subject* rather than a true azimuthal projection. Which it is changes how
it must be warped.

**Good news on the warp instruction:** on both polar sheets the areas a warp would distort are
overwhelmingly open ocean. North sheet: land is only 11% of the canvas, all three landmass groups sit
well inset from the edges and corners. South sheet: all four corner patches are water, and the
nearest land is ~1,043 mi from the closest frame edge. **A warp can be fitted that trims only ocean
and distorts no coastline** — the constraint the author set is satisfiable on both sheets.

---

## 1. The flagged bug — L/P vs Ulthwain — CONFIRMED, with a mechanism

### Measured directly from v10

| Canon anchor | Should be | v10 actually has |
|---|---|---|
| Strait west end, −15°N / 34°E | WATER | **LAND (Ulthwain, blob 344)** |
| Strait east end, −18°N / 42°E | WATER | **LAND (Ulthwain, blob 344)** |
| Isthmus centre, −8.5°N / 38.5°E | LAND | LAND (L/P, blob 11) ✓ |
| L/P west bay, +13°N / 16.75°E | WATER | WATER ✓ |
| L/P east bay, +14.5°N / 66.25°E | WATER | WATER ✓ |
| Drake pinch, −56°N / 38.5°E | WATER | WATER ✓ |
| Sironia arctic gap, +79°N / 355°E | WATER | **LAND (blob 2)** |

Transect at lon 40°E scanning south from −6°N: L/P land to −11.5 · water −12 to −13.5 · **L/P again
−14 to −16** · water −16.5 · **L/P again −17 to −17.5** · water −18 · Ulthwain from −18.5.
The two continents interleave in ragged fingers across lon 36–40°E, lat −12 to −18°N.

### What the art says

Three independent sheets agree a strait exists there:

- **Southern zoom** (the precise source): both canonical endpoints are **water**. Narrowest channel
  **≈115 mi at lon 38.4°E**, between L/P ending at −17.31°N and Ulthwain beginning at −18.32°N.
- **Front-half rough sheet**: L/P and Ulthwain are two separate components at every threshold,
  narrowest approach **86 mi at ≈38.7°E** — independent agreement on the longitude.
- **L/P zoom**: the −15°N/34°E point samples as water-blue.

### Mechanism — why v10 got it wrong, and the translation choice it forces

Ulthwain's northern coast **never reaches north of −10.19°N anywhere** in the art (at lon 9.7°E).
v10 has it at −8.6°N — 1.6° / 181 mi further north than anything drawn. And the previous session's
+21% expansion (331K → 400K cells) came from applying this same sheet.

The reason is visible in the art: the strait corridor between lon 34–42°E is **not one clean channel**.
It is a mosaic of L/P land, Ulthwain land, and roughly a dozen islets — many of them **4 to 20 miles
across, i.e. smaller than a single 7.8-mile model cell.** A coastline trace at model resolution
physically cannot preserve that fingering. It must either merge the islets into one neighbour, merge
them into the other, or drop them. Session 2's trace merged them into Ulthwain, which filled the
strait and produced both the overgrowth and the collision.

**This is an ASK, not a decision** — see §9, decision 1.

---

## 2. Per-continent findings

### Lishan / Palantine — blob 11 — 759,957 cells
Grid 45.21 px/sq horizontal, 45.23 px/sq vertical — **isotropic to 0.04%**, no projection warp on
this sheet. Registration cross-validated against the orange-circled west bay (13 mi error) and the
black-circled east bay (135 mi error).

| Edge | v10 | Art | Δ |
|---|---|---|---|
| North | +67.1°N | **~+60.6°N** | **6.5° / ~450 mi — v10 too far north** |
| South | −17.8°N | ~−16.8°N | 1.0° / ~70 mi (within error) |
| West | 2.0°E | ~0.8°E | 1.2° / ~85 mi |
| East | 86.9°E | ~88.6°E | 1.7° / ~120 mi |

- **The northern fjord network does not reach +67°N in the art.** It tops out near +60.6°N, with a
  clear 1–2° ocean margin above it (land does not touch row 0, so this is not a frame clip). This is
  the largest discrepancy on this continent and it matters: it is the territory Sironia and Maris
  were moved to clear.
- Isthmus narrowest neck: **≈102 mi wide at ≈−8.9°N / 39.0°E**. Land continues ~900 mi south of the
  neck before the connected landmass ends.
- **The Carrand is probably Lake 1.** Lake 1 measures **≈1,580,000 sq mi** against canonical Carrand
  1.52 M sq mi — a 4% match. Session 2's ~150,000 sq mi figure was a ~10× undercount of this same
  basin, consistent with the mountain-ring hypothesis: Lake 1's southern and eastern shore is ringed
  by dense mountain stamps that a colour classifier fragments into land.
- **The grey circular feature is not water.** Sampled RGB ≈ (90–94, 90–94, 85), neutral grey. Per the
  new tectonic sheet, this is the **Riftlands remnant sea basin** (see §3).
- Only five numbered lakes are findable: **1, 3, 4, 5, 6. There is no "2"** in the visible frame.
- **Lake 3 flood-fills to the open sea** — it reads as a fjord/bay, not a closed lake. Medium
  confidence; a single anti-aliased pixel in a narrow channel could cause a false connection.
- Lake positions: 1 at +30.8°N/44.6°E (1.58 M sq mi) · 3 at ~+51.4°N/48.0°E · 4 at +33.9°N/27.2°E
  (77,500) · 5 at +13.7°N/48.5°E (55,600) · 6 at +36.6°N/75.2°E (78,300).

### Ulthwain / Arisca — blob 344 — 400,364 cells
Grid 46.79 px/sq, isotropic to 0.1%.

| Edge | v10 | Art | Δ |
|---|---|---|---|
| North | −8.6°N | **−10.19°N** | **1.59° / 181 mi — v10 too far north** |
| South | −53.6°N | −52.67°N | 0.93° / 106 mi |
| West | 1.4°E | (anchor) | — |
| East | 86.3°E | (anchor) | — |

Northern coastline sampled every 5° of longitude is in the subagent record; the key shape is that
Ulthwain's north coast sits between −16° and −35°N across almost the whole 30–85°E span, rising to
−10.2°N only in the far west near 10°E.

- **The 21% expansion is not supported by the art.** Most of the excess is filled strait corridor and
  embayment, not a genuine northward extension of the main body.
- Southern island chain: 12 islands catalogued between 22°E and 68°E, lat −50 to −61°N.
- **The 939-mile Austral pinch could not be verified.** This sheet's frame stops at −63.6°N, short of
  Polnaria. The Polnaria sheet is the only other source, and its azimuth is unanchored (Blocker C).
  **This canon figure is currently unverifiable from any available art.**

### Altruëasia — blob 227 — 181,870 cells (+ blob 378, 42,630 cells)
Grid 92.0 px/sq, isotropic.

| Edge | v10 | Art | Δ |
|---|---|---|---|
| North | +7.5°N | (anchor) | front-half sheet independently suggests **+14.5°N**, 7° north |
| South | −42.6°N | −43.84°N | 1.24° / 49 mi |
| West | **115.9°E** | **~99.2°E** | **16.7° / ~660 mi — v10 far too narrow** |
| East | 153.0°E | (anchor) | — |

**The west-edge finding is the strongest non-anchor-dependent result in this audit.** It does not
depend on the anchor at all: computing px/degree from v10's own stated box gives 76.0 px/°, which is
**45% off** the sheet's measured grid pitch of 52.42 px/°. Computing it from the old 100–153°E
hypothesis gives 53.2 px/° — **within 1.5%** of measured. The front-half sheet independently measured
the west edge at ~102.7°E. Two independent sources, one of them anchor-free, say v10 is wrong here.

- **Blob 378 belongs to Altruëasia.** Both the Altruëasia zoom and the front-half sheet agree it is
  the continent's southwestern arm, connected, not a separate island. But even blob 378 is too small:
  the art's coast runs to ~97.7–99.2°E versus blob 378's 103.3°E, and blob 378's northern bound
  (−12.0°N) sits 2–5° north of where solid mainland actually begins (−14.4 to −16.4°N).
- Land at −8 to −13.9°N / 113.5–120°E reads as **bay archipelago**, not mainland — possibly what
  blob 378's northern strip is picking up. Uncertain; could be a thin eroded isthmus.
- Four enclosed lakes: A at −26.0°N/135.3°E (~5,200 sq mi) · B at −37.2°N/147.2°E (~4,300) ·
  C at −31.2°N/116.2°E (~4,100) · D at −10.7°N/141.7°E (~1,200).
- Four mountain systems: SW range (−16 to −43°N, 99–116°E, N–S) · East/inner range (−9 to −31°N,
  136–145°E, N–S) · central massif (−15 to −30°N, 120–142°E, **no ridge line drawn** — reads as
  dissected upland rather than a coherent range) · northern transverse ranges (+3 to +7.5°N, E–W).
- **≥20 red tick marks along the ranges.** Too many to all be major named passes. Needs a ruling on
  what a tick means (§9, decision 5).
- A separate island/peninsula cluster at −14.6 to −18.8°N / 147.3–155.4°E runs off the sheet's right
  edge — the frame may need extending east.

### Kal Ushar — blob 89 — 124,271 cells
Grid 72.5 px/sq horizontal, 72.0 px/sq vertical (0.7% mismatch, negligible).

**The largest single discrepancy in the audit.** Measured from the sheet's own grid:

| Axis | v10 span | Art span | Δ |
|---|---|---|---|
| Longitude | 44.8° (5,108 mi) | **29.9° (3,410 mi)** | **v10 is 33% too wide — ~1,700 mi** |
| Latitude | 28.6° (3,259 mi) | **23.6° (2,690 mi)** | **v10 is 17% too tall — ~570 mi** |

Grid pitch was confirmed uniform to <1% across the whole sheet, so this is far outside measurement
noise. Two candidate explanations, not distinguishable from this sheet:
(a) the original extraction included stray outlier cells that inflated blob 89's bounding box; or
(b) this regional sheet was drawn or exported at a different implicit scale than 200 mi/square.
Note this interacts directly with Blocker B.

Because the sheet is unlabeled, absolute placement depends on which corner is pinned:
- Pinning SW (south=18.6°N, west=108.3°E) → true north edge ≈42.2°N, true east edge ≈138.2°E.
- Pinning NE (north=47.2°N, east=153.1°E) → true south edge ≈23.6°N, true west edge ≈123.2°E.

Other findings:
- **One lake**, ≈353 × 431 mi, enclosed, **no drawn outlet to the sea**. Sits athwart the mountain
  spine at the continent's narrowest waist.
- Mountain structure: a dense N–S central spine (the tallest, heaviest glyphing on the landmass),
  an E–W western range drawn at near-constant latitude, and a southern continuation of the spine.
  All three converge at a **mountain knot at the waist**, where 9 of the ~13 pass ticks cluster.
  This is the dominant orographic feature and will drive strong wet/dry asymmetry downstream.
- **No Sill visible.** The frame's ocean north of Kal Ushar is empty for 14.5° of latitude — no
  second coastline, no channel. Under the NE anchor the frame top reaches ~61.7°N, close to the
  Sill's canonical +60°N, and **nothing is drawn there.** This needs resolving; the Sill is a
  designed-for-habitability feature under master-prompt §2c.
- No collision with Altruëasia or Maris under either anchor — the art gives *more* clearance than
  v10, not less.

### Ela Tarëm — blob 197 — 218,885 cells
**The best match in the audit.** All four edges within 0.1–0.7° (7–80 mi) of v10.
Images 1 and 2 are a grid / no-grid pair of the same view (land masks pixel-identical).
Grid ~76–78 px/sq, ≤3% aspect mismatch. Registration independently anchored on blob 217 rather than
on the continent's own bbox, which makes this the one sheet whose absolute placement is not circular.

| Edge | v10 | Art | Δ |
|---|---|---|---|
| North | +24.8°N | +24.9°N | 0.1° / 7 mi |
| South | −36.2°N | −36.9°N | 0.7° / 80 mi |
| West | 323.5°E | 324.2°E | 0.7° / 65 mi |
| East | 359.1°E | 359.3°E | 0.2° / 15 mi |

- **The seam is not crossed.** Easternmost land is 359.3°E and the entire strip east of it, out to the
  frame edge at ~363°E (≈3°E wrapped), is open ocean. No wrap-handling issue.
- **Blob 217 confirmed** as a genuine offshore island — position and size both match (art ≈309,000
  sq mi vs blob 217's ≈304,700).
- **2–3 drawn islands have no blob**: a NE cluster at +15.6 to +17.5°N / 355.1–357.5°E (~31,800 sq mi,
  carries its own mountain glyph) plus an adjacent piece at +13.3 to +14.2°N; and an **equator island**
  at −0.65 to +0.77°N / 355.3–357.3°E (~15,500 sq mi). These may be merged into the mainland blob or
  missing entirely — worth checking against the full blob list.
- One large hooked lake at −15.3 to −22.0°N / 348.4–353.6°E, ≈322,000 sq mi.
- A single continuous N–S cordillera runs near the east coast from +18.1°N to −30.6°N (lon 351–357°E),
  bending west to 340–344°E in its southern reach. **This should cast a strong rain shadow over the
  west-central interior and the lake basin** — a downstream flag for L6/L7.

### Karas Guran — blob 140 — 443,455 cells
Grid 25.60 px/sq both axes (0.01% mismatch). **Subject to Blocker B.**

| Edge | v10 | Art (anchored) | Δ |
|---|---|---|---|
| North | +34.6°N | (anchor) | — |
| South | −42.6°N | −44.7°N | 2.1° / 154 mi |
| West | 248.9°E | (anchor) | — |
| East | 317.2°E | 319.0°E | 1.8° / 127 mi |

The ~3% oversize is anchor-independent (it compares measured span × scale to v10's stated span). The
*direction* of the excess is anchor-dependent — pinning the centroid instead splits it ±1° per side.

- One long sinuous cordillera runs the continent's length, from +19/+27°N down to ~−33°N, with a
  NW-forking spur creating a Y-junction in the north-central region.
- **Two confirmed lakes sit in saddle-gaps of that spine**: +9.4°N/273.5°E (bifurcated, kidney-shaped)
  and −6.1°N/287.3°E. Both visually verified, not fill-hole artifacts.
- Two further density gaps (+21°N/271°E and −11°N/280°E) are candidate dry passes, but **no explicit
  pass symbol is drawn** — these are inferred from stipple density alone, which per master-prompt §2
  may be nothing but brush spacing. **Low confidence; do not treat as passes without a ruling.**
- NE offshore archipelago at 294–315°E / 25–43°N (3–5 islands) has no counterpart in the blob list
  I gave the subagent.

### Kethara — blob 111 — 339,964 cells
**Tightest match on the back side** (1–2°, within one 200-mile grid square). Subject to Blocker B.

| Edge | v10 | Art (anchored) | Δ |
|---|---|---|---|
| North | +42.7°N | +44.5°N | 1.8° |
| South | −13.7°N | −15.0°N | 1.3° |
| West | 171.7°E | 169.8°E | 1.9° |
| East | 226.8°E | 226.5°E | 0.3° |

- **Kal Torith is absent from this frame.** Its stated southern edge (+46.8°N) sits ~2° above where
  Kethara's drawn coast ends, and the frame's top is ~+51.7°N. No strait or channel separating a
  Kal Torith piece from Kethara is drawn — the northern jagged coast reads as one continuous landform.
  Best read: Kal Torith lies above this frame, not merged into Kethara. Low-moderate confidence.
- **The NE "lake" is a fjord.** A 3,556-px water body flagged by automated hole-detection turned out
  on visual inspection to be a sound connected to open sea. A caution for any future automated lake
  detection on this heavily indented coast — and the same failure mode as L/P's Lake 3.
- Main range: coastal cordillera along the west shore for the southern 27° of latitude (+13.5 to
  −13.7°N, 172.7–183.0°E), split into two clusters with a gap near −3 to −4°N (candidate pass,
  density-inferred only). The northern fjordland reads as **dissected upland, not a discrete range**.
- Three plausible genuine lakes away from the fjord zone: +5.5°N/189.2°E · +0.9°N/212.9°E ·
  −5.8°N/207.0°E. Moderate confidence.

### Small blobs — ALL SEVEN CONFIRMED
The back-side sheet shows an island at every one of the seven positions checked.

| Blob | v10 position | Verdict |
|---|---|---|
| 205 | 172.2–178.3°E / +10.5 to +19.4°N | confirmed, close |
| 150 | 177.2–183.9°E / +21.1 to +31.4°N | confirmed, close |
| 277 | 192.7–199.2°E / −9.4 to −1.6°N | confirmed, close |
| **151** | 301.8–308.1°E / +25.4 to +31.1°N | **confirmed** — the Ela Tarëm audit could not reach it; it falls on the back-side sheet |
| 415 | 216.1–223.1°E / −30.9 to −24.9°N | confirmed, **~1.8° south of stated** |
| 419 | 232.4–237.6°E / −33.3 to −27.5°N | confirmed, **~1.9° south of stated** |
| 219 | 245.3–249.4°E / +4.9 to +12.8°N | confirmed, close |

Blobs 415 and 419 drift south by the same ~1.9°, and both back-side mainlands drift south too — a
**systematic southward offset on this sheet**, not random per-feature noise. Consistent with Blocker B:
if the true square is 1.5° rather than 1.755°, a systematic scale error of exactly this sign appears.

Additionally, ~10 further islands are drawn on the back side with no counterpart in the blob list
given to the subagent — largest at 323.9–329.9°E/+5.6 to +13.1°N (~5,183 px) and the Karas Guran NE
cluster. These need cross-checking against the full 445-component table.

### North polar group — Sironia, Maris, Kal Torith
**See Blocker C — absolute placement is not recoverable from this sheet.** Shapes and relative
geometry below are measured and solid; latitudes are not.

Annotations on the marked sheet: **exactly three red ovals labelled S, M and KT.** Nothing else.
No mark anywhere near any gap, strait, or the Sill.

- **Sironia is drawn as THREE separate landmasses**, all enclosed by the single "S" oval: a main lobe
  with a long southward-tapering mountain spit; a compact teardrop islet; and a distinct crescent /
  "J"-shaped island. v10 models Sironia as **two** blobs (1 and 2). This shape discrepancy is certain
  regardless of georeferencing.
- Separations: main lobe ↔ islet **297 mi** · islet ↔ crescent **323 mi** · main lobe ↔ crescent
  **499 mi**. These are wide open-ocean stretches, not fjords or straits.
- **The arctic sea does exist, and it does contain an island.** The islet sits in open water between
  the main lobe and the crescent, at intermediate radius — qualitatively exactly the configuration
  session 2 was trying to build. What cannot be confirmed is that it belongs at +78–80°N / 340–360°E,
  which is why v10 currently has land at +79°N/355°E. Resolving this needs the anchor, not more art.
- **Only ONE islet is drawn near Maris**, ~66 mi off its coast. v10 has two small bodies there
  (blob 12 "30 mi east of Maris" and blob 57, identity unknown). Without a longitude anchor, east and
  west cannot be distinguished — blob 57's stated longitude puts it on Maris's *western* edge while
  blob 12 is on its *eastern*. **Cannot say which of the two this islet is.**
- Kal Torith's "satellite" pieces sit only 22–136 mi from its main body — these read as
  fjord-separated peninsulas or close skerries of one landmass, qualitatively unlike Sironia's
  300–500 mi gaps.
- **The Sill is not drawn on this sheet.** No strait, narrows, channel or annotation resembling it
  exists anywhere. The largest open gap is between Maris and Kal Torith (~110° of azimuth) — a
  candidate, but pure inference.
- No collision between any two landmasses in the art. Any collision arises from v10's placement, not
  from the reference art.

### Polnaria — blob 454 — 1,397,935 cells
**See Blocker C.** Grid exactly canvas-centred; centre pixel is land, consistent with the pole lying
inside Polnaria. Scale self-consistent with R = 6530 mi.

**Polnaria's coastline is nothing like the flat cutoff v10 gives it.** Sampled every 15° of azimuth,
its equatorward limit swings from **−52.9°N** (a large peninsula, azimuth ~120°) to **−75.4°N** (a deep
embayment, azimuth ~250°) — **a 22.5° / 2,565-mile swing.**

v10 has a uniform −62.9°N limit. Parts of the real coast bulge ~1,138 mi north of that; other parts
retreat ~1,428 mi south of it. **v10's boundary fits nowhere in particular.** This conclusion holds
regardless of how azimuth maps to longitude, and it has direct consequences for the Austral current.

- **The main body is a single connected landmass** — confirms v10's single-blob structure.
- A **separate satellite archipelago** exists that v10 may not represent: largest piece ~63,892 px at
  latitude −46.3 to −54.7°N, with stepping-stone islands trailing back toward the continent.
  **Closest approach to Polnaria: a ~236-mile strait.** This is a current-relevant feature.
- Two deep embayments (azimuth ~145–160° to −74.0°N; azimuth ~245–260° to −75.4°N) and one secondary
  (azimuth ~20–30° to −72.1°N).
- Near-continuous coastal mountain bands along most of the rim, thickest on the leading edge of the
  −52.9°N peninsula — relevant to nearshore bathymetry where that sector borders the circumpolar current.
- **No ice-shelf styling and no interior lakes or rivers** are drawn. The whole landmass is one
  uniform fill broken only by mountain stamps.
- **The 939-mile pinch: not measurable.** Under the only available hypothesis (azimuth = longitude,
  clockwise, 0°E at image-up — weakly supported by an archipelago position match) the coast at 38.5°E
  sits at ≈−68.9°N, implying a ~330–670 mi passage. But given the coast's 22.5° azimuthal swing, the
  true width at the real 38.5°E could be anywhere from near-zero to over 1,000 mi. **Uncertainty band
  ≈ ±1,400 mi. Do not adopt any figure until the anchor is fixed.**
- If that archipelago *is* the canon southern island chain, no collision is evident (236 mi clearance).
  **But if the true longitude anchor differs by even 15–20°, Polnaria's −52.9°N peninsula and that
  archipelago could overlap.** Flagged as a real risk, not resolved.

### Front-half sheet — rough placement only
Grid 29.65 px/sq, isotropic. Treated as rough-relationship per the author's rule; no coastline from
this sheet is offered as canon.

Only four major landmasses appear: L/P, Ulthwain, Kal Ushar, Altruëasia.

- **L/P and Ulthwain are two distinct components** with a narrowest approach of **86 mi at ≈38.7°E** —
  independently corroborating the southern zoom's 38.4°E pinch.
- Altruëasia west edge measures **~102.7°E**, corroborating the ~100°E reading over 115.9°E.
- Altruëasia–Kal Ushar nearest approach: **~661 mi**, near 140°E.
- **Maris is absent from this frame** — only scattered islets under 8,500 px appear where a landmass
  of Maris's size should be. Either genuinely off this sheet's scope, or represented only by islets.
- Ela Tarëm is absent (lies outside the frame) — consistent.
- All N/S/E/W orderings in v10 are confirmed. The only disagreements are magnitude: Altruëasia's west
  edge (§Altruëasia) and its north edge (~14.5°N measured vs v10's 7.5°N, a 7° gap larger than the
  2–5° agreement seen on every other edge).

---

## 3. Tectonics — the two new sheets (canon, not coastline)

Per the author, these are for canon and for categorising where the supercontinents split. They do not
change any coastline. Recorded here so the divisions enter the canon set.

### Lishan / Palantine — a collision, closing westward

- **Red line — the collision suture.** Runs roughly NNE–SSW through the middle of the landmass, from
  about (1110, 435) down to (765, 930) in the 2000×1334 view. This is the boundary: **Lishan to the
  west, Palantine to the east.**
- **White line — the subduction ridge**, lying west of and sub-parallel to the suture, a curved arc.
- **Yellow arrow points WEST.** Convergence direction: **Palantine (east) is subducting beneath
  Lishan (west).**
- **The large mountain chain east of the red line is the collision orogen** — built by the collision,
  not inherited.
- **The northern curve of that chain is the ring around the remnant sea basin — the Riftlands.**
  This identifies the dark grey circular feature at ~(1180, 555) that the L/P audit sampled as
  "neutral grey, not water-blue, possibly a blighted zone": it is the **remnant sea basin of the
  Riftlands**, ringed by collision mountains. It is not the Carrand and it is not ordinary terrain.

**Consequence for the mask:** the Riftlands basin is a distinct terrain class, neither land-as-usual
nor water. How it should be classified in `g9_land` and later in elevation is an open question
(§9, decision 6). It also confirms the Carrand is a *different* feature — Lake 1 remains the best
candidate.

### Ulthwain / Arisca — a rift, opening east–west

- **Yellow line running N–S is the rift axis**, with **yellow arrows pointing east and west** —
  they are moving apart. **Ulthwain to the west, Arisca to the east.**
- **Two red lines form a Y/wishbone** from a common apex at the north (~(725, 600) in the 2000×1334
  view), diverging to the southwest and southeast. These are **the mountains forming in response to
  the rifting** — rift-flank uplift, not collision ranges.
- The Y's apex sits at the northward-pointing peninsula — i.e. **at the strait region**, which is
  where the collision bug lives.

**Consequence for the mask:** Ulthwain and Arisca are **one landmass (blob 344) divided by an internal
rift, not two landmasses separated by ocean.** The audit treated "Ulthwain/Arisca" as a single
continent throughout, which is correct — but the rift axis should be carried into L2/L3 as a canon
feature, and the rift-flank ranges will matter orographically.

---

## 4. Cross-cutting observations

1. **Every sheet's grid is internally isotropic.** Measured aspect mismatches: L/P 0.04%, Ulthwain
   0.1%, Altruëasia ~0%, Kal Ushar 0.7%, Ela Tarëm ≤3%, back side 0.01%, front half 0%.
   **The session-2 lesson that "the art is 7–15% non-equirectangular" is wrong as stated.** The
   sheets' pixel grids are square. The 7–15% figure was a *registration-hint* error — an incorrect
   assumed lat/lon frame — not projection distortion. This is a meaningful correction to the master
   lessons doc.
2. **Automated fill-hole lake detection fails on indented coasts.** It produced a false lake on
   Kethara's NE lobe and probably a false one at L/P's Lake 3 (or a real lake falsely opened to sea).
   Any future lake extraction needs visual confirmation per candidate.
3. **Mountain-glyph density gaps are not passes.** Karas Guran and Kethara have candidate "passes"
   inferred only from stipple density with no drawn symbol. Master-prompt §2 explicitly warns that
   glyph spacing may be brush spacing. Kal Ushar and Altruëasia *do* have drawn tick symbols; those
   are real marks whose *meaning* still needs a ruling.
4. **Sub-cell features are pervasive in the strait corridor.** Islets of 4–20 mi against a 7.8-mi cell.
   This is a general rasterization problem, not specific to one continent.
5. The audit found **at least 13 drawn islands with no blob counterpart** (Ela Tarëm's NE cluster and
   equator island, Karas Guran's NE archipelago, ~10 on the back side). A full reconciliation against
   the 445-component table has not been done.

---

## 5. What is NOT yet checked

- The full 445-component table against the art (only the 14 continent-scale blobs plus 7 named small
  blobs were audited).
- Interior elevation, bathymetry, fjord carving — all blocked on coasts.
- The Sill's actual geometry — not drawn on any available sheet.
- The 939-mile Austral pinch — blocked on Blocker C.
- Whether the Riftlands basin should be land, water, or a third class.

---

# 6. RECONCILIATION — after the anchor and the true scale

**This section supersedes §2 wherever the two differ.**

## 6.1 The anchor — `CEAROI_L7_koppen_v2_web.png`

The author supplied the v2 Köppen render as an absolute reference. It is a **true 2:1 equirectangular
plot with a labelled graticule and named continents** — the one thing missing from every reference
sheet. Measured directly:

- Plot frame: rows 168–2079, cols 120–3943 → **3822 × 1910 px, ratio 2.0010**.
- 10.619 px/° longitude, 10.617 px/° latitude — isotropic, confirming a clean equirectangular.
- Land fraction **0.306**, against v10's 0.315 — close, as expected for the same world.

Caveats the author stated and this audit confirms: it is an **earlier stitch**, so some shapes are not
final and some positions have since moved. It is therefore an authority on **absolute position**, not
on coastline shape. Where it and a per-continent zoom disagree about shape, the zoom wins (the
author's standing rule); where they disagree about *where a continent sits*, this render is the only
absolutely-referenced source available and the zooms cannot arbitrate at all.

Connected-component extents measured from it (scipy, 8-connectivity, after a 3×3 opening to kill
graticule speckle):

| Component | Identified as | Latitude | Longitude |
|---|---|---|---|
| 265 (711,512 px) | Polnaria | −89.7 to −62.8 | all |
| 13 (258,476) | Lishan/Palantine | −16.4 to +47.6 | 11.1–81.2 |
| 27 (251,370) | Karas Guran | −42.8 to +34.7 | 248.8–317.4 |
| 16 (196,683) | Kethara | −13.8 to +44.5 | 171.5–227.0 |
| 133 (187,128) | Ulthwain/Arisca | −50.3 to −8.5 | 0.9–84.2 |
| 53 (133,366) | Altruëasia | −42.8 to +7.7 | **100.5–153.2** |
| 37 (123,882) | Ela Tarëm | −36.3 to +24.9 | 323.4–359.3 |
| 15 (77,464) | Kal Ushar | +15.0 to +44.5 | 108.2–153.2 |
| 7 (45,241) | Maris | +51.4 to +69.7 | **77.6–116.5** |
| 3 (40,563) | Kal Torith | +51.4 to +72.6 | 196.1–227.4 |
| 5 (30,175) | **Sironia piece A** | +51.4 to +70.4 | 0.0–22.6 |
| 1 (16,719) | **Sironia piece B** | +65.4 to +77.1 | 334.7–360.0 |
| 10 (11,626) | **Sironia piece C** | +52.0 to +64.0 | 346.8–360.0 |
| 261 (7,422) | southern island chain | −64.1 to −57.3 | 28.7–52.6 |

Named labels printed on the render confirm the tectonic sheets independently:
**Lishan west / Palantine east**, and **Ulthwain west / Arisca east**. The render also prints
**"Carrand Sea"** as an interior label in L/P at roughly +28°N / 40°E.

## 6.2 The true grid scale — 195.4 mi, not 200

From `reference/CEAROI_PLANETARY_REFERENCE.md` §Map frame and
`canon_final/01_planet_and_system_REFRESHER.md`:

> The two sheets tile the globe as 90 + 120 = 210 cells, so **1 cell = 195.4 mi** and the mapped belt
> runs to **±51.43°**. The chart's printed "200 miles" is the in-world round number and is 2.4%
> optimistic.

So **1 grid square = 360/210 = 1.71428° = 195.4 mi**, not 1.755°/200 mi. Every subagent used the
printed 200-mile figure, so **all §2 degree measurements are 2.4% too large** and must be multiplied
by 0.9768.

This resolves Blocker B exactly, with no residue:

- Back sheet measured **120 × 60 squares**. At 1.71428°: **205.71° × 102.86°**.
- 120 cells of 210 = 205.71° — "slightly more than a hemisphere", precisely as the author said.
- 60 rows → ±51.43° of latitude — **exactly the canon mapped belt**.

Both figures land on canon to the second decimal. The 120×60 integer tiling was not a coincidence and
the sheet is not anomalous.

## 6.3 What the scale correction fixes

| §2 finding | At 200 mi | At 195.4 mi | Verdict |
|---|---|---|---|
| Karas Guran ~3% oversize | 3% | **0.6%** | **artifact — v10 is correct** |
| Kethara 1–2° drift | 1–2° | **<0.5°** | **artifact — v10 is correct** |
| Blobs 415/419 ~1.9°S drift | 1.9° | ~0.3° residual | **mostly artifact** |
| Altruëasia span | 53.8° | **52.6°** | vs Köppen's **52.7°** — **exact match, confirms the art** |
| L/P north extent | +60.6°N | **+59.0°N** | still far short of v10's +67.1°N |
| L/P south extent | −16.8°N | **−16.6°N** | vs Köppen's −16.4°N — good agreement |
| Kal Ushar longitude span | 29.9° | **29.2°** | vs v10's 44.8° and Köppen's 45.0° — **unresolved** |

The systematic back-side drift was a unit error, not a mask defect. **Karas Guran and Kethara need no
correction.**

## 6.4 Reconciled per-continent table — Köppen anchor vs v10

| Continent | Köppen anchor | v10 | Verdict |
|---|---|---|---|
| **Ela Tarëm** | −36.3/+24.9, 323.4–359.3 | −36.2/+24.8, 323.5–359.1 | ✅ **exact** — all three sources agree |
| **Karas Guran** | −42.8/+34.7, 248.8–317.4 | −42.6/+34.6, 248.9–317.2 | ✅ **exact** |
| **Polnaria (extent)** | −89.7/−62.8, all lon | −90.0/−62.9, all lon | ✅ extent matches; **shape does not** (§6.5) |
| **Kethara** | −13.8/+44.5, 171.5–227.0 | −13.7/+42.7, 171.7–226.8 | ✅ lon exact; north 1.8° low |
| **Kal Torith** | +51.4/+72.6, 196.1–227.4 | +46.8/+72.4, 196.1–227.3 | ✅ lon exact; south extends 4.6° too far |
| **Ulthwain/Arisca** | −50.3/−8.5, 0.9–84.2 | −53.6/−8.6, 1.4–86.3 | ⚠️ north edge agrees; south 3.3° too far, east 2.1° too far |
| **Kal Ushar** | +15.0/+44.5, 108.2–153.2 | +18.6/+47.2, 108.3–153.1 | ⚠️ lon exact; **v10 sits 3.5° too far north**; zoom disagrees with both (§6.6) |
| **Maris** | +51.4/+69.7, **77.6–116.5** | +49.2/+71.6, **84.7–123.5** | ❌ **v10 is 7.0° too far east** — session 2's shift |
| **Altruëasia** | −42.8/+7.7, **100.5–153.2** | −42.6/+7.5, **115.9–153.0** | ❌ **v10's west edge is 15.4° / ~1,750 mi too far east** |
| **Lishan/Palantine** | −16.4/+47.6, 11.1–81.2 | −17.8/+67.1, 2.0–86.9 | ❌ north +19.5°, west −9.1°, east +5.7° (but north is a *deliberate* canon revision — §6.6) |
| **Sironia** | **three pieces**, +51.4 to +77.1, 334.7→22.6 | **two blobs**, +61.4 to +87.2, 324.4→12.2 | ❌ **wrong count and ~10–14° too far north** |

**Altruëasia is now settled beyond argument.** Three independent sources agree: the zoom sheet's own
grid (52.6° span, anchor-free), the front-half rough sheet (west edge ~102.7°E), and the Köppen anchor
(100.5°E, 52.7° span). v10's 115.9°E is wrong by ~1,750 miles. Blob 378 is the missing southwestern
arm and belongs merged into blob 227.

**Sironia is now settled too.** The polar art shows three landmasses; the Köppen anchor shows three
components (5, 1, 10) spanning +51.4 to +77.1°N across the 0°E seam. v10 has two blobs at +61.4 to
+87.2°N. Both independent sources agree against v10 on **both** the count and the latitude. Session 2's
NW shift of 10.3° moved Sironia off its anchored position.

## 6.5 The strait — all three sources reconciled

Running the same transects on the Köppen anchor as were run on v10:

| Anchor point | Köppen v2 | v10 |
|---|---|---|
| Isthmus −8.5°N / 38.5°E | L/P land ✓ | L/P land ✓ |
| Strait east end −18°N / 42°E | **water** ✓ | **Ulthwain land** ✗ |
| Strait west end −15°N / 34°E | **Ulthwain land** ✗ | **Ulthwain land** ✗ |

In the Köppen anchor a water gap exists at **every** longitude from 30°E to 46°E — 2° wide at 34°E,
narrowing to ~0.5–1° (55–115 mi) around 38–40°E. In v10 the corridor is choked with interleaved L/P
and Ulthwain fingers.

**Consolidated reading.** The strait runs roughly WNW–ESE from about **(−14°N, 34°E)** to
**(−18°N, 42°E)**, pinching to **86–115 miles near 38.4–38.7°E**. Three independent sources put the
pinch at that longitude: southern zoom 38.4°E, front-half sheet 38.7°E, Köppen anchor 38–40°E.

**New finding: the canonical strait west end is itself stale.** −15°N/34°E is Ulthwain land in the
Köppen anchor *and* in v10 *and* is only marginally water in the zoom. The drawn strait's west end
sits nearer −14°N, and the whole feature is further east and slightly south than the recorded canon
coordinates. The east end (−18°N/42°E) checks out in both the zoom and the anchor. **The west-end
coordinate should be updated in canon, not used to validate the mask.**

## 6.6 What remains genuinely open

1. **Kal Ushar's scale.** The zoom sheet's own grid gives a 29.2° longitude span. v10 says 44.8° and
   the Köppen anchor independently says 45.0°. **Two absolutely-referenced sources agree with each
   other and disagree with the zoom by 33%.** Since the zoom is the precise-coastline authority and
   the anchor is the position authority, they cannot both be right about size. Either Kal Ushar was
   deliberately redrawn substantially smaller in the revision, or that sheet was exported at a
   different scale than its grid implies. **Needs an authorial ruling.**
2. **L/P's northern fjords.** Köppen says +47.6°N, the zoom says +59.0°N, v10 says +67.1°N. The
   session-2 log records the fjord extension as a deliberate canon revision, so Köppen's +47.6°N is
   simply pre-revision and not evidence against it. But **v10 overshot the revised art by 8.1° / ~920
   miles** — and that northern territory is precisely what Sironia and Maris were moved to clear.
   Correcting L/P's north may remove the reason for both of those moves.
3. **The north polar sheet's projection.** Still has no graticule, no pole marker and no longitude
   anchor. The Köppen render now fixes Sironia's, Maris's and Kal Torith's absolute positions, which
   is enough to *place* them — but not enough to warp the polar sheet's coastline detail onto the
   grid. South pole is authorised and proceeding; **north pole still needs a ruling.**
4. **The sub-cell islets in the strait corridor** (4–20 mi against a 7.8-mi cell) — the translation
   choice from §9 decision 1, still unanswered.
5. **The Sill.** Not drawn on any available sheet, including the Köppen render. Canon requires it at
   ~+60°N/100°E as a habitability-designed feature.
6. **The Riftlands basin** terrain class — land, water, or a third class.

---

# 7. RESOLVED — author rulings and derived projections (same session)

## 7.1 Author rulings received

1. **Kal Ushar** — the zoom sheet is at an odd scale. Use the zoom for exact coastline *shape*; its
   *size* is correct relative to Altruëasia as drawn in the combined front-half sheet.
2. **North polar sheet** — derive the projection by matching the three landmasses to their
   anchored positions.
3. **Strait islets** — **drop to water.**
4. **Riftlands** — land: a sunken basin ringed with mountains. Canon docs carry the detail.

## 7.2 Both polar projections, derived

Fitted by maximising agreement between the warped sheet and the Köppen anchor. Azimuth θ is measured
clockwise from image-up; r is pixel radius from the pole.

**North sheet** (`Cëaroi north pole geo No Grid.jpg`, 3072²) — fitted against the three separated
landmasses, which pin it tightly:

- **Pole = image centre (1536, 1536)** — the fit returned the exact centre.
- **lat = 90° − 0.025111 × r**
- **lon = 345.0° − θ** (longitude increases **counter-clockwise**)
- **92.5% of art land pixels fall on anchored land.**

The azimuth constant was also derived analytically and independently from each continent before the
fit: Maris gives A = 345.0, Kal Torith gives A = 345.05, Sironia's total span confirms it.
**Three independent derivations agree to 0.1°.** Azimuth maps 1:1 to longitude (Maris: 38.8° of
azimuth against 38.9° of longitude), so the sheet *is* a genuine azimuthal projection in longitude.

**South sheet** (`Cëaroi South Pole - Polnaria no grid.jpg`, 3072²) — area overlap is a weak
constraint here because Polnaria is one huge blob, so this was fitted on the **coastline** instead:
the art's outer land radius per azimuth against the anchor's northernmost Polnaria latitude per
longitude.

- **Pole = image centre** (the fit returned 1528, 1536 — 8 px, under one grid square, off centre)
- **lat = −90° + 0.025111 × r**
- **lon = 316.0° + θ** (longitude increases **clockwise** — opposite handedness to the north, which
  is exactly right for viewing the opposite pole from outside)
- **Coastline RMS 0.95° ≈ 107 miles**, about half a grid square.

### The projection lands on canon, which is the real confirmation

The scale constant was **not** fitted to canon — it was fitted to the anchor, and then found to match.
At the sheets' edge midpoints (r = 1536):

> lat = 90 − 0.025111 × 1536 = **51.43°N**

**±51.43° is exactly the canon mapped belt** from `CEAROI_PLANETARY_REFERENCE.md`. The free fit gave
0.02505 (north) and 0.02450 (south) against the canon-derived 0.025111 — agreement to 0.2% and 2.4%
respectively, and for the south the canon value scores within 0.03° RMS of the free optimum, i.e. the
data cannot distinguish them.

**So the four sheets tile the globe exactly:** two belt sheets covering ±51.43° (90 + 120 = 210 cells)
plus two polar caps covering the remainder. No gap, no overlap. This was not designed for — it fell
out of an independent fit, and it is strong evidence both polar sheets are true azimuthal equidistant
projections centred on the pole.

## 7.3 Kal Ushar's true size, per the author's method

Measured from the combined front-half sheet (connected components, no-grid version):

| Component | Identified as | bbox width | bbox height | area |
|---|---|---|---|---|
| 60 | Kal Ushar | 696 px | 545 px | 181,618 px |
| 129 | Altruëasia | 956 px | 911 px | 349,486 px |

Kal Ushar / Altruëasia **width ratio = 0.728**; area ratio 0.520, whose square root is 0.721 —
consistent, so the ratio is robust.

Altruëasia's true longitude span is **52.7°** (Köppen anchor 100.5–153.2°E; its own zoom gives 52.6°
at the corrected scale — two independent sources agreeing to 0.1°). Therefore:

- **Kal Ushar longitude span = 52.7 × 0.728 = 38.4°**
- **Kal Ushar latitude span = 50.5 × 545/911 = 30.2°**

Cross-check: scaling the zoom's own measurements (29.2° × 23.0° at the corrected 195.4 mi scale) by
the required factor of **1.315×** gives 38.4° × **30.3°** — against 30.2° from the ratio method.
**Agreement to 0.1°.** The two methods are independent, so the scale factor is solid.

| Source | Longitude span | Latitude span |
|---|---|---|
| Kal Ushar zoom, own grid | 29.2° | 23.0° |
| **Author's method (combined-sheet ratio)** | **38.4°** | **30.2°** |
| Köppen anchor | 45.0° | 29.5° |
| v10 | 44.8° | 28.6° |

**Reading:** latitude agrees across every source at ~29–30°; only longitude was in dispute. The
revised Kal Ushar is genuinely **~15% narrower east–west** than the old stitch — a real shape change
in the revision, not an error. **Apply the zoom's coastline scaled by 1.315×**, giving a final extent
of about **112.3–150.7°E, +13.7 to +43.9°N** when centred on its anchored centroid.

## 7.4 The Riftlands — already canon, already modelled

`canon_final/02_geology_and_tectonics_REFRESHER.md` carries the full treatment:

> **B2 Riftlands Ring** — closed-basin collision — arc round the dark circle.
> Dark circle = **relict ocean basin** (trapped old oceanic crust, ~1,000 mi, ringed by dead
> subduction, like the Black Sea). Basin = **sunken plain below sea level**, rim scarp, Num Ri range
> on N/E rim. Four craters: Sil Eterna 2.10 mi deep, Sil Noxa 1.40, Sil Inferma 1.25, Sil Arctinis 1.20.

And from the v11→v12 addendum:

> **Riftlands restored to canon** — the **−800 ft ± 200 ft blight floor** and the four named craters
> (Sil Eterna −11,088 ft, Noxa −7,392 ft, Inferma −6,600 ft, Arctinis −6,336 ft) were accidentally
> flattened by an earlier hygiene sweep and are now reinstated.

**Three consequences:**

1. It is **land** in `g9_land` — a dry basin below sea level, like the Dead Sea or Qattara. No mask
   change needed; the grey disc should stay land, which is what v10 already does.
2. The elevation treatment **already exists** in `g9_elev_v3fix9.npy` at the −800 ft floor with the
   four craters. It must be **preserved** through any re-derivation — it has been accidentally
   flattened once already.
3. It confirms the audit's reading of the tectonic sheet: the four dark blotches the L/P subagent saw
   inside the grey disc are the four Sil craters, and Palantine hosts the Riftlands, which is why the
   ring sits east of the B1 suture.

## 7.5 Two other flags closed by the canon docs

**The Sill is not missing.** `CEAROI_GLOSSARY.md`:

> **The Sill** — **submarine ridge** across the mouth of the northern sea; gates warm-water reach to
> the far north.

It is bathymetry, not coastline. It was never supposed to appear on a surface map, so its absence
from every sheet is correct and the §6.6 flag is withdrawn. It still has to be carried into the
bathymetry step, where §2c's habitability rule applies to it.

**The Carrand is confirmed twice over.** Canon: *"B1 Lishan–Palantine Suture — cont. collision — NW
interior spine; non-volcanic; **Carrand Sea in trapped basin**."* The Köppen render prints
"Carrand Sea" at roughly +28°N/40°E; the L/P zoom's Lake 1 measures 1.58 M sq mi against canon's
1.52 M and sits at +30.8°N/44.6°E. Lake 1 is the Carrand, it sits in the suture's trapped basin, and
the tectonic sheet's red line runs right past it. All four sources agree.

## 7.6 NEW — the Austral pinch is far narrower than canon

With the south projection derived, the pinch is measurable for the first time.

**Polnaria's northern coastline, warped to the grid, every 15° of longitude:**
it swings from **−62.9°N** (at 165°E) to **−79.3°N** (at 105°E) — a **16.4° swing**. v10's flat
−62.9°N boundary corresponds only to the single most equatorward point, so **v10 overstates Polnaria
almost everywhere.**

**At the canonical pinch longitude of 38.5°E:**

| Quantity | Value |
|---|---|
| Polnaria north coast (warped art) | **−65.22°N** |
| Island chain southern edge (anchor) | **−61.59°N** |
| **Gap** | **3.64° = 414 miles** |
| **Canon figure** | **939 miles** |

The south polar sheet's own satellite archipelago comes even closer to Polnaria — **236 miles** at its
tightest. Whichever chain is the canonical one, **the passage is substantially narrower than canon
records** — somewhere between 236 and 414 miles against 939.

**This is a drift flag under master-prompt §2c and it needs a decision before L4 is re-run.**

Mechanism and direction: a narrower Austral passage throttles circumpolar transport. Canon currently
records ~232 Sv streamfunction / ~200 Sv net section flux through a 939-mile gap. Cutting the gap to
~414 miles cannot leave that number intact. Physically, a weaker circumpolar current means **less
thermal isolation of the south polar region** — more meridional heat reaches Polnaria's coast. By
§2c's test that is **habitability-positive drift** (a warmer, more survivable southern rim), so the
rule says inform and accept rather than fix. But it is not a small correction: it invalidates the
recorded Sv figures and forces an L4 re-run rather than a patch, and it interacts with the Sill,
which does the analogous job in the north.

Three readings, none of which I should pick:

- **(a) The art is right and canon is stale.** The 939-mile figure predates the coastline revisions;
  accept ~414 mi, re-run L4, update the transport figures. Habitability-positive, largest rebuild.
- **(b) The 939-mile figure is canon and the geometry should be adjusted to honour it.** Polnaria's
  coast or the island chain moves at 38.5°E until the gap measures 939 mi. Preserves all downstream
  L4 numbers; requires moving drawn coastline, which conflicts with the precise-zoom rule.
- **(c) The pinch is at a different longitude than 38.5°E.** The recorded pinch coordinate may be as
  stale as the strait's west end turned out to be. Worth checking before either of the above — the
  narrowest gap around the whole circumpolar path may sit elsewhere and may measure closer to 939 mi.

**Recommendation: check (c) first.** It is cheap, it has precedent from this same audit, and if the
true narrowest point is elsewhere the choice between (a) and (b) may not arise.

## 7.7 NEW — a tectonic canon conflict

`CEAROI_GLOSSARY.md` records:

> **Arisca** — eastern half of the southern continent; equal-mass twin of Ulthwain, **split along the
> Ridgeline (B6 suture)**.

and `02_geology_and_tectonics_REFRESHER.md` lists **B6 Meridian Suture** as a *continental collision*.

The new `ulthwain and arisca split.png` shows the opposite: a **rift**, with divergence arrows east
and west and rift-flank mountains forming in response. A collision suture and an active rift are not
the same structure and imply opposite histories, opposite stress regimes and different mountain types.

Under canon precedence §4 the author's statement in conversation outranks the layer docs, so the rift
reading governs — but **B6 needs re-describing in L2 and in the glossary**, and it changes what the
Ridgeline mountains are. Flagged for the canon-update pass, not resolved here.

---

# 8. v11 BUILT — outcome, and a correction to §7.6

## 8.1 CORRECTION: the Austral pinch is NOT a crisis. Canon is essentially right.

**§7.6's 414-mile figure was an artefact and is withdrawn.** It compared Polnaria's coast taken
from the *warped art* against the island chain taken from the *Köppen anchor* — two different
registrations. With both in the same v11 mask, and scanning every longitude:

| Barrier considered | Narrowest gap | Longitude |
|---|---|---|
| continent-scale only (Ulthwain/Arisca) | 1,665–1,727 mi | **38.0–38.5°E** |
| including the island chain | **≈1,047 mi** | 38.0–38.5°E |
| **canon** | **939 mi** | **38.5°E** |

Two findings, both favourable:

1. **The canonical pinch longitude is confirmed exactly.** Scanned at 0.5° resolution around the
   whole circumpolar path, the narrowest continent-to-continent constriction falls at
   **38.0–38.5°E** — precisely where canon puts it. The worry in §6.5 that the pinch coordinate
   might be as stale as the strait's west end was unfounded.
2. **The width agrees to ~11%.** 1,047 mi measured against 939 mi recorded, with the island chain
   as the barrier — which is therefore what canon was measuring to.

So the §2c drift flag is withdrawn. The recorded ~232 Sv / ~200 Sv transport figures rest on a
passage geometry that v11 reproduces within about a tenth, and L4 does not need re-deriving on
this account. (It still needs re-running on the new coastline generally.)

One genuine curiosity remains: several points where Polnaria's coast passes within **55–95 miles**
of a small offshore island (lon 190.5, 334, 248, 199.5). These are not circumpolar chokes — flow
goes around an islet — but they are places where the drawn coast nearly touches, and they may
matter for local bathymetry and shelf work. Full profile in `modeling/austral_profile_v11.json`.

## 8.2 What v11 is

| Quantity | v10 | **v11** | anchor | canon |
|---|---|---|---|---|
| land cells | 4,368,900 | **4,263,139** | — | — |
| land fraction | 0.3150 | **0.3093** | 0.3005 | 0.2837 |
| land area (spherical) | 165.05 M sq mi | **162.43 M sq mi** | — | 152.03 M |
| components | 445 | **330** | — | — |

Built from scratch as the union of registered reference sheets rather than by patching v10 —
every cell traces to a zoom sheet (shape) plus the Köppen render (position). Karas Guran, Kethara
and Ela Tarëm were confirmed correct and are essentially unchanged; the 2.4% scale error that made
them look 3% oversize in §2 was mine.

Land area is **+6.8% over canon** (v10 was +8.6%), i.e. v11 moves toward canon but the reference-art
expansions still leave the world wetter in land than the 152.03 M figure. Worth a ruling eventually;
not blocking.

**All eight litmus anchors now read correctly, including the author's flagged bug:** the strait's
west and east ends are open water in v11 where v10 had Ulthwain land.

## 8.3 Two collisions — reported, not resolved

Per the author's standing rule, a revised zoom coastline is accepted and any collision it creates
is reported for the author to adjust.

1. **Lishan/Palantine × Sironia — 2,101 cells (~128,000 sq mi) at lat 51.2–56.4°N, lon 4.6–21.4°E.**
   L/P's revised northern fjord network reaches ~+60°N and overruns Sironia's southernmost piece.
   The two have merged into a single component in v11. This is the direct consequence of the fjord
   revision, and it is worth noting that **the fjord extension is also what Sironia and Maris were
   moved to clear in session 2** — those moves are now undone (both are back at their anchored
   positions), so this collision is the unresolved remainder of that same problem.
2. **Ulthwain/Arisca × Polnaria — 452 cells (~27,600 sq mi) at lat −59.4 to −58.1°N, lon 49.5–52.5°E.**
   The southern island chain overlaps Polnaria's warped coast. Small, and near the Austral passage,
   so it has current implications.

## 8.4 NEW — the Carrand is drawn open to the sea

Canon: *"B1 Lishan–Palantine Suture ... Carrand Sea in trapped basin"*, 1.52 M sq mi.

In v11 the Carrand is **connected to the open ocean** — it is a gulf, not an enclosed sea. I checked
whether this was a rasterisation artefact (a land neck thinner than one 7.81-mi cell) and it is
**not**: the Carrand is ocean-connected **in the reference art itself**, at full art resolution.

So the revised L/P art draws the Carrand with an outlet, while canon describes a trapped basin.
Under canon precedence §4 the layer documents outrank the drawn map, which would favour closing it;
under the author's standing rule the revised zoom is accepted and the conflict is reported. **This
one needs a ruling** — it changes whether the Carrand is a salt basin or a marine gulf, which
changes its temperature, its salinity, its effect on regional climate, and whether L8 drains into it.

For scale: the largest genuinely enclosed water body anywhere in v11 is 0.379 M sq mi (in Karas
Guran). Nothing approaching 1.52 M exists as a closed basin.

## 8.5 A correction to the session-2 lessons

`SESSION_LESSONS_2026-09-13_v2.md` §2 records "the reference art is 7–15% non-equirectangular" as
the session's single biggest lesson. **It is wrong as stated.** Measured aspect mismatch per sheet:
L/P 0.04%, Ulthwain 0.1%, Altruëasia ~0%, Kal Ushar 0.7%, Ela Tarëm ≤3%, back side 0.01%, front
half 0%. Every sheet's pixel grid is square. The 7–15% figure came from an incorrectly assumed
lat/lon frame — a registration-hint error — not from projection distortion. The correct lesson is
the one in derivation 08 §6: **key colour segmentation on the uniform thing (water), never on the
variable thing (land)**, which is what actually cost this session a rebuild.

## 8.6 Data preserved

Per the data-preservation rule, nothing was discarded. Backed up before the build:
`_pre-rerun/g9_land_v10_pre-v11.npy`, `labels_v10_pre-v11.npz`, `g9_elev_v3fix9_pre-v11.npy`.

Note: the handoff records `_pre-rerun/g9_land_v3fix9_pre-lp-and-moves.npy` as existing. **It does
not.** The pristine `g9_land_v3fix9.npy` is still intact in `v12/`, so the baseline is preserved
regardless, but the handoff's claim should be corrected.

All build scripts saved to `modeling/scripts/` (helpers_v11, fit_sheets_v11, fit_refine_v11,
build_v11, austral_scan_v11, render_v11_map) and referenced by name in derivation 08, per the
reproducibility rule.

## 8.7 Open items before topography

1. **The two collisions** (§8.3) — author adjustment needed.
2. **The Carrand's enclosure** (§8.4) — ruling needed.
3. **Land area +6.8% over canon** — accept or correct.
4. **North polar sheet** is now registered, but Sironia's three-piece structure replaces v10's two
   blobs; confirm that is wanted.
5. **B6 tectonic conflict** (§7.7) — suture vs rift, needs a canon edit.
6. **Riftlands elevation must be preserved** through the topography step — the −800 ft floor and
   the four Sil craters already exist in `g9_elev_v3fix9` and have been accidentally flattened once
   before.
