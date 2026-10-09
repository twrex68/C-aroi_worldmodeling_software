"""R5-2: bounded refit with a like-for-like (lake-excluded) area match.

Only the BASELINE changes. `search()` from refit_registration_v1 is reused unmodified, as
R5-2 requires, so results stay comparable with the hill_art_v3 run.

The bug (R5-2): `geom.baseline_transform` derives nominal scale as
    sqrt(target.sum() / full_land.sum())
where the source includes lakes and the world target paints interior water as ocean. The
initial guess is therefore too small by ~1/sqrt(1-L), and the bounded search must spend its
+-6% budget recovering that before it can refine anything. LP (5.48% lakes) exhausts it.

The fix: derive scale and centroid from land & ~lakes on the source side, against the
lake-free world target. Frame geometry -- reduction, reflect, rotation, crop box -- still
comes from the FULL continental footprint, because the full footprint is what gets placed;
only the area/centroid statistics become like-for-like.

Nothing is adopted. Candidate transforms remain proposals pending visual review.
"""
import argparse, json, sys, time
from dataclasses import asdict
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "ChatGPT/physical_model/scripts"))
import c1_registration_review_v1 as geom
from refit_registration_v1 import search
from connected_components_v2 import components
geom.components = components

VERSION = "c1_refit_drymatched_v1"


def drymatched_baseline(full_land, lakes, target, reflect, angle, reduction=8):
    """Like-for-like area match. Frame from full land; scale and centroid from dry land."""
    if full_land.shape != lakes.shape:
        raise ValueError("Land and freshwater masks must share a frame")
    if np.any(lakes & ~full_land):
        raise ValueError("Freshwater must remain part of the continental footprint")
    reduced = tuple(max(1, n // reduction) for n in full_land.shape)

    def to_frame(m):
        a = geom.nearest_resize(m, reduced)
        if reflect:
            a = a[:, ::-1]
        return geom.rotate_nearest(a, angle)

    full = to_frame(full_land)
    dry = to_frame(full_land & ~lakes)
    box = geom.bbox(full)
    y0, y1, x0, x1 = box
    full, dry = full[y0:y1, x0:x1], dry[y0:y1, x0:x1]
    if not dry.sum():
        raise ValueError("Dry-land mask is empty; cannot area-match")
    scale = float(np.sqrt(target.sum() / dry.sum()))
    shape = tuple(max(1, round(n * scale)) for n in full.shape)
    offset = tuple(int(round(v)) for v in
                   geom.centroid(target) - geom.centroid(geom.nearest_resize(dry, shape)))
    return geom.Transform(tuple(full_land.shape), reduced, bool(reflect), float(angle),
                          box, shape, offset, tuple(target.shape), scale)


def run(slug, mask_path, targets_path, output):
    start = time.perf_counter()
    targets = json.loads(targets_path.read_text(encoding="utf-8"))
    world_path = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy"
    if geom.sha256(world_path) != targets["world_mask_sha256"]:
        raise ValueError("Component IDs cannot be applied to a different world mask")
    with np.load(mask_path, allow_pickle=False) as z:
        land, lakes, extraction_meta = z["land"], z["lakes"], str(z["_meta"])
    if land.dtype != bool or lakes.dtype != bool:
        raise ValueError("Expected boolean native land and freshwater masks")
    world = np.load(world_path, allow_pickle=False)
    labeling = world.copy()
    labeling[int(112 / 120 * world.shape[0]):] = False
    labels, _ = geom.components(labeling)
    target = np.isin(labels, targets["targets"][slug]["world_components"])
    fits_path = PROJECT / "v3_new_world/modeling/intermediates/rotate_fits.json"
    fit = json.loads(fits_path.read_text(encoding="utf-8"))[slug]

    prior = geom.baseline_transform(land, target, fit["reflect"], fit["rot"])
    baseline = drymatched_baseline(land, lakes, target, fit["reflect"], fit["rot"])

    output.mkdir(parents=True, exist_ok=False)
    with (output / "trials.jsonl").open("x", encoding="utf-8") as stream:
        candidate, best, trials = search(
            geom.nearest_resize(land, baseline.reduced_shape), land.shape, target, baseline, stream)

    geometry = geom.read_geometry(PROJECT / "v3_new_world/CEAROI_V3_CONSTANTS.md")
    report = {
        "_meta": f"{VERSION}; lake-excluded area match per R5-2; search unchanged; proposal only",
        "slug": slug, "extraction_meta": extraction_meta, "trials": trials, "best_trial": best,
        "scale_derivation": {
            "prior_nominal_scale": prior.nominal_scale,
            "drymatched_nominal_scale": baseline.nominal_scale,
            "correction_applied": baseline.nominal_scale / prior.nominal_scale,
            "lake_fraction_of_land": float(lakes.sum() / land.sum()),
            "absolute_scale_prior_run": None,
            "absolute_scale_this_run": baseline.nominal_scale * best["scale_factor"],
        },
        "results": {},
        "inputs": {str(p): geom.sha256(p) for p in
                   (mask_path, targets_path, world_path, fits_path, Path(__file__))},
    }
    panels = []
    for name, transform in (("initial", baseline), ("candidate", candidate)):
        (output / f"{name}_transform.json").write_text(json.dumps(asdict(transform), indent=2), encoding="utf-8")
        placed, freshwater = transform.apply(land), transform.apply(lakes)
        report["results"][name], _, _ = geom.evaluate(placed, freshwater, target, world, geometry)
        rgb = np.full((*world.shape, 3), (242, 239, 233), np.uint8)
        rgb[world] = (185, 192, 177); rgb[target] = (80, 120, 200)
        rgb[placed] = (215, 70, 55); rgb[placed & target] = (65, 100, 65)
        rgb[freshwater] = (145, 95, 180)
        panels.append(Image.fromarray(rgb))
    report["search_boundary_hit"] = bool(
        abs(candidate.rotation_deg - baseline.rotation_deg) >= 9.99 or
        best["scale_factor"] <= .94001 or best["scale_factor"] >= 1.05999 or
        max(map(abs, best["translation_from_centroid_yx"])) == 4)
    report["elapsed_seconds"] = round(time.perf_counter() - start, 1)

    canvas = Image.new("RGB", (world.shape[1], world.shape[0] * 2 + 90), "#f2efe9")
    draw = ImageDraw.Draw(canvas)
    draw.text((12, 10), f"{slug}: dry-matched initial / bounded candidate; neither approved", fill="black")
    draw.text((12, 30), "Green overlap; red detail only; blue target only; purple freshwater; grey other land", fill="black")
    for i, panel in enumerate(panels):
        canvas.paste(panel, (0, 70 + i * world.shape[0]))
    canvas.save(output / "placement_review.png")
    (output / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"{slug}: nominal x{report['scale_derivation']['correction_applied']:.4f}, "
          f"best factor {best['scale_factor']:.3f}, bound={report['search_boundary_hit']}, "
          f"IoU {report['results']['initial']['iou_freshwater_excluded_fixed_transform']:.3f}"
          f"->{report['results']['candidate']['iou_freshwater_excluded_fixed_transform']:.3f}, "
          f"{report['elapsed_seconds']}s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--masks", required=True, type=Path)
    ap.add_argument("--targets", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    a = ap.parse_args()
    run(a.slug, a.masks, a.targets, a.output)
