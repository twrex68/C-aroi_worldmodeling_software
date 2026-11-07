"""Compile a portable LP planning manifest from retained evidence, not terrain.

REUSE CHECK: cearoi_provenance_v1.local_imports (existing AST dependency
closure), legacy district report and current repair ledger. This compiler
only writes the requested manifest; no new runner, data copy or shaping.
Run from project root with PYTHONPATH=ChatGPT;<installed scripts directory>.
"""
from pathlib import Path
import argparse
import ast
import hashlib
import json

import cearoi_provenance_v1 as provenance
from world_model.production_readiness import SCHEMA, GATES, validate_manifest


def build(root):
    scripts = root / "v3_new_world/modeling/scripts"
    evidence = root / "ChatGPT/world_model/evidence/LP_R04_20261025"
    read = lambda p: json.loads(p.read_text(encoding="utf-8-sig"))
    def identity(path):
        with path.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        return {"path": path.relative_to(root).as_posix(), "sha256": digest}
    district_path = root / "v3_new_world/modeling/intermediates/rf1/districts_20260920_v9/lp_districts.json"
    report = read(district_path)
    # This is the actual loader fallback for LP. A newly present generation
    # must be inspected instead of silently retaining the old planning basis.
    for generation in ("districts_20261001_v11", "districts_20260920_v10"):
        assert not (district_path.parents[1] / generation / "lp_districts.json").exists()
    ledger = read(evidence / "repair25_approved_cycle_20261101.json")
    names = {"D01": "alpine/branching massif", "D02": "collision front and hinterland",
             "D05": "rounded dissected uplands", "D06": "fault-block basin and range",
             "D07": "rift corridor", "D08": "plateau/escarpment country",
             "D09": "quiet veined plain", "D11": "mountain-front piedmont",
             "D13": "lake-rich lowland", "D15": "fjord coast",
             "D16": "rocky coastal mosaic", "D17": "river-mouth/lake-margin lowland"}
    rows = [{"id": r["district_instance_id"], "class_id": r["class_id"],
             "legacy_area_km2": r["geometry"]["area_km2"], "legacy_bbox_blocks": r["geometry"]["bbox_blocks"],
             "legacy_contract_status": r["contract_status"],
             "subclass_status": "partially_bound" if r["district_instance_id"] == "LP-E024" else "needs_binding",
             "bank_ids": ["rolling_dendritic_plains"] if r["district_instance_id"] == "LP-E024" else []}
            for r in report["instances"]]
    roots = ["c1_s12_medium_chain_v59.py", "l3_uplift_field_v34.py", "l3_mountain_lem_v63.py",
             "l3_seam_grade_v7.py", "l3_seam_grade_v15.py", "l3_glacial_v10.py", "l3_glacial_v12.py",
             "l3_mountain_interiors_v14.py", "l3_plains_stage_v95.py",
             "l3_plains_stage_v125.py", "l3_plains_stage_v126.py", "l3_source_support_v26.py",
             "l3_drainage_integrity_v14.py", "cearoi_erosion_v7.py", "cearoi_route_v4.py",
             "cearoi_f5_metrics_v4.py", "c1_dem_anchors_v8.py", "cearoi_districts_loader_v2.py",
             "l3_spike_grade_v1.py", "l3_sea_cliff_collapse_v1.py", "c1_terrain_routing_qa_v4.py"]
    code = set()
    for name in roots:
        path = scripts / name
        code.add(path)
        code.update(provenance.local_imports(path, search=(scripts,)))
    gis = root / "ChatGPT/gis_conversion_pilot_20261002_v1"
    for name in ("run_pilot_v3.py", "verify_pilot_v3.py", "crs_adapter_v2.py"):
        path = gis / name
        code.add(path)
        code.update(provenance.local_imports(path, search=(gis, scripts)))
    for path in code:
        ast.parse(path.read_text(encoding="utf-8-sig"))
    local = [identity(district_path)]
    preservation = ledger["profile_repair_review"]
    local.append({"path": Path(preservation["surface"]).as_posix(), "sha256": preservation["surface_sha256"]})
    for path in ("production_single_support_20261103/read_support.npz", "production_fitting_support_20261106/fitting_support.npz",
                 "connected_soft_profile_20261107_r2/profile_guidance.npz"):
        local.append(identity(evidence / path))
    source = read(evidence / "production_receiving_arrangement_20261107/INPUTS.json")
    examples = []
    for r in source["references"]:
        entry = {"id": r["id"], "assets": []}
        for field in ("grid", "binding", "routing"):
            path = Path(r[field]); rec = {"path": path.relative_to(root).as_posix(), "sha256": r[field + "_sha256"]}
            entry["assets"].append(rec); local.append(rec)
        examples.append(entry)
    # Avoid a giant eager array read: only hash small reports/retained inputs.
    proofs = {}
    for name in ("soft_profile_join_qualification_20261107", "receiving_continuation_readback_20261107",
                 "holistic_physical_diagnosis_20261103", "production_interface_views_20261103"):
        path = evidence / name / ("QUALIFICATION.json" if name == "production_interface_views_20261103" else "READBACK.json")
        proofs[name] = {**identity(path), "status": read(path)["status"]}
        local.append(identity(path))
    stages = []
    for ident, name, state in [
        ("controls", "l3_source_support_v26.py", "qualified_grid_not_full_feature_binding"),
        ("uplift", "l3_uplift_field_v34.py", "legacy_producer_fine_integration_pending"),
        ("mountain_carve", "l3_mountain_lem_v63.py", "accepted_carving_line_fine_integration_pending"),
        ("seams", "l3_seam_grade_v15.py", "existing_repair_candidate_fine_connected_join_pending"),
        ("glacial", "l3_glacial_v12.py", "existing_native_floor_candidate_fine_subclass_calibration_pending"),
        ("plains_fit", "l3_plains_stage_v126.py", "optional_api_qualified_not_runner_adopted"),
        ("interiors", "l3_mountain_interiors_v14.py", "reuse_A_B_B2_with_integrity_between_passes_fine_ownership_pending"),
        ("spikes", "l3_spike_grade_v1.py", "legacy_feature_rules_fine_footprint_qualification_pending"),
        ("sea_cliff", "l3_sea_cliff_collapse_v1.py", "authored_1100m_limit_fine_talus_and_drainage_pending"),
        ("drainage", "l3_drainage_integrity_v14.py", "numerical_checks_exist_full_fine_lifecycle_pending"),
        ("routing_qa", "c1_terrain_routing_qa_v4.py", "reuse_existing_QA_with_fine_interface_checks_pending"),
        ("comparison", "c1_dem_anchors_v8.py", "fine_metrics_and_coverage_integration_pending"),
        ("gis_export", "run_pilot_v3.py", "reuse_exact_export_adapter_fine_production_qualification_pending")]:
        candidate = gis / name if ident == "gis_export" else scripts / name
        stages.append({"id": ident, "candidate_path": candidate.relative_to(root).as_posix(),
                       "depends_on": [stages[-1]["id"]] if stages else [], "retained_spacing_m": 25, "state": state})
    phase_specs = [
        ("bindings_and_source_reuse", 1800, "Complete actual LP subclass/control/source coverage matrix", "Every affected footprint mapped or explicitly blocked; no unknown fallback"),
        ("runner_and_model_integration", 3600, "One existing chain carries qualified behavior and25m fields", "Fresh-checkout tests, real pre/post comparisons and retained default regressions"),
        ("representative_production", 10800, "At most6 complete real LP work units including a shared interface", "All distinct applicable production paths exercised; stop if coverage cannot fit selection"),
        ("independent_readback_export_recovery", 5400, "Whole-unit drainage/detail/repetition and25m GIS/restart proof", "Independent saved arrays, interface destinations, source comparisons and resumed identity"),
        ("diagnosed_retry_and_contingency", 7200, "At most2 diagnosed retries; preserve prior attempts", "Same acceptance gates; no automatic loop or hidden scope expansion")]
    return {"schema": SCHEMA, "sheet": "lp", "state": "planning", "production_authorized": False,
            "repository": "https://github.com/twrex68/C-aroi_worldmodeling_software", "land_spacing_m": 25,
            "district_inventory": {**identity(district_path), "instance_count": len(rows),
                                   "role": "legacy coverage inventory; superseding authored overlays and current subclass bindings still required",
                                   "legacy_class_count": len({r["class_id"] for r in rows})},
            "legacy_classes": names, "districts": rows,
            "reference_banks": [{"id": "rolling_dendritic_plains", "district_ids": ["LP-E024"],
                                  "scope": "Accepted examples; not blanket approval for all D09 or all LP terrain",
                                  "examples": examples}],
            "preservation": {"pilot_role": "immutable_evidence", "fixed_geography": "authored_features_and_prescribed_hydrology",
                             "accepted_detail_carving_outlet": "preserve", "numerical_boundaries_fixed": False,
                             "physical_outlet": {"latitude_deg": 39.84171070008533, "longitude_deg": 83.89446464284964,
                                                 "height_m": 308.0863342285156,
                                                 "role": "retained pilot anchor; complete authored production obligations still require binding"}},
            "stages": stages, "code": [identity(p) for p in sorted(code)], "local_assets": local,
            "reused_evidence": proofs,
            "gates": [{"id": gate, "status": "open", "evidence": []} for gate in sorted(GATES)],
            "runner_gap": {"entry": "v3_new_world/modeling/scripts/c1_s12_medium_chain_v59.py",
                           "general_production": "EARTH_WORKFLOW_HOLD", "fine_production_selected_fitter": "l3_plains_stage_v95.py",
                           "later_fitter": "l3_plains_stage_v126.py", "automatic_latest_version_switch_allowed": False},
            "integration_proposal": {"limits": {"status": "proposed_not_approved", "owned_seconds": 28800,
                    "time_interpretation": "Replace the remaining allowance with8hours; do not add overlapping clocks; prior usage retained",
                    "new_output_bytes": 24*1024**3, "memory_bytes": 32*1024**3, "cpu_count": 4,
                    "min_free_bytes": 64*1024**3, "total_frame_cells": 64000000,
                    "terrain_attempts": 8, "comparison_layouts": 12, "file_count_cap": None},
                "prior_remaining_owned_seconds_at_inventory": ledger["new_execution_seconds_remaining"],
                "prior_attempts_used": ledger["candidate_attempts_used"], "prior_layouts_used": ledger["layout_baseline"]+ledger["new_layouts"],
                "phases": [{"id": a, "owned_seconds": b, "production_result": c, "acceptance_test": d} for a,b,c,d in phase_specs],
                "cost_basis": "9.44M-free-cell fitting fixture816.97s/26.11GiB; existing162contract tests16.80s. Six work units use30min each as an allowance, not a measured terrain duration; first unit measures physical cost before further launch.",
                "stop_conditions": ["Unresolved authored-feature overlap", "Missing subclass bank or unsupported effective resolution", "Work unit lacks natural support/interface dependencies", "Measured forecast exceeds remaining total", "Two diagnosed retries exhausted", "Required production path absent from at most6units"],
                "exclusions": ["Full LP carve", "Earth-gap reconstruction", "Perfecting temporary receiving course", "Replacing the existing pipeline", "Unreviewed fields or authored changes", "Unbounded new GIS acquisition"]}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[3]
    doc = build(root)
    validate_manifest(doc)
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False); f.write("\n")
    print(json.dumps({"districts": len(doc["districts"]), "legacy_classes": len(doc["legacy_classes"]), "code_files": len(doc["code"]), "production_ready": False}))
