"""Run the relocation-aware read-only inventory under tested Windows supervision.

Audit-only completion means declared reference bytes/headers were checked. It
does not approve a model release or assert complete recursive dependency closure.
"""
import argparse
from dataclasses import asdict
from pathlib import Path
import platform
import sys
import time

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE.parent))
from world_model.completion import StageContract
from world_model.contracts import ContractError, WorldSpec, identifier
from world_model.safe_io import file_identity, load_json
from world_model.supervisor import JobLimits, run_stage


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--cold-root", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--work-root", type=Path, required=True)
    parser.add_argument("--generation-id", required=True)
    args = parser.parse_args()
    identifier(args.generation_id, "generation_id")
    project, cold, work = args.project_root.resolve(strict=True), args.cold_root.resolve(strict=True), args.work_root.resolve()
    baseline, ledger = args.baseline.resolve(strict=True), args.ledger.resolve(strict=True)
    baseline_doc = load_json(baseline)
    world_profile = project / next(row for row in baseline_doc["assets"] if row["asset_id"] == "world.profile")["path"]
    world = WorldSpec.from_dict(load_json(world_profile))
    worker = Path(__file__).with_name("build_legacy_bindings_v1.py")
    limits = JobLimits(memory_bytes=256 * 1024 * 1024, output_bytes=16 * 1024 * 1024,
                       wall_seconds=600, process_limit=4, cpu_count=2, max_attempts=1, poll_seconds=0.1)
    roots = {"project": project, "runtime": Path(sys.executable).parent}
    bindings = {group: {} for group in ("inputs", "code", "configuration", "geometry", "controls")}
    deps = {group: {} for group in bindings}
    for group, logical, path, root_id in [("inputs", "baseline", baseline, "project"),
                                          ("inputs", "world_profile", world_profile, "project"),
                                          ("configuration", "cold_ledger", ledger, "project")]:
        bindings[group][logical] = {"root": root_id, "path": path.relative_to(roots[root_id]).as_posix()}
        deps[group][logical] = file_identity(path)["sha256"]
    sources = sorted(PACKAGE.glob("*.py")) + [worker, Path(__file__)]
    for index, source in enumerate(sources):
        key = f"source.{index}"
        bindings["code"][key] = {"root": "project", "path": source.resolve().relative_to(project).as_posix()}
        deps["code"][key] = file_identity(source)["sha256"]
    for binary in (Path(sys.executable), Path(sys.executable).with_name("python313.dll")):
        key = "runtime." + binary.name.replace(".", "-")
        bindings["code"][key] = {"root": "runtime", "path": binary.name}
        deps["code"][key] = file_identity(binary)["sha256"]
    deps.update(parameters={"limits": asdict(limits), "max_payload_bytes": 8589934592, "audit_only": True,
                            "cold_root": str(cold)}, seeds={}, environment={"python": sys.version, "platform": platform.platform()})
    contract = StageContract.from_dict({"schema": "stage-contract-v1", "_meta": "Read-only migration audit; original assets retained",
                                      "world_id": "cearoi", "release_id": "migration-audit-v1", "generation_id": args.generation_id,
                                      "stage_id": "legacy-bindings-audit", "dependencies": deps,
                                      "expected_outputs": ["bindings.json"], "expected_array_headers": {}, "required_gates": ["declared_references"]})

    def gates(artifacts):
        report = load_json(artifacts / "bindings.json")
        passed = (report["schema"] == "cearoi-legacy-bindings-v1" and report["world_id"] == "cearoi"
                  and report["plan_only"] is False and report["references_verified"] is True and report["errors"] == []
                  and len(report["terrain"]) == 12 and len(report["pass1"]) == 13
                  and report["vertical_datum"] == world.vertical_datum
                  and all(len(row["field_contracts"]) == 3
                          and row["field_contracts"][2]["vertical_datum"] == world.vertical_datum
                          for row in report["terrain"].values()))
        return {"declared_references": {"passed": passed, "evidence": "bindings.json"}}

    last_progress = time.monotonic()
    def progress():
        nonlocal last_progress
        if time.monotonic() - last_progress > 30:
            print("Read-only binding verification still running within its bounded job", flush=True)
            last_progress = time.monotonic()
        return False
    command = [sys.executable, "-B", "-X", "faulthandler", str(worker), "--project-root", str(project), "--cold-root", str(cold),
               "--baseline", str(baseline), "--ledger", str(ledger), "--max-payload-bytes", "8589934592",
               "--out", str(work / "artifacts/bindings.json")]
    result = run_stage(command, work, contract, bindings=bindings, dependency_roots=roots, limits=limits,
                       gate_reader=gates, cancel_requested=progress)
    print(result)
    completion = result.get("completion") or {}
    return 0 if completion.get("may_advance") else 1


if __name__ == "__main__":
    raise SystemExit(main())
