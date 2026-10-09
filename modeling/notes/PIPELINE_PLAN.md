# L4→L9 Rerun — Pipeline Plan

The rerun re-produces the whole physical cascade from L4 (currents) upward, with every intermediate persisted so future point-inference is grounded in a real chain of computation rather than a reconstruction of outputs.

## Order of operations

1. **EBM v0** — annual + seasonal T. `01_ebm.py` — done.
2. **L5 winds v0** — Hadley/Ferrel belts, ITCZ position, wind stress + curl. `02_l5_winds.py` — done.
3. **L4 currents v0** — Stommel gyre solve, ψ + u + v. `03_l4_stommel_v0.py` — STUCK (see `L4_ATTEMPTS.md`).
4. **SST correction from L4** — advective SST anomalies applied to EBM Tmon → Tann_v1, Tmon_v1.
5. **L5 winds v1** — reconstruct from updated T gradient.
6. **L4 currents v1** — rerun with updated wind stress.
7. Iterate SST → L5 → L4 until Δ(Tann) < 0.5°C at 95th percentile between iterations. Expect 3-4 iterations.
8. **L6 precipitation** — full monthly + annual, capturing intermediates: T_effective, moisture_supply (Lagrangian), orographic_lift, convective_index, lake_radiator_addition, subsidence_index, plus final Pann, Pmon. Match against v12 pre-rerun 980.6 mm/yr global land mean; if diverges by >2%, understand why before proceeding.
9. **L7 Köppen** — re-classify from fresh Tmon + Pmon.
10. **L8 hydrology** — D8 route over L3 elev with fresh L6 precip.
11. **L9 storm cells** — re-derive with fresh L4 SSTs, L5 winds, L6 precip. Persist convective_index, tc_genesis_potential, monsoon_domain, storm_track_density, itcz_lat_month.

## Persistence naming

- `reference/data-archive/v12/pipeline/stepN_layer_vI.npz` for iteration outputs.
- Final results replace `l6_precip_v12.npz` etc. — but per preservation rule ASK before overwriting; the `_pre-rerun/` backups exist and must remain.
- Update `MANIFEST_v12_data.md` after each layer's final output is placed, including new md5 sums.

## Rules that apply

- Compute-locality: <4hr on device. Windows can be split; each session should aim to complete a checkpoint (e.g. "L4 done" or "L6 done") rather than stopping mid-solver.
- Data preservation: no intermediate discarded without asking. If ψ, u, v, or any layer diagnostic is computed and would ordinarily be thrown away, describe and ask.
- Pre-flight per §1 of the physical master prompt: state scope + estimated time + assumptions before starting each significant step.
- Ask-don't-decide (§2): if any translation choice arises during the run (grid coarsening for a step, tolerance, iteration count), put it to the user with options.

## Sanity anchors — what "right" looks like

- Global land-mean precip 980.6 mm/yr ±2% (v12 pre-rerun).
- Land total 152.03 M sq mi (fixed by v3fix9 geometry, does not change in rerun).
- Gyre peak transport ~300 Sv (Cëaroi = ~5× Earth's 65 Sv per ocean skill).
- Current speeds 0.1-2 m/s ocean interior; peak at western boundary intensification.
- Hadley annual terminus 21.3°; ITCZ seasonal envelope ±17° (per Hadley skill).
- Trade wind peak ~8-12 m/s easterly at 5-15° latitude; westerly peak ~12 m/s at 40-55°.

## Session budget

Rough per-window budget with ~2 hr device compute + monitoring per window:
- Window 1: EBM + L5v0 + L4v0 clean + SST_v1 + L5v1
- Window 2: L4v1 + SST_v2 + L5v2 + L4v2 + check convergence
- Window 3: L4v3 (if needed) + L6 rerun + L7/L8/L9 sequential

Each window checkpoints so the next can pick up without redoing prior work. Fresh session should confirm this budget still holds before starting.
