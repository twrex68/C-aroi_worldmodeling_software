"""Tiny deterministic/fault-injection worker; never a terrain or climate model."""
import argparse
import os
from pathlib import Path
import struct
import subprocess
import sys
import time
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from world_model.checkpoint import CheckpointStore, publish_bytes
from world_model.completion import canonical_bytes
from world_model.contracts import ContractError, exact_keys
from world_model.safe_io import load_json


def save(path, document):
    raw = canonical_bytes(document) + b"\n"
    if path.exists():
        if path.read_bytes() != raw:
            raise ContractError("Existing fixture artifact differs; refuse replacement")
    else:
        publish_bytes(path, raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--mode", choices=("normal", "memory", "memory-allowed", "child-memory", "disk", "tree", "child", "child-failure"), default="normal")
    parser.add_argument("--fault-phase", choices=("blob_flushed", "blob_published", "commit_flushed", "commit_published"))
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    if args.mode == "child":
        save(root / "child_ready.json", {"pid": os.getpid()})
        time.sleep(10)
        return 0
    if args.mode in {"tree", "child-failure", "child-memory"}:
        command = [sys.executable, "-B", str(Path(__file__).resolve()), "--root", str(root), "--input", str(args.input), "--mode", "child"]
        if args.mode == "child-failure":
            command = [sys.executable, "-B", "-c", "raise SystemExit(66)"]
        if args.mode == "child-memory":
            command[-1] = "memory"
        child = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                 creationflags=subprocess.CREATE_NO_WINDOW)
        if args.mode in {"child-failure", "child-memory"}:
            return child.wait(timeout=3)
        until = time.monotonic() + 3
        while not (root / "child_ready.json").exists() and time.monotonic() < until:
            time.sleep(0.01)
        if not (root / "child_ready.json").exists():
            raise RuntimeError("Fixture child did not become ready")
        save(root / "tree_ready.json", {"pid": os.getpid(), "child_pid": child.pid})
        child.wait(timeout=12)
        return 0
    if args.mode == "memory":
        try:
            allocation = bytearray(256 * 1024 * 1024)
            save(root / "worker_diagnostic.json", {"kind": "memory_limit_did_not_refuse", "allocated": len(allocation)})
            return 76
        except MemoryError:
            save(root / "worker_diagnostic.json", {"kind": "memory_refused", "requested_bytes": 256 * 1024 * 1024})
            return 75
    if args.mode == "memory-allowed":
        allocation = bytearray(64 * 1024 * 1024)
        save(root / "worker_diagnostic.json", {"kind": "memory_allowed", "allocated_bytes": len(allocation)})
        time.sleep(0.3)  # allow several independent current-memory samples
        return 0  # resources proof only; absent model artifacts must still fail completion
    if args.mode == "disk":
        for index in range(8):
            publish_bytes(root / f"disk-{index}.bin", b"d" * (128 * 1024))
            time.sleep(0.03)
        return 0
    configuration = load_json(args.input)
    exact_keys(configuration, {"chunks", "seed", "qa_passed"}, "fixture_input")
    if type(configuration["chunks"]) is not int or not 1 <= configuration["chunks"] <= 32 or type(configuration["seed"]) is not int or not 0 <= configuration["seed"] <= 1000 or type(configuration["qa_passed"]) is not bool:
        raise ContractError("Malformed fixture input")
    expected = load_json(root / "dependency_snapshot.json")["contract"]
    from world_model.completion import StageContract
    store = CheckpointStore(root / "checkpoints", StageContract.from_dict(expected).signature, max_blob_bytes=64, max_entries=32)
    records = store.recover()
    seed, total = configuration["seed"], 0
    for index, record in enumerate(records, 1):
        total += (seed + index) ** 2
        if record["state"] != {"completed_chunks": index, "total": total} or (store.root / record["blob"]["path"]).read_bytes() != struct.pack("<Q", total):
            raise ContractError("Checkpoint algorithm state/payload is inconsistent")

    def fault(phase):
        if phase == args.fault_phase:
            save(root / "fault_ready.json", {"pid": os.getpid(), "phase": phase})
            time.sleep(10)  # controller intentionally terminates this owned fixture

    for index in range(len(records) + 1, configuration["chunks"] + 1):
        total += (seed + index) ** 2
        store.commit(struct.pack("<Q", total), {"completed_chunks": index, "total": total}, on_phase=fault)
    artifacts = root / "artifacts"
    save(artifacts / "result.json", {"schema": "fixture-result-v1", "chunks": configuration["chunks"], "total": total})
    save(artifacts / "qa.json", {"schema": "fixture-qa-v1", "passed": configuration["qa_passed"]})
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception:
        # Preserve bounded raw diagnostics. Exit failure, never emit completion.
        if "--root" in sys.argv:
            directory = Path(sys.argv[sys.argv.index("--root") + 1])
            publish_bytes(directory / "worker_error.txt", traceback.format_exc().encode("utf-8")[:65536])
        raise SystemExit(65)
