"""Diagnostic: where does the centroid-offset optimum actually lie, beyond the +-4 search box?

Pure measurement. Adopts nothing, writes no transform, modifies no array. Sweeps translation
at the candidate rotation and scale already chosen by the bounded refit, over a wider radius,
so a pinned sheet's true optimum and its physical displacement can be put to the author.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "ChatGPT/physical_model/scripts"))
import c1_registration_review_v1 as geom
from refit_registration_v1 import overlap_score
from connected_components_v2 import components
geom.components = components


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--masks", required=True, type=Path)
    ap.add_argument("--targets", required=True, type=Path)
    ap.add_argument("--refit", required=True, type=Path, help="report.json from the bounded refit")
    ap.add_argument("--radius", type=int, default=12)
    a = ap.parse_args()

    targets = json.loads(a.targets.read_text(encoding="utf-8"))
    world_path = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy"
    world = np.load(world_path, allow_pickle=False)
    labeling = world.copy()
    labeling[int(112 / 120 * world.shape[0]):] = False
    labels, _ = geom.components(labeling)
    target = np.isin(labels, targets["targets"][a.slug]["world_components"])
    _, holes = geom.ocean_and_inland(target)
    silhouette = target | holes

    with np.load(a.masks, allow_pickle=False) as z:
        land = z["land"]
    rep = json.loads(a.refit.read_text(encoding="utf-8"))
    base = json.loads((a.refit.parent / "initial_transform.json").read_text(encoding="utf-8"))
    best = rep["best_trial"]

    reduced = geom.nearest_resize(land, tuple(base["reduced_shape"]))
    if base["reflect"]:
        reduced = reduced[:, ::-1]
    rot = geom.rotate_nearest(reduced, best["rotation_deg"])
    y0, y1, x0, x1 = geom.bbox(rot)
    cropped = rot[y0:y1, x0:x1]
    scale = base["nominal_scale"] * best["scale_factor"]
    shape = tuple(max(1, round(n * scale)) for n in cropped.shape)
    placed = geom.nearest_resize(cropped, shape)
    anchor = np.rint(geom.centroid(target) - geom.centroid(placed)).astype(int)

    r = a.radius
    grid = np.zeros((2 * r + 1, 2 * r + 1))
    for i, dy in enumerate(range(-r, r + 1)):
        for j, dx in enumerate(range(-r, r + 1)):
            grid[i, j] = overlap_score(placed, silhouette, (int(anchor[0] + dy), int(anchor[1] + dx)))
    iy, ix = np.unravel_index(int(grid.argmax()), grid.shape)
    dy, dx = iy - r, ix - r

    km_lat = 2 * 84.375 / world.shape[0] * 183.42
    km_lon = 360 / world.shape[1] * 183.42
    out = {
        "_meta": "c1_translation_probe_v1; diagnostic only; nothing adopted",
        "slug": a.slug, "radius": r,
        "rotation_deg": best["rotation_deg"], "scale_factor": best["scale_factor"],
        "bounded_best": {"translation_yx": best["translation_from_centroid_yx"],
                         "iou": best["silhouette_iou"]},
        "unbounded_best": {"translation_yx": [int(dy), int(dx)], "iou": float(grid[iy, ix])},
        "iou_gain": float(grid[iy, ix]) - best["silhouette_iou"],
        "displacement_km": {"north_south": abs(float(dy)) * km_lat,
                            "east_west": abs(float(dx)) * km_lon},
        "at_probe_edge": bool(abs(dy) == r or abs(dx) == r),
        "iou_by_dy_at_best_dx": {int(k - r): float(grid[k, ix]) for k in range(grid.shape[0])},
    }
    print(json.dumps({k: v for k, v in out.items() if k != "iou_by_dy_at_best_dx"}, indent=2))
    print("\nIoU vs north-south offset at best dx:")
    for k in range(grid.shape[0]):
        m = "  <-- unbounded best" if k == iy else ("  (bounded limit)" if abs(k - r) == 4 else "")
        print(f"  dy {k-r:+3d}  IoU {grid[k, ix]:.4f}{m}")
    (a.refit.parent / "translation_probe.json").write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
