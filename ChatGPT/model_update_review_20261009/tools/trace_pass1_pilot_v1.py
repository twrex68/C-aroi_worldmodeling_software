"""Read-only Cëaroi pilot trace and generic sparse-field binding under supervision.

Project-specific selection stays in this adapter. No historical source executes,
no array payload is loaded, and the result never claims recursive closure.
"""
import argparse
import ast
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
import sys
import traceback

PACKAGE = Path(__file__).resolve().parents[2] / "world_model"
sys.path.insert(0, str(PACKAGE.parent))
from world_model.completion import StageContract
from world_model.contracts import ArrayHeader, ContractError, GridSpec, WorldSpec
from world_model.fields import AxisSpec, CellIndexSpec, PhaseAxis, TemporalSpec, TensorFieldSpec
from world_model.provenance import snapshot_source
from world_model.safe_io import file_identity, load_json, resolve_asset, write_new_json
from world_model.supervisor import JobLimits, run_stage
from world_model.windows_job import ExclusiveRunLock

RF = "v3_new_world/modeling/intermediates/rf1/"
PILOT = "l8_routing_20260923_v8_r1_kal_ushar"


def locate(original, roots, ledger):
    live = roots["project"] / original
    if live.is_file():
        return "project", original, None
    matches = []
    for old_path, item in ledger["entries"].items():
        if item.get("status") != "moved":
            continue
        try:
            remainder = Path(original).relative_to(Path(old_path).relative_to(roots["project"])).as_posix()
        except ValueError:
            continue
        dest = Path(item["dst"]).resolve(strict=True)
        if not dest.is_relative_to(roots["rf1_cold"]):
            raise ContractError("Ledger destination outside explicit cold root")
        relative = dest.relative_to(roots["rf1_cold"]).as_posix()
        if remainder != ".":
            relative += "/" + remainder
        key = Path(original).name if remainder == "." else remainder
        matches.append((relative, item["sha256"].get(key)))
    if len(matches) != 1 or matches[0][1] is None:
        raise ContractError(f"No unique hash-authorized exact relocation: {original}")
    return "rf1_cold", *matches[0]


def immediate_paths(prov):
    report = prov["producer_report"]["kal_ushar_l8_report.json"]
    result = [("terrain", report["inputs"]["heights"]), ("drainage_graph", report["inputs"]["graph"]),
              ("partition", RF + report["inputs"]["partition"]),
              ("lake_levels", RF + "final_rechecks_20260921_v1.json"),
              ("registration", RF + "c1/refit_drymatched_20260918/kal_ushar/candidate_transform.json"),
              ("climate_freeze", prov["freeze"]["path"])]
    result += [(name, report["inputs"][name]["path"]) for name in ("air2d", "precip")]
    return [(role, path.replace("\\", "/")) for role, path in result]


