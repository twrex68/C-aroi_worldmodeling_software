"""Verify saved bounded portable fixtures and the final immediate-read trace."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import sys

PACKAGE = Path(__file__).resolve().parents[2] / "world_model"
sys.path.insert(0, str(PACKAGE.parent))
from world_model.completion import StageContract, validate_completion
from world_model.contracts import ArrayHeader, GridSpec, WorldSpec
from world_model.fields import CellIndexSpec, PhaseAxis, TensorFieldSpec
from world_model.provenance import snapshot_source
from world_model.safe_io import file_identity, load_json, resolve_asset, write_new_json
from world_model.supervisor import verify_dependencies


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("project-root", "cold-root", "world", "fixtures", "trace-job", "report"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--expected-tests", type=int, required=True)
    args = p.parse_args()
    errors, counts = [], {"fixture_snapshots": 0, "declared_trace_files": 0, "indexed_field_pairs": 0}

    def require(ok, reason):
        if not ok:
            errors.append(reason)

    fixtures = load_json(args.fixtures)
    require(args.expected_tests > 0 and fixtures["passed"] is True and fixtures["tests_run"] == args.expected_tests and not any(fixtures[k] for k in (
        "failures", "errors", "skipped", "changed_during_run", "supervision_errors")), "Ordinary fixtures did not pass")
    require(fixtures["exit_code"] == 0 and fixtures["process_tree_stopped"] is True and
            fixtures["accounting"]["active_processes"] == 0, "Fixture process ownership differs")
    for row in fixtures["code_identity"] + fixtures["input_identity"]:
        expected = {k: row[k] for k in ("sha256", "bytes")}
        require(file_identity(resolve_asset(PACKAGE, row["path"])) == expected, "Changed current source/profile: " + row["path"])
        require(file_identity(resolve_asset(PACKAGE, row["stored"])) == expected, "Changed saved source/profile: " + row["stored"])
        counts["fixture_snapshots"] += 1
    for row in (fixtures["runner_identity"], fixtures["policy_identity"]):
        expected = {k: row[k] for k in ("sha256", "bytes")}
        require(file_identity(Path(row["path"])) == expected and file_identity(Path(row["stored"])) == expected,
                "Fixture launcher/policy or snapshot changed")
    worker = fixtures["worker_report"]
    require(file_identity(Path(worker["path"])) == {k: worker[k] for k in ("sha256", "bytes")}, "Worker report changed")
    job = args.trace_job.resolve(strict=True)
    snapshot = load_json(job / "dependency_snapshot.json")
    contract = StageContract.from_dict(snapshot["contract"])
    start, end = load_json(job / "attempts/001-start.json"), load_json(job / "attempts/001-end.json")
    roots = {"project": args.project_root.resolve(strict=True), "rf1_cold": args.cold_root.resolve(strict=True),
             "runtime": Path(start["argv"][0]).parent}
    supplied = {g: {} for g in ("inputs", "code", "configuration", "geometry", "controls")}
    for row in snapshot["bindings"]:
        supplied[row["group"]][row["id"]] = {"root": row["root"], "path": row["path"]}
    actual = verify_dependencies(contract, supplied, roots)
    require(actual == snapshot["bindings"], "Trace declared file bindings changed")
    counts["declared_trace_files"] = len(actual)
    required = {"pilot." + role for role in ("terrain", "drainage_graph", "partition", "lake_levels", "registration",
                                             "climate_freeze", "air2d", "precip")}
    require(required <= set(contract.as_dict()["dependencies"]["inputs"]), "Trace omits an immediate input from signature")
    completion = load_json(job / "artifacts/completion.json")
    verdict = validate_completion(completion, contract, job / "artifacts", max_payload_bytes=8 * 1024 ** 2)
    require(verdict["record_valid"] and verdict["may_advance"] and verdict["author_accepted"] is False,
            "Trace completion invalid or implies adoption")
    require(end["state"] == "COMPUTED" and end["exit_code"] == 0 and end["accounting"]["active_processes"] == 0,
            "Trace did not finish with stopped owned job")
    trace = load_json(job / "artifacts/trace.json")
    require(trace["full_dependency_closure"] is False and trace["payloads_loaded"] is False, "Trace scope changed")
    require(len(trace["inputs"]) == 8 and len(trace["sources"]) == 8 and len(trace["indexed_fields"]) == 11, "Trace counts differ")
    world = WorldSpec.from_dict(load_json(args.world))
    phase = PhaseAxis(**{**trace["phase_axis"], "edges_s": tuple(trace["phase_axis"]["edges_s"])})
    phase.validate_world(world)
    review_path = resolve_asset(roots["project"], supplied["inputs"]["review"]["path"])
    review = load_json(review_path)
    original = {n["generation"]: n for n in review["native"]}
    for row in trace["indexed_fields"]:
        native = original[row["generation"]]
        require(row["array_asset_id"] == native["asset_id"] and row["payload_validity_verified"] is False and
                row["registration_verified"] is False, "Indexed field selection or acceptance changed")
        grid = GridSpec(**{**row["grid"], "shape": tuple(row["grid"]["shape"])})
        index = CellIndexSpec.from_dict(row["index"])
        field = TensorFieldSpec.from_dict({"schema": "tensor-field-v1", "_meta": "Saved trace", **row["field"]})
        headers = {f["member"]: ArrayHeader.from_dict(f["header"]) for f in native["fields"]}
        index.validate_header(headers["river_idx"])
        field.validate_header(headers["river_Q_phase_m3s"])
        field.validate_bindings(grid, phase=phase, index=index)
        require(list(grid.shape) == native["grid_shape"] and field.quantity == "discharge" and field.units == "m3/s"
                and field.temporal.meaning == "interval_mean", "Indexed field semantic mismatch")
        counts["indexed_field_pairs"] += 1
    evidence = roots["project"] / "ChatGPT/model_update_review_20261009/evidence"
    register = load_json(evidence / "audit_handoff_register.json")
    facts = load_json(evidence / "checked_facts.json")
    for row in register:
        require(file_identity(resolve_asset(roots["project"], row["path"]))["sha256"] == row["sha256"],
                "Inherited audit/handoff changed: " + row["path"])
    for name, row in facts["source_hashes"].items():
        require(file_identity(resolve_asset(roots["project"], row["path"]))["sha256"] == row["sha256"],
                "Inherited source changed: " + name)
    counts.update(original_audit_paths=len(register), original_audit_distinct_hashes=len({r["sha256"] for r in register}),
                  original_model_sources=len(facts["source_hashes"]))
    source = snapshot_source(Path(__file__), PACKAGE / "evidence/source_store")
    report = {"schema": "portable-delivery-v1", "written_utc": datetime.now(timezone.utc).isoformat(),
        "passed": not errors, "errors": errors, **counts, "fixture_identity": file_identity(args.fixtures),
        "trace_identity": file_identity(job / "artifacts/trace.json"), "tool_identity": source,
        "completion_verdict": verdict, "scope": "Exact saved/current file and typed-header checks; no physical model, upstream closure or reboot approval"}
    write_new_json(args.report, report)
    print({"passed": report["passed"], "errors": errors, **counts})
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
