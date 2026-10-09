# Author rulings R114 (2026-10-01): batch 27 — the stitch v2 (Stage I), and the bathymetry handoff

Recorded by the integrator (S12, Opus). Chain: … R112 → R113 → **R114**. Source: the author's reply in session 2026-10-01,
quoted verbatim per item, on batch 27 (`CEAROI_S12_STAGE_I_PROPOSAL_2026-10-01.md`; audit F82).

| item | the author | reading |
|---|---|---|
| R114-1 (ADQ-164) | *"Verify"* | The polar rules (R6 / R8 / R15) are already in every sheet since heights v13; the stitch verifies and applies nothing. The audit / handoff lines that said "at the stitch" were wrong (F82). |
| R114-2 (ADQ-165) | *"yes"* | The world map is 32,768 × 15,360 (2.016 km/px, ±84.375°); the pyramid later. |
| R114-3 (ADQ-166) | *"Yes, after bathymetry finish"* | The house palette first, and the image set as planned (11 LAEA continent images at 4–6K, the world at 8,192, 4 showcase regions). They are rendered AFTER the bathymetry is built. |
| R114-4 (ADQ-167) | *"Keep as sea, Polnaria lone drawing wins"* | The 603 cells stay sea: Polnaria's own drawing wins on its coast (R10-3). R6-3's world-map precedence no longer applies at Polnaria's coast. |
| R114-5 (ADQ-168) | *"Off map grid, will be viewable in its detail plate or on the globe artifact"* | Kal Torith's tip north of +84.375° (3,795 km²) is an off-grid north-cap record, counted in the land total. |
| R114-6 (ADQ-169) | *"How much of Karas Gurans coast needs fixing? For the others fixing is accepted"* | The clip seams on Arisca-Ulthwain (two islands: ARISCA_ULTHWAIN-ISL-045 16,206 km², ISL-058 8,818 km²) and LP (LP-ISL-141, 1,494 km²) are completed as R107-2 did. Karas Guran's seam is one island's west coast — Larens Island, KARAS_GURAN-ISL-017, 142 km of straight edge. Its fix was recommended in the reply, and the author answered *"Fix larens"*: **all four clip seams are completed.** |
| R114-7 (ADQ-170) | *"we will rebuild ocean in the bathymetry stage instructions on which to be provided."* | The stitch is land-only. The ocean is rebuilt in the bathymetry stage. **The instructions followed in the same session (R114-10).** |
| R114-8 (ADQ-171…173) | *"what decision is needed here?"* | None: these are technical defaults, adopted by the integrator. The physics grid keeps the ANY mask with f_dry / f_lake / f_sea fractions and a pocket passage list; Titha's physics cell keeps its honest mean, with the exact 6,500 m summit layer and feature record; the overlap rule is a guard only (no feather). The author then confirmed: *"apply recommended for q8"*. |
| R114-9 (ADQ-174) | *"update canon figures with fine detail"* | Canon's relief figures are updated from the finely detailed build (the stitched world's measured relief set) once the tracked stitch exists. The Farhold `foreign`-mask gap is recorded. |

## R114-10 — the bathymetry handoff (the author's message, 2026-10-01)
The author pasted the handoff for bathymetry creation on the new stitch (the package
`ChatGPT/bathymetry_creation_instructions_20260925/`: CLAUDE_START_HERE.md, BATHYMETRY_CREATION_INSTRUCTIONS.md,
CURRENT_STATE_AND_AUDIT_CROSSWALK.md, REFERENCE_AND_FEATURE_ATLAS.md, PROTECTION_AND_BUILD_CONTRACT.json). It designates
`ChatGPT/s12v2 audit/medium_handoff_v1/` (CLAUDE_START_HERE.md, HANDOFF_PLAN.md, AUTHOR_REQUEST.txt, SOURCE_MAP.md) as the
governing process for BOTH the later medium terrain / hydrology update AND its marine refresh.

**The order of work:**
1. Resolve the NEW land stitch, the base assembly. The September stitch is not acceptable.
2. Create the bathymetry now on that base stitch: the protected controls, connected marine provinces and fine relief, the R109
   reefs, joins to the new coasts.
3. Complete the marine phase, with an acceptance and exception report.
4. THEN run the medium terrain / hydrology update (all-branch fjords, terrain-derived rivers), refresh only the affected marine
   dependencies, rebuild the affected stitch tiles, and run the combined checks.

**The final 32k release follows that integration.**
