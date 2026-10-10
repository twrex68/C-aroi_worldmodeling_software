"""Source/metadata consistency checks for this diagnostic milestone only."""
import argparse
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    root = args.project_root.resolve(strict=True)
    package = root / "ChatGPT/world_model"
    evidence = package / "evidence"
    checks, sources = {}, []

    def data(path, maximum=2 * 1024**2):
        with path.open("rb") as stream:
            value = stream.read(maximum + 1)
        if len(value) > maximum:
            raise ValueError("Read budget exceeded")
        return value

    def json_file(path):
        return json.loads(data(path))

    def same(path, row):
        raw = data(path, 32 * 1024**2)
        if len(raw) != row["bytes"] or hashlib.sha256(raw).hexdigest() != row["sha256"]:
            raise ValueError(f"Identity differs: {path}")

    bindings = json_file(evidence / "jobs/legacy_bindings_v2/artifacts/bindings.json")
    schema = json_file(evidence / "hydrology_schema_review_v2.json")
    same(evidence / "jobs/legacy_bindings_v2/artifacts/bindings.json", schema["binding_identity"])
    same(Path(schema["tool_identity"]["path"]), schema["tool_identity"])
    if schema["full_dependency_closure"] or schema["payloads_reopened"]:
        raise ValueError("Schema scope overstated")
    for row in schema["sources"] + schema["provenance"]:
        same(Path(row["identity"]["path"]), row["identity"])
    assets = {a["asset_id"]: a for a in bindings["assets"]}
    members = 0
    for grid in schema["native"] + schema["forcing"]:
        expected = {h["member"]: h for h in assets[grid["asset_id"]]["array_headers"]}
        if len(grid["fields"]) != len(expected) or {f["member"] for f in grid["fields"]} != set(expected):
            raise ValueError("Member set differs")
        for field in grid["fields"]:
            if field["header"] != expected[field["member"]]:
                raise ValueError("Header differs from earlier verified record")
            if field["member"] == "swe_phases" and field["temporal_meaning"] != "phase_end_state":
                raise ValueError("Snow state mislabeled as flux")
            if field["member"] == "river_Q_phase_m3s" and field["axes"] != "river_phase":
                raise ValueError("Indexed river table axes differ")
            members += 1
    planet = json_file(package / "profiles/cearoi_v1.json")["planet"]
    phases = schema["phase_axis"]
    if not (phases["year_seconds"] == planet["year_s"] == 620 * 86400
            and phases["phase_seconds"] * phases["count"] == planet["year_s"]
            and phases["origin"] == "perihelion"):
        raise ValueError("Historical year/phase/profile disagreement")
    if members != schema["members_reviewed"] or members != 203:
        raise ValueError("Review coverage differs")
    checks.update(hydrology_members=members, frozen_sources=len(schema["sources"]),
                  provenance_records=len(schema["provenance"]),
                  empty_input_lists=sum(not p["recorded_inputs"] for p in schema["provenance"]))

    host = json_file(evidence / "host_diagnostics_v3.json")
    same(Path(host["script_identity"]["path"]), host["script_identity"])
    same(Path(host["script_identity"]["stored"]), host["script_identity"])
    if host["disk_errors"]["count"] != len(host["disk_errors"]["rows"]):
        raise ValueError("Disk record count differs")
    checks["host_collector_current_and_snapshot_match"] = True
    installation = json_file(evidence / "windbg_install_v1.json")
    if installation["package"] != "Microsoft.WinDbg" or installation["version"] != "1.2610.1001.0":
        raise ValueError("Approved debugger identity differs")
    for binary in installation["binaries"]:
        same(Path(binary["path"]), binary)
        if binary["status"] != "Valid" or "Microsoft Corporation" not in binary["signer"]:
            raise ValueError("Saved debugger signature identity differs")
    checks["debugger_binaries_rehashed"] = len(installation["binaries"])
    summary = json_file(evidence / "kernel_dumps_summary_v1.json")
    if summary["commands_completed"] != 5 or len(summary["rows"]) != 5:
        raise ValueError("Dump coverage differs")
    for row in summary["rows"]:
        same(Path(row["result_identity"]["path"]), row["result_identity"])
        same(Path(row["log_identity"]["path"]), row["log_identity"])
        result = json_file(Path(row["result_identity"]["path"]))
        if not (result["identities_before"] == result["identities_after"]
                and row["accounting"]["active_processes"] == 0
                and row["budgets"]["memory_bytes"] == 1024**3
                and row["cache_after_bytes"] < 2 * 1024**3
                and row["wall_seconds"] <= 600):
            raise ValueError("Dump identity/completion/budget mismatch")
        store = Path(row["result_identity"]["path"]).parent / "source_store"
        for source in row["execution_source_identities"]:
            same(store / (source["sha256"] + ".py"), source)
    checks["saved_dump_job_and_log_pairs"] = 5
    for row in json_file(evidence / "diagnostic_snapshot_paths_v1.json")["relocations"]:
        for source in row["files"]:
            target = Path(row["new"]) / source["name"]
            if hashlib.sha256(data(target)).hexdigest() != source["sha256"]:
                raise ValueError("Relabeled snapshot identity differs")
    documents = [package / n for n in ["HOST_STABILITY.md", "HYDROLOGY_SCHEMA_REVIEW.md",
                                      "SOURCE_INDEX_APPLICATION.md", "HANDOFF_HOST_SCHEMA.md"]]
    links = 0
    for document in documents:
        for target in re.findall(r"\]\(<(C:/[^>]+)>\)", document.read_text(encoding="utf-8")):
            match = re.fullmatch(r"(.*?)(?::(\d+))?", target)
            path = Path(match[1])
            if not path.is_file():
                raise ValueError("Missing diagnostic document link")
            if match[2] and not 1 <= int(match[2]) <= len(path.read_text(encoding="utf-8-sig").splitlines()):
                raise ValueError("Invalid line link")
            links += 1
    checks["new_document_links"] = links
    tools = list(Path(__file__).parent.glob("*.py")) + [root / "ChatGPT/model_update_review_20261009/tools/derive_hydrology_schema_v1.py"]
    store = evidence / "source_store/host_review"
    store.mkdir(parents=True, exist_ok=True)
    for tool in tools:
        raw = data(tool)
        ast.parse(raw.decode("utf-8"), filename=str(tool))
        digest = hashlib.sha256(raw).hexdigest()
        snapshot = store / (digest + ".py")
        if snapshot.exists():
            if data(snapshot) != raw:
                raise ValueError("Tool snapshot mismatch")
        else:
            with snapshot.open("xb") as stream:
                stream.write(raw)
        sources.append({"path": str(tool), "bytes": len(raw), "sha256": digest, "stored": str(snapshot)})
    index = root / "ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md"
    index_raw = data(index)
    report = {"schema": "host-schema-delivery-v1", "written_utc": datetime.now(timezone.utc).isoformat(),
              "passed": True, "checks": checks, "tools": sources,
              "author_source_index_identity": {"path": str(index), "bytes": len(index_raw),
                                               "sha256": hashlib.sha256(index_raw).hexdigest()},
              "scope": "Small source/metadata/log/signature-record/link consistency. No numerical tests, dump uploads, original-array rehashing, root-cause or health certificate."}
    with args.report.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    print(json.dumps({"passed": True, **checks}))


if __name__ == "__main__":
    main()
