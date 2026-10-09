"""Refit explicit fresh masks against corrected targets; no implicit RF1 mask load.

Uses the previously authorized bounded search unchanged. New source frames are
read from the supplied arrays. Candidate transforms require visual review.
"""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import c1_registration_review_v1 as geom
from refit_registration_v1 import search
from connected_components_v2 import components
geom.components = components

def run(slug, mask_path, targets_path, output):
    targets = json.loads(targets_path.read_text(encoding="utf-8"))
    world_path = geom.PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy"
    if geom.sha256(world_path) != targets["world_mask_sha256"]:
        raise ValueError("Component IDs cannot be applied to a different world mask")
    with np.load(mask_path, allow_pickle=False) as z:
        land = z["land"]
        lakes = z["lakes"]
        extraction_meta = str(z["_meta"])
    if land.dtype != bool or lakes.dtype != bool or land.shape != lakes.shape:
        raise ValueError("Expected matching boolean native land and freshwater masks")
    if np.any(lakes & ~land):
        raise ValueError("Freshwater must remain part of the continental footprint")
    world = np.load(world_path, allow_pickle=False)
    labeling = world.copy()
    labeling[int(112 / 120 * world.shape[0]):] = False
    labels, _ = geom.components(labeling)
    target = np.isin(labels, targets["targets"][slug]["world_components"])
    fits_path = geom.PROJECT / "v3_new_world/modeling/intermediates/rotate_fits.json"
    fit = json.loads(fits_path.read_text(encoding="utf-8"))[slug]
    baseline = geom.baseline_transform(land, target, fit["reflect"], fit["rot"])
    output.mkdir(parents=True, exist_ok=False)
    with (output / "trials.jsonl").open("x", encoding="utf-8") as stream:
        candidate, best, trials = search(geom.nearest_resize(land, baseline.reduced_shape), land.shape, target, baseline, stream)
    constants = geom.PROJECT / "v3_new_world/CEAROI_V3_CONSTANTS.md"
    geometry = geom.read_geometry(constants)
    report = {"_meta": "refit_registration_v2; explicit masks and corrected target; proposal only",
              "slug": slug, "extraction_meta": extraction_meta, "trials": trials,
              "best_trial": best, "results": {},
              "inputs": {str(p): geom.sha256(p) for p in (mask_path, targets_path, world_path, fits_path, constants, Path(__file__))}}
    panels = []
    for name, transform in (("initial", baseline), ("candidate", candidate)):
        (output / f"{name}_transform.json").write_text(json.dumps(asdict(transform), indent=2), encoding="utf-8")
        placed, freshwater = transform.apply(land), transform.apply(lakes)
        report["results"][name], _, _ = geom.evaluate(placed, freshwater, target, world, geometry)
        rgb = np.full((*world.shape, 3), (242, 239, 233), np.uint8)
        rgb[world] = (185, 192, 177)
        rgb[target] = (80, 120, 200)
        rgb[placed] = (215, 70, 55)
        rgb[placed & target] = (65, 100, 65)
        rgb[freshwater] = (145, 95, 180)
        panels.append(Image.fromarray(rgb))
    report["search_boundary_hit"] = bool(abs(candidate.rotation_deg - baseline.rotation_deg) >= 9.99 or
        best["scale_factor"] <= .94001 or best["scale_factor"] >= 1.05999 or
        max(map(abs, best["translation_from_centroid_yx"])) == 4)
    canvas = Image.new("RGB", (world.shape[1], world.shape[0] * 2 + 90), "#f2efe9")
    draw = ImageDraw.Draw(canvas)
    draw.text((12, 10), f"{slug}: initial placement / bounded candidate; neither approved", fill="black")
    draw.text((12, 30), "Green overlap; red detail only; blue target only; purple freshwater; grey other land", fill="black")
    for i, panel in enumerate(panels):
        canvas.paste(panel, (0, 70 + i * world.shape[0]))
    canvas.save(output / "placement_review.png")
    (output / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--masks", required=True, type=Path)
    ap.add_argument("--targets", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    run(args.slug, args.masks, args.targets, args.output)
