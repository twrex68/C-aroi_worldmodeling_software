#!/usr/bin/env python3
# REUSE CHECK: Existing v53 physical-engine fixture covered _grow but not the
# tile worker's absent optional trace. Exercise that same worker on a tiny LP tile.
"""Regression for absent and present pit trace at Stage D's tile boundary."""

import json
import tempfile
from pathlib import Path

import numpy as np

import l3_mountain_lem_v53 as old
import l3_mountain_lem_v54 as new


def run(module, root, points):
    sg = module.SGEO.sheet_geom("lp", 8, 8)
    yy, xx = np.mgrid[:8, :8]
    z = (500 - 1.5 * yy - 2.0 * xx + 5 * np.exp(-((yy - 3)**2 + (xx - 3)**2) / 4)).astype(np.float32)
    outl = np.zeros((8, 8), bool)
    outl[-1, :] = True
    root.mkdir()
    job = dict(ti=0, bbox=(0, 8, 0, 8), origin=(1592, 4400),
               lat_affine=(sg.c0, sg.cy, sg.cx), J=sg.J,
               dl=(sg.dlat_km, sg.dlon_km), sg=sg,
               zs=z, km=np.ones_like(z), dmf=np.ones_like(z),
               u=np.zeros_like(z), accf=np.ones_like(z),
               own=np.ones_like(z, bool), outl=outl,
               cls=np.full(z.shape, 5, np.uint8),
               kalp=1.25e-3, D=0.3, u0=6e-4, acc_scale=1.0,
               dt=1e5, max_steps=3, n_steps=3, iso_mode="fine",
               sig="optional-trace-fixture", work=str(root),
               n_groups=1, iso33=None, no_stop=True, trunk=None,
               routing="d8", pit_trace_points=points, prefix_steps=None)
    meta = module._tile_job(job)
    with np.load(root / "tile_0000.npz") as ck:
        height = ck["z"].copy()
        saved = json.loads(str(ck["meta"]))
    assert saved["steps"] == 3
    return height, meta, saved


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    old_empty, _, _ = run(old, root / "old_empty", [])
    new_none, meta_none, saved_none = run(new, root / "new_none", None)
    assert np.array_equal(old_empty, new_none), "absent trace changed physical terrain"
    assert "pit_trace_v52" not in meta_none and "pit_trace_v52" not in saved_none
    one = [dict(id="P", y=1595, x=4403)]
    old_point, old_meta, _ = run(old, root / "old_point", one)
    new_point, new_meta, _ = run(new, root / "new_point", one)
    assert np.array_equal(old_point, new_point), "trace-enabled terrain changed"
    assert old_meta["pit_trace_v52"] == new_meta["pit_trace_v52"]
    assert np.array_equal(new_none, new_point), "observation changed physical terrain"

print("v54 optional trace: no-trace tile completes; empty/point parent physical parity; trace metadata parity PASS")