def audit(args):
    roots = {"project": args.project_root.resolve(strict=True), "rf1_cold": args.cold_root.resolve(strict=True)}
    bindings, review, ledger = load_json(args.bindings), load_json(args.review), load_json(args.ledger)
    if file_identity(args.bindings) != {k: review["binding_identity"][k] for k in ("sha256", "bytes")}:
        raise ContractError("Schema review is not bound to supplied historical audit")
    if not bindings["references_verified"] or bindings["errors"] or bindings["world_id"] != "cearoi":
        raise ContractError("Expected successful Cëaroi baseline binding")
    assets = {a["asset_id"]: a for a in bindings["assets"]}
    profile = WorldSpec.from_dict(load_json(args.world))
    if profile.world_id != "cearoi":
        raise ContractError("Cëaroi-only trace adapter cannot select another world")

    def path_for(asset):
        return resolve_asset(roots[asset["root"]], asset["path"])

    rows = []
    total = 0

    def record(original, *, expected=None, role):
        nonlocal total
        root, rel, ledger_hash = locate(original, roots, ledger)
        path = resolve_asset(roots[root], rel)
        size = path.stat().st_size
        total += size
        if total > 1024 ** 3:
            raise ContractError("Pilot trace exceeds 1 GiB cumulative streaming budget")
        identity = file_identity(path)
        if (expected and any(identity[k] != expected[k] for k in ("sha256", "bytes") if k in expected)) or (
                ledger_hash is not None and identity["sha256"] != ledger_hash):
            raise ContractError(f"Pilot input identity differs: {original}")
        rows.append({"role": role, "original_path": original, "root": root, "path": rel, **identity,
                     "original_input_hash_recorded": expected is not None, "ledger_hash_checked": ledger_hash is not None})
        return path

    selected = bindings["pass1"][PILOT]
    prov_asset = assets[selected["provenance"]]
    prov_path = path_for(prov_asset)
    if file_identity(prov_path) != {k: prov_asset[k] for k in ("sha256", "bytes")}:
        raise ContractError("Pilot provenance changed")
    prov = load_json(prov_path)
    source_rows = []
    for aid in selected["recorded_code"]:
        a = assets[aid]
        path = path_for(a)
        identity = file_identity(path)
        if identity != {k: a[k] for k in ("sha256", "bytes")}:
            raise ContractError("Preserved pilot source changed")
        tree = ast.parse(path.read_text(encoding="utf-8-sig"))
        imports = [ast.unparse(n) for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))]
        source_rows.append({"asset_id": aid, "original_path": a["original_path"], **identity, "imports": imports})
    producer = prov["code"]["producer"]
    if producer["sha256"] != "4a3c53c649ba54c17329fc864c45b7a336f667839b5f51ce88c50079792cd1c1":
        raise ContractError("This trace requires the reviewed v8 producer, not a replacement")
    reports = prov["producer_report"]
    report = reports["kal_ushar_l8_report.json"]
    for key, value in immediate_paths(prov)[:5]:
        record(value, role=key)
    freeze_path = record(prov["freeze"]["path"], expected=prov["freeze"], role="climate_freeze")
    freeze = load_json(freeze_path)
    for name in ("air2d", "precip"):
        entries = [e for e in freeze["entries"] if e["name"] == name]
        if len(entries) != 1:
            raise ContractError("Ambiguous frozen climate entry")
        entry, declared = entries[0], report["inputs"][name]
        if any(entry[k] != declared[k] for k in ("path", "sha256", "bytes")) or declared["freeze_sha256"] != prov["freeze"]["sha256"]:
            raise ContractError("Producer report and exact freeze disagree")
        record(entry["path"], expected=entry, role=name)
    phase_doc = review["phase_axis"]
    phase = PhaseAxis("pass1-season", "cearoi", phase_doc["year_seconds"],
                      tuple(phase_doc["year_seconds"] * k / phase_doc["count"] for k in range(phase_doc["count"] + 1)),
                      phase_doc["origin"], "Frozen hydro_v2 and historical schema review v2")
    phase.validate_world(profile)
    typed = []
    for native in review["native"]:
        by_member = {f["member"]: f for f in native["fields"]}
        ih, qh = (ArrayHeader.from_dict(by_member[n]["header"]) for n in ("river_idx", "river_Q_phase_m3s"))
        grid = GridSpec("pass1." + native["generation"], "cearoi", tuple(native["grid_shape"]),
                        "legacy_native_pending_adapter", "historical-registration-pending", "center")
        index = CellIndexSpec(native["asset_id"] + ".river_idx", grid.grid_id, ih.shape[0], ih.dtype, "C")
        field = TensorFieldSpec(native["asset_id"] + ".river_q", "cearoi", grid.grid_id, "discharge", "m3/s", None, None,
                                qh.dtype, False, "indexed_grid", (AxisSpec("river", "entity", ih.shape[0]),
                                AxisSpec("phase", "phase", phase.count)), TemporalSpec("interval_mean", phase.axis_id), index.index_asset_id)
        index.validate_header(ih)
        field.validate_header(qh)
        field.validate_bindings(grid, phase=phase, index=index)
        typed.append({"generation": native["generation"], "array_asset_id": native["asset_id"],
                      "grid": asdict(grid), "index": asdict(index), "field": asdict(field),
                      "payload_validity_verified": False, "registration_verified": False})
    out = {"schema": "pass1-pilot-trace-v1", "written_utc": datetime.now(timezone.utc).isoformat(),
        "passed": len(rows) == 8 and len(source_rows) == 8 and len(typed) == 11,
        "pilot": PILOT, "inputs": rows, "sources": source_rows, "streamed_bytes": total,
        "phase_axis": asdict(phase), "indexed_fields": typed,
        "binding_identity": file_identity(args.bindings), "review_identity": file_identity(args.review),
        "provenance_identity": file_identity(prov_path), "tool_identity": file_identity(Path(__file__)),
        "warnings": ["Producer report says cearoi_route_v1; exact frozen producer imports cearoi_route_v2. Preserve both; use source identity.",
                     "Five immediate inputs lack original input hashes in this provenance; current bytes/relocation are not proof of run-time bytes."],
        "full_dependency_closure": False, "payloads_loaded": False,
        "remaining": ["Other native producers, world-island and forcing input reads",
                      "Upstream terrain/climate producer data/source/environment closure",
                      "Exact numerical kernels, masks, indices, conservation, coordinates and restart equality"]}
    write_new_json(args.job_root / "artifacts/trace.json", out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("project-root", "cold-root", "bindings", "review", "ledger", "world", "policy", "job-root"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    if args.worker:
        try:
            audit(args)
        except Exception:
            write_new_json(args.job_root / "worker_error.json", {"schema": "trace-worker-error-v1", "error": traceback.format_exc()[:131072]})
            return 1
        return 0
    project = args.project_root.resolve(strict=True)
    roots = {"project": project, "runtime": Path(sys.executable).parent,
             "rf1_cold": args.cold_root.resolve(strict=True)}
    supplied = {g: {} for g in ("inputs", "code", "configuration", "geometry", "controls")}
    dependencies = {g: {} for g in supplied}
    paths = [("inputs", "bindings", args.bindings), ("inputs", "review", args.review),
             ("inputs", "ledger", args.ledger), ("configuration", "world", args.world),
             ("configuration", "policy", args.policy)]
    paths += [("code", "core." + p.stem, p) for p in sorted(PACKAGE.glob("*.py"))]
    paths += [("code", "trace-adapter", Path(__file__))]
    for group, name, path in paths:
        path = path.resolve(strict=True)
        supplied[group][name] = {"root": "project", "path": path.relative_to(project).as_posix()}
        dependencies[group][name] = file_identity(path)["sha256"]
        if group == "code":
            snapshot_source(path, PACKAGE / "evidence/source_store")
    for path in (Path(sys.executable), Path(sys.executable).with_name("python313.dll")):
        name = path.name.replace(".", "-")
        supplied["code"][name] = {"root": "runtime", "path": path.name}
        dependencies["code"][name] = file_identity(path)["sha256"]
    # Declare the audit's actual immediate reads before launch, including cold files.
    # This closes this small audit's file set; upstream model closure remains open.
    baseline = load_json(args.bindings)
    assets = {a["asset_id"]: a for a in baseline["assets"]}
    selected = baseline["pass1"][PILOT]
    historical = [assets[aid] for aid in [selected["provenance"], *selected["recorded_code"]]]
    for index, asset in enumerate(historical):
        name = f"historical.{index}"
        group = "inputs" if index == 0 else "code"
        supplied[group][name] = {"root": asset["root"], "path": asset["path"]}
        dependencies[group][name] = asset["sha256"]
    prov = load_json(resolve_asset(roots[historical[0]["root"]], historical[0]["path"]))
    ledger = load_json(args.ledger)
    for role, original in immediate_paths(prov):
        root, rel, ledger_hash = locate(original, roots, ledger)
        identity = file_identity(resolve_asset(roots[root], rel))
        if ledger_hash is not None and identity["sha256"] != ledger_hash:
            raise ContractError("Pilot relocation identity changed")
        supplied["inputs"]["pilot." + role] = {"root": root, "path": rel}
        dependencies["inputs"]["pilot." + role] = identity["sha256"]
    dependencies.update(parameters={"pilot": PILOT, "project_root": str(project), "cold_root": str(args.cold_root.resolve(strict=True))},
                        seeds={}, environment={"python": sys.version, "os": "Windows", "worker": "standard library, AST only"})
    contract = StageContract.from_dict({"schema": "stage-contract-v1", "_meta": "Read-only source/input trace; recursive model closure remains false",
        "world_id": "cearoi", "release_id": "foundation-v3", "generation_id": args.job_root.name,
        "stage_id": "pass1-pilot-trace", "dependencies": dependencies, "expected_outputs": ["trace.json"],
        "expected_array_headers": {}, "required_gates": ["trace_structure"]})

    def gates(artifacts):
        r = load_json(artifacts / "trace.json")
        passed = r["passed"] is True and len(r["inputs"]) == 8 and len(r["sources"]) == 8 and len(r["indexed_fields"]) == 11
        return {"trace_structure": {"passed": passed, "evidence": "trace.json"}}

    policy = load_json(args.policy)
    if policy["schema"] != "bounded-host-policy-v1" or policy["automatic_retry"] is not False or policy["serial_jobs"] is not True:
        raise ContractError("Expected author-approved bounded/no-retry policy")
    argv = [sys.executable, "-B", str(Path(__file__).resolve())]
    for name in ("project-root", "cold-root", "bindings", "review", "ledger", "world", "policy", "job-root"):
        argv += ["--" + name, str(getattr(args, name.replace("-", "_")).resolve())]
    argv.append("--worker")
    result = run_stage(argv, args.job_root, contract, bindings=supplied, dependency_roots=roots,
                       limits=JobLimits(**policy["limits"]), gate_reader=gates)
    may_advance = (result.get("completion") or {}).get("may_advance", False)
    print({"state": result["state"], "may_advance": may_advance})
    return 0 if may_advance else 1


if __name__ == "__main__":
    if "--worker" in sys.argv:
        raise SystemExit(main())
    with ExclusiveRunLock(PACKAGE / "evidence/host_serial.lock"):
        raise SystemExit(main())
