# Author rulings R86 (2026-09-24, S12): batch 6 — shoreline feather amplitude; the lake lobe pass

Recorded by the integrator (S12, Opus). Chain: … R84 → R85 → **R86**.

The author, on the Stage G decision plate (`Review/overlays and ai output/S12_shore_feather/DECISION_lp_shore_feather_amplitude_v3.png`)
and `CEAROI_S12_STAGES_G_A_B_DOSSIER_2026-09-24.md`:

> *"adq-84 2.0 amplitude"*
> *"adq-85 agreed on separate lakes only pass with plates"*

## R86-1 — ADQ-84: the shoreline feather runs at 2×

- The amplitude is A_rms = 2 × 0.25 world cell = 4.03 km, with A_peak 8.06 km.
- Bays reach 80 km, and the octave floor is 4 px.
- The producer is `l3_shoreline_feather_v3.py` (core `cearoi_shore_feather_v3`, derivation 47), on every sea coast
  and lake shore of all eleven sheets.
- *(impl)* The output is **partition v17** plus the shore-adjusted heights, as per-sheet generations
  `partition_20260924_v17_<slug>`, run as sequential tracked runs. LP is re-run under that name, and the run must
  reproduce the pilot candidate `shore_feather_20260924_lp_v3_a200` bit for bit.
- Every sheet gets its diff plate.

## R86-2 — ADQ-85: a separate LAKES-ONLY lobe pass, judged on plates

- The 50–150 km lobe shapes of the lakes are reshaped by a pass of their own.
- Sea coasts are untouched.
- Every lake keeps its area, its drawn islands and its seal, and no islands are invented (R84-4).
- The pass is shown first as candidate plates on the LP pilot, and no rollout happens before the author picks.
- *(impl)* It runs on top of partition v17: a smooth, lake-scale shift of the feathered level set, which keeps the
  feathered detail. Its amplitude and wavelengths are candidates on the plate.
