# Author rulings — 2026-09-22 (R47)

Recorded by the integrator (S9). Authority: the author's session statements
of 2026-09-22.

Author verbatim:

> *"ADQ 34 lets go with B and move if it solves in an undesireable direction
> for habitability/comfortability
> ADQ 35 -b is the third trench best on the subtropical margin, or to wet
> another continent? B is accepted with the caveat that we may move the third
> if we need it else where.
> Also whenever we make a change or complete a set of data (topo maps, ocean
> current/topo, climate, etc.) search canon and compare new and old and ask
> for acceptance of updates. Note how the new numbers change things from a
> prior state. For current work any constants/numbers/climate assumptions not
> built on the NEW MAP are invalid as it was built on a different planetary
> configuration."*

> *"ADQ 36, re point the chain, do not run yet, but note it in your audits.
> ADQ37 proceed with correction"*

---

## R47-1 — STANDING RULE: the new map invalidates old numbers; audit and ask

Added to the master prompt as **§3b — "The new map invalidates old numbers —
AUDIT AND ASK AT EVERY COMPLETION"**.

Two parts, both standing:

**(a) Invalidation.** Every constant, figure and climate assumption
*derived from the map* was computed on a different planetary configuration
and is **invalid for current work** — it may not be quoted, carried forward
or used as a target until re-derived. This holds even inside `canon_final/`.
The test is **provenance, not plausibility**: *could this number have come
out differently if the coastlines moved?*

- **Invalid until re-derived:** areas and fractions, hypsometry, ocean
  depths, current transports, SSTs, precipitation, Köppen, habitable
  fraction, ice and sea-ice extent, upwelling and desert placement, river
  and basin figures.
- **Still valid:** radius, mass, gravity, rotation, tilt, year, insolation,
  moon and tides, material properties — and what follows from those alone
  (the Hadley terminus from Ω·a is the notable climate survivor).

**(b) Audit and ask at every completion.** At every change and every
completed data set, **before reporting it done**: search canon for the
figures the work bears on; tabulate old vs new with the delta; say what it
moves and what it invalidates, flagging habitability direction under §2c;
and **ask the author to accept the update**. Canon is not edited on the
integrator's authority. *A completed layer that has not been compared
against canon is not complete.*

## R47-2 — The rule applied: canon validity audit

Delivered as **`CEAROI_CANON_VALIDITY_AUDIT_2026-09-22.md`**. Headline:

- **`canon_final/01` survives almost entirely** — the planetary
  configuration did not change.
- **`canon_final/03` is almost entirely invalid** — it is a map-derived
  cascade: ACC, gyres, boundary currents, upwelling margins, sill overflow,
  north-coast temperatures, the latitude temperature profile, global mean
  temperature, sea-ice limits, reef band, precipitation, **the Köppen split
  and the habitable fraction**.
- **`canon_final/02` is mixed** — relief partly re-derived (R43/R44); land
  mean/median, hypsometry bands, mountain-belt and lake areas and the ice
  cap still pending.

**Stated plainly: Cëaroi currently has no valid climate description.** It
has topography and bathymetry; every temperature and rainfall figure in
canon was solved on the old map.

