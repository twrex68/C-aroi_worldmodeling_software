"""Read-only production manifest checks; no terrain launch or approval inference.

REUSE CHECK: contracts.ContractError, safe_io.file_identity, completion.py,
and the installed chain's Earth-evidence admission already exist. This adds
the missing portable planning manifest validation, not another run controller.
Scientific acceptance and tracked stage completion remain their own gates.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path, PurePosixPath
import re

from .contracts import ContractError
from .safe_io import file_identity

SCHEMA = "terrain-production-readiness-v1"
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


def validate_manifest(doc: dict) -> None:
    """Validate an explicit plan. Valid does NOT mean production-ready."""
    _require(doc.get("schema") == SCHEMA, "Manifest schema")
    _require(doc.get("land_spacing_m") == 25 and type(doc["land_spacing_m"]) is int,
             "Author's retained 25 m land standard required")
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
        _require(6 <= len(examples) <= 12, "Each subclass needs 6–12 distinct examples")
        _require(set(bank["district_ids"]) <= ids, "Bank district not in inventory")
        bank_scope[bank["id"]] = set(bank["district_ids"])
        for example in bank["examples"]:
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
        _require(stage["retained_spacing_m"] == 25, "Stage loses retained land resolution")
        done.add(stage["id"])
    _require(done == stages, "Missing stages")
    limits = doc["integration_proposal"]["limits"]
    _require(limits["status"] == "proposed_not_approved", "New numerical allowance is not approved")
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


def audit_manifest(doc: dict, root: Path, *, verify_local_assets=False) -> dict:
    validate_manifest(doc)
    checked = 0
    records = list(doc["code"])
    for gate in doc["gates"]:
        records.extend(gate.get("evidence", []))
    for district in doc["districts"]:
        records.extend(district.get("binding_evidence", []))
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
    return {"manifest_valid": True, "production_ready": False,
            "evidence_validation": "identity_only",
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
