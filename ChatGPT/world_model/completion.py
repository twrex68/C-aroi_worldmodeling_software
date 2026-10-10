"""Strict completion records for migrated stages, distinct from author acceptance.

An expected stage contract defines outputs, gates and the declared dependency
closure before a run. A valid failed-QA result can be reused as computation but
cannot advance. The caller still owns complete dependency discovery and physical
gate implementation; neither is inferred from a completion marker.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

from .contracts import ArrayHeader, ContractError, exact_keys, identifier, nonempty, positive_int
from .safe_io import array_headers, file_identity, load_json, relative_asset_path, resolve_asset


def canonical_bytes(doc) -> bytes:
    try:
        return json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                          allow_nan=False).encode("utf-8")
    except (TypeError, ValueError, RecursionError) as exc:
        raise ContractError("Dependency material must be finite JSON data") from exc


def _hash(value, where):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
        raise ContractError(f"{where}: SHA-256 hex required")


@dataclass(frozen=True)
class StageContract:
    """Immutable canonical bytes prevent later mutation of an expected contract."""
    canonical: bytes

    @classmethod
    def from_dict(cls, doc: dict) -> StageContract:
        exact_keys(doc, {"schema", "_meta", "world_id", "release_id", "generation_id", "stage_id",
                         "dependencies", "expected_outputs", "expected_array_headers", "required_gates"}, "stage_contract")
        if doc["schema"] != "stage-contract-v1":
            raise ContractError("Unsupported stage contract schema")
        nonempty(doc["_meta"], "stage_contract._meta")
        for key in ("world_id", "release_id", "generation_id", "stage_id"):
            identifier(doc[key], key)
        deps = exact_keys(doc["dependencies"], {"inputs", "code", "configuration", "geometry", "controls",
                                               "parameters", "seeds", "environment"}, "dependencies")
        for key in ("inputs", "code", "configuration", "geometry", "controls"):
            if not isinstance(deps[key], dict) or (key in {"inputs", "code", "configuration"} and not deps[key]):
                raise ContractError(f"dependencies.{key}: explicit hash mapping required")
            for name, digest in deps[key].items():
                identifier(name, f"dependencies.{key}.name")
                _hash(digest, f"dependencies.{key}.{name}")
        for key in ("parameters", "seeds", "environment"):
            if not isinstance(deps[key], dict):
                raise ContractError(f"dependencies.{key}: object required")
        for name, seed in deps["seeds"].items():
            identifier(name, "seed.name")
            if type(seed) is not int:
                raise ContractError("Seeds must be integers, not floats or booleans")
        if not deps["environment"] or any(not isinstance(v, str) or not v for v in deps["environment"].values()):
            raise ContractError("environment: explicit runtime/version strings required")
        outputs = doc["expected_outputs"]
        if not isinstance(outputs, list) or not 1 <= len(outputs) <= 512 or any(not isinstance(v, str) or not v for v in outputs) or len(set(outputs)) != len(outputs):
            raise ContractError("Expected outputs must be a nonempty unique filename list")
        for name in outputs:
            relative_asset_path(name)
        headers = doc["expected_array_headers"]
        if not isinstance(headers, dict) or set(headers) != {p for p in outputs if Path(p).suffix in {".npy", ".npz"}}:
            raise ContractError("Expected array headers must cover exactly every array output")
        for path, values in headers.items():
            if not isinstance(values, list) or not 1 <= len(values) <= 512:
                raise ContractError(f"{path}: nonempty expected header list required")
            parsed_headers = [ArrayHeader.from_dict(value) for value in values]
            members = [h.member for h in parsed_headers]
            if len(set(members)) != len(members) or (Path(path).suffix == ".npy" and members != [None]):
                raise ContractError(f"{path}: invalid or duplicate expected array members")
        gates = doc["required_gates"]
        if not isinstance(gates, list) or not 1 <= len(gates) <= 128 or any(not isinstance(v, str) for v in gates) or len(set(gates)) != len(gates):
            raise ContractError("Required gates must be a nonempty unique list")
        for gate in gates:
            identifier(gate, "gate")
        return cls(canonical_bytes(doc))

    def as_dict(self) -> dict:
        return json.loads(self.canonical)

    @property
    def signature(self) -> str:
        return hashlib.sha256(self.canonical).hexdigest()


def validate_completion(record: dict, expected: StageContract, artifact_root: Path,
                        *, max_payload_bytes: int) -> dict:
    """Always return refusals for malformed records; do not mutate or run models."""
    result = {"record_valid": False, "computation_reusable": False, "may_advance": False,
              "author_accepted": False, "reasons": []}
    try:
        positive_int(max_payload_bytes, "max_payload_bytes")
        if not isinstance(expected, StageContract):
            raise ContractError("Validated expected StageContract required")
        contract = expected.as_dict()
        exact_keys(record, {"schema", "_meta", "world_id", "release_id", "generation_id", "stage_id",
                            "dependency_signature", "status", "artifacts", "gates"}, "completion")
        if record["schema"] != "stage-completion-v1":
            raise ContractError("Unsupported completion schema")
        nonempty(record["_meta"], "completion._meta")
        for key in ("world_id", "release_id", "generation_id", "stage_id"):
            if record[key] != contract[key]:
                raise ContractError(f"completion.{key}: identity mismatch")
        if record["dependency_signature"] != expected.signature:
            raise ContractError("Stale or incomplete dependency/parameter/seed signature")
        if not isinstance(record["gates"], dict) or set(record["gates"]) != set(contract["required_gates"]):
            raise ContractError("Completion must contain exactly the expected gates")
        for name, gate in record["gates"].items():
            exact_keys(gate, {"passed", "evidence"}, f"gate.{name}")
            if type(gate["passed"]) is not bool or not isinstance(gate["evidence"], str) or gate["evidence"] not in contract["expected_outputs"]:
                raise ContractError(f"gate.{name}: boolean result and declared evidence artifact required")
        gates_passed = all(gate["passed"] for gate in record["gates"].values())
        status = "COMPUTED" if gates_passed else "COMPUTED_FAILED_QA"
        if record["status"] != status:
            raise ContractError("Completion status contradicts its raw gates")
        artifacts = record["artifacts"]
        if not isinstance(artifacts, list) or len(artifacts) != len(contract["expected_outputs"]):
            raise ContractError("Completion artifact list is incomplete")
        by_path = {}
        for artifact in artifacts:
            exact_keys(artifact, {"path", "sha256", "bytes"}, "artifact")
            if not isinstance(artifact["path"], str) or artifact["path"] in by_path:
                raise ContractError("Duplicate/invalid artifact path")
            _hash(artifact["sha256"], "artifact.sha256")
            if type(artifact["bytes"]) is not int or artifact["bytes"] < 0:
                raise ContractError("artifact.bytes: invalid size")
            by_path[artifact["path"]] = artifact
        if set(by_path) != set(contract["expected_outputs"]):
            raise ContractError("Completion outputs differ from the expected contract")
        for name, artifact in by_path.items():
            path = resolve_asset(artifact_root, name)
            if file_identity(path) != {"sha256": artifact["sha256"], "bytes": artifact["bytes"]}:
                raise ContractError(f"Artifact changed/corrupt: {name}")
            if name in contract["expected_array_headers"]:
                if array_headers(path, max_payload_bytes=max_payload_bytes) != contract["expected_array_headers"][name]:
                    raise ContractError(f"Artifact has wrong grid/type/header: {name}")
            elif path.suffix == ".json":
                load_json(path)
        result.update(record_valid=True, computation_reusable=True, may_advance=gates_passed)
        if not gates_passed:
            result["reasons"].append("Computed result preserved; failed QA prevents dependent advancement")
    except (OSError, ValueError, TypeError, RuntimeError, KeyError) as exc:
        result["reasons"].append(str(exc))
    return result


def publish_completion(path: Path, record: dict, expected: StageContract,
                       artifact_root: Path, *, max_payload_bytes: int) -> dict:
    """Validate, fsync and atomically publish a new record without replacement.

    Hard-link publication is exclusive on local NTFS/POSIX filesystems. Unsupported
    filesystems refuse; no unsafe replacement fallback. Restart must revalidate
    bytes. This is not a claim of tested full-machine power-loss recovery.
    """
    verdict = validate_completion(record, expected, artifact_root, max_payload_bytes=max_payload_bytes)
    if not verdict["record_valid"]:
        raise ContractError("Invalid record cannot be published: " + "; ".join(verdict["reasons"]))
    path = Path(path)
    base = Path(artifact_root).resolve(strict=True)
    if not path.resolve().is_relative_to(base):
        raise ContractError("Completion publication must remain inside the supplied artifact root")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=".completion-", suffix=".tmp", dir=path.parent)
    temp_path = Path(temp_name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(canonical_bytes(record) + b"\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temp_path, path)  # atomic exclusive publication; existing marker is preserved
        readback = load_json(path)
        if readback != record:
            raise ContractError("Published completion failed readback")
        return validate_completion(readback, expected, artifact_root, max_payload_bytes=max_payload_bytes)
    finally:
        # Own small temporary metadata only; the published link retains its bytes.
        if temp_path.parent.resolve() == path.parent.resolve():
            temp_path.unlink(missing_ok=True)