**Two canon claims survived independent testing** — the Hadley terminus
(20.8° derived vs 21.3 canon) and the northern circumpolar closure (closed
above +55° vs canon's "50–78°N"). Evidence the redraw kept the world's
large-scale character even as the numbers moved.

## R47-3 — ADQ-34 AUTHORED: ridge option (b), the Jenti–Sironia ridge

> *"lets go with B and move if it solves in an undesireable direction for
> habitability/comfortability"*

The spreading ridge goes in the **northern basin** (lon ~340°E→20°E, +10° to
+50°N), NE–SW, chosen for its potential to steer the northern subtropical
gyre and push warm water onto the Sironia/Maris coasts.

**(impl)** Sited as a candidate and **tested against habitability before
adoption**: the re-pointed L4 solve reports the change in northern heat
delivery, and if the ridge deflects warmth *away* from those coasts rather
than toward them, it moves — the author's caveat is a standing instruction,
not a one-off. B4/B8/B9 geometry is realized only once that test passes.

## R47-4 — ADQ-35 AUTHORED: trench option (b), with a refinement the
author's question earned

> *"is the third trench best on the subtropical margin, or to wet another
> continent? B is accepted with the caveat that we may move the third if we
> need it else where."*

**The answer to the question: a trench cannot wet a coast — it can only dry
one.** The mechanism runs one way. A deep trench close inshore narrows the
shelf, which makes wind-driven upwelling more effective at bringing cold
water to the surface: colder, more stable air, a drier coast. A broad warm
shelf does the opposite. So there is no placement that *wets* a continent;
the real choice is **which coast can best afford the drying**, and the
wetting levers live elsewhere (shelf width, and the ADQ-34 ridge steering
warm water).

**(b) is therefore right, and sharper than stated.** Measured against the
L5 wind field, the Karas Guran west margin spans two regimes:

| section | latitudes | west-coast longitude | wind | verdict |
|---|---|---|---|---|
| subtropical | **−12° to −35°** | ~211–220°E | trades/calm belt, upwelling-favourable | **put the deep here — already dry, near-zero marginal cost** |
| westerly | −40° to −60° | ~209–273°E | westerlies **onshore** (peak +12 m/s at −42.5°) | **keep the trench OFF this section — it should be wet** |

**(impl)** The **−11,500 m** deep is restricted to the **subtropical section
of the Karas Guran west margin (−12° to −35°)**, not run along the whole
margin as a blanket (b) would have done. Kethara keeps one deep (B3 Ostral)
instead of two. The author's caveat stands: the third may move again.

## R47-5 — ADQ-36 EXECUTED IN PART: chain re-pointed, NOT run

> *"re point the chain, do not run yet, but note it in your audits."*

**`c1_l4_ocean_repointed_v1.py`** ports
`modeling/cearoi_model/scripts/l4_ocean_v20_islands.py` onto the new world.
Physics and constants carried over unchanged (R_B 4.3e-3, R_EDDY 2.0e-7,
**R_CHAN 0**, K_FD 0.13, N_FD 6, 656×1312, island floor 40 cells, south-cap
gauge). **It refuses to execute without `--run`.**

Four adaptation decisions, declared rather than buried:

1. **land/bed from the new map** — the change that invalidates the prior
   results while leaving the method sound;
2. **full-sphere embed** — the 481×1024 frame sits inside a −90…+90 grid
   with the **north cap OCEAN** (R6-2) and the **south cap LAND** (Polnaria's
   off-grid third). Getting this backwards would either open a fake polar
   passage or seal the ACC;
3. **bed v5 depths**, so `r = R_B/H` reads the new bathymetry;
4. **DEBT: the L5 wind is zonal (1-D) and is broadcast to 2-D.** The old
   chain fed a true 2-D stress field. Land-sea stress contrast — and so
   monsoon and basin-asymmetric forcing — is therefore **absent** until
   `l5_winds_v20`'s 2-D construction is ported. Recorded, not hidden.

**Noted in the audits** as directed: the prior benchmark (ACC 210 Sv, gyres
102/68/137) is **not expected to reproduce**, because Polnaria is 4.33 M sq
mi against the 14.81 those numbers were solved with.

Still to port: `l4_thermocline_v20`, `l4_advect_relax_v20`,
`sst_overturning_v20`, `sea_temperature_v20`, `q_ocean_v20`, `ebm_2d_v20`.

## R47-6 — ADQ-37 EXECUTED: canon corrected

> *"ADQ37 proceed with correction"*

`canon_final/03` now reads **R_CHAN = 0 — there is no form-drag brake**,
with the calibrated 1.47e-6 marked superseded as belonging to the retired
30-hour build. The same line carries a **§3b map-derived warning**: the
232 Sv, the 939-mile strait and its 38.5°E longitude were all computed on
the pre-redraw geography, and on the new map the southern corridor
constricts to ~1,480 km near **339°E**.

---

**Open after R47:** ADQ-33 (arid-drift flag, decided at the L6/L7 gate),
ADQ-36 remainder (run the chain, port the rest, port 2-D winds),
acceptance of the canon validity audit's proposals, and the gazetteer
naming rounds.
