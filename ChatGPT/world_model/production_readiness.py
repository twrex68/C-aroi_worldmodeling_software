"""Read-only production manifest checks; no terrain launch or approval inference.

REUSE CHECK: contracts.ContractError, safe_io.file_identity, completion.py,
and the installed chain's Earth-evidence admission already exist. This adds
the missing portable planning manifest validation, not another run controller.
Scientific acceptance and tracked stage completion remain their own gates.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path, PurePosixPath
import re

from .contracts import ContractError
from .safe_io import file_identity

SCHEMA = "terrain-production-readiness-v1"
# Author, 11 November: 50 m global land, local refinement, representative
# sources at 50 m or finer. Pinned 25 m evidence keeps its actual spacing.
_POLICY = json.loads((Path(__file__).parent / "profiles/worlds/cearoi/policy_v1.json").read_text(encoding="utf-8"))
GLOBAL_LAND_GOAL_M = _POLICY["global_land_goal_m"]
MAX_REPRESENTATIVE_SOURCE_RESOLUTION_M = _POLICY["maximum_representative_source_resolution_m"]
BANK_REQUIREMENTS = _POLICY["district_reference_banks"]
GATES = {"subclass_coverage", "authored_controls", "fine_stage_integration",
         "connected_fitting", "hydrology_interfaces", "process_closure",
         "fidelity_and_novelty", "recovery_and_resources", "gis_export", "author_review"}


def project_path(root: Path, relative: str) -> Path:
    if not isinstance(relative, str) or not relative or "\\" in relative or ":" in relative:
        raise ContractError("Portable project-relative path required")
    path = PurePosixPath(relative)
    if path.is_absolute() or ".." in path.parts:
        raise ContractError("Path leaves project")
    resolved = (root / relative).resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise ContractError("Resolved path leaves project")
    return resolved


def _require(condition, message):
    if not condition:
        raise ContractError(message)


def _unique(rows, key):
    values = [row[key] for row in rows]
    _require(len(set(values)) == len(values), "Duplicate " + key)
    return set(values)


def _bound_evidence(records):
    """Validate identity records only, never infer scientific truth from their presence."""
    _require(isinstance(records, list) and bool(records), 'Bound evidence must be a nonempty list')
    for record in records:
        _require(isinstance(record, dict), 'Bound evidence must contain records')
        _require(isinstance(record.get('path'), str) and bool(record['path']), 'Bound evidence path required')
        digest = record.get('sha256')
        _require(isinstance(digest, str) and bool(re.fullmatch(r'[0-9a-f]{64}', digest)),
                 'Bound evidence SHA-256 required')


def reference_bank_status(bank: dict) -> dict:
    """Report long-term library targets, not a universal carver release gate.

    Reuse the manifest's bound-evidence contract. Historical examples without
    this metadata remain readable but cannot complete the library target. The
    author's 29 November policy qualifies actual uses and carver behavior.
    """
    samples, regions, physical_areas, continents = [], set(), set(), set()
    area = 0.0
    screened_regions, screened_physical, screened_continents = set(), set(), set()
    screened_area, screened_count, reviewed_count = 0.0, 0, 0
    known_continents = {"Africa", "Antarctica", "Asia", "Europe",
                        "North America", "Oceania", "South America"}
    for example in bank["examples"]:
        sample = example.get("representative_sample", {})
        issues = []
        value = sample.get("area_km2")
        if (type(value) not in (int, float) or not math.isfinite(value)
                or not BANK_REQUIREMENTS["minimum_sample_area_km2"] <= value
                <= BANK_REQUIREMENTS["maximum_sample_area_km2"]):
            issues.append("sample_area_missing_or_outside_1000_5000_km2")
        region = sample.get("region_id")
        physical = sample.get("physical_area_id")
        for label, identity, used in (("region", region, regions),
                                      ("physical_area", physical, physical_areas)):
            if not isinstance(identity, str) or not identity.strip():
                issues.append(label + "_missing")
            elif identity.strip().casefold() in used:
                issues.append(label + "_repeated")
        continent = sample.get("continent")
        if continent not in known_continents:
            issues.append("continent_missing_or_unknown")
        if sample.get("qualification_status") != "qualified":
            issues.append("source_qualification_missing")
        if 'qualification_scope' in sample:
            from .reference_use import USE, validate_use_contract
            _require(sample['qualification_scope'] == USE, 'Unknown reference qualification scope')
            validate_use_contract(sample.get('consumer_contract'))
        resolution = example.get("effective_resolution_m")
        if (type(resolution) not in (int, float) or not math.isfinite(resolution)
                or not 0 < resolution <= MAX_REPRESENTATIVE_SOURCE_RESOLUTION_M):
            issues.append("effective_resolution_missing_or_invalid")
        # Expose acquisition-size progress without crediting it as qualified
        # support. Keep this identity set separate: an unqualified duplicate
        # must not inflate the size screen merely because it was not admitted.
        size_screened = (
            type(value) in (int, float) and math.isfinite(value)
            and BANK_REQUIREMENTS["minimum_sample_area_km2"] <= value
            <= BANK_REQUIREMENTS["maximum_sample_area_km2"]
            and isinstance(region, str) and bool(region.strip())
            and isinstance(physical, str) and bool(physical.strip())
            and continent in known_continents
            and type(resolution) in (int, float) and math.isfinite(resolution)
            and 0 < resolution <= MAX_REPRESENTATIVE_SOURCE_RESOLUTION_M
            and region.strip().casefold() not in screened_regions
            and physical.strip().casefold() not in screened_physical)
        if size_screened:
            screened_regions.add(region.strip().casefold())
            screened_physical.add(physical.strip().casefold())
            screened_continents.add(continent)
            screened_area += value
            screened_count += 1
            reviewed_count += sample.get("author_review_status") == "confirmed"
        for field in ("qualification_evidence", "landscape_context_evidence"):
            if not sample.get(field):
                issues.append(field + "_missing")
            else:
                _bound_evidence(sample[field])
        if not issues:
            regions.add(region.strip().casefold())
            physical_areas.add(physical.strip().casefold())
            continents.add(continent)
            area += value
        samples.append({"id": example["id"], "size_screened": bool(size_screened),
                        "qualification_scope": sample.get('qualification_scope', 'historical_unspecified'),
                        "metadata_meets_sample_targets": not issues,
                        "issues": issues})
    count = sum(row["metadata_meets_sample_targets"] for row in samples)
    gaps = []
    if not BANK_REQUIREMENTS["minimum_examples"] <= count <= BANK_REQUIREMENTS["maximum_examples"]:
        gaps.append("needs_7_15_distinct_qualified_representative_samples")
    if area < BANK_REQUIREMENTS["minimum_bank_area_km2"]:
        gaps.append("representative_area_below_10000_km2")
    exception = bank.get("continental_exception", {})
    documented_exception = (exception.get("status") == "not_feasible"
                            and isinstance(exception.get("reason"), str)
                            and bool(exception["reason"].strip()) and bool(exception.get("evidence")))
    if documented_exception:
        _bound_evidence(exception["evidence"])
    continental_target_met = len(continents) >= BANK_REQUIREMENTS["minimum_continents_where_possible"]
    if not continental_target_met and not documented_exception:
        gaps.append("three_continents_or_evidenced_feasibility_exception_required")
    return {"bank_id": bank["id"], "metadata_meets_targets": not gaps,
            "requirements_role": BANK_REQUIREMENTS["requirements_role"],
            "collection_targets_block_carver_development": False,
            "metadata_eligible_examples": count, "metadata_eligible_area_km2": area,
            "continents": sorted(continents), "continental_target_met": continental_target_met,
            "size_screen": {
                "examples": screened_count, "area_km2": screened_area,
                "continents": sorted(screened_continents),
                "author_review_confirmed_examples": reviewed_count,
                "numerical_targets_met": (
                    BANK_REQUIREMENTS["minimum_examples"] <= screened_count <= BANK_REQUIREMENTS["maximum_examples"]
                    and screened_area >= BANK_REQUIREMENTS["minimum_bank_area_km2"]
                    and len(screened_continents) >= BANK_REQUIREMENTS["minimum_continents_where_possible"]),
                "qualified": False,
                "meaning": "Size and declared regional identities only; review confirmation does not complete source qualification."},
            "continental_exception_documented": bool(documented_exception),
            "samples": samples, "gaps": gaps, "scientifically_qualified": False,
            "limitation": "Declared metadata and evidence identities require scientific review; no generation-area cap is inferred."}


def validate_manifest(doc: dict) -> None:
    """Validate an explicit plan. Valid does NOT mean production-ready."""
    _require(doc.get("schema") == SCHEMA, "Manifest schema")
    spacing = doc.get("land_spacing_m")
    _require(type(spacing) is int and 0 < spacing <= GLOBAL_LAND_GOAL_M,
             "Land spacing must be a positive integer at 50 m or finer")
    _require(doc.get("state") in {"planning", "qualified"}, "Manifest state")
    _require(doc.get("production_authorized") is False, "This manifest never authorizes a terrain launch")
    _require(doc.get("preservation", {}).get("pilot_role") == "immutable_evidence", "Pilot evidence role")
    _require(doc["preservation"].get("fixed_geography") == "authored_features_and_prescribed_hydrology",
             "Numerical edges must not become authored geography")
    _require(doc["preservation"].get("numerical_boundaries_fixed") is False,
             "Numerical boundaries are not fixed geography")
    _require(doc["preservation"].get("accepted_detail_carving_outlet") == "preserve",
             "Accepted terrain obligations must be preserved")
    ids = _unique(doc["districts"], "id")
    _require(ids and len(ids) == doc["district_inventory"]["instance_count"], "District coverage count")
    for row in doc["districts"]:
        _require(row["class_id"] in doc["legacy_classes"], "Unknown legacy class")
        _require(row["subclass_status"] in {"needs_binding", "partially_bound", "verified"}, "Subclass state")
    banks = _unique(doc["reference_banks"], "id")
    # local_assets is the single canonical identity inventory; every bank
    # example asset must be one of its records, so an edited bank mapping
    # cannot point at data the inventory does not carry.
    _unique(doc["local_assets"], "path")
    local_identity = {row["path"]: row["sha256"] for row in doc["local_assets"]}
    bank_scope = {}
    for bank in doc["reference_banks"]:
        examples = _unique(bank["examples"], "id")
        # Counts belong to the library progress report. A development manifest
        # can carry an incomplete bank; its actual evidence and production
        # gates still have to be demonstrated independently.
        _require(set(bank["district_ids"]) <= ids, "Bank district not in inventory")
        bank_scope[bank["id"]] = set(bank["district_ids"])
        for example in bank["examples"]:
            # Historical planning records may lack resolution metadata. Its
            # absence does not qualify a source; the scientific gates stay open.
            if "effective_resolution_m" in example:
                resolution = example["effective_resolution_m"]
                _require(type(resolution) in (int, float) and math.isfinite(resolution)
                         and 0 < resolution <= MAX_REPRESENTATIVE_SOURCE_RESOLUTION_M,
                         "Representative source effective resolution must be finite, positive and at most 50 m")
            _bound_evidence(example["assets"])
            for asset in example["assets"]:
                _require(local_identity.get(asset["path"]) == asset["sha256"],
                         "Bank asset disagrees with the checked local inventory: " + asset["path"])
    for row in doc["districts"]:
        _require(set(row["bank_ids"]) <= banks, "Unknown bank binding")
        for bank_id in row["bank_ids"]:
            _require(row["id"] in bank_scope[bank_id],
                     "Cited bank does not declare this district: " + row["id"])
        if row["subclass_status"] == "verified":
            _require(bool(row["bank_ids"]) and bool(row.get("binding_evidence")), "Verified subclass needs evidence")
            _bound_evidence(row['binding_evidence'])
    code_paths = _unique(doc["code"], "path")
    for row in doc["code"]:
        _require(bool(re.fullmatch(r"[0-9a-f]{64}", row["sha256"])), "Code identity")
    _require(_unique(doc["gates"], "id") == GATES, "All production gates required")
    for gate in doc["gates"]:
        _require(gate["status"] in {"open", "passed"}, "Gate state")
        if gate["status"] == "passed":
            _require(bool(gate.get("evidence")), "Passed gate needs bound evidence")
            _bound_evidence(gate['evidence'])
    stages = _unique(doc["stages"], "id")
    done = set()
    for stage in doc["stages"]:
        _require(set(stage["depends_on"]) <= done, "Stages must be topologically ordered")
        _require(stage["candidate_path"] in code_paths, "Stage code is not pinned")
        retained = stage["retained_spacing_m"]
        _require(type(retained) is int and 0 < retained <= spacing,
                 "Stage loses declared retained land resolution or has invalid spacing")
        done.add(stage["id"])
    _require(done == stages, "Missing stages")
    if "runner_binding" in doc:
        binding = doc["runner_binding"]
        _require(binding.get("runner_path") in code_paths, "Runner binding code is not pinned")
        _require(any(row["path"] == binding["runner_path"] and row["sha256"] == binding.get("runner_sha256")
                     for row in doc["code"]), "Runner binding identity disagrees with the code inventory")
        aliases = binding.get("stage_aliases", {})
        _require(isinstance(aliases, dict), "Stage aliases must be a mapping")
        for stage_id, names in aliases.items():
            _require(stage_id in stages, "Alias for unknown stage: " + str(stage_id))
            _require(isinstance(names, list) and bool(names)
                     and all(isinstance(n, str) and bool(n) for n in names),
                     "Stage aliases must be nonempty string lists")
        for stage_id, root_value in binding.get("stage_command_roots", {}).items():
            _require(stage_id in stages, "Command root for unknown stage: " + str(stage_id))
            _require(isinstance(root_value, str), "Command root must be a string")
    if "environment_lock" in doc:
        lock = doc["environment_lock"]
        _bound_evidence([lock["source"]])
        _require(isinstance(lock.get("python"), str) and bool(lock["python"]),
                 "Environment lock needs a Python version")
        packages = lock.get("packages")
        _require(isinstance(packages, dict) and bool(packages)
                 and all(isinstance(v, str) and bool(v) for v in packages.values()),
                 "Environment lock needs package versions")
    if "accepted_lineage" in doc:
        for record in doc["accepted_lineage"]["records"]:
            hashes = [record[key] for key in ("sha256", "producer_sha256") if key in record]
            _require(bool(hashes), "Accepted lineage record needs an identity")
            for digest in hashes:
                _require(isinstance(digest, str) and bool(re.fullmatch(r"[0-9a-f]{64}", digest)),
                         "Accepted lineage identity")
    if "coverage" in doc:
        _bound_evidence([doc["coverage"]["matrix"]])
        _require(doc["coverage"]["mapped_instances"] == len(doc["districts"]),
                 "Coverage count disagrees with the district inventory")
    limits = doc["integration_proposal"]["limits"]
    _require(limits["status"] in {"proposed_not_approved", "approved_by_author"},
             "Unknown allowance status")
    if limits["status"] == "approved_by_author":
        approval = doc["integration_proposal"].get("approval", {})
        for field in ("date", "verbatim", "recorded_in"):
            _require(isinstance(approval.get(field), str) and bool(approval[field]),
                     "Approved allowance needs its recorded authority: " + field)
    for name in ("owned_seconds", "new_output_bytes", "memory_bytes", "cpu_count", "min_free_bytes",
                 "total_frame_cells", "terrain_attempts", "comparison_layouts"):
        _require(type(limits[name]) is int and limits[name] > 0, "Positive integer limit: " + name)
    _require(limits["file_count_cap"] is None, "Retired file-count limit")
    _require(sum(p["owned_seconds"] for p in doc["integration_proposal"]["phases"]) <= limits["owned_seconds"],
             "Phase allocations exceed total allowance")
    for p in doc["integration_proposal"]["phases"]:
        _require(type(p["owned_seconds"]) is int and p["owned_seconds"] >= 0, "Invalid phase allocation")
        _require(bool(p["production_result"]) and bool(p["acceptance_test"]), "Task needs production result and test")
    if doc["state"] == "qualified":
        _require(all(g["status"] == "passed" for g in doc["gates"]), "Qualified state has open gates")
        _require(all(d["subclass_status"] == "verified" for d in doc["districts"]), "Qualified state has unbound subclasses")


def _audit_runner_binding(doc: dict, root: Path):
    """Statically verify the stored runner binding; selection evidence, never launch authority."""
    from .runner_bindings import compare_manifest, extract_file
    binding = doc["runner_binding"]
    runner = project_path(root, binding["runner_path"])
    _require(runner.is_file(), "Missing runner: " + binding["runner_path"])
    extraction = extract_file(runner)
    _require(extraction["sha256"] == binding["runner_sha256"],
             "Runner identity changed: " + binding["runner_path"])
    _require(bool(extraction["holds"]), "Runner binding lost the production hold")
    rows = compare_manifest(extraction, doc, producer_root=binding.get("producer_root"),
                            stage_map=binding.get("stage_aliases"),
                            stage_roots=binding.get("stage_command_roots"))
    unresolved = [row["stage"] for row in rows if row["unresolved"]]
    _require(not unresolved, "Runner binding unresolved stages: " + ", ".join(unresolved))
    unmatched = [row["stage"] for row in rows if row["candidate_observed"] is not True]
    _require(not unmatched, "Runner binding does not observe candidates: " + ", ".join(unmatched))
    return {"runner": binding["runner_path"], "stages_observed": len(rows),
            "declared_stages": [row["stage"] for row in rows if row["status"] == "declared_static_match"],
            "holds": [hold["message"] for hold in extraction["holds"]],
            "meaning": "static selection evidence only; not integration, qualification or launch authority"}


def audit_manifest(doc: dict, root: Path, *, verify_local_assets=False) -> dict:
    validate_manifest(doc)
    bank_checks = [reference_bank_status(bank) for bank in doc["reference_banks"]]
    binding_report = _audit_runner_binding(doc, root) if "runner_binding" in doc else None
    checked = 0
    records = list(doc["code"])
    for gate in doc["gates"]:
        records.extend(gate.get("evidence", []))
    for district in doc["districts"]:
        records.extend(district.get("binding_evidence", []))
    for bank, check in zip(doc["reference_banks"], bank_checks):
        for example in bank["examples"]:
            sample = example.get("representative_sample", {})
            for field in ("qualification_evidence", "landscape_context_evidence"):
                records.extend(sample.get(field, []))
        if check["continental_exception_documented"]:
            records.extend(bank["continental_exception"]["evidence"])
    if verify_local_assets:
        records.extend(doc["local_assets"])
    for row in records:
        path = project_path(root, row["path"])
        _require(path.is_file(), "Missing bound file: " + row["path"])
        _require(file_identity(path)["sha256"] == row["sha256"], "Changed bound file: " + row["path"])
        checked += 1
    # Validate path safety even when large local assets are intentionally absent in CI.
    for row in doc["local_assets"]:
        project_path(root, row["path"])
        _require(bool(re.fullmatch(r"[0-9a-f]{64}", row["sha256"])), "Local asset identity")
    blockers = [g["id"] for g in doc["gates"] if g["status"] != "passed"]
    unbound = [d["id"] for d in doc["districts"] if d["subclass_status"] != "verified"]
    if unbound:
        blockers.append("unverified_district_subclass_bindings")
    # The v1 planning reader verifies identity, not measured inspector schemas or
    # author dispositions. Even correctly hashed arbitrary JSON must not certify
    # science. Lift this only with qualified semantic validation in the existing
    # production integration path, not another self-declared manifest boolean.
    blockers.append('scientific_evidence_semantics_unverified')
    blockers.append('terrain_hydrology_climate_feedback_unverified')
    # Collection shortfalls remain visible. They do not replace the actual
    # source-use, construction, scientific, author and feedback gates above.
    library_targets_met = bool(bank_checks) and all(
        check["metadata_meets_targets"] for check in bank_checks)
    collection_gaps = [check["bank_id"] for check in bank_checks
                       if not check["metadata_meets_targets"]]
    return {"manifest_valid": True, "production_ready": False,
            "global_land_goal_m": GLOBAL_LAND_GOAL_M,
            "plan_land_spacing_m": doc["land_spacing_m"],
            "maximum_representative_source_resolution_m": MAX_REPRESENTATIVE_SOURCE_RESOLUTION_M,
            "district_reference_bank_requirements": BANK_REQUIREMENTS,
            "reference_bank_checks": bank_checks,
            "reference_library_targets_met": library_targets_met,
            "reference_library_gaps": collection_gaps,
            "reference_readiness_basis": BANK_REQUIREMENTS["readiness_basis"],
            "build_cycle_requirement": _POLICY["build_cycle"],
            "terrain_policy": {"path": "ChatGPT/world_model/profiles/worlds/cearoi/policy_v1.json",
                               "sha256": file_identity(Path(__file__).parent / "profiles/worlds/cearoi/policy_v1.json")["sha256"]},
            "evidence_validation": "identity_only",
            "runner_binding": binding_report,
            "production_authorized": False, "checked_file_identities": checked,
            "local_assets_verified": verify_local_assets, "district_count": len(doc["districts"]),
            "unverified_districts": unbound, "blockers": blockers,
            "limitation": "CI validates code/contracts; it does not accept terrain morphology or authorize execution."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--verify-local-assets", action="store_true")
    parser.add_argument("--require-ready", action="store_true")
    args = parser.parse_args()
    try:
        result = audit_manifest(json.loads(args.manifest.read_text(encoding="utf-8")), args.root,
                                verify_local_assets=args.verify_local_assets)
    except (ContractError, KeyError, TypeError, ValueError) as exc:
        parser.exit(1, str(exc) + "\n")
    print(json.dumps(result, indent=2))
    return int(args.require_ready and not result["production_ready"])


if __name__ == "__main__":
    raise SystemExit(main())
