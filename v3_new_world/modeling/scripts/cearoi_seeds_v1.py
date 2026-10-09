"""Stable per-feature seeds — S7-04 repair (R25-1).

Python's ``hash()`` on strings is process-salted (PYTHONHASHSEED), so the v12 pattern
``default_rng(abs(hash((SEED,) + keys)) % 2**32)`` produces different terrain in every
ordinary launch, defeating the explicit project seed. This library derives seeds from a
SHA-256 digest of a canonical JSON serialization instead: identical inputs give the
identical seed in every process, on every host, under any PYTHONHASHSEED.

Contract (audit S7-04 proposed fix):
- inputs: project seed, schema version, immutable feature keys (str/int/bool only;
  floats are REFUSED — decimal/binary representation drift would silently re-roll
  seeds; convert to a string or scaled int at the call site, deliberately);
- the serialization is versioned: changing SEED_SCHEMA intentionally re-rolls every
  seed and must be recorded as a new generation;
- ``feature_seed`` returns the digest's first 8 bytes as an int (stable, printable,
  persistable in run reports); ``rng`` seeds numpy from the full 256-bit digest.

The consumer records each generation's (project seed, SEED_SCHEMA, realized seeds) in
its report so a run is reconstructible from the JSON alone.
"""

from __future__ import annotations

import hashlib
import json

import numpy as np

SEED_SCHEMA = "cearoi-seeds-v1"

_OK_TYPES = (str, int, bool)


def _canonical(project_seed: int, keys: tuple) -> bytes:
    for k in keys:
        # bool is an int subclass; list bool first in the message for clarity.
        if not isinstance(k, _OK_TYPES) or isinstance(k, float):
            raise TypeError(
                f"feature key {k!r} has type {type(k).__name__}; only str/int/bool are "
                f"stable — convert floats to a string or scaled int deliberately")
    if not isinstance(project_seed, int) or isinstance(project_seed, bool):
        raise TypeError("project_seed must be an int")
    # json distinguishes 1 / "1" / true, keeps key order, and is whitespace-fixed here.
    return json.dumps([SEED_SCHEMA, project_seed, list(keys)],
                      separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def digest(project_seed: int, *keys) -> bytes:
    """Full 32-byte SHA-256 digest for (project_seed, SEED_SCHEMA, keys)."""
    return hashlib.sha256(_canonical(project_seed, keys)).digest()


def feature_seed(project_seed: int, *keys) -> int:
    """Stable 64-bit seed: first 8 digest bytes, big-endian. For reports/logs."""
    return int.from_bytes(digest(project_seed, *keys)[:8], "big")


def rng(project_seed: int, *keys) -> np.random.Generator:
    """Generator seeded from the full 256-bit digest (not just 64 bits)."""
    return np.random.default_rng(int.from_bytes(digest(project_seed, *keys), "big"))


def jit_factor(project_seed: int, *keys, amp: float = 0.03) -> float:
    """R23-1 deterministic per-feature jitter factor in [1-amp, 1+amp].

    Stable replacement for v12's ``jit()``; same distribution, process-independent.
    """
    r = rng(project_seed, *keys)
    return 1.0 + amp * (2.0 * r.random() - 1.0)
