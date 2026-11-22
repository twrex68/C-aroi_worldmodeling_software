"""Locate named inventory islands inside enclosed gaps in the accepted sea maps."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
import cearoi_metric_v1 as planet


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
    ctl = read(Path(__file__).with_name("CONTROL.json"))
    paths = {Path(k).name: args.root / k for k in ctl["source_sha256"]}
    for k in ("inventory.json", "MARINE_CONTROLS.json"):
        assert digest(paths[k]) == ctl["source_sha256"][paths[k].relative_to(args.root).as_posix()]
    bodies = [r for r in read(paths["inventory.json"])["islands"] if r["sheet"] == "lp"]
    controls = read(paths["MARINE_CONTROLS.json"])
    cases = {}
    for sea in ("Libera", "Kunis"):
        item = next(r for r in controls["inputs"] if sea.lower()+"_boundary_registration.json" in r["path"])
        assert digest(args.root / item["path"]) == item["sha256"]
        rec = read(args.root / item["path"])
        reg, fill = rec["registration"], rec["candidate_fill"]
        mask_path = args.root / fill["mask_path"]
        assert digest(mask_path) == fill["mask_sha256"] and reg["scale"] == 1
        with Image.open(mask_path) as image:
            wet = np.array(image.convert("L")) != 0
        # Use eight-connected gaps: diagonal contact with the exterior disqualifies an island.
        labels, _ = ndimage.label(~wet, np.ones((3, 3), bool))
        outside = set(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
        width, height = reg["world_size_px"]
        ox, oy = reg["translation_world_x"], reg["translation_world_y"]
        dlon, dlat = 360 / width, 2 * planet.WORLD_LAT_MAX / height
        near = {}
        for body in bodies:
            x = int(np.floor(body["lon"] / dlon)) - ox
            y = int(np.floor((planet.WORLD_LAT_MAX - body["lat"]) / dlat)) - oy
            if 0 <= y < wet.shape[0] and 0 <= x < wet.shape[1]:
                label = int(labels[y, x])
                if label and label not in outside:
                    near.setdefault(label, []).append((body, y, x))
        matches = []
        for label, hits in near.items():
            if len(hits) != 1:
                continue
            body, y, x = hits[0]
            if not body["gazetteer_id"] or body["name"] in (None, "", "Unnamed"):
                continue
            yy, xx = np.where(labels == label)
            area = float(planet.cell_area_km2(planet.WORLD_LAT_MAX-(oy+yy+.5)*dlat, dlat, dlon).sum())
            dx = int(np.flatnonzero(wet[y, x:])[0])
            matches.append(dict(name=body["name"], gazetteer_id=body["gazetteer_id"], body=body["body"],
                                native_bbox_yxyx=body["bbox_yxyx"], centroid_lat_lon=[body["lat"], body["lon"]],
                                map_pixels=int(yy.size), map_gap_area_km2=area, inventory_area_km2=body["area_km2"],
                                centre_world_xy=[ox+x, oy+y], east_shore_land_world_xy=[ox+x+dx-1, oy+y],
                                adjacent_sea_world_xy=[ox+x+dx, oy+y]))
        # Select one reproducible lead per sea by closest area agreement.
        chosen = min(matches, key=lambda r: (abs(np.log(r["map_gap_area_km2"]/r["inventory_area_km2"])),
                                             r["gazetteer_id"])) if matches else None
        cases[sea] = dict(unique_named_matches=len(matches), candidate=chosen, mask_sha256=fill["mask_sha256"])
    args.out.mkdir(exist_ok=True, parents=True)
    (args.out / "CONTACTS.json").write_text(json.dumps(dict(seas=cases, coordinate_tier="source map",
        native_shore_confirmed=False, terrain_created=False), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
