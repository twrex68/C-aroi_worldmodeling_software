# Author rulings R90 (2026-09-25, S12): ADQ-94/95/96, and carving by mountain type

Recorded by the integrator (S12, Opus). Chain: … R88 → R89 → **R90**.

## The author, verbatim

On the Stage D engine fix (2026-09-25):
> *"make sure their are some different random seeds and directions and that you vary channel carving and dendritic
> nature slightly by mountain TYPE (so alpines get similar carving but slightly different then himalayan, etc.)"*

Then:
> *"adq-96 Go / ADq-94 confirmed / Adq-95 LP r01 should be andean, otherwise correct and r01 foreground faces west/north
> west. KG andean face sea, AL r05 should be alpine, only r07 is himalayan, r01 is andean, r06/r02/r03 are volcanic."*

## R90-1 — Carving varies by mountain type, with per-range seeds and directions

- *(impl)* **Stage C v2** (`l3_uplift_field_v2.py`) carries per-type carving. Each range's erodibility is modulated by
  noise seeded per range (`cearoi_seeds_v1` keys: slug, 'carve', range id) and stretched along that range's own valley
  direction (across its axis for himalayan, Andean, rift and alpine; along it for trellis).
- **The per-type table:**

| type | channel-initiation area | diffusion |
|---|---|---|
| alpine | 10 km² | 1.0× |
| himalayan | 14 km² | 0.8× |
| Andean | 8 km² | 1.0× |
| dissected | 6 km² | 1.6× |
| rift | 12 km² | 1.0× |
| old glaciated | 12 km² | 1.3× |
| volcanic | 6 km² | 0.8× |
| lones | 0 (incise freely) | — |

- Every value is a candidate judged on the Stage D plates.
- **Engine v6** takes the per-cell channel-initiation field. **Driver v4** reads the fields.

## R90-2 — ADQ-96: the Stage D follow-up sweep, GO

- The grid is the alpine D ∈ {0.3, 0.6, 1.0} m²/yr, with the per-type table above (acc scale 1), lones at acc 0, and
  600 steps at most.
- It runs on LP himalayan, LP alpine and Ela Tarëm alpine.
- *(impl)* The Ela Tarëm window runs after the ET ranges confirmed in R90-3 are promoted.

## R90-3 — ADQ-94: the delineations are CONFIRMED

- **Ela Tarëm C01** (the coastal crescent between ET-R01 and ET-R03) is a new range: Andean.
- **Ela Tarëm C02** (the squarish range south of the inland great lake) is a new range: dissected upland.
- **Polnaria C01** (the interior range on the left) is a new range: alpine, glaciated.
- **Kethara's northern fjord coast** is land within 200 km of the indented northern sea, with intensity centred on the
  drawn terrain and tapering east, west and inland.
- *(impl)* The new ranges are promoted: lone class → range class, new owner ids, envelopes from the R18 width ladder.
  Numbering continues: ET-R06 (crescent), ET-R07 (square), PO-R04.

## R90-4 — ADQ-95 and the Alturasia corrections

- **LP-R01: Andean, its front facing west / north-west** (296°, as proposed).
- **KG Andean ranges (R01, R03, R05, R07): fronts face the sea** (their seaward flanks, as proposed).
- **Alturasia:**
  - **AL-R05: alpine.**
  - **AL-R07: the ONLY himalayan.** Its front side is not stated, so it stays symmetric.
  - **AL-R01: Andean.**
  - **AL-R02, AL-R03, AL-R06: volcanic.**
  - AL-R04 is not restated, so it stays alpine (the proposal).

## R90-5 — Kal Ushar: the missed ranges, circled by the author

> *"in ...\Review\overlays and ai output\S12_range_atlas KU additional Mountains circled.png has the mountains you
> missed on kal ushar circled, all alpine"*

- The author circled **four ranges down the east side of Kal Ushar**, north of and beside the inland lake. This is the
  north–south belt canon describes.
- **All four are alpine.**
- *(impl)* `c1_author_circles_extract_v1` takes each red stroke's filled convex hull and assigns member stamps by R7's
  60% rule, giving C01–C04: 5, 5, 4 and 1 lone-stamp components.
- They are promoted as **KU-R05, R06, R07, R08** (alpine, symmetric) into partition v17e and ranges v4 for Kal Ushar.
