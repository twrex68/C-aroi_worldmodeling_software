# Cëaroi v3 — L3 Topography + Bathymetry (v2, rebuilt on corrected registration)

**2026-09-16.** Rebuilt after the rotation-registration fix + LP re-extraction.
Hires 1024×481, downsampled to 256×120. Metres. Ceiling 8,011 m.

## Land
- Base plains 120 m + interior rise (≤~870 m). Foothills to ~1,700 m.
- Ranges: crest ∝ normalized belt thickness (stamp-size proxy), 45–100% of ceiling,
  ×0.92 for volcanic arcs. With the corrected/complete extraction the LP interior
  collision belts are now thick → tall (fixes the earlier undersizing).
- Riftlands flat 450 m; hotspot peaks ~2,600 m at the 3 placed centers.
- Land: mean 780 m, max 8,011 m, 9% above 3,000 m.

## Bathymetry (Tyler spec)
- **Mean ocean depth 3,834 m = 4.0% deeper than Earth (3,688)** — target 2–5% ✓.
- **Deepest −12,000 m = 9.7% deeper than Earth's −10,935** — target 5–10% ✓. Three deep
  trenches (−12,000 / −11,800 / −11,500) at major volcanic-arc margins.
- Broad shelves dropping slowly (0–4 cells shallow, then slope), varied abyssal floor
  (smoothed noise, ±1,600 m) for "lots of floor variety".
- **Libera Sea** (W ocean between L/P and U/A, lon <46°, lat −16–22°): shallow warm
  shelf sea (−90 to −650 m), Caribbean-like.
- Mid-ocean ridge swells (4 bounded segments, crest ~−2,700 m).
- Tropical reef shelves (|lat|<24°, ≤3 cells offshore): −10 to −70 m.
- Island-arc back-basins: abyssal between arc islands, dropping outside (via the varied floor).

## Fields / renders
`l3_elevation.npy` (256×120), `l3_elevation_hires.npy` (1024×481). Render `renders/l3_v2.png`.

## Open / next
- Ridges are functional but blocky — can be made sinuous if desired.
- Then L4 ocean currents (Libera Sea warm, circumpolar current) → L5 winds → L6 precip →
  L7 Köppen → L8 hydrology → L9 biomes. Axial tilt locked at L4 (test 22/24/26°).
