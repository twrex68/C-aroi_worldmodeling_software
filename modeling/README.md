# modeling/ — Cëaroi Physical-Model Pipeline

Working folder for the L4→L9 physical-model rerun.

## Start here

Read `HANDOFF.md` first. It describes the state of the pipeline as of the last session, what's done, what's stuck, and where the fresh session should pick up.

## Structure

- `HANDOFF.md` — session-continuation instructions.
- `scripts/` — Python pipeline scripts. `00_constants.py`, `01_ebm.py`, `02_l5_winds.py` all work as-is. `03_l4_stommel_v0.py` is the failed attempt — needs a rewrite (see notes/L4_ATTEMPTS.md for guidance).
- `notes/L4_ATTEMPTS.md` — postmortem of the three L4 solver approaches tried and why each failed. Read before touching L4.
- `notes/PIPELINE_PLAN.md` — full sequence of operations from L4 through L9, sanity anchors, session-budget guidance.

## Where the data lives

Not in this folder. The actual data files, including intermediates and backups, live at `reference/data-archive/v12/` and its `pipeline/` and `_pre-rerun/` subfolders. This `modeling/` folder holds *code + instructions*, not data.

## Rules

Compute-locality and data-preservation rules apply — see `prompts/CEAROI_MASTER_PROMPT_physical.md` §1.
