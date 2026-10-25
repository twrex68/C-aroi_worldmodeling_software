#!/usr/bin/env python3
"""Throwaway file-placement fixture for the v3 tracked runner; no terrain data."""
import argparse
import hashlib
import json
import os
from pathlib import Path

import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--profile-sha256", required=True)
    a = ap.parse_args()
    if len(a.profile_sha256) != 64:
        raise SystemExit("fixture profile digest must be 64 characters")
    out = Path(a.out).resolve()
    work = out.parent / f"_work_{out.name}_verified_native"
    if out.exists() or work.exists():
        raise SystemExit("fixture paths must be fresh")
    work.mkdir()
    with (work / "field.bin").open("xb") as stream:
        stream.write(b"fixture-retained-raw\n")
        stream.flush()
        os.fsync(stream.fileno())
    out.mkdir()
    field = out / "lp_uplift_field.npz"
    with field.open("xb") as stream:
        np.savez_compressed(stream, fixture=np.asarray([1, 2, 3], dtype=np.int16))
        stream.flush()
        os.fsync(stream.fileno())
    digest = hashlib.sha256(field.read_bytes()).hexdigest()
    table = dict(producer=Path(__file__).name, generation=out.name,
                 source_pre_fit=True, terrain_complete=False,
                 inputs=dict(verified_native_profile_sha256=a.profile_sha256),
                 verified_native_import=dict(terrain_complete=False,
                                             npz_sha256=digest))
    with (out / "lp_uplift_table.json").open("x", encoding="utf-8") as stream:
        json.dump(table, stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())


if __name__ == "__main__":
    main()
