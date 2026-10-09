# Derivation 41: provenance, rerunnability and the generation registry (2026-09-23)

**Authority:** R73-1. The author: *"make sure all of this is being saved as rerunnable code,
models, seeds, data, scripts, etc. Make sure all data we produce for this project is saved and
tracked by generation and what drove its creation in the meta data."*

## What already held (measured, not assumed)

- **Generations are never overwritten.** Producers refuse an existing generation (S7-06 guard).
  Scripts are versioned by filename and are not edited in place.
- **Seeds are stable.** Current terrain producers draw from `cearoi_seeds_v1`, whose SHA-256 seeds
  are independent of `PYTHONHASHSEED` (the S7-04 repair).
- **Climate inputs are read through hashed freezes** (F08 loader). The R71 chain replays
  byte-identically (derivation 40).
- **Gap:** provenance lived only in each producer's own `report.json` (or per-sheet JSON), with
  no common schema. 63 generation folders and most loose files had no producer record at all.
  Nothing tied a generation to the code version that made it.

## What was built

| piece | file | role |
|---|---|---|
| provenance library | `scripts/cearoi_provenance_v1.py` | one schema (`cearoi-provenance-v1`); hashing; AST code closure; content-addressed code store; environment capture; `write_provenance` (refuses overwrite) |
| tracked-run wrapper | `scripts/c1_tracked_run_v1.py` | see below |
| registry | `scripts/c1_generation_registry_v4.py` (v1–v3 kept, each fixed a defect v_n's output revealed) | see below |
| errata | `registry/PROVENANCE_ERRATA.json` | integrator corrections, each with evidence at source; generations never edited |
| standing rule | `prompts/CEAROI_MASTER_PROMPT_physical.md` §3d | all producers run through the wrapper; registry refreshed per session; reruns of adopted results must match bit-exactly |

**The tracked-run wrapper** runs any producer unchanged:
`--authority R## --why "..." -- producer.py args`. It writes `PROVENANCE.json` into every new
generation, recording:
- why, and the exact command;
- the producer and its local code closure, each stored by hash;
- the freeze and its hash, and argv inputs with their hashes;
- seeds and provenance keys from the producer's own report;
- the environment, and every output's sha256.

It appends every run, failed runs included, to `registry/RUN_LEDGER.jsonl`. `--retries` re-launches
only when a native fault occurred before any output was written.

**The registry**:
1. hashes every file in the project;
2. stores every code file by content;
3. catalogues every generation with its producer, authority, inputs, seeds, parameters, status,
   **lineage**, rerunnability and a provenance grade;
4. writes the gaps.

## Result: `registry/GENERATION_REGISTRY_20260923_v3.json` (+ `.md`, `GAPS_`, `FILE_INVENTORY_`, `CODE_INDEX_`)

**Coverage:**
- **10,110 files, 124.27 GiB, all sha256-hashed.** 83 GiB were reused from the verified archive
  manifests; 37 GiB were newly hashed.
- **1,985 code files** are in `registry/code_store/` (content-addressed): project scripts, legacy
  code and the Codex side.
- **518 generations**, of which:
  - 37 PRODUCTION (in climate freeze v16 or detail freeze v7);
  - **43 PRODUCTION LINEAGE**, upstream of production through declared inputs or recorded hashes;
  - 20 experiment, 14 replay evidence, 12 archived (verified on F:), 5 superseded, 2 solver
    checkpoints;
  - the rest working/historical.

**Provenance grades:**

| grade | count | meaning |
|---|---:|---|
| A | 94 | producer, authority and inputs all declared |
| B | 55 | producer and authority known |
| C | 285 | a candidate producer or a ruling naming it; mostly loose sidecars, previews, plates and legacy layers |
| D | 82 | nothing recorded; mostly render/layer images and a few underscore diagnostics |

**Every production generation is grade A or B**, except four frozen hand-authored inputs (grade C,
authority R34-2): `authored_drainage_v1`/`v2`, `district_author_corrections_v1` and
`partition_overrides_v1`. Their "producer" is the author, working through the integrator.

**Lineage** reaches the terrain. The world stitch records its eleven sheets by sha256, not by path.
Registry v4 resolves those hashes through the inventory to `heights_v14_20260920_v1`,
`heights_v14_20260921_v2` (ET corrected), `heights_v15_20260921_v1` (LP) and `c1` (world land).
Terrain is chained to climate: heights → stitch → climate freeze v16.

**Metadata errors found and corrected in the registry** (generations untouched):
- **E001:** `c1_l7_koppen_v3.py:272` records its producer as `c1_l7_koppen_v2.py`. This affects the
  adopted L7 `l7_koppen_20260922_v3_sth` and 6 other v3 generations.
- **E002:** `c1_l6_precip_v7.py:350` records `c1_l6_precip_v6.py`. This affects
  `l6_precip_20260922_v7_*`.

Both are stale strings copied from the previous version. The tracked-run wrapper cannot repeat
this error, because it records the file actually run.

**Rerunnability flags:**
- 17 generations have a stochastic producer that does not use the stable seed library and records
  no seed. All are legacy or superseded: the R7 and v12 heights (the S7-04 defect, whose repair
  created `cearoi_seeds_v1`), one calibration figure, and marine proof P3. None is production.
- 0 declared inputs are missing.

**Self-test:** a tracked L7 run (`l7_koppen_20260922_v3_trk1`) wrote complete provenance and
reproduced the adopted L7 **byte-identically**.

## Registry versions (none edited after producing output)

| version | fix |
|---|---|
| v1 | first pass |
| v2 | detail freeze keyed by backslash paths (v1 missed all terrain production); freeze-entry producer/authority as a declared source; replay `.py` parse; `.py`-less producer names; continent-slug f-string inference; errata |
| v3 | production lineage over declared inputs; same-family version check |
| v4 | **hash lineage**; version check limited to tagged generations, whose version is the script version (untagged terrain serials `_v1…_vN` come from one script by design) |

## Host note

Registry v2 crashed **three times in a row** with access violations, in pure-Python code (dict
comprehensions, substring search). A pure-Python stress test (no numpy/scipy) then crashed **1 of
8** runs. This extends derivation 40: **the machine's instability is not library-specific.**

Registry outputs are written only by completed runs. The file hashes survived every rerun
consistently, and later cached runs reused them. The F: archive copy re-verified 996/996 earlier.

## Open, recorded

1. **C/D generations need a human-confirmed producer and ruling.** `GAPS_20260923_v3.md` lists
   each one with its candidate scripts and the rulings that name it. Confirmed attributions go into
   the errata/attribution file, never into the generations.
2. **Hand-authored inputs** (authored drainage, district corrections, partition overrides) should
   carry an explicit `authored_by: author (ruling R##)` record. A small attribution entry per file
   would lift them to grade A.
3. **The registry does not yet re-hash the F: archive.** `COPY_VERIFICATION_REPORT.json` covers it.
