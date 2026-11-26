"""Check the two island leads against the retained native partition and C2 heights.

REUSE CHECK: use the island inventory's component definition and geometry, and
fq21's hashed LP partition and C2 parent. Return an existing dry/ocean edge at
each location. No coastline, sea polygon or depth field is constructed.
"""
import argparse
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


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser()
    for key in ("root", "work", "out"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    here = Path(__file__).parent
    rf = args.root / "v3_new_world/modeling/intermediates/rf1"
    sources = read(here.parent / "fq21/native_r2/out/BINDING.json")["sources"]
    source_hashes = {}
    for key in ("partition", "parent"):
        source_hashes[key] = digest(args.root / sources[key]["path"])
        assert source_hashes[key] == sources[key]["sha256"]
    inventory = rf / "island_inventory_20260926_v2/inventory.json"
    source_hashes["inventory"] = digest(inventory)
    assert source_hashes["inventory"] == read(here / "CONTROL.json")["source_sha256"][inventory.relative_to(args.root).as_posix()]
    islands = {r["gazetteer_id"]: r for r in read(inventory)["islands"] if r["sheet"] == "lp" and r["gazetteer_id"]}
    geometry = sheets.sheet_geom("lp")
    source_hashes["transform"] = digest(sheets.REFIT / "lp/candidate_transform.json")
    assert source_hashes["transform"] == "c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d"
    with np.load(args.root / sources["partition"]["path"], allow_pickle=False) as pack:
        cls, lake = pack["cls"], pack["lake_id"]
    z = np.load(args.root / sources["parent"]["path"], mmap_mode="r")
    assert cls.shape == lake.shape == z.shape
    contacts = read(here / "locator_r1/out/CONTACTS.json")["seas"]
    marine_inputs = read(here.parent / "fm14/marine_r1/out/MARINE_CONTROLS.json")["inputs"]
    results = {}
    for sea, case in contacts.items():
        pick = case["candidate"]
        row = islands[pick["gazetteer_id"]]
        reg_item = next(i for i in marine_inputs if sea.lower()+"_boundary_registration.json" in i["path"])
        assert digest(args.root / reg_item["path"]) == reg_item["sha256"]
        spec = read(args.root / reg_item["path"])
        reg = spec["registration"]
        mask_path = args.root / spec["candidate_fill"]["mask_path"]
        assert digest(mask_path) == case["mask_sha256"]
        with Image.open(mask_path) as img:
            wet = np.asarray(img.convert("L")) != 0
        y0, x0, y1, x1 = row["bbox_yxyx"]
        y0, x0 = y0-1, x0-1
        sl = np.s_[y0:y1+1, x0:x1+1]
        labels, _ = ndimage.label((cls[sl] >= 4) & (lake[sl] == 0), np.ones((3, 3), bool))
        hits = np.flatnonzero(np.bincount(labels.ravel()) == row["px"])
        assert len(hits) == 1 and hits[0] != 0
        yy, xx = np.where(labels == hits[0])
        yy, xx = yy + y0, xx + x0
        assert [int(yy.min()), int(xx.min()), int(yy.max()+1), int(xx.max()+1)] == row["bbox_yxyx"]

        def map_xy(y, x):
            lat, lon = geometry.latlon(y, x)
            w, h = reg["world_size_px"]
            return ((lon * w/360).astype(int), ((planet.WORLD_LAT_MAX-lat)*h/(2*planet.WORLD_LAT_MAX)).astype(int))

        def sea_at(x, y):
            return wet[y-reg["translation_world_y"], x-reg["translation_world_x"]]

        gx, gy = map_xy(yy, xx)
        target = pick["adjacent_sea_world_xy"]
        nearest = None
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            sy, sx = yy+dy, xx+dx
            wx, wy = map_xy(sy, sx)
            valid = (cls[sy, sx] == 0) & (lake[sy, sx] == 0) & sea_at(wx, wy) & ~sea_at(gx, gy)
            if np.any(valid):
                dist_sq = (wx-target[0])**2 + (wy-target[1])**2
                i = int(np.argmin(np.where(valid, dist_sq, np.inf)))
                if nearest is None or dist_sq[i] < nearest["map_offset_px"]**2:
                    nearest = dict(map_offset_px=float(np.sqrt(dist_sq[i])), island_yx=[int(yy[i]),int(xx[i])],
                                   sea_yx=[int(sy[i]),int(sx[i])], island_world_xy=[int(gx[i]),int(gy[i])],
                                   sea_world_xy=[int(wx[i]),int(wy[i])], dry_c2_height_m=float(z[yy[i],xx[i]]))
        results[sea] = dict(gazetteer_id=pick["gazetteer_id"], name=pick["name"],
                            native_component_cells=len(yy), existing_native_contact=nearest)
    args.out.mkdir(exist_ok=True, parents=True)
    (args.out / "NATIVE.json").write_text(json.dumps(dict(sources=source_hashes, contacts=results,
        final_shoreline=False), indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
