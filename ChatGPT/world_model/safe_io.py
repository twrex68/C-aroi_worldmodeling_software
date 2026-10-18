"""Bounded metadata reads and streamed identity checks; never load array payloads.

Headers are parsed as primitive literals, never unpickled. Data-size checks refer
to decompressed payloads. This is a trusted local archive inspector, not an upload
sandbox or a guarantee against concurrent malicious filesystem replacement.
"""
from __future__ import annotations

import ast
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import struct
import zipfile

from .contracts import ContractError, PRIMITIVE_DTYPE_PATTERN, exact_keys, positive_int

MAX_JSON_BYTES = 8 * 1024 * 1024
MAX_HEADER_BYTES = 64 * 1024
MAX_MEMBERS = 512


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ContractError(f"JSON: duplicate key {key!r}")
        result[key] = value
    return result


def load_json(path: Path, *, max_bytes: int = MAX_JSON_BYTES):
    positive_int(max_bytes, "max_bytes")
    with Path(path).open("rb") as stream:
        raw = stream.read(max_bytes + 1)
    if len(raw) > max_bytes:
        raise ContractError(f"JSON exceeds {max_bytes} bytes: {path}")
    try:
        return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique_object,
                          parse_constant=lambda value: _reject_constant(value), parse_float=_finite_float)
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise ContractError(f"Invalid JSON at {path}: {exc}") from exc


def _reject_constant(value):
    raise ContractError(f"JSON: nonfinite constant {value}")


def _finite_float(value):
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ContractError("JSON: overflowing/nonfinite numeric literal")
    return parsed


def relative_asset_path(relative: str) -> PurePosixPath:
    """Validate the path syntax before any file or output directory exists."""
    if not isinstance(relative, str) or not relative or "\\" in relative or ":" in relative:
        raise ContractError("asset.path: forward-slash relative path required")
    pp, wp = PurePosixPath(relative), PureWindowsPath(relative)
    if pp.is_absolute() or wp.is_absolute() or wp.drive or any(p in {"..", ".", ""} for p in relative.split("/")):
        raise ContractError(f"asset.path: absolute/traversal path refused: {relative}")
    if any(p.endswith((".", " ")) or re.fullmatch(r"(?i)(con|prn|aux|nul|com[1-9]|lpt[1-9])(\..*)?", p)
           for p in pp.parts):
        raise ContractError("asset.path: ambiguous Windows device/path name")
    if any(char in relative for char in '<>"|?*') or any(ord(char) < 32 for char in relative):
        raise ContractError("asset.path: invalid/control characters refused")
    return pp


def resolve_asset(root: Path, relative: str) -> Path:
    relative_asset_path(relative)
    base = Path(root).resolve(strict=True)
    candidate = (base / relative).resolve(strict=True)
    if not base.is_dir() or not candidate.is_relative_to(base) or not candidate.is_file():
        raise ContractError(f"asset.path: file must remain under supplied root: {relative}")
    return candidate


