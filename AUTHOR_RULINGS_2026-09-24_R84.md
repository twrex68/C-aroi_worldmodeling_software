# Author rulings R84 (2026-09-24): mountain fidelity — architect the fix at the Opus level; feather lakes and coasts

Recorded by the integrator (S11). Chain: … R83 → **R84**.

## R84-1 — The mountains are the lowest-fidelity feature; bring reference-grade fine detail to every sheet and world island

The author, on the three newest references (`us-topography-map`, `Detailed Topography Map of Asia`,
`shaded-relief-map-of-europe`) and the rest of `Review/3rd party Reference images/topography and bathymetry/`:

> *"Note how their is fine detail in mountain ranges even at a continent scale. What we have our blobs with the
> occasional random large valley, or noise carving. We need to replicate the level of fine detail seen in these maps on
> our topo base before it is final and locked. The plains and foothills from your plates are starting to look good,
> although we still have lakes that are composites of straight lines instead of rounded and organic as seen in the real
> world. the mountains are the feature that has the lowest fidelity to what we are trying to accomplish. Take your time,
> ask questions, ask for additional sources or references if needed, and build a plan to bring this level of detail to
> EACH continent map and world island we need to so it has fine detail at the continent scale."*

**(impl)** The plan and its diagnosis are `CEAROI_S11_MOUNTAIN_FIDELITY_PLAN_2026-09-24.md`; the proof runs are
`Review/overlays and ai output/S11_mountain_plan/lem_proof_v*`.

## R84-2 — Architect the fix; conduct it at the Opus level

> *"architect this fix to be conducted at the opus level"*

**(impl)** The architecture is `CEAROI_S11_TERRAIN_DETAIL_ARCHITECTURE_2026-09-24.md`. Reading (master prompt §1):
the design, every producer, its null regression and its gates are built and validated by the integrator; the
sheet rollout runs as sequential tracked chains (one tracked run at a time, R73-1); Opus-level subagents are used only
for parallelisable read-only work (per-sheet plate review, DEM statistics per family, island-layout proposals), with
inline sourcing, and never ratify; nothing below Opus touches this track.

## R84-3 — Feather lakes and coasts: organic shape, no massive change

> *"add on a fix to feather the edges of lakes and coasts, no massive changes, but add organic shape and deformation to
> existing coasts to remove the lobeness"*

**(impl)** A shoreline-feathering stage on BOTH the sea coasts and the lake shores: a seeded, mean-zero, multi-octave
deformation of the drawn shoreline below the drawn pen width (the master prompt §3 licence: fractal elaboration
below the cell; R15-1 coastlines "accurate as drawn" at map scale), area conserved per body, sealed lakes never
opened, the authored Minith throat, fjord mouths, channel mouths, cliff arcs and craters held. The amplitude is an
implementation value shown on plates (architecture §G); "no massive changes" is the bound.

## R84-4 — The drawn islands inside some freshwater lakes

> *"also note the lslands inside some (not all) of the freshwater lakes"*

**(impl)** The drawing decides which lakes have islands: the drawn islands are kept, feathered like any shore, never
removed or merged; **no islands are invented** in lakes (or seas) that the drawing does not show. This supersedes the
"seeded islands/shoals" half of ADQ-76(a); ADQ-76 resolves as *feather, drawn islands only*.

## Consequences recorded

- ADQ-79 (the method fork) resolves as **(c), the hybrid** ("this fix"); ADQ-76 as above.
- ADQ-75, 77, 78, 80, 81, 82, 83 remain open (the architecture states the assumption each stage runs under until
  answered).
- The S11 order: this architecture's stages A–I → the carve pilot's plains stage inside it → stitch v2 → L8 re-route →
  sign-off → the deferred wind decisions and pass 3 (R83) → preserve → L9 → maps → globe.
