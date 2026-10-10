"""Write the path-complete audit/handoff disposition table from explicit groups."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "ChatGPT/model_update_review_20261009"
rows = json.loads((OUT / "evidence/audit_handoff_register.json").read_text(encoding="utf-8"))

def disposition(rel):
    name = Path(rel).name
    if "GIS" in name:
        return "P5, P7", "Conversion and reader evidence; retain accepted ArcGIS checks; QGIS/final source acceptance pending."
    if "CANON_VALIDITY" in name:
        return "P0, P8", "Narrative and generation discrepancy evidence; reconcile after selecting a coherent release."
    if "SCIENCE_ASSUMPTIONS" in name:
        return "P0, P6", "Physical assumptions and licensed fictional exceptions; separate design targets from predictions."
    if name == "CEAROI_TERRAIN_AUDIT_2026-10-09.md":
        return "P0, P1, P2, P3", "Latest terrain integration and execution record; rechecked current source/saved KT evidence."
    if "S13_HANDOFF" in name:
        return "P0–P5", "Current reconstructed handoff amended by R139–R147; installed work is not a new accepted full rebuild."
    if "S12_TOPOGRAPHY_BUILD_AUDIT" in name:
        return "P0–P5", "Cumulative F/D repair ledger at this file's hash; later status may close or withdraw earlier findings."
    if "S12_HANDOFF" in name:
        return "P0, P1, P2, P3, P4, P5", "Dated candidate/run/resume record; bind by hash and effective later rulings, not old opening status."
    if "S11_HANDOFF" in name:
        return "P0, P5, P6, P8", "Climate/terrain/island interface and next-layer record; later F80/F81 and stitch work supersede old geometry."
    if "S10_HANDOFF" in name or "S9_HANDOFF" in name or "S9_L3_L9" in name:
        return "P0, P5, P6, P8", "Climate and marine readiness history; verify selected R71 freeze and later repairs separately from experiments."
    if "S4_HANDOFF" in name or "S6_HANDOFF" in name or "S7_HANDOFF" in name or "S8_HANDOFF" in name:
        return "P0, P2, P3", "Earlier extraction/terrain/metric/protection state; retain regression anchors and later fix disposition."
    if "DISTRICT_TRANSITION" in name or "district_transition_audit" in name:
        return "P2, P3", "Metric/domain/classification counterexamples and reproducibility; later geometry/kernel repairs need regression preservation."
    if "S5_AUDIT" in name or "S7_READINESS_AUDIT" in name:
        return "P0, P2, P3", "Earlier verified extraction/water/metric/source defects; do not present repaired historical code as current failure."
    if name == "AUDIT.md" and "environmental_gap" in rel:
        return "P0, P6, P7, P8", "G01–G29 and TH/OA/ECO companions; active pressure/lake/budget defects, scale limits and conditional later scope."
    if name == "AUDIT_REPORT.md" and "topography_audit" in rel:
        return "P1, P2, P3", "A1–A12 diagnosis of pilot height/drainage/cache failures; later fixes do not establish full-chain acceptance."
    if name == "AUDIT_REPORT_v1.md":
        return "P2, P3, P5", "October 1 terrain/reference and negative trial evidence; author's medium selection supersedes minimal-plan preference."
    if name in {"HANDOFF_PLAN.md", "HANDOFF_before_branch_and_grade_clarification.md"}:
        return "P2, P3, P5", "Medium controls, branching/datum/render contract; draft amended and older bathymetry-first order superseded by R120."
    if name == "CURRENT_STATE_AND_AUDIT_CROSSWALK.md":
        return "P0, P5", "Post-ruling marine baseline and audit disposition; subsequently resolve actual final candidates and controls."
    if name == "pipeline_audit_v1.md" or name == "visual_audit_v1.md":
        return "P2, P3, P5", "Stage attribution, real scale, delta paths, D8 and selective reuse evidence; historical per-sheet measurements."
    if name == "02_native_audit_and_refit.md" or (name == "AUDIT.md" and "native_audit" in rel):
        return "P0, P2, P3", "Native extraction/registration provenance gaps and sampled old v6 values; no authority to adopt v6 terrain."
    if name == "L10plus_handoff.md":
        return "P0, P7, P8", "Physical-versus-authored track boundary; L9 storms, later ecological/biology/culture scope."
    if name == "CEAROI_L3_EXTRACTION_HANDOFF.md":
        return "P2, P3, P7", "Native-detail, map extraction and lake-surface contract; local refinement must add declared data/model detail."
    if name == "CEAROI_V3_AUDIT_LOG.md":
        return "P0, P2, P6", "Chronological authority/calculation history; later parameter rulings supersede early constants."
    if name.startswith("audit_") and "v12" in rel:
        return "P0, P6", "Retired v12 numerical/calibration evidence and inconsistent success labels; comparison only, not current-world output."
    if name in {"COAST_AUDIT.md", "COAST_AUDIT_2026-09-14.md"}:
        return "P0, P2, P3", "Older registration/scale/shape diagnosis with explicit retractions and rulings; preserve successful anchors."
    if name.startswith("HANDOFF") or name == "SESSION_HANDOFF.md":
        return "P0, P1, P6, P8", "Retired session/pipeline state and solver lessons; no old geography, climate or layer completion silently promoted."
    raise ValueError(f"No explicit disposition for {rel}")

by_hash = {}
for row in rows:
    by_hash.setdefault(row["sha256"], []).append(row["path"])
canonical = {h: min(paths, key=lambda p: (len(Path(p).parts), p)) for h, paths in by_hash.items()}

intro = """# Cëaroi audit and handoff crosswalk

