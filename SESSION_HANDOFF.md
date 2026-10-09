# Session Handoff — 2026-09-11

Two threads carried significant state into a fresh session. Read this to route to the right one.

## Physical-model pipeline (L4→L9 rerun)

**Home:** `modeling/HANDOFF.md`

State: EBM v0 + L5 winds v0 done and saved as intermediates. L4 Stommel solver got stuck after three attempts; recommended next approach documented. L6-L9 pending L4 completion.

Data files: `reference/data-archive/v12/pipeline/` (intermediates) and `reference/data-archive/v12/_pre-rerun/` (backups of the pre-rerun binaries — do not overwrite).

## Habitability read-out (canon)

**Home:** `canon_final/HABITABILITY_STATUS.md` (status) + `canon_final/HABITABILITY_v12.md` (draft)

State: Northwest region drafted (4 continents, 16 quadrants). Three remaining regions and 14 island chains pending. Numbers need re-verification against the L4→L9 rerun output when that completes.

## Rules the fresh session inherits

The four master prompts (`prompts/CEAROI_MASTER_PROMPT_*.md`) are the operating law. Two rules added during this session are especially relevant:
- **Compute-locality rule** — bounded jobs under 4 hours run on the user's machine via `device_bash`. State estimated run time before starting. Ask before installing packages.
- **Data preservation rule** — never discard computed data (including intermediates) without asking. Describe what it is and let the user decide.

Both are in the "Division of labour" section of each master prompt.

## Other threads that closed cleanly this session

- v12 canon audit-trail addenda: all 13 canon docs in `canon_final/` carry the `v11→v12 audit-trail addendum` block and the `v12 CANON — locked 2026-09-11` version banner. `MANIFEST_v12_data.md` corrected to reflect 980.6 mm/yr land-mean precip (was 954 in an earlier draft).
- v12 map renders: 98 maps under `reference/data-archive/v12/maps/`, plus `render_maps_v12.py` there for reproducibility, plus `README.md` describing the palette. Also `island_chain_reference.png` with the A-N labeled boxes that gave rise to the 14 island-chain names.
- v12 data-archive manifest updated. `_pre-rerun/` folder holds the pre-rerun copies of L6-L9 for safety.
