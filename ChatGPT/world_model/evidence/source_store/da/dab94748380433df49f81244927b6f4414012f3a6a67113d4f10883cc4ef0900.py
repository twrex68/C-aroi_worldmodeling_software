"""A selected baseline catalogue preserves identity and status separately.

Candidate terrain and adopted climate live in different bundles. Verification
does not upgrade either an asset's status or a bundle's scientific acceptance.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

from .contracts import ContractError, WorldSpec, exact_keys, identifier, nonempty, positive_int
from .safe_io import array_headers, file_identity, load_json, resolve_asset

STATUSES = {"approved", "validated", "candidate", "installed", "experiment",
            "historical", "withdrawn", "staged_control"}
BUNDLE_STATES = {"candidate_baseline", "adopted_reference", "experiment_reference", "installed_code"}


@dataclass(frozen=True)
class AssetSpec:
    asset_id: str
    path: str
    role: str
    status: str
    sha256: str
    bytes: int
    authority: tuple[str, ...]
    array_headers: tuple[dict, ...]

    @classmethod
    def from_dict(cls, doc: dict) -> AssetSpec:
        exact_keys(doc, set(cls.__dataclass_fields__), "asset")
        identifier(doc["asset_id"], "asset.asset_id")
        nonempty(doc["path"], "asset.path")
        identifier(doc["role"], "asset.role")
        if not isinstance(doc["status"], str) or doc["status"] not in STATUSES:
            raise ContractError("asset.status: unsupported status")
        if not isinstance(doc["sha256"], str) or not re.fullmatch("[0-9a-f]{64}", doc["sha256"]):
            raise ContractError("asset.sha256: SHA-256 hex required")
        if type(doc["bytes"]) is not int or doc["bytes"] < 0:
            raise ContractError("asset.bytes: nonnegative integer required")
        if not isinstance(doc["authority"], list) or not doc["authority"]:
            raise ContractError("asset.authority: nonempty citation list required")
        for citation in doc["authority"]:
            nonempty(citation, "asset.authority")
        headers = doc["array_headers"]
        if not isinstance(headers, list) or len(headers) > 512:
            raise ContractError("asset.array_headers: bounded header list required")
        if Path(doc["path"]).suffix in {".npy", ".npz"} and not headers:
            raise ContractError("asset.array_headers: array assets require inspected headers")
        for header in headers:
            exact_keys(header, {"member", "shape", "dtype", "fortran_order", "payload_bytes"}, "array_header")
            if header["member"] is not None:
                nonempty(header["member"], "array_header.member")
            if not isinstance(header["shape"], list) or len(header["shape"]) > 8 or any(
                    type(n) is not int or n < 0 for n in header["shape"]):
                raise ContractError("array_header.shape: invalid dimensions")
            nonempty(header["dtype"], "array_header.dtype")
            if type(header["fortran_order"]) is not bool or type(header["payload_bytes"]) is not int or header["payload_bytes"] < 0:
                raise ContractError("array_header: invalid order/size")
        return cls(**{**doc, "authority": tuple(doc["authority"]), "array_headers": tuple(headers)})


@dataclass(frozen=True)
class BundleSpec:
    bundle_id: str
    state: str
    authority: tuple[str, ...]
    selected: tuple[tuple[str, str], ...]
    dependencies: tuple[str, ...]

    @classmethod
    def from_dict(cls, doc: dict) -> BundleSpec:
        exact_keys(doc, set(cls.__dataclass_fields__), "bundle")
        identifier(doc["bundle_id"], "bundle.bundle_id")
        if not isinstance(doc["state"], str) or doc["state"] not in BUNDLE_STATES:
            raise ContractError("bundle.state: unsupported state")
        if not isinstance(doc["authority"], list) or not doc["authority"]:
            raise ContractError("bundle.authority: citations required")
        for source in doc["authority"]:
            nonempty(source, "bundle.authority")
        if not isinstance(doc["selected"], dict) or not doc["selected"]:
            raise ContractError("bundle.selected: nonempty field-to-asset mapping required")
        for name, asset in doc["selected"].items():
            identifier(name, "bundle.field")
            identifier(asset, "bundle.asset")
        if not isinstance(doc["dependencies"], list) or any(not isinstance(n, str) for n in doc["dependencies"]) or len(set(doc["dependencies"])) != len(doc["dependencies"]):
            raise ContractError("bundle.dependencies: unique asset IDs required")
        for name in doc["dependencies"]:
            identifier(name, "bundle.dependencies")
        return cls(doc["bundle_id"], doc["state"], tuple(doc["authority"]),
                   tuple(sorted(doc["selected"].items())), tuple(doc["dependencies"]))


@dataclass(frozen=True)
class Catalog:
    catalog_id: str
    world_id: str
    world_profile_asset_id: str
    assets: tuple[AssetSpec, ...]
    bundles: tuple[BundleSpec, ...]
    limitations: tuple[str, ...]

    @classmethod
    def from_dict(cls, doc: dict) -> Catalog:
        exact_keys(doc, {"schema", "_meta", *cls.__dataclass_fields__}, "catalog")
        if doc["schema"] != "baseline-catalog-v1":
            raise ContractError("catalog.schema: unsupported schema")
        nonempty(doc["_meta"], "catalog._meta")
        for key in ("catalog_id", "world_id", "world_profile_asset_id"):
            identifier(doc[key], f"catalog.{key}")
        if not isinstance(doc["assets"], list) or not 1 <= len(doc["assets"]) <= 1024:
            raise ContractError("catalog.assets: 1..1024 assets required")
        if not isinstance(doc["bundles"], list) or not 1 <= len(doc["bundles"]) <= 128:
            raise ContractError("catalog.bundles: 1..128 bundles required")
        assets = tuple(AssetSpec.from_dict(a) for a in doc["assets"])
        bundles = tuple(BundleSpec.from_dict(b) for b in doc["bundles"])
        ids = {a.asset_id for a in assets}
        if len(ids) != len(assets) or len({b.bundle_id for b in bundles}) != len(bundles):
            raise ContractError("catalog: duplicate asset or bundle identity")
        if doc["world_profile_asset_id"] not in ids:
            raise ContractError("catalog: world profile asset missing")
        by_id = {a.asset_id: a for a in assets}
        for bundle in bundles:
            used = {asset for _, asset in bundle.selected} | set(bundle.dependencies)
            if not used <= ids:
                raise ContractError(f"{bundle.bundle_id}: dangling asset references {sorted(used - ids)}")
            for _, asset_id in bundle.selected:
                asset = by_id[asset_id]
                if asset.status in {"withdrawn", "historical"}:
                    raise ContractError(f"{bundle.bundle_id}: cannot select {asset.status} asset {asset_id}")
                if bundle.state == "adopted_reference" and asset.status not in {"approved", "validated"}:
                    raise ContractError(f"{bundle.bundle_id}: unadopted selected asset {asset_id}")
        if not isinstance(doc["limitations"], list) or not doc["limitations"]:
            raise ContractError("catalog.limitations: explicit scope limitations required")
        for note in doc["limitations"]:
            nonempty(note, "catalog.limitations")
        return cls(doc["catalog_id"], doc["world_id"], doc["world_profile_asset_id"],
                   assets, bundles, tuple(doc["limitations"]))

    def selected_asset(self, bundle_id: str, field: str, *, require_adopted: bool = False) -> AssetSpec:
        """Resolve only a named bundle/field; no latest-file or cross-bundle fallback."""
        for bundle in self.bundles:
            if bundle.bundle_id == bundle_id:
                if require_adopted and bundle.state != "adopted_reference":
                    raise ContractError(f"{bundle_id}: not an adopted reference")
                choices = dict(bundle.selected)
                if field not in choices:
                    raise ContractError(f"{bundle_id}: field {field} is not selected")
                return next(a for a in self.assets if a.asset_id == choices[field])
        raise ContractError(f"Unknown bundle {bundle_id}")


def verify_catalog(catalog: Catalog, root: Path, *, max_payload_bytes: int) -> dict:
    """Verify all selected references; preserve each failure without promotion."""
    positive_int(max_payload_bytes, "max_payload_bytes")
    observations, errors = [], []
    for asset in catalog.assets:
        try:
            path = resolve_asset(root, asset.path)
            actual = file_identity(path)
            if actual != {"sha256": asset.sha256, "bytes": asset.bytes}:
                raise ContractError("file identity mismatch")
            if asset.array_headers:
                if tuple(array_headers(path, max_payload_bytes=max_payload_bytes)) != asset.array_headers:
                    raise ContractError("array header mismatch")
            observations.append({"asset_id": asset.asset_id, **actual, "verified": True})
        except (OSError, ValueError, RuntimeError) as exc:
            errors.append({"asset_id": asset.asset_id, "reason": str(exc)})
    if not errors:
        profile_asset = next(a for a in catalog.assets if a.asset_id == catalog.world_profile_asset_id)
        try:
            world = WorldSpec.from_dict(load_json(resolve_asset(root, profile_asset.path)))
            if world.world_id != catalog.world_id:
                raise ContractError("catalog/profile world identity mismatch")
        except (OSError, ValueError, RuntimeError) as exc:
            errors.append({"asset_id": profile_asset.asset_id, "reason": str(exc)})
    return {"schema": "baseline-verification-v1", "_meta": "world_model.catalog.verify_catalog; identity/header checks only",
            "catalog_id": catalog.catalog_id, "world_id": catalog.world_id,
            "verified": not errors, "observations": observations, "errors": errors,
            "production_ready": False, "scope": "Metadata and preserved-byte identity; no numerical/visual model acceptance"}