This register maps every audit/handoff text found in the inherited inventory to the update plan. It covers 72 paths and 58 distinct file hashes. Exact duplicates remain listed, while dated snapshots with different hashes remain separate evidence. An alias is not a second independent finding.

The review uses every document's section/finding index and authority/status context, with deeper current-source and critical-package checks. This does not certify every historical algorithm or repeat every recorded numerical/visual test. Full text remains at each linked original path. The broader 463-document corpus includes governing rulings, plans and companion review notes.

P0–P8 refer to packages in [REVIEW_AND_PLAN.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/model_update_review_20261009/REVIEW_AND_PLAN.md>). Source hashes were rechecked by `verify_review_evidence.py`; full values are in `evidence/audit_handoff_register.json` and block/alias lineage in `evidence/document_manifest.json`.

## Disposition by audit family

| Evidence family | Current disposition and consequence |
|---|---|
| S4–S8 and native/district audits | Extraction, metric, circle/member, protection, island and deterministic-seed failures informed later repairs. Keep their counterexamples; rerun relevant tests on refactored adapters. Do not recreate resolved errors as new author questions. |
| S9–S11 and science/canon audits | Adopted/candidate climate distinction, flawed wind forcing, calibration, missing layers and stale narrative. Later wind v10 repairs G01/G02; adopting it and repairing pressure/lake budgets remain separate steps. |
| S12 cumulative audit and day handoffs | Successful plateau/lone/headroom/seam/geometry fixes and expensive rejected cases remain reusable evidence. D29 sensitivity and later-stage invalidation remain test targets. Stage D gates never certify the complete pipeline. |
| October 1 terrain/medium/marine package | Equal-scale render and delta/system-count failures; negative continuation trials; exact branch and water contracts. Medium option was selected; R120 changes its older ordering, R133 supplies authored compositions. |
| October 3 diagnosis and plan review | Basin enclosure/nesting, stage-to-stage reversals, cache false success, cut/fill budgets and scaffold survival. S13 W0.5 and design routing address portions; full final physical proofs remain. |
| S13 and October 9 terrain record | C25/D43/seam7 fixes, controls and receiving datums; R139 lake/falls acceptance; R145 depth-scatter withdrawal; R147 limited steepness permission; final chain/control/bed/locality proof unresolved. |
| Environmental G/TH/OA/ECO audit | Pressure, wet/dry lake equation, source accounting, artificial budget closure and unconverged storage need repair. Daily storms/tides are deferred by current user scope; seasonal coastal, local terrain and metadata are needed for routes. |
| GIS handoffs | Existing 99-raster, 1,002-point ArcGIS checks and 14 export cases remain valuable. Default sampling/longitude behavior documented; QGIS and final-source acceptance remain separate. |
| Retired v12/modeling handoffs | Solver, calibration and geography history; no old climate, storm or biome product counts as completion on the current world. |

## Complete source register

| Source | Hash prefix | Packages | Applicability |
|---|---|---|---|
"""
lines = [intro]
for row in rows:
    rel = row["path"]
    packages, note = disposition(rel)
    name = Path(rel).name
    is_snapshot = any(p in rel for p in ("source_snapshot", "/sources/", "/records/authority/"))
    label = name + (" — snapshot" if is_snapshot else "")
    link = f"[{label}](<{ROOT.as_posix()}/{rel}>)"
    alias = canonical[row["sha256"]]
    if alias != rel:
        note += f" Exact-hash alias of `{alias}`."
    lines.append(f"| {link} | `{row['sha256'][:12]}` | {packages} | {note} |\n")

lines.append("""
## Additional governing and companion evidence

The path register is supplemented by the physical master prompt, current project instructions, project goals, S13 plan r2 and its October 3 review/amendments, R53/R69 planetary rulings, effective R117–R147 terrain/control rulings, S10 complete record and R71 climate freeze, generation provenance and installed source. These are needed to resolve status; an audit's proposed remedy is not an author ruling.

The environmental specialist companions `reviewer_terrain_hydrology.md`, `reviewer_ocean_atmosphere.md` and `reviewer_ecology_references.md` contribute detailed TH/OA/ECO methods. The GIS pilot reader/render records, October 3 numerical evidence and October 9 saved-KT checks distinguish an existing report from an independently repeated check. Their full paths are linked in the plan and software/source comparison.

Historical visual observations and numerical totals retain their original generation and date. The current review does not claim to have visually re-inspected all 66 Earth reference images or all 167 historic crop panels. New equal-scale and final-surface validation is a specific P3 requirement.
""")
(OUT / "AUDIT_CROSSWALK.md").write_text("".join(lines), encoding="utf-8")
print(json.dumps(dict(paths=len(rows), unique_hashes=len(by_hash), all_paths_disposed=True)))
