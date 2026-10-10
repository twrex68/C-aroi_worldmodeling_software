"""Read back complete graph evidence, exact dependencies and measured limits."""
import argparse
from datetime import datetime,timezone
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[3]
PACKAGE=ROOT/"ChatGPT/world_model"
sys.path.insert(0,str(PACKAGE.parent))
from world_model.completion import StageContract,validate_completion
from world_model.provenance import snapshot_source
from world_model.safe_io import load_json,file_identity,write_new_json,resolve_asset
from world_model.supervisor import verify_dependencies


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("job","fixtures","report"):
        p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--expected-tests",type=int,required=True)
    args=p.parse_args()
    errors=[]
    def require(value,reason):
        if not value:
            errors.append(reason)
    fixture=load_json(args.fixtures)
    require(fixture["passed"] is True and fixture["tests_run"]==args.expected_tests and args.expected_tests>0,"Fixture count/pass differs")
    require(not any(fixture[k] for k in ("failures","errors","skipped","changed_during_run","supervision_errors")),"Fixture failures/skips present")
    current=sorted(p.relative_to(PACKAGE).as_posix() for p in PACKAGE.rglob("*.py") if "source_store" not in p.parts)
    require(current==sorted(r["path"] for r in fixture["code_identity"]),"Current source set differs")
    for row in fixture["code_identity"]+fixture["input_identity"]:
        identity={k:row[k] for k in ("sha256","bytes")}
        require(file_identity(resolve_asset(PACKAGE,row["path"]))==identity and file_identity(resolve_asset(PACKAGE,row["stored"]))==identity,"Fixture file/snapshot differs")
    report=load_json(args.job/"report.json")
    require(report["passed"] is True and report["host_health_verified"] is False and report["scientific_water_closure_verified"] is False,"Job result/scope differs")
    for row in report["source_snapshots"]+report["config_snapshots"]:
        identity={k:row[k] for k in ("sha256","bytes")}
        require(file_identity(Path(row["path"]))==identity and file_identity(Path(row["stored"]))==identity,"Job source/config differs")
    contract=StageContract.from_dict(report["contract"])
    actual=verify_dependencies(contract,report["bindings"],{k:Path(v) for k,v in report["roots"].items()})
    target=args.job/"cycles"
    snapshot=load_json(target/"dependency_snapshot.json")
    require(snapshot["bindings"]==actual and snapshot["contract"]==report["contract"],"Dependency snapshot differs")
    result=report["result"]
    require(load_json(target/"attempts/001-end.json")==result and result["attempt"]==1 and result["state"]=="COMPUTED" and result["exit_code"]==0,"Attempt differs")
    start=load_json(target/"attempts/001-start.json")
    require(start["limits"]==report["limits"] and start["dependency_signature"]==contract.signature==result["dependency_signature"],"Signature/policy differs")
    require(result["accounting"]["active_processes"]==0 and result["accounting"]["sampled_peak_private_bytes"]<=report["limits"]["memory_bytes"],"Stop/memory evidence differs")
    require(result["elapsed_seconds"]<report["limits"]["wall_seconds"] and result["logical_work_bytes"]<report["limits"]["output_bytes"],"Time/disk evidence differs")
    artifacts=target/"artifacts"
    verdict=validate_completion(load_json(artifacts/"completion.json"),contract,artifacts,max_payload_bytes=report["limits"]["output_bytes"])
    require(verdict["record_valid"] and verdict["may_advance"] and not verdict["author_accepted"],"Completion differs or implies adoption")
    doc,qa=load_json(artifacts/"result.json"),load_json(artifacts/"qa.json")
    require(doc["passed"] is True and doc["global_acyclicity_verified"] is True and qa["passed"] is True,"Cycle gate differs")
    require(doc["cycles"]["total_cells"]==doc["cycles"]["visited_cells"]==44744704 and doc["cycles"]["cycle_components"]==doc["cycles"]["cyclic_nodes"]==0,"Complete traversal differs")
    require(doc["invalid_domain_edges"]==0 and doc["selected_payload_bytes_scanned"]==402702336 and doc["completed_members"]==["archive:rcv","partition:land_final"],"Complete domain/CRC scan differs")
    require(doc["cycles"]["receiver_storage_bytes"]==178978816 and doc["cycles"]["state_storage_bytes"]==44744704,"Storage accounting differs")
    require(doc["scientific_water_closure_verified"] is False and doc["terrain_adopted"] is False,"Scientific scope differs")
    receipt=dict(schema="complete-receiver-delivery-v1",written_utc=datetime.now(timezone.utc).isoformat(),passed=not errors,errors=errors,
        fixture_files=len(fixture["code_identity"]+fixture["input_identity"]),job_snapshots=len(report["source_snapshots"]+report["config_snapshots"]),
        total_cells_checked=doc["cycles"]["visited_cells"],job_report_identity=file_identity(args.job/"report.json"),fixture_identity=file_identity(args.fixtures),
        checker=snapshot_source(Path(__file__),PACKAGE/"evidence/source_store"),scientific_water_closure_verified=False)
    write_new_json(args.report,receipt)
    print(dict(passed=receipt["passed"],errors=errors,cells=receipt["total_cells_checked"]))
    return 0 if receipt["passed"] else 1


if __name__=="__main__":
    raise SystemExit(main())
