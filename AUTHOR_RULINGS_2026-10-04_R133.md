# Author ruling R133 (2026-10-04): the fjord compositions go AUTHOR-DRAWN on fresh marking plates — the ET sketch reference discarded; zoom plates with scale markers for every fjord district

Recorded by the integrator (S13, session ce718594). Chain: … R131 → R132 → **R133**. Source: two author messages in
session 2026-10-04 evening, after R132.

## The author, verbatim

> *"give zoom ins for each fjord district and I will mark general location of fjords same as here"*

> *"same with this. discard current reference, give a fresh plate with scale markers and I will draw in higher detail
> to avoid confusion"*

## R133-1 — the reading

1. **The ET L2 sketch reference is DISCARDED** ("same with this. discard current reference"): the L2-a1/a2/a3 lineage
   is closed as a record; nothing further is built from the old strokes. The L2-a3 rebuild (R132 impl) was stopped
   mid-build; R132-1's structural reading of the two-secondaries mark stands as the author's intent and will be
   REDRAWN by the author on the fresh plate rather than reconstructed from the old sketch.
2. **Every fjord district gets fresh zoom plates with scale markers**, and the author draws the fjords on them in
   higher detail — the same marking convention as the ET round (red = main fjords, orange = branches).
3. This supersedes the generated-layout path for the other fjord sheets: **all fjord-district compositions become
   author-drawn designs**, elaborated by the system per R131-1(3) (organic bends, subordinate branches) once each
   drawing returns.

## R133-2 — the district inventory (from the tracked fjord-region generations)

| sheet | generation | regions | extent |
|---|---|---|---|
| Ela Tarëm | `rf1/fjord_regions_20261003_m1_ela_tarem` | 1 | 2,228 km |
| LP | `rf1/fjord_regions_20260926_v2_lp` | 2 | R1 north coast 7,147 km; R2 (LP-3 ext) 1,143 km |
| Kethara | `rf1/fjord_regions_20260927_v1_kethara` | 1 | 3,523 km |
| Kal Torith | `rf1/fjord_regions_20260927_v1_kal_torith` | 1 | 2,261 km |
| Arisca-Ulthwain | `rf1/fjord_regions_20260927_v1_arisca_ulthwain` | 3 | 635 / 493 / 719 km |

(Sironia and Maris have no fjord regions — R104-6.)

*(impl)*
- Long districts are split into overlapping segments so each plate is drawable at high detail [PROPOSED: long axis
  ≤ ~2,000 km per plate, ~5% overlap, ≥1 px/km]: LP R1 × 4, Kethara × 2, ET × 2, the rest 1 each ≈ 13 plates.
- Plate format: ONE large clean paint panel per plate (muted hillshade palette, no saturated red/orange ink), a
  labelled 100-km grid + scale bar + lat-lon frame ticks (the "scale markers"), the district boundary faint-dashed,
  locator inset, small Norway reference inset, baseline provenance line, and the drawing convention printed on the
  plate. Pristine copies sha-registered for stroke extraction.
- Baselines: the F80 final candidates (`drainage_integrity_20261001_c2_{ela_tarem,lp,arisca_ulthwain,kal_torith}`,
  `_r2_kethara`); ET may use the medium-chain m1 baseline already in use for its composition work.
- The returned drawings are processed with the NEW full skeleton-graph extractor (R132-2 impl) — every drawn branch
  carried, coverage-audited.
- Staging: `Review/overlays and ai output/S13_fjord_marking/`.

## Delivered (2026-10-04 late night, builder W2; integrator-checked, staged, hash-verified)

- **14 marking plates + `REGISTRY.json`** (registry sha256 `2e430a46…d473`; per-plate sha256 and the native bbox,
  upsample and baseline of each panel are in the registry): ET-F1/F2, LP-F1…F5 (region 1, five segments all at 2×
  after a re-split — the first cut left two segments at 1×), LP-F6 (the LP-3 extension), KE-F1/F2, KT-F1 (native
  0.71 km/px), AU-F1/F2/F3. Baselines: the F80 final candidates, read-only (ET uses `20261001_c2` for uniformity).
- Integrator review caught and had fixed before staging: the "Ela Taräm" title misspelling (canon **Ela Tarëm**);
  furniture overlapping the paint panel (the Norway inset's unbounded height + labels drawn on the panel itself —
  both structural, fixed in the shared renderer, all 14 re-rendered under one code path); caption clipping (now
  wrapped to measured pixel width). Every panel is now 100% unobstructed terrain; all labels live in margin lanes.
- **The stroke extractor is ready** (`builder_W2/extract_strokes.py`): skeleton-graph decomposition at junctions
  (every drawn branch carried, cycle-safe), HSV red/orange separation, pristine-plate sha registration, and the
  R132-2 coverage audit as a callable. Its smoke-test coverage numbers against the DISCARDED old sketch were
  moderate and unexplained — flagged to be understood on the first real drawing before the coverage gate is trusted.
- **Awaiting the author:** the drawings themselves — red = main fjords, orange = branches, on any or all of the 14
  plates (the convention is printed on each plate; lines are rough guides per R131).

## Inland revision (2026-10-05 morning; the author: "the lp and kethara plates are TOO zoomed in, they should both capture a larger amount of the area inland of the fjords")

- **LP-F1…F6 and KE-F1/F2 re-windowed inland** (landward side determined from the data — south on both sheets;
  extension = 2× the segment's median region depth, floor 500 km): LP +1,105…+3,527 km, Kethara +2,934/+4,198 km of
  interior beyond the fjord zone. Along-coast splits and ids unchanged. ET/KT/AU untouched (byte-identical,
  hash-proven).
- KE-F1 alone needed a fractional upsample to stay above ~1 px/km at its 4,198 km depth: the renderer gained a
  guarded 1.5× path (integer factors bit-identical by construction; the 13 other plates re-hashed unchanged).
  KE-F1 is 1.5× (~1.29/1.07 km/px); all other revised plates kept 2×.
- Staged and hash-verified 14/14; **REGISTRY sha256 `e94f0549…a7e650`** (entries carry `inland_extension_km`).
- One flagged judgment call: LP region 2 (LP-F6) has no independent coast; it was extended in region 1's landward
  direction (south) — open to the author's correction.

## Lake revision (2026-10-05; the author: "the LP crops dont show interior lakes.")

- Root cause: the panel coloured water only at `z <= 0`; interior lake surfaces sit above sea level (R11/R12), so
  they rendered as land. Fix: the authored partition classes 2 (lake) and 3 (channel) overlay as water, loaded per
  window from each sheet's partition generation (now recorded per entry in the registry). **Not LP-only: Kethara's
  two windows also carried hidden lake area** (59,945 / 76,399 px) — the author drew KE-F1/F2 blind to those lakes;
  the KE confirmation plates will show the lakes and flag any stroke-lake collisions for the author's call.
- 7 plates changed (LP-F2…F6, KE-F1/F2 — LP-F3 now shows the Carrand Sea chain); the 7 zero-lake plates are
  byte-identical (hash-proven no-op). Staged and verified 14/14; REGISTRY sha256 `2c1b65b4…1a6434`.
- The pre-lake pristine set is preserved at `S13_fjord_marking/_superseded_20261005_nolakes/` — **the author's seven
  returned drawings (found staged 2026-10-05: ET-F1/F2, KE-F1/F2, AU-F1/F2/F3, "marked" copies) register against
  THOSE bytes**, and their processing (extraction → elaboration → carve previews → confirmation plates, builder RET)
  runs from that snapshot.