def file_identity(path: Path) -> dict:
    """Hash in 1 MiB chunks, refusing observed changes during the read."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        before = os.fstat(stream.fileno())
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
        after = os.fstat(stream.fileno())
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise ContractError(f"File changed during identity check: {path}")
    return {"sha256": digest.hexdigest(), "bytes": after.st_size}


def _read_exact(stream, count):
    raw = stream.read(count)
    if len(raw) != count:
        raise ContractError("Truncated NPY header")
    return raw


def _npy_header(stream, file_bytes: int, max_payload_bytes: int) -> dict:
    if _read_exact(stream, 6) != b"\x93NUMPY":
        raise ContractError("Not an NPY stream")
    version = tuple(_read_exact(stream, 2))
    if version not in {(1, 0), (2, 0), (3, 0)}:
        raise ContractError(f"Unsupported NPY header version {version}")
    length_bytes = 2 if version == (1, 0) else 4
    length = struct.unpack("<H" if length_bytes == 2 else "<I", _read_exact(stream, length_bytes))[0]
    if length > MAX_HEADER_BYTES:
        raise ContractError("NPY header exceeds metadata limit")
    try:
        raw = _read_exact(stream, length).decode("utf-8" if version == (3, 0) else "latin1")
        spec = ast.literal_eval(raw.strip())
    except (ValueError, SyntaxError, UnicodeError, RecursionError) as exc:
        raise ContractError("Invalid NPY literal header") from exc
    exact_keys(spec, {"descr", "fortran_order", "shape"}, "NPY.header")
    dtype = spec["descr"]
    # Metadata strings are common in legacy NPZs; inspect them without loading.
    if not isinstance(dtype, str) or not re.fullmatch(PRIMITIVE_DTYPE_PATTERN, dtype):
        raise ContractError(f"Object/structured/unsupported NPY dtype refused: {dtype!r}")
    itemsize = int(dtype[2:]) * (4 if dtype[1] == "U" else 1)
    shape = spec["shape"]
    if not isinstance(shape, tuple) or len(shape) > 8 or any(type(n) is not int or n < 0 for n in shape):
        raise ContractError("Invalid NPY shape")
    if type(spec["fortran_order"]) is not bool:
        raise ContractError("Invalid NPY order flag")
    payload = math.prod(shape) * itemsize
    if payload > max_payload_bytes:
        raise ContractError("NPY decompressed payload exceeds caller's limit")
    if 8 + length_bytes + length + payload != file_bytes:
        raise ContractError("NPY payload length does not match header")
    return {"shape": list(shape), "dtype": dtype, "fortran_order": spec["fortran_order"],
            "payload_bytes": payload}


def array_headers(path: Path, *, max_payload_bytes: int) -> list[dict]:
    """Convert corrupt ZIP metadata into a normal contract refusal."""
    try:
        return _array_headers(path, max_payload_bytes=max_payload_bytes)
    except zipfile.BadZipFile as exc:
        raise ContractError(f"Invalid NPZ archive: {path}") from exc


def _array_headers(path: Path, *, max_payload_bytes: int) -> list[dict]:
    """Inspect NPY/NPZ header schemas within an explicit decompressed-size limit."""
    positive_int(max_payload_bytes, "max_payload_bytes")
    path = Path(path)
    if path.suffix == ".npy":
        with path.open("rb") as stream:
            return [{"member": None, **_npy_header(stream, path.stat().st_size, max_payload_bytes)}]
    if path.suffix != ".npz":
        raise ContractError("Header inspector requires .npy or .npz")
    with zipfile.ZipFile(path) as archive:
        members = archive.infolist()
        if len(members) > MAX_MEMBERS or len({m.filename for m in members}) != len(members):
            raise ContractError("NPZ contains too many or duplicate members")
        if sum(m.file_size for m in members) > max_payload_bytes + MAX_MEMBERS * MAX_HEADER_BYTES:
            raise ContractError("NPZ declared decompressed size exceeds caller's limit")
        results = []
        total = 0
        for member in members:
            if not member.filename.endswith(".npy") or "/" in member.filename or "\\" in member.filename:
                raise ContractError("NPZ requires flat NPY members")
            with archive.open(member) as stream:
                header = _npy_header(stream, member.file_size, max_payload_bytes)
            total += header["payload_bytes"]
            if total > max_payload_bytes:
                raise ContractError("NPZ aggregate payload exceeds caller's limit")
            results.append({"member": member.filename[:-4], **header})
        return results


def write_new_json(path: Path, doc: dict) -> None:
    """Exclusive creation: existing evidence is never replaced. fsync before return.

    A crash may leave a partial file; readers must validate it. This is not P1's
    multi-file checkpoint protocol and does not advertise model completion.
    """
    raw = (json.dumps(doc, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode("utf-8")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
