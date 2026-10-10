"""Single-pass bounded primitive payload streams, without extraction or NumPy.

Exhaust every iterator before claiming CRC/payload validation. A consumer which
stops early has inspected a prefix only. Chunk offsets are C-flat value offsets;
boolean chunks contain canonical integer bytes 0/1. Archive aggregate, selected
payload scanning and resident chunk limits are distinct caller-supplied budgets.
"""
from array import array
from contextlib import contextmanager
from dataclasses import asdict
from pathlib import Path
import sys
import zipfile

from .contracts import ArrayHeader, ContractError, positive_int
from .safe_io import _npy_header, array_headers


_CODES = {("f", 4): "f", ("f", 8): "d", ("i", 1): "b", ("u", 1): "B",
          ("i", 2): "h", ("u", 2): "H", ("i", 4): "i", ("u", 4): "I",
          ("i", 8): "q", ("u", 8): "Q", ("b", 1): "B"}


def stream_flat_chunks(path, expected, *, max_payload_bytes, max_scan_bytes,
                       chunk_values, max_chunk_bytes):
    """Yield (offset, compact array) and verify exact length/CRC on exhaustion.

    Half precision is deliberately refused here; the small struct-based reader
    supports it. No format silently changes its dtype or storage order.
    """
    for name, value in (("max_payload_bytes", max_payload_bytes), ("max_scan_bytes", max_scan_bytes),
                        ("chunk_values", chunk_values), ("max_chunk_bytes", max_chunk_bytes)):
        positive_int(value, name)
    if not isinstance(expected, ArrayHeader) or expected.fortran_order:
        raise ContractError("stream: explicit C-order ArrayHeader required")
    kind, size = expected.dtype[1], int(expected.dtype[2:])
    code = _CODES.get((kind, size))
    if code is None or (size > 1 and expected.dtype[0] not in "<>") or array(code).itemsize != size:
        raise ContractError("stream: unsupported primitive or platform item size")
    if expected.payload_bytes > max_scan_bytes or chunk_values * size > max_chunk_bytes:
        raise ContractError("stream: scan/chunk budget exceeded")
    path = Path(path)
    headers = array_headers(path, max_payload_bytes=max_payload_bytes)
    matches = [h for h in headers if h["member"] == expected.member]
    if matches != [asdict(expected) | {"shape": list(expected.shape)}]:
        raise ContractError("stream: exact header mismatch")
    try:
        with _open(path, expected.member) as (stream, file_bytes):
            if _npy_header(stream, file_bytes, max_payload_bytes) != {k: v for k, v in matches[0].items() if k != "member"}:
                raise ContractError("stream: header changed before read")
            left, offset = expected.payload_bytes, 0
            while left:
                count = min(left, chunk_values * size)
                raw = stream.read(count)
                if len(raw) != count:
                    raise ContractError("stream: truncated payload")
                values = array(code)
                values.frombytes(raw)
                if size > 1 and ((expected.dtype[0] == "<") != (sys.byteorder == "little")):
                    values.byteswap()
                if kind == "b" and any(v not in (0, 1) for v in values):
                    raise ContractError("stream: noncanonical boolean byte")
                yield offset, values
                offset += len(values)
                left -= count
            if stream.read(1):
                raise ContractError("stream: excess payload")
    except (zipfile.BadZipFile, RuntimeError, EOFError) as exc:
        raise ContractError("stream: corrupt/unsupported archive payload") from exc


@contextmanager
def _open(path, member):
    if path.suffix == ".npy":
        with path.open("rb") as stream:
            yield stream, path.stat().st_size
    else:
        with zipfile.ZipFile(path) as archive, archive.open(member + ".npy") as stream:
            yield stream, archive.getinfo(member + ".npy").file_size
