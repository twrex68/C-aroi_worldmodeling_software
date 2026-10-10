"""Small content-addressed source snapshots for foundation checks.

Numerical generation provenance still uses R73's established wrapper. These
snapshots preserve the exact source of bounded fixtures between Git commits.
"""
from pathlib import Path

from .contracts import ContractError
from .safe_io import file_identity
import os
import hashlib

MAX_SOURCE_BYTES = 2 * 1024 * 1024


def snapshot_source(source: Path, store: Path) -> dict:
    return _snapshot(source, store, ".py")


def snapshot_config(source: Path, store: Path) -> dict:
    """Preserve small configuration bytes; large authored assets remain external."""
    from .safe_io import load_json
    load_json(source)
    return _snapshot(source, store, ".json")


def _snapshot(source: Path, store: Path, suffix: str) -> dict:
    source, store = Path(source), Path(store)
    identity = file_identity(source)
    if identity["bytes"] > MAX_SOURCE_BYTES or source.suffix != suffix:
        raise ContractError("Snapshot requires a bounded file with the declared suffix")
    raw = source.read_bytes()
    if len(raw) != identity["bytes"] or hashlib.sha256(raw).hexdigest() != identity["sha256"]:
        raise ContractError("Source changed while being snapshotted")
    target = store / identity["sha256"][:2] / (identity["sha256"] + suffix)
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        with target.open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
    except FileExistsError:
        if file_identity(target) != identity:
            raise ContractError("Existing source snapshot is corrupt; refuse replacement")
    if file_identity(target) != identity:
        raise ContractError("Source snapshot failed readback")
    return {"path": str(source), **identity, "stored": str(target)}
