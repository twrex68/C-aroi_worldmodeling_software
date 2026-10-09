"""test_stitch_independence_more_v1.py -- tile independence on the hard cases (Agent N, 2026-10-01):
  * a ROTATED, FINE sheet where the anti-alias Gaussian is active (Maris, rot 83 deg, 0.11-0.64 km cells);
  * the Minith junction (two sources, Arisca-Ulthwain + LP, their 0.34 deg overlap strip);
  * the 0/360 SEAM on Polnaria (azeq: per-256-block footprints): a window straddling the seam vs the two edge tiles;
  * Titha (the Farhold group frame against Arisca-Ulthwain).
Each: one monolithic window vs the normal 2,048 tiles vs 512-px subdivisions vs a shifted window -> bit-identical fields.
    python test_stitch_independence_more_v1.py --manifest <dir> --out <report.json>
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cearoi_world_stitch_lib_v1 as L  # noqa: E402

CASES = {"maris_rotated_fine": (70.0, 135.0), "minith_two_sources": (-11.09, 60.2), "titha_group_frame": (-7.67, 13.58)}


def eq(a, b):
    return bool(np.array_equal(a, b, equal_nan=True)) if a.dtype.kind == "f" else bool(np.array_equal(a, b))


def compare(srcs, Y0, Y1, X0, X1):
    mono, _ = L.sample_block("master", Y0, Y1, X0, X1, srcs)
    res = {}
    # 2,048 cores aligned to the global schedule inside the window
    norm = {k: np.empty_like(v) for k, v in mono.items()}
    sub = {k: np.empty_like(v) for k, v in mono.items()}
    for ya in range(Y0, Y1, 2048):
        for xa in range(X0, X1, 2048):
            yb, xb = min(Y1, ya + 2048), min(X1, xa + 2048)
            f, _ = L.sample_block("master", ya, yb, xa, xb, srcs)
            for k, v in f.items():
                norm[k][ya - Y0:yb - Y0, xa - X0:xb - X0] = v
            for yc in range(ya, yb, 512):
                for xc in range(xa, xb, 512):
                    yd, xd = min(yb, yc + 512), min(xb, xc + 512)
                    g, _ = L.sample_block("master", yc, yd, xc, xd, srcs)
                    for k, v in g.items():
                        sub[k][yc - Y0:yd - Y0, xc - X0:xd - X0] = v
    sy, sx = 333, 901
    sh, _ = L.sample_block("master", Y0 + sy, Y0 + sy + 1024, X0 + sx, X0 + sx + 1024, srcs)
    for k in mono:
        res[k] = dict(normal=eq(norm[k], mono[k]), subdivided=eq(sub[k], mono[k]),
                      shifted=eq(sh[k], mono[k][sy:sy + 1024, sx:sx + 1024]))
    land = float((mono["f_dry"] + mono["f_lake"]).mean())
    return res, land


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    man = json.loads((Path(a.manifest) / "stitch_input_manifest.json").read_text(encoding="utf-8"))
    deps = {d["tile_id"]: d for d in json.loads((Path(a.manifest) / "tile_dependencies.json").read_text(encoding="utf-8"))["master"]}
    g = L.GRIDS["master"]
    rep = {}
    for name, (la, lo) in CASES.items():
        y = int((L.LAT_MAX - la) / g["dlat"]); x = int(lo / g["dlon"])
        ty, tx = y // 2048, x // 2048
        Y0, X0 = ty * 2048, tx * 2048
        Y1, X1 = min(g["H"], Y0 + 4096), min(g["W"], X0 + 4096)
        tids = [t["tile_id"] for t in L.tiles("master") if Y0 <= t["y0"] < Y1 and X0 <= t["x0"] < X1]
        slugs = sorted(set(s for t in tids for s in deps[t]["sources"]))
        srcs = L.load_sources(man, slugs=slugs)
        res, land = compare(srcs, Y0, Y1, X0, X1)
        sig = {s.slug: [round(v, 4) for v in L.source_sigma(s, "master")[2]] if s.geo.kind == "affine" else "per-256-block" for s in srcs}
        rep[name] = dict(window=[Y0, Y1, X0, X1], sources=slugs, sigma_native_px=sig, land_share=land,
                         all_equal=all(all(v.values()) for v in res.values()), fields=res)
        print(name, rep[name]["all_equal"], slugs, sig, flush=True)
    # the 0/360 seam: a window straddling it (columns W-1024 .. W+1024, wrapped) vs the two edge tiles
    W = g["W"]
    ty = int((L.LAT_MAX + 83.0) / g["dlat"]) // 2048
    Y0, Y1 = ty * 2048, min(g["H"], ty * 2048 + 2048)
    srcs = L.load_sources(man, slugs=["polnaria"])
    win, _ = L.sample_block("master", Y0, Y1, W - 1024, W + 1024, srcs)
    east, _ = L.sample_block("master", Y0, Y1, 0, 2048, srcs)
    west, _ = L.sample_block("master", Y0, Y1, 92160, W, srcs)
    seam = {k: dict(west_part=eq(win[k][:, :1024], west[k][:, -1024:]), east_part=eq(win[k][:, 1024:], east[k][:, :1024]))
            for k in win}
    d = np.abs(np.nan_to_num(win["z_dry"][:, 1023].astype(np.float64)) - np.nan_to_num(win["z_dry"][:, 1024].astype(np.float64)))
    dd = np.abs(np.diff(np.nan_to_num(win["z_dry"].astype(np.float64)), axis=1))
    rep["seam_0_360_polnaria"] = dict(rows=[Y0, Y1], all_equal=all(all(v.values()) for v in seam.values()), fields=seam,
                                      dz_across_seam_p99=float(np.percentile(d, 99)),
                                      dz_adjacent_columns_p99_elsewhere=float(np.percentile(dd, 99)))
    print("seam", rep["seam_0_360_polnaria"]["all_equal"], rep["seam_0_360_polnaria"]["dz_across_seam_p99"],
          rep["seam_0_360_polnaria"]["dz_adjacent_columns_p99_elsewhere"], flush=True)
    rep["ALL_OK"] = all(v["all_equal"] for v in rep.values() if isinstance(v, dict))
    Path(a.out).write_text(json.dumps(rep, indent=1, default=str), encoding="utf-8")
    print("ALL_OK" if rep["ALL_OK"] else "FAILED")


if __name__ == "__main__":
    main()
