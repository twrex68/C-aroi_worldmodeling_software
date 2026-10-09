# Author ruling R83 (2026-09-24): the detailed topography update comes first; the wind decisions after it

Recorded by the integrator (S11). Chain: … R82 → **R83**.

The author, on the wind-repair dossier (`CEAROI_S11_WIND_REPAIR_DOSSIER_2026-09-24.md`, ADQ-67…69):

> *"lets address these after we have done the detailed update to topography."*

**R83-1 — Order amended.** The R82-5 sequence ("repair first, then carve") is amended: the wind-model repair is DONE
(winds v10 built, proven, candidate `l5_winds_20260924_v10_p3c`, experiment status) and **stops there for now**. The
**detailed topography update (the carve, R82-1…4) proceeds next**, on the pass-2 state (climate
`climate_stage_freeze_20260924_exp_p2c_f7`, hydrology `l8_routing_20260924_v16_p2d_*`) as a provisional base.
**ADQ-67 (thermal coefficient), ADQ-68 (the pass-3 chain, including the L8-side repairs G03/G04/G06) and ADQ-69
(the subtropical highs' cap) are deferred until the carve is signed off.**

**(impl)** The carve's L8 re-route (R82-1) runs with the current route driver (v16) on the pass-2 climate; when pass 3
runs later on winds v10 and the repaired L8 drivers, that re-route is repeated mechanically on the carved heights.
Nothing in the carve depends on the deferred decisions (its valley network is terrain-driven; only its
discharge-scaling reads the climate and is a re-run).

**Consequence for the S11 order:** §1 carve (pilot → candidates → rollout → stitch v2 → L8 re-route) → the deferred
wind decisions + pass 3 → §2 preserve → §3 L9 → §4 maps → §5 globe.
