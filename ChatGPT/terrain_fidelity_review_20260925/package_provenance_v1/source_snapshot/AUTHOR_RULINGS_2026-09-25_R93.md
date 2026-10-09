# Author rulings R93 (2026-09-25, S12): batch 13 (ADQ-99/100/101), preservation, detail and illiriac relief

Recorded by the integrator (S12, Opus). Chain: … R91 → R92 → **R93**.

## The author, verbatim

> *"adq-99 fix artifacts / adq-100 keep filled until climate pace and glaciation / adq-101 confirm"*

Then, while the fix round was being set up:
> *"make sure to preserve fixes, all code and scripts used to generate the topography and eroision, and strive for
> maximum detail and realism while preserving the heights sharp reliefs implied by illiriac strengthening of rock"*

> *"and preserve data and intermediates and an audit trail of decisions, fixes, successes, and issues"*

## R93-1 — ADQ-99: one fix round before the sheet sign-off (option a)

The artifacts on the heights v17 candidates (`heights_v17_20260925_v2_lp`, `heights_v17_20260925_v3_ela_tarem`) are
fixed, then both sheets are rebuilt and re-plated:

1. **Channel spacing at grid scale.** The dissected-upland, volcanic and hill channel-initiation areas are raised to at
   least 10 km².
2. **Fjord family.** A calibration sweep on the LP fjord window, which is Stage E's calibration: fjord-family carving
   in Stage D and fjord-trough geometry in Stage E, scored with the confirmation instrument against the Norway window.
3. **Plains inside mountain districts** get a pre-relief floor at the intermontane value, so no long straight D8
   channels.
4. **Gap fill.** The filled brush gaps are rounded, with no rings and no square shapes.

## R93-2 — ADQ-100: the trough-lake candidates stay infilled

They stay filled to their sills until climate pass 3 and the glaciation work re-read the glacial scope. The candidate
lists (`glacial_*/trough_lake_candidates.json`) are carried forward.

## R93-3 — ADQ-101: the implementation values are confirmed

These values become ruled for this build:
- lones take their family's channel-initiation area;
- Stage D tiles run on an isotropic grid;
- enclosed holes of up to 1,000 km² continue the range at 0.85;
- foothills use a 12 km² initiation area, with seeded noise on the uplift ramp;
- plains trunk valleys are capped at 180 m;
- the glacial snowline proxy is L8 peak SWE ≥ 1,000 mm, with cirques only at or above 500 m.

## R93-4 — Maximum detail and realism, keeping the heights and the illiriac sharp relief

- **The heights are kept.** Ranges meet their envelopes and lones their record summits; the ceilings, polar
  flattening and protections are unchanged.
- **Illiriac rock strength is already in the engine** (R24: K × 0.75, critical slope S_c 45°). The fix round keeps it
  and does not blunt relief to meet a target. The fjord calibration therefore prefers glacial trough sculpture and
  channel spacing over more hillslope diffusion; no family's diffusion is raised.
- **Maximum detail.** *(impl)* The Stage D isotropic tiles now resample to the FINER axis. On the high-latitude sheets
  the native E-W cell (down to about 0.9 km) is finer than the N-S cell (2.25 km). v2 resampled E-W to the coarser
  axis, which removed the combing but threw away native E-W detail. The fix round instead runs each tile on an
  isotropic grid at the fine spacing (N-S upsampled), then area-averages back to the native rows. The native detail
  is kept in both axes, with no directional bias.

## R93-5 — Preservation and the audit trail

- **Code.**
  - Every producer runs tracked, and its whole code closure is stored content-addressed in `registry/code_store`.
  - The patchers and in-development edit scripts are kept in `scripts/_s12_patchers/`.
  - The scratch probes and test scripts are kept in `_s12_patchers/scratch_2026-09-25/`.
  - A code manifest lists every S12 topography and erosion script with its sha256.
- **Data and intermediates.**
  - Every generation is kept, the superseded ones included.
  - The Stage D tile checkpoints and the scratch window-test outputs are copied from the session scratchpad into
    `intermediates/archive_s12_20260925/` by a tracked archiver, with a sha256 manifest.
- **Audit trail.** `CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md` records the decisions (rulings), fixes (symptom,
  cause, evidence, change, version), successes (gates, calibration passes), the open issues, and the code and data
  inventories. The dossier §12 carries the numbers.
