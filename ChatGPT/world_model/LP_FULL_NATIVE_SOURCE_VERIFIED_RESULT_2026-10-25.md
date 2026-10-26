# Complete LP Carry source — independent verification, 25 October 2026 MDT

**Verdict: the complete pre-fit LP source is independently verified for a separately gated Stage D plan and bounded diagnostics. Terrain is not accepted or runnable through the held full-sheet chain yet.** The author answered **“Make the fix and then run.”** This closes the held checker correction in the [producer progress record](LP_FULL_NATIVE_SOURCE_IMPORT_PROGRESS_2026-10-25.md). The definitive Carry, Stage C output, terrain model and old results were not changed during this correction.

## Exact same-line checker repair

**REUSE CHECK.** Existing `_scratch/native_import_restart_readback_20261025_v3.py` already read all source tiles, 50 NPZ members, owner/provenance and physical-class samples. Its one defective sample comparison used `np.array_equal`, which rejects matching NaNs. Parent-pinned `_s12_patchers/make_native_import_readback_v4.py` generated `_scratch/native_import_restart_readback_20261025_v4.py`, SHA-256 `e8f8ce21f27c21a1423035000f442e3d0659c07f6039fdc9deaa29afc4c932d6`. Only the sample check changed: it now requires identical shape, dtype and C-order bytes. The bounded checker `main` AST remained identical to v3/v2. Tiny controls proved identical NaN bytes pass, changed NaN payloads and changed finite values fail. The separately read 90/90 Carry sample mappings were already byte-identical. No new importer or producer was made.

The first v3 scan cost **11.131 s** and wrote no receipt. It invalidated no source or terrain data. Re-running Stage C was unnecessary.

## Two independent saved-file checks

| Check | Result | Receipt SHA-256 |
|---|---:|---|
| Primary complete-source read, checker v4 | **PASS**, 19.898 s | `d7a21c64e6e5485a5377944d5a77d72df274b050027a98bbcdcec9616df1d7d5` |
| Delayed complete-source read, 41 s after primary | **PASS**, 19.825 s | `4116141e186c34cc0557f06c9e6d1cc22acc6e1c8175be95b3bb13cf92fa270a` |

Each separate process rehashed the selected source profile, all **1,920** source payloads and controls, exact non-overlapping **62,029,824-cell** coverage, all **50** saved NPZ members by shape/dtype/raw-byte hash, owner/provenance, six physical sample tiles, producer-reported mask counts and the full NPZ SHA-256. The two field hashes are identical and match the producer table: `2f2a5c194f56d9bbb623d5d7ae5618571169d3122373140349560725d2c94c98`. The checked source masks contain **1,371,798 wet**, **155 island**, **32,448 bank** and **1,062 valley** cells. These are source-mask counts, not a replacement for the separately approved 1,296,128 named-lake bed cells.

The fsynced [source evidence receipt](evidence/LP_R04_20261025/lp_full_native_source_verified_v1.json), SHA-256 `409e40cce6bc03f0a72eb77c745847a1979e70794233aa1f75d242dd3ac4f4e1`, binds both scans, checker/profile identities, producer table, provenance, owner result, pending completion marker and the source field. Its scope is explicitly **pre-fit source**. `terrain_accepted=false`, `gis_ready=false`, `runner_scientific_reuse_valid=false`. The held chain's `COMPLETE.json` still says `REVIEW_PENDING`; no `ACCEPTANCE.json` was fabricated. The field may be bound directly to the next separately gated v54 **plan-only** R04 test using these exact evidence hashes. Later production-chain reuse needs its own qualified source gate contract and acceptance-state promotion.

The one-time Windows task `Cearoi-LP-Source-20261025` is **disabled** after verified completion. Its definition and owner records remain for recovery audit. The producer was one attempt: owner `WORKER_EXITED`, exit 0, **735.428 s**, peak job memory **1,205,592,064 bytes** under the 8 GiB cap. Its final NPZ is **699,617,491 bytes**; the **11,661,606,912-byte** raw slab remains retained. The scheduler's result code 1 was the runner's intentional hold after writing a structurally complete, scientifically pending Stage C record.

**Next:** use the exact complete source and receipt for v54 plan-only measurement of the post-pass LP-R04 growth group. The held western Himalayan front and complete-context morphology remain scientific gates before a whole LP terrain run. That is a separate operating-law §2.3 cycle; no Stage D job was started here.

**§7 wall-clock spent:** v4 primary and delayed scans took 19.898 s and 19.825 s, 41 s apart; the initial checker stop took 11.131 s. Code correction, small controls and record work took additional minutes.

**§7 compute and disk consumed:** two full independent source scans, tiny byte-comparison controls and three small receipts; no new terrain compute or source-field rewrite. The previously produced 11.66 GB slab and 699.6 MB NPZ remain unchanged.

**§7 files added:** one v4 checker, its parent-pinned patcher, two readback JSON receipts, one source evidence JSON and this result record, plus temporary publication names. The cycle remains within the author-approved 70 created-path-event budget.

**§7 product value:** the complete current Carrand-based LP source now has two independent 1,920-tile/50-field receipts and a durable source identity for the first complete-context mountain plan.
