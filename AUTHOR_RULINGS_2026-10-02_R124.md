# Author ruling R124 (2026-10-02): the interior extent; one Alturasia basin left low

Recorded by the integrator. Chain: … R122 → R123 → **R124**.

> *".45 mf threshold accepted for Altrueasia, .35 for ela tarem and LP. On altrueasia there is one basin I want to leave low, the large one
> circled in orange in a modified plate alturasia_interior_overview_v1_corrected basin.png in the cearoi reference images folder"*

## R124-1 — the interior extent (the R121-2 "inside the mountains")

The mountain-share rule decides it: land with at least the threshold share of mountain within 30 km. The thresholds are:

| sheet | threshold |
|---|---|
| Alturasia | 0.45 |
| Ela Tarëm | 0.35 |
| LP | 0.35 |

*(impl)*
- The other sheets keep the 0.45 default. Their overview plates showed it, and the author did not object.
- This SUPERSEDES the integrator's R123-4 note that called for a topological redefinition: the author accepted the extent as shown.
- At 0.35 the extent includes broad rings around the mountain clusters. The lift there must blend into the mountains as raised foothill
  plains, not terraces (F103).

## R124-2 — one Alturasia basin stays LOW

The large western lowland basin, circled in orange on `Review/Cearoi reference images/alturasia_interior_overview_v1_corrected basin.png`,
is exempt from the floor raise.

*(impl)*
- The outline is being mapped to a native mask (`<scratchpad>/worker_ALTB/`). It comes to the author on a confirmation plate.
- If the basin is closed, it is Alturasia's one allowed endorheic basin (R117-9). Its inflow must balance its evaporation, so that no
  excessive salt lake forms. Its water balance is reported.
- *(impl, 2026-10-02)* The mask is `<scratchpad>/worker_ALTB/alturasia_low_basin_mask.npz` (bc19c3f9…). The plate-to-native mapping is exact: a fresh render is pixel-identical to the author's plate outside the paint, and the landmark residuals are ≤ 1.1 display px. The integrator uses the RAW outline (the author's whole circle, ~358,000 km²) as the exemption, so nothing inside it rises, rim included. The terrain-snapped alternative traces only the mountain-foot ring, because the open floor is MARGIN class and fails the mountain-share test. The confirmation plate `S12_medium_interiors/alturasia_low_basin_confirmation_v1.png` shows both; the author may choose the ring instead.

