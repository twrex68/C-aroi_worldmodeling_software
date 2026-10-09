# Cëaroi S12 rollout audit

Start with [the report and three plans](AUDIT_REPORT_v1.md), or open [the local visual index](index.html) in a browser. The report is the final integrated interpretation; the independently written notes retain the discovery history and may contain earlier framing corrected by the author's preview clarification.

## Scope and status

The author requested an audit of S12_rollout_v2 against the supplied references, code/data review, and at least three recomputation plans with bounded tests. This folder contains that review and its experiments. Every physical trial is unaccepted. Production terrain, canon and active island work were not modified. No software was installed.

The current plates are previews, as the author explicitly clarified during the audit. Their display resolution is not classified as a terrain defect. The final 8K presentation remains a separate completion step. Native crops and arrays support the physical observations here.

## Reading order

1. `AUDIT_REPORT_v1.md`: recommendation, tested results, three plans, cost and acceptance conditions.
2. `notes/01_author_preview_clarification.md`: the correction that governs the integrated report.
3. `notes/visual_audit_v1.md` and `notes/pipeline_audit_v1.md`: detailed per-sheet evidence and exact source locations.
4. `notes/02_integrator_findings_v1.md` and the terrain pilot notes: measured results, visual decisions and limitations.
5. `experiments/`: retained source windows, variants, figures and numerical reports. `delta_v1` is the empty failed attempt; `delta_v2` corrects its plain-class code. Seven `terrain_pilot_v1` runs completed; the KT refined attempt was interrupted. The proposed v2 acceleration was not executed or validated. `terrain_pilot_common_v1` compares completed outputs on original grid nodes without further evolution.
6. `evidence/`, `sources/` and `ARTIFACT_MANIFEST_v1.json`: image/crop inventories, copied run metadata, source snapshots and artifact hashes.

## Reproduction

The helpers are under `code/`. Each establishes the project root from its own location, reads production data in place, and writes under this audit directory. Most refuse to overwrite output directories/files. For an independent rerun, make a new version with a new output directory and record the change; do not delete or overwrite the retained experiment to rerun it.

The successful local runtime for the root helpers was:

`C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe`

Existing NumPy/SciPy packages were loaded from `ChatGPT/.python-packages`; the sandbox required approved access to those libraries. Pillow provides the figure layout. The default bundled environment did not include SciPy, Numba or matplotlib. The historical production Python path was also investigated, but was not assumed to reproduce the previous environment. The terrain pilot records its explicit interpreted harness and limitations; its proposed vectorized v2 has no execution or equivalence result. It is not a full compiled-driver production replay. The final common-node comparisons use bundled NumPy 2.3.5 and Pillow and perform no terrain evolution.

The main helper entry points are `render_audit_v1.py`, `stage_transfer_v1.py`, `delta_pilot_v2.py`, the versioned `terrain_pilot_*` files, `pipeline_metadata_audit_v1.py`, and `visual_contacts_v2.py` / `visual_review_rows_v1.py`. Fixed pilot constants and their bases are stated in the corresponding derivation notes and metadata. The HTML index is local and has no remote dependencies.

Large shared terrain arrays were not duplicated. Each extracted height window records the source path, crop coordinates and content SHA256; source generations retain their existing production provenance. The source snapshot copies only consulted code and authority documents. The artifact manifest hashes this audit's files, excluding itself and disposable Python bytecode. Original reference photographs/maps remain in the author's reference folder; diagnostic copies are retained for local review.

## Interpretation limits

Small windows do not prove full drainage or discharge, complete island contracts, final passes, land–sea integration or climate consequences. The reference set mixes measured maps and stylized/exaggerated imagery. Numerical relief descriptors and image sharpness are not a realism score. Read the limitations beside each result, including the source-coverage padding in Earth comparisons and the final-mouth uncertainty in the existing super-river records.
