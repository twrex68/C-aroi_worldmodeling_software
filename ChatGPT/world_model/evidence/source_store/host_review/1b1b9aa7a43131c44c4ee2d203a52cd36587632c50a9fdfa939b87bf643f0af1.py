"""Verify bounded local debugger records and extract stack evidence, no diagnosis."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re


def bounded(path, maximum):
    with path.open("rb") as stream:
        data = stream.read(maximum + 1)
    if len(data) > maximum:
        raise ValueError("Diagnostic evidence exceeds its read budget")
    return data


def identity(path, data):
    return {"path": str(path), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch-dir", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    root = args.batch_dir.resolve(strict=True)
    batch_path = root / "batch_result.json"
    batch_raw = bounded(batch_path, 64 * 1024)
    batch = json.loads(batch_raw)
    if not batch["all_commands_completed"] or len(batch["attempted"]) != 5 or len(set(batch["requested"])) != 5:
        raise ValueError("Exactly five completed explicit dumps required")
    rows = []
    for item in batch["attempted"]:
        path = Path(item["result"]).resolve(strict=True)
        if not path.is_relative_to(root):
            raise ValueError("Result escaped batch root")
        raw = bounded(path, 64 * 1024)
        result = json.loads(raw)
        if (item["exit_code"] != 0 or result["status"] != "COMMANDS_COMPLETED"
                or result["exit_code"] != 0 or result["stop_reason"] is not None
                or not result["commands_finished"] or not result["source_and_dump_unchanged"]
                or result["identities_before"] != result["identities_after"]
                or result["accounting"]["active_processes"] != 0):
            raise ValueError("Incomplete, changed or active debugger result")
        if (result["wall_seconds"] > result["budgets"]["wall_seconds"]
                or result["cache_after_bytes"] > result["budgets"]["cache_bytes"]
                or result["accounting"]["sampled_peak_private_bytes"] > result["budgets"]["memory_bytes"]):
            raise ValueError("Recorded debugger budget exceeded")
        log_path = Path(result["log_identity"]["path"]).resolve(strict=True)
        if not log_path.is_relative_to(root):
            raise ValueError("Log escaped batch root")
        log_raw = bounded(log_path, result["budgets"]["log_bytes"])
        if identity(log_path, log_raw) != result["log_identity"]:
            raise ValueError("Raw log identity differs")
        text = log_raw.decode("utf-16").replace("\r\n", "\n")
        if not any(line.strip() == "WORLD_MODEL_ANALYSIS_END" for line in text.splitlines()):
            raise ValueError("Debugger end marker missing")
        def value(name):
            match = re.search(r"^" + re.escape(name) + r":[ \t]*([^\n]+)", text, re.M)
            return match.group(1).strip() if match else None
        stack = re.search(r"^STACK_TEXT:[^\n]*\n(.*?)(?:\n\s*\n)", text, re.M | re.S)
        functions = [line.rsplit(" : ", 1)[-1].strip() for line in stack.group(1).splitlines()] if stack else []
        bugcheck = re.search(r"^Bugcheck code ([0-9A-Fa-f]+)\nArguments ([^\n]+)", text, re.M)
        kernel_symbols = re.search(r"^.*\bnt\s+\(pdb symbols\)[^\n]*", text, re.M)
        cpu = re.search(r"^CP  F/M/S[^\n]*\n([^\n]+)", text, re.M)
        session = re.search(r"^Debug session time: ([^\n]+)", text, re.M)
        if not stack or not bugcheck or not kernel_symbols or not cpu or not session:
            raise ValueError("Required stack/kernel/dump fields missing")
        rows.append({"dump_identity": result["identities_before"][1],
                     "result_identity": identity(path, raw), "log_identity": result["log_identity"],
                     "started_utc": result["started_utc"], "dump_session_time": session.group(1),
                     "bugcheck_code": "0x" + bugcheck.group(1).lstrip("0").upper(),
                     "bugcheck_arguments_raw": bugcheck.group(2),
                     "process_name": value("PROCESS_NAME"), "symbol_name": value("SYMBOL_NAME"),
                     "image_name": value("IMAGE_NAME"), "image_version": value("IMAGE_VERSION"),
                     "failure_bucket": value("FAILURE_BUCKET_ID"),
                     "bugcheck_p1": value("BUGCHECK_P1"), "bugcheck_p2": value("BUGCHECK_P2"),
                     "bugcheck_p3": value("BUGCHECK_P3"), "bugcheck_p4": value("BUGCHECK_P4"),
                     "stack_functions": functions, "kernel_pdb_record": kernel_symbols.group(0).strip(),
                     "cpuinfo_raw": cpu.group(0),
                     "warnings": sorted({line.strip() for line in text.splitlines() if
                         any(word in line for word in ["WARNING", "Unable to", "failed", "paged out"])}),
                     "wall_seconds": result["wall_seconds"], "budgets": result["budgets"],
                     "accounting": result["accounting"], "cache_after_bytes": result["cache_after_bytes"],
                     "execution_source_identities": result["identities_before"][2:]})
    own_path = Path(__file__).resolve()
    report = {"schema": "five-kernel-dumps-summary-v1",
              "written_utc": datetime.now(timezone.utc).isoformat(),
              "batch_identity": identity(batch_path, batch_raw),
              "summary_tool_identity": identity(own_path, bounded(own_path, 128 * 1024)),
              "commands_completed": 5, "rows": rows,
              "totals": {"analysis_wall_seconds": round(sum(r["wall_seconds"] for r in rows), 4),
                         "cache_bytes": max(r["cache_after_bytes"] for r in rows),
                         "max_sampled_private_bytes": max(r["accounting"]["sampled_peak_private_bytes"] for r in rows),
                         "max_reported_peak_job_memory_bytes": max(r["accounting"]["reported_peak_job_memory_bytes"] for r in rows)},
              "scope": "Verified saved job/log evidence and extracted stacks; not root-cause or host-health certification. Original dumps remain local and unchanged per elevated before/after hashes."}
    payload = (json.dumps(report, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    with args.report.open("xb") as stream:
        stream.write(payload)
        stream.flush()
        os.fsync(stream.fileno())
    if args.report.read_bytes() != payload:
        raise ValueError("Summary readback differs")
    print(json.dumps({"commands_completed": 5, **report["totals"]}))


if __name__ == "__main__":
    main()
