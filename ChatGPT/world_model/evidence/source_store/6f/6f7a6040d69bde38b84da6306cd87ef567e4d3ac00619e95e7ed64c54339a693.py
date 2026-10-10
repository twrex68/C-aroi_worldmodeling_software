"""Explicit resolution of preserved legacy code identities, without hash waivers.

Resolution data names a recorded original, its exact preserved bytes, the exact
working version, and a pinned erratum. No source is executed or rewritten.
"""
from pathlib import Path

from .contracts import ContractError, exact_keys
from .safe_io import file_identity, load_json, resolve_asset


def resolve_code_identity(entry: dict, resolution: dict, root: Path) -> dict:
    exact_keys(resolution, {"original_path", "frozen_sha256", "preserved_path", "current_sha256",
                            "authority_path", "authority_id"}, "legacy_resolution")
    if not entry["path"].endswith(".py") or entry["path"] != resolution["original_path"] or entry["sha256"] != resolution["frozen_sha256"]:
        raise ContractError("Legacy resolution does not match the exact frozen code entry")
    original = resolve_asset(root, resolution["preserved_path"])
    working = resolve_asset(root, resolution["original_path"])
    if file_identity(original)["sha256"] != resolution["frozen_sha256"]:
        raise ContractError("Preserved original source does not match frozen identity")
    if file_identity(working)["sha256"] != resolution["current_sha256"]:
        raise ContractError("Working source differs from the explicitly documented version")
    errata_path = resolve_asset(root, resolution["authority_path"])
    errata = load_json(errata_path)
    if not isinstance(errata, dict) or not isinstance(errata.get("errata"), list):
        raise ContractError("Legacy resolution authority is not an errata record")
    rows = [row for row in errata["errata"] if isinstance(row, dict) and row.get("id") == resolution["authority_id"]]
    if len(rows) != 1:
        raise ContractError("Legacy resolution requires one exact erratum identity")
    return {**resolution, "entry_name": entry["name"], "authority_identity": file_identity(errata_path),
            "rule": "Use preserved bytes as frozen-code evidence; keep current code separately; neither is executed here"}
