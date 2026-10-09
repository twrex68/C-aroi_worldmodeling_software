# Author ruling R138 (2026-10-06): the falls located (yellow box); the retaining strip is an artifact; the channel drops ~400 m in several dramatic falls; the 4-lake system's plains ≥500 m

Recorded by the integrator (S13, session ce718594). Chain: … R136 → R137 → **R138**. Source: the author's message
with two marked images — (1) the LP east confirmation plate with a YELLOW BOX at the falls site (session image
`2.webp`), (2) the R127/R128 basin-routing ledger plate with the 4-lake system CIRCLED IN RED (`3.webp`).

## The author, verbatim

> *"this yellow box shows where the falls should be located, that strip of land identified in your call out plate
> was an artifact put in to 'retain' the freshwater in earlier stages. what the terrain SHOULD show is in that
> section the channel drops in several dramatic falls by 400m to sea level. the plains height for all 4 lakes that
> feed the system should be a minimum of 500m above sea level if they aren't already. the 4 lake system is circled
> in red in the second image"*

## R138-1 — the rulings

1. **The falls' location = the author's yellow box** (drawn on the LP east confirmation plate at the NE outlet /
   narrows area). The ~8 km land strip the integrator's call-out plate identified is **an artifact from earlier
   freshwater-retention modeling, not canon geography**.
2. **The terrain there shows the channel dropping ~400 m to sea level in SEVERAL DRAMATIC FALLS** — a stepped
   falls section, not a smooth ramp and not a single drop.
3. **The plains height for all FOUR lakes feeding the system is a MINIMUM of 500 m above sea level** — raised
   where the current baseline sits lower. (The current Stage-D baseline has the main lake surface at 84.5 m —
   a ~+415 m raise of the lake surfaces and their surrounding plains is implied.)
4. **The 4-lake system = the red circle** on the routing-ledger plate (the Carrand complex incl. the western lake
   joined by the mapped lake-to-lake channel).

*(impl)*
- The yellow box is registered against the exact staged plate it was drawn on (sha-matched panel inversion, the
  established procedure) → the falls site in native cells; `r137_channel_create` becomes **`r138_falls_create`**:
  course through the box, total drop = (channel level above the falls) → 0 m in several stepped falls
  [PROPOSED: 3–6 steps, individual drops 40–150 m, plunge pools, consistent with "dramatic"], width as before
  [PROPOSED 4 km] unless the box implies otherwise.
- The red circle is registered against the routing-ledger plate → the 4-lake basin extent; a **`lake_basin_raise`**
  object: lake surfaces and their surrounding plains to ≥500 m [the lakes' levels and the R12 staircase between
  them re-derived above 500 m; the channel from the lakes descends to the falls head, then the ~400 m falls].
- **This is a chain-input terrain directive for the LP rebuild** (interior-raise scope, like the clear-sea boxes a
  land/мask-level change): recorded on the LP control, applied by the chain producers, NOT carved into any preview
  by hand. The 30 lake-draining strokes' `receiving_level_m` becomes the POST-raise lake level (recorded as
  "design ≥500 m, resolve actual at chain time"); glacial v8/v9's datum mechanics are unaffected (only the level
  values move).
- Confirmation: a levels-and-falls schematic plate (lakes ≥500 m, staircase, falls steps to sea) returns to the
  author before the LP rebuild consumes it.

## Delivered (2026-10-06, builder RET; integrator-checked and staged in `S13_compositions/`)

- **The falls box registered** (drawn on the mouth-extension-round east plate, 3a8adb97…): falls site native
  y 1543.6–1596.1, x 4585.4–4625.7; `r138_falls_create` = 4 stepped falls [PROPOSED 150/120/80/50 m + plunge
  pools, steepest first], width 4 km [PROPOSED]; the r137 pinch-crossing recorded as `retaining_strip_artifact`.
- **The red circle registered and rasterized to its TRUE interior**: **14,176,685 km²** (53.8% of the bbox),
  containing exactly the four lakes — Carrand/Wuran/Osul (100% inside) and Saral (100% inside), lakes 2/4/5
  outside — the geometry recovering the author's "four lakes" independently. Authoritative raster
  `r138_raise_mask_native.npy` (fd1f21f6…), staged beside the control.
- **Levels measured**: Carrand system 84.5 m (→ +415.5 m to the 500 m floor), **Saral 287.4 m (→ +212.6 m)**,
  both confirmed flat. 37 lake-receiving features (the 30 + their generated descendants) carry "design ≥500 m,
  resolve actual at chain time"; mouth depths will be recomputed by the chain post-raise.
- Staged: `control_LPF-b1_full.json` (2681883e…), `PLATE_LP_r138_falls_raise_schematic.png` (9705ccec…), the
  raise mask. **Awaiting the author on the schematic**: the falls step split, the raise extent, both deltas.
