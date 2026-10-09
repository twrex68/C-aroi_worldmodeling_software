# Author rulings R74 (2026-09-23): L8 hydrology method

The author answered ADQ-41…44 (dossier `CEAROI_L8_DOSSIER_2026-09-23.md`), choosing the
recommended option each time.

**R74-1 (ADQ-41): route on the NATIVE height sheets.**
- Rivers follow the approved native terrain: v14 on nine sheets, ET v14 corrected, LP v15. The
  valleys, lake rings, ports and authored channels live there.
- World-only islands and Titha are routed on the world stitch.
- Climate forcing is interpolated from the 656×1312 climate grid, with P and T adjusted to native
  elevation.
- Routing uses a conditioned COPY. Approved heights are never re-incised.

**R74-2 (ADQ-42): a 16-phase seasonal water balance.**
- A snow store and a soil-moisture bucket give AET, runoff and discharge for every phase, so
  high/low flow and snowmelt timing are real.
- PET is Priestley–Taylor from the model's own radiation and temperature. This respects the
  star, the 27.9-h day and the 620-Ed year; Earth-empirical PET formulas are not used.
- The annual result is checked against the **correct** Fu law, `Q/P = (1+φ^ω)^(1/ω) − φ`
  (F12), and against Earth anchors.

**R74-3 (ADQ-43): closed basins are decided by water balance.**
- A depression **spills** if its catchment runoff exceeds evaporation from its lake at spill
  level. Otherwise it is **endorheic**: a terminal lake, playa or salt flat.
- The endorheic share is an OUTPUT, compared with Earth's ~25% and not tuned to the old 4.5%.
- The rulings' lakes stay interior freshwater draining through legal ports (R12, R35-5), and the
  Riftlands follow R15-6.
- Any great lake the balance cannot sustain as an outflowing lake is **flagged to the author**,
  never silently changed.

**R74-4 (ADQ-44): the Carrand falls outlet is ADDED as a REQUIRED edge.**
- The Carrand drains to the sea over the falls at 41.5–44.3°N / 51.9–53.1°E, fresh to the SW and
  brackish to the NE (`canon_final/CEAROI_L_P_HYDROLOGY_canon.md`).
- The LP drainage graph lacked this edge; it is supplied at L8 as a new drainage-graph generation.
  The old graph is kept.

**Standing:**
- The runs go through `c1_tracked_run_v1.py` (R73-1).
- The legacy L8 formulas are not reused (dossier §1).
- The build-instructions text at `v3_new_world/CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md` §8, l.281 is
  superseded by F12 and R74-2.
- Canon changes wait for the one-pass climate sign-off (R52-5).
