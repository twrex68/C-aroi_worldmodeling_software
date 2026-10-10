"""Immutable, signed checkpoint journal for trusted chunked workers.

Committed records form a contiguous hash chain. Orphan blobs/temporary files
are never accepted as checkpoints. Corruption refuses recovery without deleting
evidence. Callers own the algorithm/state schema and dependency discovery.
"""
from pathlib import Path
import os
import re
import tempfile

from .completion import canonical_bytes
from .contracts import ContractError, exact_keys, positive_int
from .safe_io import file_identity, load_json, resolve_asset


def publish_bytes(path: Path, raw: bytes, *, on_phase=None, label="record"):
    """Exclusive same-directory publication with fsync; no replacement fallback."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".uncommitted-", suffix=".tmp", dir=path.parent)
    temp = Path(name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        if on_phase:
            on_phase(label + "_flushed")
        os.link(temp, path)
        if on_phase:
            on_phase(label + "_published")
        if path.read_bytes() != raw:
            raise ContractError("Published checkpoint bytes failed readback")
    finally:
        temp.unlink(missing_ok=True)  # only this call's small unpublished temporary


class CheckpointStore:
    def __init__(self, root: Path, signature: str, *, max_blob_bytes: int, max_entries: int = 256):
        if not isinstance(signature, str) or not re.fullmatch(r"[0-9a-f]{64}", signature):
            raise ContractError("Checkpoint requires an exact dependency signature")
        positive_int(max_blob_bytes, "max_blob_bytes")
        positive_int(max_entries, "max_entries")
        if max_entries > 999999:
            raise ContractError("Checkpoint journal supports at most 999999 entries")
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.root = self.root.resolve(strict=True)
        self.signature, self.max_blob_bytes, self.max_entries = signature, max_blob_bytes, max_entries

    def recover(self) -> list[dict]:
        files = sorted(self.root.glob("commit-*.json"))
        if len(files) > self.max_entries:
            raise ContractError("Checkpoint journal exceeds configured entry limit")
        records, previous = [], None
        for index, path in enumerate(files, 1):
            if path.name != f"commit-{index:06}.json":
                raise ContractError("Checkpoint journal has a gap or invalid filename")
            path = resolve_asset(self.root, path.name)
            record = load_json(path, max_bytes=1024 * 1024)
            exact_keys(record, {"schema", "_meta", "sequence", "signature", "previous", "blob", "state"}, "checkpoint")
            if (record["schema"] != "checkpoint-commit-v1" or record["_meta"] != "Immutable worker checkpoint"
                    or type(record["sequence"]) is not int or record["sequence"] != index
                    or record["signature"] != self.signature or record["previous"] != previous):
                raise ContractError("Checkpoint schema, dependency signature or chain differs")
            exact_keys(record["blob"], {"path", "sha256", "bytes"}, "checkpoint.blob")
            blob = record["blob"]
            if (not isinstance(blob["sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", blob["sha256"])
                    or type(blob["bytes"]) is not int or not 0 <= blob["bytes"] <= self.max_blob_bytes
                    or blob["path"] != f"blobs/{blob['sha256']}.bin" or not isinstance(record["state"], dict)):
                raise ContractError("Invalid checkpoint blob identity/size/state")
            if file_identity(resolve_asset(self.root, blob["path"])) != {"sha256": blob["sha256"], "bytes": blob["bytes"]}:
                raise ContractError("Checkpoint blob changed or is corrupt")
            previous = file_identity(path)["sha256"]
            records.append(record)
        return records

    def commit(self, raw: bytes, state: dict, *, on_phase=None) -> dict:
        import hashlib
        if not isinstance(raw, bytes) or len(raw) > self.max_blob_bytes or not isinstance(state, dict):
            raise ContractError("Checkpoint requires bounded bytes and an explicit state object")
        records = self.recover()
        sequence = len(records) + 1
        if sequence > self.max_entries:
            raise ContractError("Checkpoint entry budget exhausted")
        digest = hashlib.sha256(raw).hexdigest()
        record = {"schema": "checkpoint-commit-v1", "_meta": "Immutable worker checkpoint", "sequence": sequence,
                  "signature": self.signature, "previous": file_identity(self.root / f"commit-{sequence-1:06}.json")["sha256"] if records else None,
                  "blob": {"path": f"blobs/{digest}.bin", "sha256": digest, "bytes": len(raw)}, "state": state}
        encoded = canonical_bytes(record) + b"\n"
        if len(encoded) > 1024 * 1024:
            raise ContractError("Checkpoint state exceeds metadata limit")
        blob_path = self.root / record["blob"]["path"]
        if not blob_path.parent.resolve().is_relative_to(self.root):
            raise ContractError("Checkpoint blob directory escapes the supplied root")
        if blob_path.exists():
            if file_identity(resolve_asset(self.root, record["blob"]["path"])) != {"sha256": digest, "bytes": len(raw)}:
                raise ContractError("Existing content-addressed blob is corrupt; refuse replacement")
        else:
            publish_bytes(blob_path, raw, on_phase=on_phase, label="blob")
        publish_bytes(self.root / f"commit-{sequence:06}.json", encoded, on_phase=on_phase, label="commit")
        if self.recover()[-1] != record:
            raise ContractError("Checkpoint journal failed readback")
        return record
