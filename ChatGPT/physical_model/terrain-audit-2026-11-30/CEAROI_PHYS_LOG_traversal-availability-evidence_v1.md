# Original traversal errors: bounded availability correction

30 November 2026. This task rechecked exactly the 166 original traversal-error records in the combined inventory, separately from its 198 intentional exclusions. It did not read, hash or decode any target payload. The original inventory, its 166 error receipts, counts and cutoff remain unchanged.

All 166 original ordinary-path stat calls still return `WinError 3`. All 166 corresponding Windows extended-length aliases return metadata successfully. This is direct evidence that those named entries currently exist despite the ordinary API's "path not found" response. It is not evidence that their contents can be read, that their hashes match another source, or that a scientific dataset is valid.

The result is 165 regular files and one directory. The directory's bounded first-level listing completed with four regular files, no child directories, no reparse points and no cap reached. Thus there was no recursive expansion. No current `AccessDenied` remained to diagnose or escalate, and no entry remained missing after extended-length retry. No permission bypass or elevated execution was needed.

## Scope and method

The immutable input is `F:/LP-terrain/ChatGPT/world_model/evidence/au120/combined_r1/out/CEAROI_PHYS_LOG_inventory-summary_v1.json`, SHA `ac0c5615106e223d7fa2bce80d8511feb02c4ff278bee1a90dd533e972c4081b`.

The scope freeze preserves each original record unchanged, including its original index, path and error text. Every path was validated as lying within one of the two original named inventory roots: the main Cëaroi project or `F:/LP-terrain`. There were 121 path strings longer than 260 characters and 45 at most 260; a particular universal length threshold is not inferred from those counts. The ordinary and extended-path stat results are recorded separately for every entry. The original paths have no doubled-separator defect, and a checked ordinary full-path normalization retains the same path string.

Before probing, the parent was given the finite bounds: 166 named paths, original and extended stat aliases, at most 1,000 first-level entries per directory, no recursive expansion, no link following, no payload opening and no payload hashes. The maximum possible retained first-level entries was 166,000; only four were encountered. File metadata includes size, modification time, type and Windows attributes. Directory-entry inode zero is preserved as returned, not treated as a content identity.

An exact normalized path comparison against the original file-inventory CSV found none of the 165 named regular files and none of the four directory children already catalogued at those paths. This comparison read only the original inventory metadata. It did not attempt content deduplication or promote any file into the canonical inventory.

## Finite noncanonical supplement

There are **169 unique file paths**, totaling **5,660,891 bytes by stat**, in the separate availability supplement. They are not asserted to be 169 distinct contents. Same basename and byte length do not establish identity.

| Extension | Paths | Stat bytes | Metadata-only description |
| --- | ---: | ---: | --- |
| `.md` | 24 | 1,112,845 | Document extension; bodies unread |
| `.py` | 6 | 119,880 | Source extension; bodies unread and unhashed |
| `.json` | 11 | 171,147 | Metadata extension; contents unread |
| `.xml` | 1 | 29,124 | Metadata extension; contents unread |
| `.nbc` | 84 | 3,937,290 | Numba cache extension; bytes unread |
| `.nbi` | 42 | 127,260 | Numba cache extension; bytes unread |
| `.jpg` | 1 | 163,345 | Image extension; no pixels decoded |

These descriptions are based on extensions only, not inferred semantic roles or harmlessness. The six Python paths are copied provenance snapshots in the `mystifying-mendeleev-db5cd0` and `obligations-registry` worktrees. Their basenames include `c1_bathymetry_gates_v4.py`, `c1_bathymetry_stageb_v7.py`, `c1_world_stitch_v1.py` and `cearoi_reef_rule_v1.py`. Some names and sizes repeat. Without reading or hashing those payloads, they cannot be identified with already reviewed source bodies or assigned new body credit.

The one formerly unlisted directory is the `mystifying-mendeleev-db5cd0` worktree's `ChatGPT/bathymetry_creation_instructions_20260925/package_provenance_v2_interrupted_1/source_snapshot/ChatGPT/bathymetry_creation_instructions_20260925` directory. Its four children are `BATHYMETRY_CREATION_INSTRUCTIONS.md`, `CLAUDE_START_HERE.md`, `CURRENT_STATE_AND_AUDIT_CROSSWALK.md` and `REFERENCE_AND_FEATURE_ATLAS.md`. Their names describe possible documentary scope, not their contents, authority or currentness. Their full paths and per-file metadata are retained in the supplement.

The old catalogue's stated completion must therefore continue to mean resumed traversal completed **subject to its recorded errors and exclusions**. This result corrects availability for the named 166 locations and exposes an explicit finite 169-path metadata supplement. It does not retroactively make the old catalogue exhaustive, establish semantic review of the supplement, prove dataset headers, or close unrelated inaccessible dependency paths. The 198 intentional exclusions were not probed.

## Retained evidence

All paths below are also copied under this audit folder, preserving the owned-job originals:

- `CEAROI_PHYS_LOG_traversal-error-scope_v1.json`, SHA `0eb660de7c784c86e6a92058f5d696b09721fb68f36fa706e30ab1d44a2d0c79`: all 166 original records and predeclared bounds.
- `CEAROI_PHYS_LOG_traversal-availability_v1.json`, SHA `e7fac86f79c48d221865b54a4bc10163fa2aa2d6b259bf52769948b96527ac51`: per-original-path ordinary and extended stat results, exact aliases and catalogue-path comparisons.
- `CEAROI_PHYS_LOG_traversal-first-level-supplement_v1.jsonl`, SHA `d3e05f89dfbb252fe1ca2fa1c981c4988845bc05e2039da334161e2479b1b9fa`: the four bounded directory entries.
- `CEAROI_PHYS_LOG_traversal-metadata-supplement_v1.json`, SHA `a037b69cc33044328afe35ccfd1dea72d54cfaf2b0783effdfac237008e31f9e`: all 169 unique file paths, metadata and explicit unread/unhashed state.
- `CEAROI_PHYS_LOG_traversal-final-summary_v1.json`: exact counts, extension bytes and limitations.

The jobs used the existing au120 obligations gate and owner. `traversalfreeze_r1` exited 0 in 0.328 seconds, wrote 233,754 bytes and reported peak job memory 71,327,744 bytes. `traversalprobe_r1` exited 0 in 2.953 seconds, wrote 507,980 bytes and reported peak 72,032,256 bytes. `traversalsummary_r1` read only those retained metadata results, exited 0 in 0.328 seconds, wrote 267,208 bytes and reported peak 73,494,528 bytes. All left zero active processes. The probe's first-level cap and all exclusions were respected; no failure was discarded.

Semantic credit is zero. Shared source coverage, the original canonical catalogue, terrain and scientific payloads were not changed. No further payload read or recursive probe is part of this completed finite task.
