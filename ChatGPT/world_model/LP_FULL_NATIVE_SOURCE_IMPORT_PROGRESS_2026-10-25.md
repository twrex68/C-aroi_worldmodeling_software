# Complete LP native source import — producer result and held readback, 25 October 2026 MDT

**Status: Stage C source-only producer completed; independent acceptance is held at a checker error.** The author confirmed points exhausted for the [source-only preflight](LP_FULL_NATIVE_SOURCE_CRITICAL_PATH_PREFLIGHT_2026-10-25.md), then replied **“Approved proceed”** to its §2.5 output-name and file-budget corrections. No Stage D terrain, fjord carve, hydrology, GIS export or source-array modification has run. The approved Carry remains definitive pre-fit geography.

## Launch and producer result

The source-only `c1_s12_medium_chain_v29.py` command ran through the registered `Cearoi-LP-Source-20261025` logon task as the current user, with one CPU, 8 GiB owned-memory cap, 48 GiB active-output cap, 64 GiB free-disk floor and 1,200 s owner wall stop. Full input closure hashed **2,409 input identities and 48 code identities in 6.617 s** before launch. The task's same-command logon restart remains configured; it has not been needed. The corrected output generation and work directory were fresh before launch.

The Windows owner saved `WORKER_EXITED`, exit **0**, zero active processes, **735.428 s** elapsed, peak reported job memory **1,205,592,064 bytes** and 526.891 CPU seconds, within the caps. The scheduler's last task result is **1** because the held runner intentionally exits after writing a `COMPLETE.json` with `acceptance_state=REVIEW_PENDING`; this is not an owner or importer failure. The producer table reports **1,920** unique source tiles, **62,029,824** cells, **50** fields, `source_pre_fit=true` and `terrain_complete=false`. Its raw slab is **11,661,606,912 bytes** and final NPZ is **699,617,491 bytes**. A separate whole-file SHA-256 read matched the producer table: `2f2a5c194f56d9bbb623d5d7ae5618571169d3122373140349560725d2c94c98`. The final NPZ, table, tracked provenance, owner start/result and pending structural completion are preserved at `v3_new_world/modeling/intermediates/rf1/uplift_field_20261025_full_native_c34_lp/` and its sibling work path.

## Independent readback anomaly and diagnosis (G2, §2.5)

The opt-in full-field checker v3 first read stopped after **11.131 s** at `source_land_target_m`, before writing a receipt. Its spatial sample used `np.array_equal`, which returns false for equal NaNs in inactive land-target cells. On the first tile, all 32,768 sampled land-target cells are NaN on both sides, and their raw bytes are identical. The same is true of the flagged field on the other selected tiles. A separate read-only comparison checked all **15** key source/output field mappings on the six selected edge/water/island/bank/valley tiles: **90/90 byte-identical**, zero byte mismatches. The accepted source payloads, imported NPZ and owner artifacts were not changed. The whole-file NPZ hash also matches the table.

The author has been asked whether to repair **only the checker** to compare exact bytes and repeat primary plus delayed full-field readback now. Until answered and both receipts pass, this generation is **not independently accepted or reusable for Stage D**. The failed checker wrote no receipt. If approved, the same-line v3→v4 checker change must preserve the bounded v2 logic, prove the byte comparison on NaN and non-NaN fixtures, then run both scans. No new producer run is needed. A red byte comparison would stop again and preserve all data.

The scheduler task remains registered so a host interruption can invoke the same checked command; with a pending `COMPLETE.json`, a later invocation refuses scientific reuse and launches no new import. After independent acceptance, disable the one-time task and record its final state.

**§7 wall-clock spent:** the owned import took 735.428 s; preparation, monitoring and the held checker/diagnosis occupied the surrounding session. Exact session start was not captured.

**§7 compute and disk consumed:** one full 1,920-tile source import, 11.66 GB retained raw slab, 699.6 MB NPZ, one 11.131 s incomplete independent scan and small read-only diagnostic scans. No terrain compute.

**§7 files added:** one source generation and sibling work directory, tracked/owner records, a scheduler task and this progress record; approximately within the author-corrected 70 created-path-event budget. The failed checker added no receipt.

**§7 product value:** LP now has its first complete current Carry-based pre-fit field, ready for independent acceptance and then a complete-context R04 Stage D plan.
