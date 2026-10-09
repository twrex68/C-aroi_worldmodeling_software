# Author rulings R125 (2026-10-02): batch 37 — the fjord-district upland

Recorded by the integrator. Chain: … R123 → R124 → **R125**. Source: the author's reply *"ADQ 199 A / ADQ 200 c"*.

## R125-1 — how far inland the R94 upland reaches (ADQ-199): **(a) the whole district**

All land inside each of the author's nine fjord districts (R122-1, `rf1/fjord_districts_20261002_v1`) becomes the R94 fjord-upland base.
- The base runs 700–2,500 m by the R94 profile.
- Drawn ranges inside a district stay higher; the upland is a base, not a cap.
- The base tapers back to the surrounding terrain over 150 km at the district's inland edge.

The drawn extent governs, as LP's old region was built. The district land totals 20.4 M km²:

| district | land |
|---|---|
| LP | 8.39 M km² |
| Kethara | 4.45 M km² |
| Arisca-Ulthwain | 4.56 M km² |
| Kal Torith | 0.99 M km² |
| Ela Tarëm | 1.13 M km² |
| Maris | 0.54 M km² |
| Sironia | 0.37 M km² |

## R125-2 — the centre-to-ends profile (ADQ-200): **(c)**

- **One straight axis per district, as built** (`c1_fjord_regions_v4 --districts --axis snap`): LP, Kethara (terrain centre, R89-2), Arisca-Ulthwain, Ela Tarëm, Maris and the three Sironia districts.
- **Kal Torith's L-shaped district** measures its profile ALONG ITS COAST. The centre sits at the middle of the coast's length, a third of the way out lies a third of the half-length along the coast each way, and the ends are the coast's two ends. The north arm is therefore not put at one end.

*(impl)*
- Kal Torith's coast-following profile needs a small producer change: `c1_fjord_regions_v5 --axis spine`, with t = the arc-length position along the district's smoothed spine. Null path bit-exact to v4. It is a Sonnet 5 build.
- Then the seven tracked fjord-region runs: v4 for six sheets, v5 for Kal Torith.
- Then the district treatment joins the medium update's combined pre-flight. The fjord-upland tiles re-grow on driver v39 with the Kethara G5 fjord-detail set, `--fit-texture-preserve` and `--erod-bands`; the rest resume from archived tiles (R106).
- The like-for-like Norway comparison (R117-8) is made at the pilot.
