# Bounded 384-tile tracked native import — independent readback result, 25 October 2026

**Verdict: bounded source-recovery diagnostic PASSED; full LP and terrain remain held.** Read this with the [attempt and retention record](LP_NATIVE_TRACKED_384_TILE_RUN_PROGRESS_2026-10-25.md). The author answered the operating-law §2.5 mid-cycle correction choice verbatim **“Repair and read back now (Recommended)”**. No importer, Carry array, terrain model or saved 384-tile field was changed after the two owned attempts.

## Checker correction and preserved evidence

The first independent readback stopped in **0.418 s** before field validation because the Windows tracker log had a single-byte encoded `ë` in a path. The diagnostic checker formerly decoded the entire log as UTF-8. I changed only that check to search for the planned ASCII interruption marker in raw bytes and to reject the marker in the success log. The checked source is `_scratch/native_import_restart_readback_20261025_v2.py`, SHA-256 **`6e57521eb8dee5f9d02d1df20802fdd52f69fbac6f51162a2e1060831ebb7f91`**; its preceding SHA-256 was `ea3b908e5571d743779df60e9bcda82da0465d3e4f0da2476bd8f405e1e003d5`. AST parse and direct byte-marker checks passed. The failed readback wrote **no** acceptance receipt, and the two owned attempts, their slabs, NPZ, table, provenance and logs remain unchanged.

## Independent results

The separate-process [primary receipt](evidence/LP_R04_20261025/native_tracked_384_readback_v1.json), SHA-256 **`5c29b1af5b13a4011e001df6c9bcf9d965a70d2f7944eab8695361839fa8ddab`**, passed in **12.426 s**. The [delayed second receipt](evidence/LP_R04_20261025/native_tracked_384_delayed_readback_v1.json), SHA-256 **`223d97ffd381bb125264d2704bab27b9c1fcadf4a7a6634a3970eb687d8bc900`**, passed in **11.701 s**, more than ten seconds after the primary receipt. Both independently rechecked:

- The two Windows job start/result records: first intentional worker failure, second zero exit, each with zero active processes and the same scientific command and resource limits.
- The two tracked-run ledger rows and logs: intentional stop after **360** verified reads only on attempt 1, successful **384**-tile rebuild on attempt 2, no modified existing files, and provenance on final output only.
- The exact v9 retention manifest and its archived slab, the rebuilt slab, and final NPZ/table identities. The failed slab is **2,365,587,456 bytes**, SHA-256 `1530bacd3750faa9d344b1209e061373816ccc9ac88d6795634fe3542b204830`; the rebuilt slab is the same size, SHA-256 `880906fc9367e4a215cad5410214ca1aac8f31c335df979a832ea62e087e70fe`. The final **189,102,280-byte NPZ** has SHA-256 `31b5ec35dde0d50c6f669ed764c5518f35684b31edac1aca30555d72ced05eda` on both reads, matching the producer report and the October 19 direct proof.
- All **384 unique source tile payloads and 48 producer/verifier controls** by pinned hash, non-overlapping bbox coverage of all **12,582,912** crop cells, and all **50 NPZ members** by independent shape, dtype and raw-byte SHA-256 against the pinned direct proof.

The saved table SHA-256 is `f6f92883d036cf86196a2acd3c3bc4f92a11bf769999481f8d64fcf598f81028`; final-output provenance SHA-256 is `9274b44c5904d6a02de7fe6651e7233bf14154d43f65296b6c813ce8d192a181`; the v9 retention manifest SHA-256 is `db528665327afe65f3cc02760af95b108c0d06da263e3afa1fae37ab8aa6e296`. Both receipt JSON files initially had Windows CRLF line endings. Fsynced same-volume replacements converted **only line endings** to LF; parsed contents, pass findings and source data are identical. The cited receipt hashes are after that conversion.

## Meaning and remaining gates

This qualifies **one bounded, same-command 384-tile retained-source rebuild** through the existing v9 importer, tracked-run v3 and Windows job owner, with separate-process and delayed readback. Measured owner durations were **27.944 s** to the planned interruption and **61.144 s** to the completed rebuild; the peaks reported by the job owner were approximately **280 MB** and **479 MB**. These measurements replace the speculative tracker overhead for this diagnostic footprint. They do not establish full-LP peak memory or duration.

The result is **not** an accepted LP terrain or GIS product. Its northern rectangle contains no Carrand island/bank/valley cells; the full **1,920-tile** source import, live held runner v27 C34 branch, actual host-crash relaunch, Stage D complete growth context, physical morphology, hydrology, shore/bathymetry and GIS standard output remain open. The prior NUL-write anomaly's root cause is still unknown, although this bounded multi-GB write and two independent reads found no corruption. Any new anomaly remains a G2 stop. A separate source-only full-LP resource/recovery/acceptance decision precedes that import; no automatic rollout follows this receipt.

**§7 wall-clock spent:** approximately 18:39–18:41 MDT for checker repair, primary and delayed readback and record; no producer rerun. The failed readback cost 0.418 s, passing reads 12.426 s and 11.701 s.

**§7 compute and disk consumed:** two independent scans of the saved 384-tile controls, payloads and 50-field NPZ; two small receipts and their transient/line-ending files. The two 2.365 GB slabs and NPZ were produced earlier and retained unchanged. No terrain computed.

**§7 files added:** primary and delayed receipt paths plus their temporary and LF-replacement names and this result record. The complete bounded cycle remains within the written **30 created-path** budget (approximately 27 including this record); no recovery artifact deleted.

**§7 product value:** the LP source importer now has a measured, independently verified multi-GB tracked recovery proof before any full-continent source build is proposed.
