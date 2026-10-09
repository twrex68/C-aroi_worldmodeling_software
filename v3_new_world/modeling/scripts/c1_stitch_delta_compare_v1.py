#!/usr/bin/env python3
"""c1_stitch_delta_compare_v1.py -- the LOCALITY PROOF of a delta stitch: the new stitch differs from the base only where
the changed sheet changed (Agent N2, 2026-10-01; PROPOSED for installation in v3_new_world/modeling/scripts/).

    python c1_stitch_delta_compare_v1.py --slug lp --fjord-mouth <fjord_mouth gen> \
        --base-sheet <base integrity gen> --new-sheet <new integrity gen> --base-partition <gen> --new-partition <gen> \
        --base-master <gen> --new-master <gen> [--base-map <gen> --new-map <gen>] [--base-stitch65 <gen> --new-stitch65 <gen>] \
        --out <new dir>

  A  NATIVE: every cell of the changed sheet outside the mouth zones and channels (the fjord-mouth generation's zone
     labels) is bit-identical in heights / cut / fill / basins / sinks; the partition differs only on the channel cells.
  B  THE CHANGE FOOTPRINT: each mouth's zone + channel (native bounding box + 3 cells) mapped to lat / lon and onto the
     master (+4 px), the map grid (+2 px) and the 65-km grid (+1 cell).
  C  MASTER: every tile present in both generations is compared by its decoded hash; a tile that differs must meet a
     mouth footprint, and inside it every field outside the footprint must be bit-identical (pixel locality).
  D  MAP GRID: the same at 32,768 x 15,360.
  E  65-KM GRID: world_stitch_v2.npz and physics_mask_v2.npz differ only inside the footprints.
  F  THE MOUTHS ON THE MASTER, base vs new: fjord point and sea point in one 4-connected f_ocean >= 0.5 component (the base
     is expected CLOSED, the new OPEN).
  G  The land-area change on the master inside the footprints vs the native channel area (reported, not gated).
Writes delta_report.json; refuses nothing but prints DELTA_OK / DELTA_RED. Tiles absent from either index are counted,
not compared (a partial smoke index).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
_PARENTS = Path(__file__).resolve().parents
_CAND = _PARENTS[3] if len(_PARENTS) > 3 else HERE
PROJECT = _CAND if (_CAND / "v3_new_world").exists() else Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
SCRIPTS = PROJECT / "v3_new_world/modeling/scripts"
for _p in (str(HERE), str(SCRIPTS)):
    if _p not in sys.path:
        sys.path.append(_p)
import cearoi_world_stitch_lib_v1 as L  # noqa: E402

ARR = ("elev_integrity", "integrity_cut", "integrity_fill", "integrity_basins", "integrity_sinks")
PART = ("cls", "lake_id", "valley_id", "corridor_id", "land_final")
FIELDS = [f for f, _ in L.MASTER_FIELDS]


def footprints(slug, mouth_dir, pad_cells=3):
    rep = json.loads((Path(mouth_dir) / "report.json").read_text(encoding="utf-8"))
    zones = np.load(Path(mouth_dir) / rep["outputs"]["zones"])
    geo = L.G3.sheet_geom(slug)
    H, W = zones.shape
    out = []
    for m in rep["mouths"]:
        lab = m["window"]["label"]
        sel = (zones == lab)
        ch_y, ch_x = np.nonzero(sel | ((zones == 255) & ndimage.binary_dilation(sel, np.ones((3, 3), bool), iterations=6)))
        y0, y1 = max(0, ch_y.min() - pad_cells), min(H - 1, ch_y.max() + pad_cells)
        x0, x1 = max(0, ch_x.min() - pad_cells), min(W - 1, ch_x.max() + pad_cells)
        ys = np.array([y0, y0, y1, y1, (y0 + y1) / 2, y0, y1, (y0 + y1) / 2, (y0 + y1) / 2], float)
        xs = np.array([x0, x1, x0, x1, x0, (x0 + x1) / 2, (x0 + x1) / 2, x1, (x0 + x1) / 2], float)
        la, lo, _ = geo.forward_cells(ys, xs)
        out.append(dict(id=m["id"], native_box=[int(y0), int(y1), int(x0), int(x1)], lat=[float(la.min()), float(la.max())],
                        lon=[float(lo.min()), float(lo.max())], fjord_point=m.get("fjord_point"), sea_point=m.get("sea_point"),
                        channel_cells=m["channel_cells"]))
    return out, zones


def grid_box(grid, fp, pad):
    g = L.GRIDS[grid]
    r0 = int((L.LAT_MAX - fp["lat"][1]) / g["dlat"]) - pad
    r1 = int((L.LAT_MAX - fp["lat"][0]) / g["dlat"]) + pad + 1
    c0 = int((fp["lon"][0] % 360.0) / g["dlon"]) - pad
    c1 = int((fp["lon"][1] % 360.0) / g["dlon"]) + pad + 1
    return [max(0, r0), min(g["H"], r1), c0, c1]


def compare_grid(grid, base, new, boxes):
    bi = {t["tile_id"]: t for t in json.loads((Path(base) / "index.json").read_text(encoding="utf-8"))["tiles"]}
    ni = {t["tile_id"]: t for t in json.loads((Path(new) / "index.json").read_text(encoding="utf-8"))["tiles"]}
    common = sorted(set(bi) & set(ni))
    differing, equal, outside_bad, pix_inside = [], 0, [], {}
    for tid in common:
        b, n = bi[tid], ni[tid]
        if b["decoded_sha256"] == n["decoded_sha256"]:
            equal += 1
            continue
        differing.append(tid)
        meets = [bx for bx in boxes if bx[0] < n["y1"] and bx[1] > n["y0"] and bx[2] < n["x1"] and bx[3] > n["x0"]]
        if not meets:
            outside_bad.append([tid, "differs but meets no footprint"])
            continue
        fb, _ = L.read_tile(Path(base) / b["file"], FIELDS)
        fn, _ = L.read_tile(Path(new) / n["file"], FIELDS)
        inside = np.zeros((n["y1"] - n["y0"], n["x1"] - n["x0"]), bool)
        for bx in meets:
            inside[max(0, bx[0] - n["y0"]):max(0, bx[1] - n["y0"]), max(0, bx[2] - n["x0"]):max(0, bx[3] - n["x0"])] = True
        for k in FIELDS:
            a_, c_ = fb[k], fn[k]
            d = ~((a_ == c_) | (np.isnan(a_) & np.isnan(c_))) if a_.dtype.kind == "f" else (a_ != c_)
            if (d & ~inside).any():
                outside_bad.append([tid, k, int((d & ~inside).sum())])
            pix_inside[k] = pix_inside.get(k, 0) + int((d & inside).sum())
    return dict(tiles_base=len(bi), tiles_new=len(ni), compared=len(common), equal=equal, differing=differing,
                differing_count=len(differing), violations=outside_bad, pixels_changed_inside_by_field=pix_inside,
                pass_=not outside_bad)


def mouth_open(master, pt_f, pt_s):
    if not pt_f or not pt_s:
        return None
    g = L.GRIDS["master"]
    yF, xF = int((L.LAT_MAX - pt_f["lat"]) / g["dlat"]), int((pt_f["lon"] % 360.0) / g["dlon"])
    yS, xS = int((L.LAT_MAX - pt_s["lat"]) / g["dlat"]), int((pt_s["lon"] % 360.0) / g["dlon"])
    y0, y1 = max(0, min(yF, yS) - 64), min(g["H"], max(yF, yS) + 65)
    x0, x1 = min(xF, xS) - 64, max(xF, xS) + 65
    idx = json.loads((Path(master) / "index.json").read_text(encoding="utf-8"))["tiles"]
    win = np.zeros((y1 - y0, x1 - x0), np.float32)
    cov = np.zeros(win.shape, bool)
    for t in idx:
        if t["y1"] <= y0 or t["y0"] >= y1 or t["x1"] <= x0 or t["x0"] >= x1:
            continue
        f, _ = L.read_tile(Path(master) / t["file"], ["f_ocean"])
        ya, yb, xa, xb = max(y0, t["y0"]), min(y1, t["y1"]), max(x0, t["x0"]), min(x1, t["x1"])
        win[ya - y0:yb - y0, xa - x0:xb - x0] = f["f_ocean"][ya - t["y0"]:yb - t["y0"], xa - t["x0"]:xb - t["x0"]]
        cov[ya - y0:yb - y0, xa - x0:xb - x0] = True
    if not cov.all():
        return None
    lab, _ = ndimage.label(win >= 0.5, ndimage.generate_binary_structure(2, 1))
    a, b = int(lab[yF - y0, xF - x0]), int(lab[yS - y0, xS - x0])
    return bool(a > 0 and a == b)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k in ("slug", "fjord-mouth", "base-sheet", "new-sheet", "base-partition", "new-partition", "base-master", "new-master", "out"):
        ap.add_argument(f"--{k}", required=True)
    for k in ("base-map", "new-map", "base-stitch65", "new-stitch65"):
        ap.add_argument(f"--{k}", default=None)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED (S7-06 guard): {out} exists")
    t0 = time.time()
    slug = a.slug
    fps, zones = footprints(slug, a.fjord_mouth)
    rep = dict(producer=Path(__file__).name, date=time.strftime("%Y-%m-%d"), slug=slug, fjord_mouth=Path(a.fjord_mouth).name,
               footprints=fps, checks={})
    # A native
    allowed = zones > 0
    nat = {}
    for k in ARR:
        x = np.load(Path(a.base_sheet) / f"{slug}_{k}.npy", mmap_mode="r")
        y = np.load(Path(a.new_sheet) / f"{slug}_{k}.npy", mmap_mode="r")
        d = np.asarray(x) != np.asarray(y)
        nat[k] = dict(changed=int(d.sum()), outside_zones=int((d & ~allowed).sum()))
    chan = zones == 255
    with np.load(Path(a.base_partition) / f"{slug}_partition.npz") as P0, np.load(Path(a.new_partition) / f"{slug}_partition.npz") as P1:
        for k in PART:
            if k in P0.files:
                d = P0[k] != P1[k]
                nat[f"partition.{k}"] = dict(changed=int(d.sum()), outside_channel=int((d & ~chan).sum()))
    rep["checks"]["A_native"] = dict(arrays=nat, pass_=all(v.get("outside_zones", v.get("outside_channel", 0)) == 0 for v in nat.values()))
    # C / D master and map
    mboxes = [grid_box("master", f, 4) for f in fps]
    rep["checks"]["C_master"] = dict(compare_grid("master", a.base_master, a.new_master, mboxes), boxes=mboxes)
    if a.base_map and a.new_map:
        kboxes = [grid_box("map32k", f, 2) for f in fps]
        rep["checks"]["D_map32k"] = dict(compare_grid("map32k", a.base_map, a.new_map, kboxes), boxes=kboxes)
    # E the 65-km grid
    if a.base_stitch65 and a.new_stitch65:
        pboxes = [grid_box("physics65", f, 1) for f in fps]
        e = {}
        for fn in ("world_stitch_v2.npz", "physics_mask_v2.npz"):
            with np.load(Path(a.base_stitch65) / fn) as A_, np.load(Path(a.new_stitch65) / fn) as B_:
                for k in A_.files:
                    x, y = A_[k], B_[k]
                    if x.shape != (L.GRIDS["physics65"]["H"], L.GRIDS["physics65"]["W"]):
                        e[f"{fn}:{k}"] = dict(equal=bool(np.array_equal(x, y, equal_nan=x.dtype.kind == "f")), gridded=False)
                        continue
                    d = ~((x == y) | (np.isnan(x) & np.isnan(y))) if x.dtype.kind == "f" else (x != y)
                    inside = np.zeros(d.shape, bool)
                    for bx in pboxes:
                        inside[bx[0]:bx[1], max(0, bx[2]):bx[3]] = True
                    e[f"{fn}:{k}"] = dict(changed=int(d.sum()), outside=int((d & ~inside).sum()))
        rep["checks"]["E_stitch65"] = dict(arrays=e, boxes=pboxes,
                                           pass_=all(v.get("outside", 0) == 0 and v.get("equal", True) for v in e.values()))
    # F the mouths on the master
    fm = {f["id"]: dict(base=mouth_open(a.base_master, f["fjord_point"], f["sea_point"]),
                        new=mouth_open(a.new_master, f["fjord_point"], f["sea_point"])) for f in fps}
    rep["checks"]["F_mouths_on_master"] = dict(mouths=fm, pass_=None if any(v["new"] is None for v in fm.values())
                                               else all(v["new"] for v in fm.values()))
    # G the land change inside the footprints (reported)
    geo = L.G3.sheet_geom(slug)
    cy, cx = np.nonzero(chan)
    _, _, ar = geo.forward_cells(cy.astype(float), cx.astype(float))
    rep["checks"]["G_area"] = dict(native_channel_km2=float(ar.sum()), note="the master's land change inside the footprints is "
                                   "read from the differing tiles' stats by the checker (sampling spreads it; not gated)")
    gates = {k: v.get("pass_") for k, v in rep["checks"].items() if "pass_" in v}
    rep["gates"] = gates
    rep["seconds"] = round(time.time() - t0, 1)
    out.mkdir(parents=True)
    (out / "delta_report.json").write_text(json.dumps(rep, indent=1, default=float), encoding="utf-8")
    ok = all(v is not False for v in gates.values())
    print(("DELTA_OK" if ok else "DELTA_RED"), gates, f"({rep['seconds']} s)")


if __name__ == "__main__":
    main()
