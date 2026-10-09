# S9 audit evidence, 2026-09-22

Companion to the [audit report](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/CEAROI_S9_L3_L9_READINESS_AUDIT_2026-09-22.md>).

These files document read-only inspection of shared project sources. They are not production climate results, a repaired model generation, or author approval.

| File | Contents |
|---|---|
| inventory.csv | Reachable file paths, sizes and modification timestamps at the scan; excludes this evidence output directory. |
| scanned_text_files.json | Text files covered by the search. |
| search_hits.json | Topic matches used to locate goals, deliverables and dependency risks; not a claim that every matching file was read line by line. |
| evidence.json | Scope/errors/runtime, current array schemas and hashes, bed statistics, port preprocessing/drag/Minith/polar probes and wind-recipe checks. |
| supplement.json | Trench and runoff counterexamples, calendar arithmetic, physics-mask land fraction, source hashes and archive member inventory. |
| reviewed_source/ | Small text snapshots of fourteen reviewed scripts. |
| verification.json | Report-reference validation, source-hash recheck and EBM source newline-normalization check. |

Producer scripts are [audit_s9_20260922_v1.py](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/scripts/audit_s9_20260922_v1.py>) and [audit_s9_supplement_20260922_v1.py](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/scripts/audit_s9_supplement_20260922_v1.py>). They ran with the bundled Python 3.12.14, NumPy 2.3.5 and Pillow 12.3.0. No SciPy installation or production solve was performed.

The scripts deliberately refuse to recreate an existing evidence generation. For a future independent recheck, select a new output generation and preserve this one. The supplement depends on the first probe's evidence. A later inventory will naturally include additional audit files and may differ in file count.

Interpretation limits: the island-drag ratios cover shoreline faces before the significant-island filter and are coefficient comparisons, not transport errors. The Minith value is a point sample, not a full connectivity proof. The trench example isolates an operator defect; the final coastal-depth distribution alone does not prove every steep margin is erroneous. The legacy source-hash mismatch does not identify its scientific cause. Accessible files were inventoried, while package access and long-path errors are recorded in evidence.json.
