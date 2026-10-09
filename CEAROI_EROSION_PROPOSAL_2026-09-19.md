# Cëaroi erosion proposal — Phase C (ADQ-5, awaiting author approval)

**Date:** 2026-09-19 (S6). **Status:** PROPOSAL — no erosion runs until approved. The
kernels are already repaired and fixture-proven (`cearoi_erosion_v1.py`, six fixtures green
against the S5 audit's synthetic basins: flats now route, deposition cannot touch protected
cells, downhill accelerates). This document asks the **material and magnitude questions**
(§2a of the master prompt) before any terrain changes.

## 1. What erosion is here (approved frame)

Bounded, process-informed terrain development on the v12.4 pre-erosion fields — NOT a
geological age simulation (approved plan §4.5). The pre-erosion generation is preserved
untouched as the reference (R8-2). Sil craters come after (R8-3). Process set:
depression handling (epsilon priority-flood), D8 stream-power incision (`dz = K·A^m·S^n`,
m=0.5, n=1, capped at half the drop to the receiver), nonlinear hillslope diffusion with a
critical slope, deposition in low-gradient reaches, and an optional droplet-detail pass
(benchmark-gated, only after the cheap passes prove the valley structure).

**Protected throughout (never eroded or deposited on):** lake surfaces and seals, drawn
channels and their descent, authored pass saddle floors, coastlines (the land mask is
frozen), the rift floor and rim, cliff benches' seaward edges, and Titha's authored peak.
The R15-8 outcome is a design goal: wide, relatively low, fertile valley floors *inside*
the ranges — deposition building valley flats is desired, not suppressed.

## 2. The illiriac translation (R15-8 → two parameters) — YOUR CALL

R15-8: illiriac rock gives sharp rises, standing cliffs, higher passes. Proposed bounded
translation (both carry R23-1's ±3% per-region jitter):

| parameter | terrestrial norm | proposed Cëaroi value | effect |
|---|---|---|---|
| erodibility multiplier on K | 1.0 | **0.75** (range 0.7–0.8) | valleys cut ~25% slower for the same water: sharper, younger-looking relief survives |
| critical stable slope S_c | ~33° | **45°** | cliffs and steep faces persist instead of diffusing into talus ramps; passes stay high-walled |

The 1.10× relief ceiling (already in the 8,424 m) is NOT double-counted as an erosion rate.

## 3. Magnitude — YOUR CALL

One class for the initial pass (all revisable after renders):

- **light** — crest lowering ~4–6%, valley networks incised but shallow; the drawn look
  survives almost intact.
- **moderate (recommended)** — crest lowering ~8–12%, clear dendritic valleys at stamp
  scale, deposition plains at range feet; reads as a real landscape while keeping the
  authored geometry legible.
- **heavy** — 15%+; older, rounder world. Not recommended given illiriac resistance.

## 4. Approval + one install ask

1. **Approve the two illiriac parameters** (or move them; one line each).
2. **Pick the magnitude class** (recommend moderate).
3. **Install approval (R15-11): `numba` from PyPI** (`pip install --user numba`) — a
   JIT compiler, no other function. The legacy erosion kernel already assumed it; without
   it the repaired kernels run pure-Python (fine for fixtures, ~hours-per-sheet at 8192²
   for the droplet pass). With it, minutes. Nothing else is installed; OpenCV stays banned
   (R10).

On your yes: benchmark one representative tile first (cost estimate before the wide run,
per the master prompt), then LP erosion pilot → renders + cross-sections at the same anchor
sites for visual sign-off → the remaining sheets.
