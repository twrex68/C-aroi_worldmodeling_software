"""Trace C2 controls around the two retained shores, without carving terrain.

REUSE CHECK: rc21 defines strict native C2 descent using great-circle step
lengths and sanctioned sinks. Use the same tie order, the v17d partition's
water roles and the accepted source mask to identify each receiving water.
"""
import argparse
from functools import lru_cache
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
import cearoi_metric_v1 as planet
import cearoi_sheet_geom_v2 as sheets


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser()
    for key in ("root", "work", "out"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    here = Path(__file__).parent
    native = read(here/"check_r2/out/NATIVE.json")
    source = read(here.parent/"fq21/native_r2/out/BINDING.json")["sources"]
    sink = read(here.parent/"fq21/native_r4/out/CROSSWALK.json")["c2_sources"]["sinks"]
    for ref in [source["parent"], source["partition"], sink]:
        assert sha(args.root / ref["path"]) == ref["sha256"]
    z = np.load(args.root/source["parent"]["path"], mmap_mode="r")
    sinks = np.load(args.root/sink["path"], mmap_mode="r")
    with np.load(args.root/source["partition"]["path"]) as arch:
        cls, lake = arch["cls"], arch["lake_id"]
    geo = sheets.sheet_geom("lp")
    dy, dx = np.array([(i,j) for i in (-1,0,1) for j in (-1,0,1) if i or j]).T

    @lru_cache(maxsize=None)
    def step(y, x):
        if cls[y,x] in (0,1,2) or lake[y,x] or sinks[y,x]:
            return None
        ys, xs = y+dy, x+dx
        lengths = planet.gc_km(*geo.latlon(y,x), *geo.latlon(ys,xs))
        grades = (float(z[y,x])-z[ys,xs].astype(float))/lengths
        direction = int(np.argmax(grades))
        if grades[direction] > 0:
            return int(ys[direction]), int(xs[direction])
        return None

    results = {}
    inputs = read(here.parent/"fm14/marine_r1/out/MARINE_CONTROLS.json")["inputs"]
    loc = read(here/"locator_r1/out/CONTACTS.json")["seas"]
    for sea, info in native["contacts"].items():
        anchor = tuple(info["existing_native_contact"]["island_yx"])
        reg_file = next(v for v in inputs if sea.lower()+"_boundary_registration.json" in v["path"])
        assert sha(args.root/reg_file["path"]) == reg_file["sha256"]
        registration = read(args.root/reg_file["path"])
        reg = registration["registration"]
        mask = args.root / registration["candidate_fill"]["mask_path"]
        assert sha(mask) == loc[sea]["mask_sha256"]
        with Image.open(mask) as image:
            wet = np.asarray(image.convert("L")) != 0
        y0,x0,y1,x1 = loc[sea]["candidate"]["native_bbox_yxyx"]
        region = np.s_[y0:y1, x0:x1]
        label, _ = ndimage.label((cls[region]>=4)&(lake[region]==0), np.ones((3,3),bool))
        body = label[anchor[0]-y0,anchor[1]-x0]
        island = label == body
        assert body and island.sum() == info["native_component_cells"]
        best = None
        starts = 0
        for y, x in zip(*np.where(island)):
            start = (int(y+y0),int(x+x0))
            if max(abs(start[0]-anchor[0]),abs(start[1]-anchor[1])) > 12:
                continue
            starts += 1
            path = [start]
            while (nxt := step(*path[-1])) is not None:
                assert z[nxt] < z[path[-1]]
                path.append(nxt)
            end = path[-1]
            if len(path) < 3 or cls[end] != 0 or lake[end]:
                continue
            lat,lon = geo.latlon(*end)
            w,h = reg["world_size_px"]
            wx,wy = int(lon*w/360), int((planet.WORLD_LAT_MAX-lat)*h/(2*planet.WORLD_LAT_MAX))
            if not wet[wy-reg["translation_world_y"],wx-reg["translation_world_x"]]:
                continue
            target = info["existing_native_contact"]["sea_yx"]
            rank = ((end[0]-target[0])**2 + (end[1]-target[1])**2, -len(path), start)
            if best is None or rank < best[0]:
                best = (rank, path, [wx,wy])
        witness = None
        if best is not None:
            _, path, world = best
            ys, xs = np.array(path).T
            la,lo = geo.latlon(ys,xs)
            heights = z[ys,xs]
            witness = dict(native_path_yx=path, height_m=heights.tolist(), terminal_world_xy=world,
                           length_km=float(planet.gc_km(la[:-1],lo[:-1],la[1:],lo[1:]).sum()),
                           drop_m=float(heights[0])-float(heights[-1]),
                           selected_edge_exact=path[-2]==anchor and list(path[-1])==info["existing_native_contact"]["sea_yx"])
        results[sea] = dict(name=info["name"], distinct_island_starts_tested=starts, witness=witness)
    args.out.mkdir(exist_ok=True,parents=True)
    (args.out/"ROUTES.json").write_text(json.dumps(dict(results=results, marine_depth_measured=False,
        authored_river_claimed=False, sink_sha256=sink["sha256"]),indent=2)+"\n")


if __name__ == "__main__":
    main()
