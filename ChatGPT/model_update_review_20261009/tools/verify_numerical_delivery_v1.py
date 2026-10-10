"""Read back exact numerical-pilot dependencies, journals, gates and equality."""
import argparse
import base64
from datetime import datetime,timezone
import hashlib
from pathlib import Path
import sys

PACKAGE = Path(__file__).resolve().parents[2]/"world_model"
sys.path.insert(0,str(PACKAGE.parent))
from world_model.checkpoint import CheckpointStore
from world_model.completion import StageContract,validate_completion
from world_model.provenance import snapshot_source
from world_model.safe_io import file_identity,load_json,resolve_asset,write_new_json
from world_model.supervisor import verify_dependencies


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("project-root","fixtures","pilot","registration-profile","report"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--expected-tests",type=int,required=True)
    args = p.parse_args()
    errors = []
    counts = {"fixture_files":0,"registration_originals":0,"job_attempts":0,"successful_completions":0,"bit_exact_restarts":0,"checkpoint_commits":0,"packed_fixture_files":0}
    def require(value,reason):
        if not value:
            errors.append(reason)
    tests = load_json(args.fixtures)
    require(tests["passed"] is True and tests["tests_run"] == args.expected_tests and args.expected_tests > 0,"Fixture result/count differs")
    require(not any(tests[k] for k in ("errors","failures","skipped","changed_during_run","supervision_errors")),"Fixture errors/skips present")
    require(tests["exit_code"] == 0 and tests["process_tree_stopped"] is True and tests["accounting"]["active_processes"] == 0,"Fixture worker stop differs")
    for row in tests["code_identity"]+tests["input_identity"]:
        identity = {k:row[k] for k in ("sha256","bytes")}
        require(file_identity(resolve_asset(PACKAGE,row["path"])) == identity and file_identity(resolve_asset(PACKAGE,row["stored"])) == identity,"Fixture source/profile or snapshot differs: "+row["path"])
        counts["fixture_files"] += 1
    project = args.project_root.resolve(strict=True)
    profile = load_json(args.registration_profile)
    for row in profile["inputs"]:
        require(file_identity(resolve_asset(project,row["path"])) == {k:row[k] for k in ("sha256","bytes")},"Pinned registration original differs: "+row["path"])
        counts["registration_originals"] += 1
    pilot = load_json(args.pilot/"report.json")
    packed_path = args.pilot/"binary_fixture_bytes.json"
    packed = load_json(packed_path,max_bytes=65536)
    require(packed["schema"] == "small-binary-fixture-pack-v1" and len(packed["files"]) == 35,"Packed fixture schema/count differs")
    require(len({row["path"] for row in packed["files"]}) == len(packed["files"]),"Duplicate packed fixture paths")
    total_packed_bytes = 0
    for row in packed["files"]:
        require(type(row["bytes"]) is int and 0 <= row["bytes"] <= 4096,"Packed fixture exceeds small-file budget")
        if len(row["base64"]) > 5500:
            raise ValueError("Encoded fixture exceeds decoding budget")
        raw = base64.b64decode(row["base64"],validate=True)
        total_packed_bytes += len(raw)
        require(len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"],"Packed fixture bytes differ")
        original = resolve_asset(args.pilot,row["path"])
        require(file_identity(original) == {k:row[k] for k in ("bytes","sha256")} and original.read_bytes() == raw,"Local fixture differs from packed bytes")
        counts["packed_fixture_files"] += 1
    require(total_packed_bytes == packed["total_bytes"] == 2002,"Packed fixture total differs")
    require(pilot["passed"] is True and not pilot["errors"] and len(pilot["cases"]) == 10,"Pilot result/count differs")
    require(pilot["reboot_verified"] is False and pilot["host_health_verified"] is False,"Pilot scope overclaims")
    for row in pilot["source_snapshots"]+[pilot["policy_snapshot"]]:
        expected = {k:row[k] for k in ("sha256","bytes")}
        require(file_identity(Path(row["path"])) == expected and file_identity(Path(row["stored"])) == expected,"Pilot source/policy or snapshot differs")
    worlds = {row["world"]:row for row in pilot["worlds"]}
    require(len(worlds) == 2 and len({row["phases"] for row in worlds.values()}) == 2 and len({row["year_s"] for row in worlds.values()}) == 2,"Two-profile period/phase proof differs")
    visited = set()
    for case in pilot["cases"]:
        path = Path(case["root"]).resolve(strict=True)
        require(path.is_relative_to(args.pilot.resolve()),"Pilot case outside declared evidence root")
        world = worlds[case["world"]]
        contract = StageContract.from_dict(world["contract"])
        result = case["result"]
        start = load_json(path/"attempts"/f"{result['attempt']:03}-start.json")
        end_path = path/"attempts"/f"{result['attempt']:03}-end.json"
        require(load_json(end_path) == result,"Case/end record differs")
        require(start["dependency_signature"] == result["dependency_signature"] == contract.signature,"Attempt signature differs")
        require(start["limits"] == pilot["limits"],"Attempt limits differ")
        require(result["accounting"]["active_processes"] == 0,"Owned job still active in evidence")
        require(result["accounting"]["sampled_peak_private_bytes"] <= pilot["limits"]["memory_bytes"],"Sampled memory over limit")
        snapshot = load_json(path/"dependency_snapshot.json")
        actual = verify_dependencies(contract,world["bindings"],{k:Path(v) for k,v in world["roots"].items()})
        require(snapshot["contract"] == world["contract"] and snapshot["bindings"] == actual,"Job dependency readback differs")
        counts["job_attempts"] += 1
        if case["fault"]:
            require(result["state"] == "CANCELLED" and result["completion"] is None,"Controlled interruption state differs")
            require(load_json(path/"fault_ready.json")["phase"] == case["fault"],"Publication-boundary witness differs")
        else:
            require(result["state"] == "COMPUTED" and result["exit_code"] == 0,"Numerical run did not succeed")
            artifacts = path/"artifacts"
            verdict = validate_completion(load_json(artifacts/"completion.json"),contract,artifacts,max_payload_bytes=pilot["limits"]["output_bytes"])
            require(verdict["record_valid"] and verdict["may_advance"] and verdict["author_accepted"] is False,"Numerical completion invalid or implies author adoption")
            qa = load_json(artifacts/"qa.json")
            require(qa["passed"] is True and qa["physics_validated"] is False,"Independent gate or scope differs")
            for name,identity in world["reference_outputs"].items():
                require(file_identity(artifacts/name) == identity,"Numerical output differs from uninterrupted reference")
            counts["successful_completions"] += 1
            if case.get("bit_exact"):
                recovery = load_json(path/"worker_recovery.json")
                require(recovery["recovered_phases"] == case["verified_predecessor_phases"],"Verified checkpoint prefix differs")
                counts["bit_exact_restarts"] += 1
        if path not in visited:
            journal = CheckpointStore(path/"checkpoints",contract.signature,max_blob_bytes=32,max_entries=world["phases"]).recover()
            require(len(journal) == world["phases"],"Final numerical checkpoint journal incomplete")
            counts["checkpoint_commits"] += len(journal)
            visited.add(path)
    require(counts["successful_completions"] == 6 and counts["bit_exact_restarts"] == 4,"Numerical recovery coverage differs")
    tool = snapshot_source(Path(__file__),PACKAGE/"evidence/source_store")
    write_new_json(args.report,{"schema":"numerical-delivery-verification-v1","written_utc":datetime.now(timezone.utc).isoformat(),"passed":not errors,
        "errors":errors,**counts,"fixtures":file_identity(args.fixtures),"pilot":file_identity(args.pilot/"report.json"),"registration_profile":file_identity(args.registration_profile),
        "packed_bytes_identity":file_identity(packed_path),"tool":tool,"scope":"Readback/dependency/journal/equality and packed-byte proof for small synthetic discharge operator; not full model, host health or reboot"})
    print({"passed":not errors,"errors":errors,**counts})
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
