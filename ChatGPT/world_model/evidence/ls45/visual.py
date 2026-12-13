"""Independently verify all saved drainage and publish matched native relief windows."""

import os
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "lm37"
BOX = [1530, 1411, 2042, 2505]
MOVES = np.array([(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1),
                  (-1, -1), (-1, 1), (1, -1), (1, 1)], np.int8)


def compare_frame(name, center, lookup, p, old, new, wet, ns, ew, latlon, directory):
    h, w = old.shape[1:]
    pad = np.array([7, 13])
    top = center - pad
    size = (2 * pad + 1) * [h, w]
    a = np.full(size, np.nan)
    b = a.copy()
    water = np.zeros(size, bool)
    for row in range(2 * pad[0] + 1):
        for col in range(2 * pad[1] + 1):
            k = lookup.get(tuple(top + [row, col]))
            if k is None:
                continue
            y, x = row * h, col * w
            patch = np.s_[y:y+h, x:x+w]
            a[patch], b[patch], water[patch] = old[k], new[k], wet[k]
    out = Image.new("RGB", (int(size[1] * 2), int(size[0] + 43)), (249, 247, 241))
    for j, heights in enumerate((a, b)):
        existing = np.isfinite(heights)
        ii = ndimage.distance_transform_edt(~existing, return_distances=False, return_indices=True)
        z = heights[tuple(ii)]
        gy, gx = np.gradient(z, ns, ew)
        shade = np.clip((.7071 + .51 * (gx - gy)) / np.sqrt(1. + gx**2 + gy**2), .12, 1.)
        rgb = np.clip((.32 + shade[..., None]) * (167, 176, 139), 0., 255.).astype(np.uint8)
        rgb[~existing] = (240, 239, 231)
        rgb[water] = (70, 140, 172)
        out.paste(Image.fromarray(rgb), (j * int(size[1]), 43))
    label = ImageDraw.Draw(out)
    label.text((6, 5), f"{name}   native {center.tolist()}   {latlon[0]:.3f} N / {latlon[1]:.3f} E", fill="black")
    label.text((6, 23), "Original revised terrain", fill="black")
    label.text((int(size[1] + 6), 23), f"Fitted outlets   {ns*size[0]/1000:.1f} x {ew*size[1]/1000:.1f} km   1x relief", fill="black")
    path = directory / f"{name}.jpg"
    out.save(path, quality=92, optimize=True)
    changed = np.nan_to_num(a - b)
    return path, dict(native_yx=center.tolist(), extent_km=[float(ns * size[0] / 1000), float(ew * size[1] / 1000)],
                      positions_lowered_over_1m=int(np.sum(changed > 1.)), maximum_lowering_m=float(changed.max()))


