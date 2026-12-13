"""Read back the retained evidence for the two canyon wall calculations."""

import argparse
import hashlib
import json
from pathlib import Path
import traceback

import numpy as np
from PIL import Image
import rasterio


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def window_measures(z, bounds):
    east = (np.arange(512) - 255.5) * .05
    y0, x0, y1, x1 = bounds
    selected = z[np.ix_((east[::-1] >= y0) & (east[::-1] < y1), (east >= x0) & (east < x1))]
    steps = np.concatenate([np.abs(np.diff(selected, axis=axis)).ravel() for axis in (0, 1)])
    kinks = np.concatenate([np.abs(np.diff(selected, n=2, axis=axis)).ravel() for axis in (0, 1)])
    return {
        "cells": int(selected.size),
        "max_step_m_per_50m": float(steps.max()),
        "step_p95_m_per_50m": float(np.percentile(steps, 95)),
        "second_difference_p99_m": float(np.percentile(kinks, 99)),
        "max_second_difference_m": float(kinks.max()),
    }


def run(out):
    round_dir = out.parents[1]
    windows = {
        "inside middle trunk bend": [2.16, -2.37, 3.33, -.85],
        "east branch bend": [3.8, 3.55, 5.6, 5.0],
        "lower trunk spur": [-8.5, 1.9, -6.7, 4.8],
    }
    result = {"window_yxyx_km": windows, "versions": {}, "scope": "analytical diagnostics"}
    for build in ("specimen_r3", "specimen_r4"):
        data = round_dir / build / "out"
        measures = json.loads((data / "MEASURES.json").read_text(encoding="utf-8"))
        with np.load(data / "fixture_512.npz") as large, np.load(data / "fixture_256.npz") as small:
            z = large["z"]
            nested = {key: bool(np.array_equal(small[key], large[key][128:384, 128:384]))
                      for key in small.files}
            assert all(nested.values())
        with rasterio.open(data / "elevation_512.tif") as geo:
            assert geo.count == 1 and geo.crs is None
            assert np.array_equal(geo.read(1), z)
            assert tuple(geo.bounds) == (-12800.0, -12800.0, 12800.0, 12800.0) and geo.res == (50, 50)
            assert geo.tags()["world_cells"] == "0"
        with rasterio.open(data / "relief_512.tif") as geo, Image.open(data / "relief_512.png") as display:
            assert np.array_equal(np.moveaxis(geo.read(), 0, -1), np.asarray(display))
        for name, record in measures["outputs"].items():
            assert digest(data / name) == record["sha256"]
            assert (data / name).stat().st_size == record["bytes"]
        assert digest(round_dir / f"{build}_source.py") == measures["source"]["sha256"]
        result["versions"][build] = {"nested_exact_by_field": nested, "tiff_raster_identity": True,
                                     "rgb_identity": True, "output_manifest_identity": True,
                                     "windows": {name: window_measures(z, box) for name, box in windows.items()}}
    network = {ch["reach"]: ch for ch in measures["channel_vertices"]}
    assert len(network) == 14
    for ch in network.values():
        assert np.all(np.diff(ch["grade_m"]) < 0)
        if ch["parent"]:
            parent = network[ch["parent"]]
            index = parent["xy_km"].index(ch["xy_km"][-1])
            assert parent["grade_m"][index] == ch["grade_m"][-1]
    result["strict_design_profiles"] = len(network)
    result["exact_design_confluences"] = sum(ch["parent"] is not None for ch in network.values())
    (out / "READBACK.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parse = argparse.ArgumentParser(description=__doc__)
    parse.add_argument("--root", type=Path, required=True)
    parse.add_argument("--work", type=Path, required=True)
    parse.add_argument("--out", type=Path, required=True)
    args = parse.parse_args()
    args.out.mkdir()
    try:
        run(args.out)
    except Exception:
        (args.out / "ERROR.txt").write_text(traceback.format_exc(), encoding="utf-8")
        raise
