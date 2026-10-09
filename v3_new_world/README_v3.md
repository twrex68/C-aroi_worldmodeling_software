# Cëaroi v3 — Physical Model Overhaul

**Started 2026-09-16.** Read this first when opening the v3 work.

## What v3 is

A complete rebuild of the Cëaroi physical model from a new set of canon maps.
The v2 revision is set aside — this is a fresh start from redrawn geography.
The geography was substantially redrawn to fix a **desertification problem**:
too much of the earlier world came out arid. Land has been rebalanced.

**We are not iterating on v2.** Tectonics, topography, bathymetry, and the full
L0–L9 pipeline are re-inferred from scratch on the new maps. Goals and most
canon points are unchanged (see `CEAROI_PROJECT_AND_GOALS.md` in the project root).

## What changed from v2

| Aspect | v2 | v3 |
|---|---|---|
| Map system | two sheets (90 + 120 cells) | single sheet, 256 × 120 cells |
| Radius | 6,912 mi | 6,530 mi |
| Gravity | 1.263 g | 1.215 g |
| Day | 30 hr | 28 hr |
| Year | 638.5 Earth days | 620 Earth days (531 local) |
| Star | F7.4V, 1.149 M☉, 1.743 L☉ | F5.6V, 1.220 M☉, 2.215 L☉ |
| Insolation | 0.785× Earth (too cold) | 0.958× Earth |
| Air density | 1.5× Earth (per goals doc) | 1.435 kg/m³ / 1.171× ⚠ (see conflict) |

## Document map

| File | Purpose |
|---|---|
| `README_v3.md` | this file — orientation |
| `CEAROI_V3_CONSTANTS.md` | all physical constants, single source of truth |
| `CEAROI_V3_MAP_INVENTORY.md` | the 23 source maps, dimensions, registration status |
| `CEAROI_V3_AUDIT_LOG.md` | running chronological log of every decision and step |
| `layers/` | per-layer audit docs (L1–L9) as they are built |
| `maps/` | extracted masks and derived map data |
| `modeling/scripts/` | reproducible pipeline scripts |
| `modeling/intermediates/` | computed binaries (never discarded without asking) |

## Standing rules (from the master prompt)

- **Ask, don't decide.** Ambiguous map features go to Tyler with the candidate
  readings and their physical consequences.
- **Habitability bias, logged.** Drift toward habitable = inform only. Drift
  toward arid/inhospitable = flag + diagnose + propose a fix.
- **Report, don't tune.** Shortfalls are diagnosed and stated; only correctness
  bugs are fixed.
- **No inherited fields.** A field is derived from the version being built or it
  is not used. No v2 data flows into v3.
- **Reproducibility.** Every derived value traces to inputs and a script.
- **Defensible, not perfect.** Held to a scientifically aware reader, not a
  climatologist. Iterate until planetary metrics stop moving, then quote the
  residual as an uncertainty band.

## Pipeline state (v3)

| Layer | State |
|---|---|
| L0 constants | **built** (this session) |
| L1 masks / geometry | in progress — map registration next |
| L2 tectonics | not started |
| L3 topography / bathymetry | not started |
| L4 ocean currents | not started |
| L5 winds | not started |
| L6 precipitation | not started |
| L7 Köppen | not started |
| L8 hydrology | not started |
| L9 biomes | not started |

## Open items awaiting Tyler

1. **Air density conflict** — Worldsmith sheet (1.435 kg/m³) vs goals doc (1.5×).
2. **Greenhouse factor** — sheet gives 1.05; crude equilibrium estimate lands
   cold (−9 °C mean). To be resolved by the EBM, flagged for watching.
