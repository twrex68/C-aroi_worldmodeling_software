"""One read-only kernel-dump analysis, using the maintained Windows Job adapter.

No live attach, shell command, settings change, dump copy, or dump upload.
Cache/log/wall limits are polled; memory/process/affinity limits are kernel-held.
This diagnostic tool does not certify host health or model correctness.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from world_model.windows_job import WindowsJob, ExclusiveRunLock


def identity(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return {"path": str(path), "bytes": path.stat().st_size,
            "sha256": digest.hexdigest()}


def publish(path, data):
    payload = (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    with path.open("xb") as stream:
        stream.write(payload)
        stream.flush()
        os.fsync(stream.fileno())
    if path.read_bytes() != payload:
        raise RuntimeError("Published diagnostic readback differs")


def tree_bytes(root, max_entries=10000):
    total, count = 0, 0
    pending = [root]
    while pending:
        directory = pending.pop()
        with os.scandir(directory) as entries:
            for entry in entries:
                count += 1
                if count > max_entries:
                    raise RuntimeError("Cache scan entry budget exceeded")
                info = entry.stat(follow_symlinks=False)
                if entry.is_symlink() or getattr(info, "st_file_attributes", 0) & 0x400:
                    raise RuntimeError("Cache contains a redirected/reparse entry")
                if entry.is_dir(follow_symlinks=False):
                    pending.append(Path(entry.path))
                else:
                    total += info.st_size
    return total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--debugger", type=Path, required=True)
    parser.add_argument("--dump", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--wall-seconds", type=int, default=600)
    args = parser.parse_args()
    if not 1 <= args.wall_seconds <= 600:
        parser.error("Wall budget must be 1..600 seconds")
    debugger = args.debugger.resolve(strict=True)
    dump = args.dump.resolve(strict=True)
    if debugger.name.lower() != "kd.exe" or dump.suffix.lower() != ".dmp":
        parser.error("Explicit verified kd.exe and kernel .dmp required")
    cache = args.cache.absolute()
    cache.mkdir(parents=True, exist_ok=True)
    cache = cache.resolve(strict=True)
    out = args.out_dir.absolute()
    out.mkdir(parents=True, exist_ok=False)
    log = out / "analysis.log"
    foundation = Path(__file__).resolve().parents[1] / "world_model"
    sources = [Path(__file__).resolve(), foundation / "windows_job.py",
               foundation / "contracts.py"]
    before = [identity(p) for p in [debugger, dump, *sources]]
    snapshots = out / "source_store"
    snapshots.mkdir()
    for source in sources:
        data = source.read_bytes()
        with (snapshots / (hashlib.sha256(data).hexdigest() + ".py")).open("xb") as stream:
            stream.write(data)
    cache_limit, log_limit = 2 * 1024**3, 8 * 1024**2
    start_cache = tree_bytes(cache)
    if start_cache >= cache_limit:
        raise RuntimeError("Symbol cache already reaches its budget")
    symbol_path = f"srv*{cache}*https://msdl.microsoft.com/download/symbols"
    commands = ("!analyze -v; .bugcheck; kv; lm t n; lmvm nt; !cpuinfo; "
                ".echo WORLD_MODEL_ANALYSIS_END; q")
    argv = [str(debugger), "-nosqm", "-noshell", "-sins", "-y", symbol_path,
            "-z", str(dump), "-logou", str(log), "-c", commands]
    environment = {key: value for key, value in os.environ.items()
                   if not key.upper().startswith(("_NT_", "DBG", "SYMSRV"))}
    environment.update({"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
                        "MKL_NUM_THREADS": "1"})
    record = {"schema": "bounded-kernel-dump-analysis-v1",
              "started_utc": datetime.now(timezone.utc).isoformat(),
              "identities_before": before, "argv": argv,
              "budgets": {"memory_bytes": 1024**3, "processes": 4, "cpus": 2,
                          "wall_seconds": args.wall_seconds, "cache_bytes": cache_limit,
                          "log_bytes": log_limit, "poll_seconds": 0.25},
              "cache_before_bytes": start_cache, "status": "STARTED"}
    publish(out / "started.json", record)
    start = time.monotonic()
    stop_reason, stats = None, None
    with ExclusiveRunLock(cache / "analysis.lock"):
        with WindowsJob(memory_bytes=1024**3, process_limit=4, cpu_count=2) as job:
            try:
                job.start(argv, cwd=out, environment=environment)
                while True:
                    stats = job.accounting()
                    cache_size = tree_bytes(cache)
                    log_size = log.stat().st_size if log.exists() else 0
                    elapsed = time.monotonic() - start
                    if cache_size > cache_limit:
                        stop_reason = "SYMBOL_CACHE_BUDGET"
                    elif log_size > log_limit:
                        stop_reason = "LOG_BUDGET"
                    elif elapsed > args.wall_seconds:
                        stop_reason = "WALL_BUDGET"
                    if stop_reason:
                        job.terminate()
                    if job.exit_code() is not None and stats["active_processes"] == 0:
                        break
                    if stop_reason and not job.wait_stopped(5):
                        raise RuntimeError("Owned debugger did not stop in grace period")
                    time.sleep(0.25)
                record.update(exit_code=job.exit_code(), accounting=job.accounting())
            except BaseException as error:
                job.terminate()
                job.wait_stopped(5)
                record["exception"] = {"type": type(error).__name__, "message": str(error)}
                stop_reason = "DIAGNOSTIC_ERROR"
    record["wall_seconds"] = round(time.monotonic() - start, 4)
    record["cache_after_bytes"] = tree_bytes(cache)
    record["identities_after"] = [identity(p) for p in [debugger, dump, *sources]]
    unchanged = record["identities_after"] == before
    raw = log.read_bytes() if log.exists() and log.stat().st_size <= log_limit else b""
    text = raw.decode("utf-16", errors="replace") if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else raw.decode("utf-8", errors="replace")
    # The echoed startup command also contains the token; require its own line.
    marker = any(line.strip() == "WORLD_MODEL_ANALYSIS_END" for line in text.splitlines())
    record["log_identity"] = identity(log) if log.exists() else None
    record["commands_finished"] = marker
    record["source_and_dump_unchanged"] = unchanged
    record["stop_reason"] = stop_reason
    record["status"] = ("COMMANDS_COMPLETED" if unchanged and marker and not stop_reason
                        and record.get("exit_code") == 0 else "INCOMPLETE")
    record["scope"] = "Command completion only; inspect symbol quality and stack evidence separately."
    publish(out / "result.json", record)
    print(json.dumps({key: record[key] for key in ["status", "exit_code", "wall_seconds",
                     "cache_after_bytes", "commands_finished", "stop_reason"]}))
    return 0 if record["status"] == "COMMANDS_COMPLETED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
