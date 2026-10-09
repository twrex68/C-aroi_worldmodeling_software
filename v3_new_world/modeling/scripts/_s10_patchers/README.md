# S10 patcher and one-off scripts (preserved 2026-09-22)

These scripts generated or edited project files during S10. They were written in the session
scratchpad and copied here so that every edit remains reproducible.

- `make_port_v5.py`, `make_port_v6.py`, `make_v7.py`: build `c1_l4_ocean_repointed_v5/v6/v7.py`
  from their predecessors by exact-match replacement.
- `make_core_v3.py`: builds `c1_l4_thermal_core_v3.py` and `c1_l4_ocean_ebm_couple_v2.py`.
- `make_air2d_v2.py`, `make_air2d_v3.py`: build `c1_l4_air2d_v2.py` and `c1_l4_air2d_v3.py`.
- `canon_r69.py`: the R69 canon edits (star L 2.2194, greenhouse 1.065).
- `fix_radius.py`, `fix_constants_doc.py`, and the `sweep_*.py` files: the earlier S10 canon and
  constants sweeps (R53/R54).
- `dbg_limb.py`: the overflow-limb mass-check diagnostic (derivation 33.3).

Note: each `make_*` file is the FINAL version of its patcher. Where a patch was re-edited after a
failed test, the fix is recorded in the corresponding derivation.

## Added 2026-09-23 (62 files, M1 → L8 pass 1 → pass 2 levers A–C)

Author, 2026-09-23: *"Preserve every generation, its exact source and its reasoning"*.

- `archive_scratchpad_v1.py` copies the session scratchpad here. It never overwrites; a same-named file must be
  byte-identical.
- `PATCHER_MANIFEST.json` lists every file here with its sha256, size, mtime, summary line and role.

**Patchers**

| patcher | builds |
|---|---|
| `make_tracked_v2.py` | `c1_tracked_run_v2.py` |
| `make_freeze_v6.py` | `c1_climate_stage_freeze_v6.py` |
| `make_winds_v7.py` | `c1_l5_winds_v7.py` |
| `make_route_v6.py` … `make_route_v8.py` | the L8 drivers `c1_l8_route_sheet_v6`–`v8` |
| `make_v9_plate_v3.py`, `make_v10.py` … `make_v15.py` | drivers `v9`–`v15`, and the plate script |
| `make_authored_v4.py` … `v6` | the R78-2 authored Riftlands rim builds |
| `make_l6_v9.py` + `fix_l6_v9.py` | `c1_l6_precip_v9.py` (lever A) and its docstring/producer-label fix |
| `make_l6_v10.py` | `c1_l6_precip_v10.py` (lever B) |
| `make_recycle_diag.py` | `c1_l6_recycling_diag_v1.py` (the lever B Earth check) |
| `make_air2d_v5.py` | `c1_l4_air2d_v5.py` (lever C) |

**Record writers.** These wrote the rulings, session record and manifest text:
- `append_m1_records.py`, `append_r73_log.py`, `l8_pilot_log.py`;
- `r74_records.py`, `r75_records.py`, `r75_5_records.py`, `r78_log.py`, `r78_2_wire.py`, `r79_records.py`,
  `r80_records.py`;
- `pass1_records.py`, `p6_records.py`;
- `record_leverB.py`, `record_e54.py`, `record_e55.py`.

**Question cards:** `adq_41_44.py`, `adq48.py`.

**Diagnostics and probes** (read-only; the numbers they printed are quoted in the rulings and derivations):
- `anchor_lever_sweep.py`, `cearoi_alpha_effect.py`, `carrand_spill.py`;
- `clip_diag.py`, `closure_diag.py`, `cmp_pair.py`, `course_diag.py`, `endo_context.py`, `et_probe.py`,
  `falls_trace.py`, `lake_exit_diag.py`, `libcheck.py`, `lp_probe.py`, `overlap_diag.py`, `pass_dist.py`,
  `pilot_diag.py` (+ `.p3`);
- `reg_breakdown.py`, `reg_breakdown2.py`, `rift_band.py`, `rift_shape.py`, `rim_sectors.py`, `sheet_survey.py`,
  `survey_gens.py`.
