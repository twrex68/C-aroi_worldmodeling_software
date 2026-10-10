"""Budgeted primitive NPY slices and small NPZ member reads, without NumPy.

NPZ slices must scan the entire selected member (CRC included); max_scan_bytes
bounds that cost. NPY slices seek directly. Caller supplies exact expected schema.
No pickle, native-endian guessing, implicit Fortran reordering or file extraction.
"""
import math
from pathlib import Path
import struct
import zipfile

from .contracts import ArrayHeader, ContractError, positive_int
from .safe_io import _npy_header, array_headers


def _format(dtype):
    kind, size = dtype[1], int(dtype[2:])
    codes = {("f", 2): "e", ("f", 4): "f", ("f", 8): "d", ("i", 1): "b", ("u", 1): "B",
             ("i", 2): "h", ("u", 2): "H", ("i", 4): "i", ("u", 4): "I", ("i", 8): "q", ("u", 8): "Q", ("b", 1): "B"}
    if (kind, size) not in codes or (size > 1 and dtype[0] not in "<>"):
        raise ContractError("payload: explicit-endian primitive numeric/bool dtype required")
    return (dtype[0] if dtype[0] in "<>" else "<") + codes[kind, size], size


def read_flat_slice(path, expected: ArrayHeader, *, start, count, max_values, max_payload_bytes, max_scan_bytes):
    """Return at most max_values in C storage order; zero-count slices supported."""
    for key, value in (("max_values", max_values), ("max_payload_bytes", max_payload_bytes), ("max_scan_bytes", max_scan_bytes)):
        positive_int(value, key)
    if not isinstance(expected, ArrayHeader) or expected.fortran_order:
        raise ContractError("payload: explicit C-order ArrayHeader required")
    if type(start) is not int or type(count) is not int or start < 0 or count < 0 or count > max_values or start + count > math.prod(expected.shape):
        raise ContractError("payload: invalid slice or returned-value budget exceeded")
    fmt, size = _format(expected.dtype)
    path = Path(path)
    headers = array_headers(path, max_payload_bytes=max_payload_bytes)
    if sum(h["member"] == expected.member for h in headers) != 1 or next(h for h in headers if h["member"] == expected.member) != {
        "member": expected.member, "shape": list(expected.shape), "dtype": expected.dtype,
        "fortran_order": expected.fortran_order, "payload_bytes": expected.payload_bytes}:
        raise ContractError("payload: exact header mismatch")
    if path.suffix == ".npy":
        if count * size > max_scan_bytes:
            raise ContractError("payload: NPY read budget exceeded")
        with path.open("rb") as stream:
            header = _npy_header(stream, path.stat().st_size, max_payload_bytes)
            if header != {k: v for k, v in headers[0].items() if k != "member"}:
                raise ContractError("payload: header changed before payload read")
            stream.seek(start * size, 1)
            raw = stream.read(count * size)
    else:
        if expected.payload_bytes > max_scan_bytes:
            raise ContractError("payload: NPZ requires whole-member scan within explicit budget")
        try:
            with zipfile.ZipFile(path) as archive, archive.open(expected.member + ".npy") as stream:
                header = _npy_header(stream, archive.getinfo(expected.member + ".npy").file_size, max_payload_bytes)
                if header != {k: v for k, v in next(h for h in headers if h["member"] == expected.member).items() if k != "member"}:
                    raise ContractError("payload: member header changed before payload read")
                offset, selected = 0, bytearray()
                left, right = start * size, (start + count) * size
                while block := stream.read(min(65536, expected.payload_bytes - offset + 1)):
                    if offset + len(block) > expected.payload_bytes:
                        raise ContractError("payload: excess member bytes")
                    lo, hi = max(left, offset), min(right, offset + len(block))
                    if lo < hi:
                        selected.extend(block[lo - offset:hi - offset])
                    offset += len(block)
                if offset != expected.payload_bytes:
                    raise ContractError("payload: truncated member")
                raw = bytes(selected)
        except (zipfile.BadZipFile, RuntimeError, EOFError) as exc:
            raise ContractError("payload: corrupt/unsupported NPZ member") from exc
    if len(raw) != count * size:
        raise ContractError("payload: truncated slice")
    values = tuple(v[0] for v in struct.iter_unpack(fmt, raw))
    if expected.dtype[1] == "b":
        if any(v not in (0, 1) for v in values):
            raise ContractError("payload: noncanonical boolean byte")
        values = tuple(bool(v) for v in values)
    return values
