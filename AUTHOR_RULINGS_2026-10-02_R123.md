# Author rulings R123 (2026-10-02): batch 36, and Opus for the build designs

Recorded by the integrator. Chain: … R121 → R122 → **R123**. Source: the author's reply *"1. A 2. a 3. a 4. opus approved for b and c"*.

## R123-1 — "larger, higher ranges" (ADQ-196): **(a) by crest height**

The floor band is set by the height of the nearby crests: the 90th percentile within 40 km. The floor rises smoothly from 1,250 m
(crests ≤ 3,000 m) to 3,000 m (crests ≥ 4,500 m).

## R123-2 — the Maris lakes below the new floor (ADQ-197): **(a) raise them with their basins**

Lakes 1, 4 and 6 (surfaces 755, 738 and 694 m) rise with the raised ground. Each is re-set by the R12 rule: its surface sits 35 m below
the mean of the land around it. The same applies to any other authored lake inside a raised interior.

## R123-3 — the Farhold islands (ADQ-198): **(a) exempt** from the interior-floor rule (their shields are authored low, R45)

## R123-4 — Opus 4.8 approved for build designs B and C (R118-1)

- **B:** the D-infinity erosion engine `cearoi_erosion_v7` and the combined driver `l3_mountain_lem_v38`.
- **C:** the fjord-district full treatment (R121-4), the glacial fjord-carve orientation fix (F101), robust outlet valleys (R117-9), and the
  interior-lift blending (F103).

*(impl)*
- **C runs as two fresh agents** to keep each context small:
  - **C1:** the fjord districts and the glacial carve.
  - **C2:** interiors v2 and the seam v6 merge.
- **C2 also fixes the INTERIOR DEFINITION.** The extent plates (`S12_medium_interiors/*_interior_overview_v1.png`,
  `*_mf_sensitivity_v1.png`) show the [PROPOSED] "mountain share within 30 km" rule catching foothill RINGS around isolated mountain
  clusters, not valleys and basins enclosed by mountains. That is not the author's "inside the mountains". The rule becomes topological:
  ground enclosed by mountains on most sides. The redefined extent is shown to the author before any run.
- **The simpler build pieces go to Sonnet 5:** Stage C v23 `--support-taper` and plains v9 `--plain-destripe` / `--plain-erod-bands`, from
  Worker B's specs.