def trace(p, z, code, wet, lookup, start, ns, ew):
    h, w = z.shape[1:]
    k, y, x = start
    length = 0.
    count = 0
    while not wet[k, y, x]:
        a, b = MOVES[code[k, y, x]]
        u, v = y + a, x + b
        j = lookup[tuple(p[k] + (u // h, v // w))]
        assert z[k, y, x] > z[j, u % h, v % w]
        length += float(np.hypot(a * ns, b * (ew[k] + ew[j]) * .5))
        k, y, x = j, u % h, v % w
        count += 1
    return dict(native_water_yx=p[k].tolist(), fine_water_rc=[int(y), int(x)],
                stage_m=float(z[k, y, x]), length_km=length / 1000., fine_steps=count)


def main(args):
    root = Path(os.environ["CEAROI_ROOT"])
    declared.require_inside("lp", BOX, root=root)
    policy = load_json(POLICY)
    store = Path(policy["destination"])
    side = load_json(SOURCE / "finish_r2/out/FINISHED.json")
    issued = load_json(HERE / "build_r1/out/CANDIDATE.json")
    plan = load_json(SOURCE / "plan_r2/out/PLAN.json")
    assert file_identity(store / side["restart"]) == side["identity"]
    assert file_identity(store / issued["restart"]) == issued["identity"]
    assert file_identity(store / issued["release"]["manifest"])["sha256"] == issued["release"]["sha256"]
    assert file_identity(store / plan["geography"]) == plan["geography_identity"]
    with np.load(store / side["restart"]) as f:
        before = f["height"]
        p = f["coords"]
        wet = f["wet"]
        signed = f["signed"]
        stamp = f["source_stamp"]
    with np.load(store / issued["restart"]) as f:
        z, code = f["height"], f["codes"]
        h, w = map(int, f["subdivision"])
        lat, lon, south, east = map(float, f["transform"])
        for key, expected in (("coords", p), ("wet", wet), ("signed", signed), ("source_stamp", stamp)):
            np.testing.assert_array_equal(f[key], expected)
    with np.load(store / plan["geography"]) as f:
        box = f["bbox"]
        declared.require_inside("lp", box.tolist(), root=root)
        np.testing.assert_array_equal(p, np.argwhere(f["dry"] | f["marine"]) + box[:2])
        np.testing.assert_array_equal(wet[:, h // 2, w // 2], f["marine"][tuple((p - box[:2]).T)])
    assert np.isfinite(z).all() and np.all(z[wet] == 0.) and np.all(z[~wet] > 0.)
    assert np.all((code[~wet] > 0) & (code[~wet] < 9)) and np.all(code[wet] == 0)
    assert np.all(z <= before)
    core = tuple(issued["peak_index"])
    assert z[core] == z.max() == issued["peak_m"] and np.count_nonzero(z == z.max()) == 1
    assert issued["peak_m"] <= issued["tier_cap_m"]
    lookup = {tuple(q): i for i, q in enumerate(p)}
    row, col = np.indices((h, w))
    min_drop = np.inf
    tight = 0
    for k, (y, x) in enumerate(p):
        neigh = np.array([[lookup.get((y + a, x + b), -1) for b in (-1, 0, 1)] for a in (-1, 0, 1)])
        a, b = np.moveaxis(MOVES[code[k]], -1, 0)
        r, c = row + a, col + b
        target = neigh[r // h + 1, c // w + 1]
        dry = ~wet[k]
        assert np.all(target[dry] >= 0)
        assert np.all(neigh[r // h + 1, col // w + 1][dry] >= 0)
        assert np.all(neigh[row // h + 1, c // w + 1][dry] >= 0)
        delta = z[k] - z[np.maximum(target, 0), r % h, c % w]
        if dry.any():
            assert np.all(delta[dry] > 0)
            min_drop = min(min_drop, float(delta[dry].min()))
            tight += int(dry.sum())
    assert tight == issued["dry_samples"]
    ns = 10512070. * np.radians(-south / h)
    ew = 10512070. * np.radians(east / w) * np.cos(np.radians(lat + p[:, 0] * south))
    choices = [
        ("original-summit", p[core[0]]),
        ("western-mountain-hollows", (1584, 2433)),
        ("highest-original-pool", issued["old"]["largest_local_pool_native"]),
        ("highest-remaining-pool", issued["selected"]["largest_local_pool_native"]),
        ("signed-mountain-apron", (1558, 2411)),
        ("marine-outlet", (2033, 1420)),
    ]
    prefix = f"restart/lone-mountain/16-25-ls45-visual/{issued['key']}"
    files = {}
    views = []
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        directory = Path(folder)
        for name, point in choices:
            center = np.array(point)
            i = lookup[tuple(center)]
            ll = lat + center[0] * south, lon + center[1] * east
            path, notes = compare_frame(name, center, lookup, p, before, z, wet, ns, ew[i], ll, directory)
            dest = f"{prefix}/{path.name}"
            files[dest] = (path, file_identity(path))
            views.append(dict(frame=dest, **notes))
        receipt = publish(store, f"16-25-ls45-matched-relief-{issued['key']}", files,
                          dict(original=side["identity"], revised=issued["identity"], native_pitch=True, views=views),
                          policy, directory)
    assert all(file_identity(store / name) == identity for name, (_, identity) in files.items())
    signed_index = int(np.flatnonzero(signed)[len(np.flatnonzero(signed)) // 2])
    write(args.out / "CHECK.json", dict(status="PASS", verified_dry_samples=tight,
          sea_samples=int(wet.sum()), strict_descent_min_m=min_drop, exact_summit_m=float(z[core]),
          signed_native=int(signed.sum()), original_stamp_native=int(stamp.sum()), frames=views,
          original_core_witness=trace(p, z, code, wet, lookup, core, ns, ew),
          signed_apron_witness=trace(p, z, code, wet, lookup, (signed_index, h//2, w//2), ns, ew),
          release=receipt, verified_restart=issued["restart"], verified_restart_identity=issued["identity"]))


if __name__ == "__main__":
    dispatch(main)
