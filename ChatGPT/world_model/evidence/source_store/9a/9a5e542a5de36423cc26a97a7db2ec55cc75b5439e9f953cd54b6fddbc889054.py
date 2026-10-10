"""Recheck preserved payload-audit artifacts, dependencies and bounded attempts."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT/"ChatGPT/world_model"
sys.path.insert(0,str(PACKAGE.parent))
from world_model.completion import StageContract, validate_completion
from world_model.provenance import snapshot_source
from world_model.safe_io import file_identity, load_json, resolve_asset, write_new_json
from world_model.supervisor import verify_dependencies


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("audit", "fixtures", "report"):
        p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--expected-tests",type=int,required=True)
    args = p.parse_args()
    errors, counts = [], dict(fixture_files=0,audit_snapshots=0,attempts=0,completions=0,window_edges=0,historical_sources=0)
    def require(value,description):
        if not value:
            errors.append(description)
    tests = load_json(args.fixtures)
    require(tests["passed"] is True and tests["tests_run"] == args.expected_tests and args.expected_tests > 0,"Fixture count/pass differs")
    require(not any(tests[k] for k in ("errors","failures","skipped","changed_during_run","supervision_errors")),"Fixture errors/skips present")
    current_sources = sorted(p.relative_to(PACKAGE).as_posix() for p in PACKAGE.rglob("*.py") if "source_store" not in p.parts)
    current_profiles = sorted(p.relative_to(PACKAGE).as_posix() for p in (PACKAGE/"profiles").glob("*.json"))
    require(current_sources == sorted(r["path"] for r in tests["code_identity"]),"Tested source set differs")
    require(current_profiles == sorted(r["path"] for r in tests["input_identity"]),"Tested profile set differs")
    for row in tests["code_identity"]+tests["input_identity"]:
        identity = {k:row[k] for k in ("sha256","bytes")}
        require(file_identity(resolve_asset(PACKAGE,row["path"])) == identity and file_identity(resolve_asset(PACKAGE,row["stored"])) == identity,"Fixture identity differs: "+row["path"])
        counts["fixture_files"] += 1
    audit = load_json(args.audit/"report.json")
    require(audit["passed"] is True and not audit["errors"] and len(audit["cases"]) == 2,"Audit result/count differs")
    for flag in ("scientific_water_closure_verified","global_acyclicity_verified","host_health_verified","terrain_adopted"):
        require(audit[flag] is False,"Overstated audit scope: "+flag)
    for row in audit["source_snapshots"]+audit["config_snapshots"]:
        identity = {k:row[k] for k in ("sha256","bytes")}
        require(file_identity(Path(row["path"])) == identity and file_identity(Path(row["stored"])) == identity,"Audit source/config snapshot differs")
        counts["audit_snapshots"] += 1
    for case in audit["cases"]:
        path = Path(case["root"]).resolve(strict=True)
        require(path.is_relative_to(args.audit.resolve()),"Case outside evidence root")
        contract = StageContract.from_dict(case["contract"])
        result = case["result"]
        require(result["attempt"] == 1 and result["state"] == "COMPUTED" and result["exit_code"] == 0,"Case state differs")
        require(result["accounting"]["active_processes"] == 0 and result["accounting"]["sampled_peak_private_bytes"] <= audit["limits"]["memory_bytes"],"Job stop/memory differs")
        require(result["logical_work_bytes"] <= audit["limits"]["output_bytes"] and result["elapsed_seconds"] < audit["limits"]["wall_seconds"],"Job disk/time differs")
        require(load_json(path/"attempts/001-end.json") == result,"Attempt readback differs")
        start = load_json(path/"attempts/001-start.json")
        require(start["limits"] == audit["limits"] and start["dependency_signature"] == contract.signature == result["dependency_signature"],"Attempt signature/limits differ")
        actual = verify_dependencies(contract,case["bindings"],{k:Path(v) for k,v in case["roots"].items()})
        saved = load_json(path/"dependency_snapshot.json")
        require(saved["contract"] == case["contract"] and saved["bindings"] == actual,"Pinned dependencies differ")
        artifacts = path/"artifacts"
        verdict = validate_completion(load_json(artifacts/"completion.json"),contract,artifacts,max_payload_bytes=audit["limits"]["output_bytes"])
        require(verdict["record_valid"] and verdict["may_advance"] and not verdict["author_accepted"],"Completion differs or implies author acceptance")
        doc, qa = load_json(artifacts/"result.json"), load_json(artifacts/"qa.json")
        require(doc["passed"] is True and all(doc["gates"].values()) and qa["passed"] is True and not qa["errors"],"Payload/independent gates differ")
        require(doc["global_acyclicity_verified"] is False and doc["scientific_water_closure_verified"] is False,"Worker overstates scope")
        if case["mode"] == "flows":
            require(doc["sparse_indices"]["count"] == 579697 and doc["seasonal_discharge"]["rows"] == 579697,"Historical river count differs")
            require(doc["seasonal_discharge"]["invalid_rows"] == doc["seasonal_discharge"]["mean_mismatches"] == 0,"River values failed")
            require(doc["selected_payload_bytes_scanned"] == 265461704,"Flow read-set size differs")
        else:
            counts["window_edges"] = sum(len(w["edges"]) for w in doc["windows"])
            require(counts["window_edges"] == 6570 and sum(w["path_resolution_counts"]["unresolved_boundary"] for w in doc["windows"]) == 539,"Window scope differs")
            require(doc["selected_payload_bytes_scanned"] == 581681152,"Graph read-set size differs")
            require(doc["water_budget_evidence"]["missing_terms"] == ["storage"] and doc["water_budget_evidence"]["residual_derived_terms"] == ["reservoir-evap"],"Water-budget gap lost")
        counts["attempts"] += 1
        counts["completions"] += 1
    originals = ("4a3c53c649ba54c17329fc864c45b7a336f667839b5f51ce88c50079792cd1c1",
                 "e297ea1cebad695e215c22bb191e48a703fec3d5f82bb959bb9409fa3123797e")
    for digest in originals:
        path = ROOT/"v3_new_world/modeling/registry/code_store"/digest[:2]/(digest+".py")
        require(file_identity(path)["sha256"] == digest,"Historical semantic reference differs")
        counts["historical_sources"] += 1
    receipt = {"schema":"hydrology-payload-delivery-v1","written_utc":datetime.now(timezone.utc).isoformat(),"passed":not errors,
        "errors":errors,"counts":counts,"audit_report":file_identity(args.audit/"report.json"),"fixture_report":file_identity(args.fixtures),
        "checker":snapshot_source(Path(__file__),PACKAGE/"evidence/source_store"),"scientific_water_closure_verified":False,"global_acyclicity_verified":False}
    write_new_json(args.report,receipt)
    print({"passed":receipt["passed"],"errors":errors,"counts":counts})
    return 0 if receipt["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
