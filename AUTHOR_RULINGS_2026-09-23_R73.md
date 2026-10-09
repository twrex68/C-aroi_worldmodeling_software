# Author rulings R73 (2026-09-23)

## R73-1: every generation is saved, rerunnable and tracked (STANDING)

The author, verbatim: *"make sure all of this is being saved as rerunnable code, models, seeds,
data, scripts, etc. Make sure all data we produce for this project is saved and tracked by
generation and what drove its creation in the meta data."* Then: *"after this move on to layer 8"*.

**Standing rule, written into `prompts/CEAROI_MASTER_PROMPT_physical.md` §3d:**

1. **Every producer runs through `c1_tracked_run_v1.py`**, with `--authority <ruling>` and
   `--why "<reason>"`.
   - It writes `PROVENANCE.json` into each new generation, recording:
     - why, and the exact command;
     - the code and its closure, stored by content hash in `modeling/registry/code_store/`;
     - the freeze and its hash, and the inputs with their hashes;
     - the seeds and the environment;
     - every output's hash.
   - Every run is appended to `registry/RUN_LEDGER.jsonl`.
2. **These stand unchanged:**
   - No generation is overwritten. No producer is edited in place.
   - Stochastic code uses `cearoi_seeds_v1`.
   - Inputs are read through freezes where a loader exists.
3. **`c1_generation_registry_v4.py` is refreshed after each working session.**
   - It hashes every project file, stores every code version, and catalogues every generation
     with its producer, authority, inputs, seeds, status, lineage and a provenance grade.
   - Gaps go to `registry/GAPS_*.md`.
   - Historical generations are backfilled in the registry, never modified.
   - Provable metadata errors go into `registry/PROVENANCE_ERRATA.json`, with evidence.
4. **An adopted result must be re-run bit-exactly** where a reference exists. On this host, a
   result without a reference is not adopted until a second run agrees.

**First registry:** `v3_new_world/modeling/registry/GENERATION_REGISTRY_20260923_v3.json` (derivation 41).
- 10,110 files and 124.27 GiB, all hashed.
- 1,985 code files stored.
- 518 generations: 37 production + 43 production lineage (heights v14/v15 → stitch → climate).
- Every production generation is grade A/B, except four hand-authored inputs (grade C).
- Errata E001 (L7 v3 labelled v2) and E002 (L6 v7 labelled v6).
- 0 missing inputs.
- 17 unseeded-RNG generations, all legacy.

**Host (reported to the author).** Plain Python now crashes on this machine: 1 of 8 in a
pure-Python stress test, and 3 consecutive registry crashes. Testing the hardware (CPU/RAM) is the
author's decision.
