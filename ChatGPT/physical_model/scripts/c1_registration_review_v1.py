"""Non-destructive RF1 registration diagnostics; geometry and masks stay separate."""
from __future__ import annotations

import argparse
from array import array
from collections import deque
from dataclasses import asdict, dataclass
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re

import numpy as np
from PIL import Image, ImageDraw

VERSION = "c1_registration_review_v1"
PROJECT = Path(__file__).resolve().parents[3]


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(4 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_geometry(path):
    text = Path(path).read_text(encoding="utf-8-sig")
    radius = re.search(r"\| Equatorial radius \|[^\n]*\(([\d,.]+) km\)", text)
    latitude = re.search(r"\| Latitude coverage \|[^\n]*±([\d.]+)°", text)
    longitude = re.search(r"\| Longitude coverage \|\s*([\d.]+)°", text)
    if not all((radius, latitude, longitude)):
        raise ValueError("Cannot read radius/map extent from current constants; no defaults used")
    r = float(radius[1].replace(",", ""))
    lat = float(latitude[1]); lon = float(longitude[1])
    if r <= 0 or not 0 < lat <= 90 or lon != 360:
        raise ValueError("Expected a positive radius and a full-wrap equirectangular map")
    return {"radius_km": r, "north": lat, "south": -lat, "west": 0., "east": lon}


def nearest_resize(a, shape):
    """Legacy OpenCV INTER_NEAREST indexing, without importing OpenCV."""
    y = np.arange(shape[0], dtype=np.int64) * a.shape[0] // shape[0]
    x = np.arange(shape[1], dtype=np.int64) * a.shape[1] // shape[1]
    return a[y[:, None], x[None, :]]


def rotate_nearest(a, angle):
    """ndimage-style order-0 rotation: pixel centers, reshape, constant-zero outside."""
    c, s = np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))
    # Exact quadrants avoid floating-point shape/boundary artifacts.
    if float(angle) % 90 == 0:
        c, s = round(c), round(s)
    matrix = np.array([[c, s], [-s, c]])
    h, w = a.shape
    bounds = matrix @ np.array([[0, 0, h, h], [0, w, 0, w]])
    shape = (np.ptp(bounds, axis=1) + .5).astype(int)
    offset = (np.array(a.shape) - 1) / 2 - matrix @ ((shape - 1) / 2)
    yy, xx = np.indices(shape, dtype=float)
    iy = matrix[0, 0] * yy + matrix[0, 1] * xx + offset[0]
    ix = matrix[1, 0] * yy + matrix[1, 1] * xx + offset[1]
    valid = (iy >= 0) & (ix >= 0) & (iy <= h-1) & (ix <= w-1)
    out = np.zeros(tuple(shape), dtype=a.dtype)
    out[valid] = a[np.floor(iy[valid]+.5).astype(int), np.floor(ix[valid]+.5).astype(int)]
    return out


def bbox(mask):
    y, x = np.where(mask)
    if not len(y):
        raise ValueError("Cannot register an empty mask")
    return int(y.min()), int(y.max()+1), int(x.min()), int(x.max()+1)


def centroid(mask):
    y, x = np.where(mask)
    if not len(y):
        raise ValueError("Empty centroid mask")
    return np.array([y.mean(), x.mean()])


@dataclass(frozen=True)
class Transform:
    source_shape: tuple
    reduced_shape: tuple
    reflect: bool
    rotation_deg: float
    crop_yxyx: tuple
    scaled_shape: tuple
    offset_yx: tuple
    world_shape: tuple
    nominal_scale: float

    def apply(self, field):
        """Diagnostic nearest sampling for any co-registered field; never recalibrates."""
        if tuple(field.shape) != tuple(self.source_shape):
            raise ValueError("Field does not match transform source shape")
        a = nearest_resize(field, self.reduced_shape)
        if self.reflect:
            a = a[:, ::-1]
        a = rotate_nearest(a, self.rotation_deg)
        y0, y1, x0, x1 = self.crop_yxyx
        a = nearest_resize(a[y0:y1, x0:x1], self.scaled_shape)
        out = np.zeros(self.world_shape, dtype=field.dtype)
        oy, ox = self.offset_yx
        # Longitude wraps; latitude is clipped to the documented map extent.
        for sy in range(a.shape[0]):
            ty = sy + oy
            if 0 <= ty < out.shape[0]:
                tx = (np.arange(a.shape[1]) + ox) % out.shape[1]
                if a.shape[1] > out.shape[1]:
                    raise ValueError("Transformed source is wider than the world")
                out[ty, tx] = a[sy]
        return out


def baseline_transform(full_land, target, reflect, angle, reduction=8):
    """Original full-land area-match and centroid method, before any lake exclusion."""
    reduced = tuple(max(1, n//reduction) for n in full_land.shape)
    a = nearest_resize(full_land, reduced)
    if reflect:
        a = a[:, ::-1]
    a = rotate_nearest(a, angle)
    box = bbox(a); y0, y1, x0, x1 = box
    a = a[y0:y1, x0:x1]
    scale = float(np.sqrt(target.sum()/a.sum()))
    shape = tuple(max(1, round(n*scale)) for n in a.shape)
    scaled = nearest_resize(a, shape)
    offset = tuple(int(round(v)) for v in centroid(target)-centroid(scaled))
    return Transform(tuple(full_land.shape), reduced, bool(reflect), float(angle),
                     box, shape, offset, tuple(target.shape), scale)


def components(mask, diagonal=False, wrap=False):
    """Raster-order labels, matching the legacy 4-connected target component IDs."""
    h, w = mask.shape
    # Keep the scalar flood-fill loop in Python buffers; avoid millions of
    # NumPy scalar accesses (a real-data run faulted in that native path).
    pixels = np.asarray(mask, dtype=bool).tobytes()
    labels = array("i", [0]) * (h*w); sizes = [0]
    steps = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)
             if (dy or dx) and (diagonal or abs(dy)+abs(dx) == 1)]
    for seed, present in enumerate(pixels):
        if not present or labels[seed]:
            continue
        lab = len(sizes); count = 0
        labels[seed] = lab; queue = deque([seed])
        while queue:
            cy, cx = divmod(queue.popleft(), w); count += 1
            for dy, dx in steps:
                ny, nx = cy+dy, cx+dx
                if wrap:
                    nx %= w
                if 0 <= ny < h and 0 <= nx < w:
                    index = ny*w+nx
                    if pixels[index] and not labels[index]:
                        labels[index] = lab; queue.append(index)
        sizes.append(count)
    return np.asarray(labels, dtype=np.int32).reshape(h, w), np.array(sizes)


def adjacent(mask):
    out = np.zeros_like(mask)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if not (dy or dx):
                continue
            a = np.roll(mask, (dy, dx), axis=(0, 1))
            if dy == 1:
                a[0] = False
            elif dy == -1:
                a[-1] = False
            out |= a
    return out


def ocean_and_inland(land):
    labels, sizes = components(~land, wrap=True)
    if len(sizes) == 1:
        return np.zeros_like(land), np.zeros_like(land)
    ocean = labels == int(np.argmax(sizes[1:])+1)
    return ocean, ~land & ~ocean


def sphere_points(mask, geometry):
    y, x = np.where(mask); h, w = mask.shape
    lat = np.deg2rad(geometry["north"] - (y+.5)/h*(geometry["north"]-geometry["south"]))
    lon = np.deg2rad(geometry["west"] + (x+.5)/w*(geometry["east"]-geometry["west"]))
    return np.column_stack((np.cos(lat)*np.cos(lon), np.cos(lat)*np.sin(lon), np.sin(lat)))


def nearest_km(query, reference, radius, backend="auto"):
    if not len(query):
        return np.empty(0)
    if not len(reference):
        raise ValueError("No reference coastline/ocean boundary for distance calculation")
    if backend != "numpy":
        try:
            from scipy.spatial import cKDTree
        except ImportError:
            if backend == "scipy":
                raise
        else:
            chord = cKDTree(reference).query(query)[0]
            return 2*radius*np.arcsin(np.clip(chord/2, 0, 1))
    result = np.empty(len(query))
    for start in range(0, len(query), 128):
        q = query[start:start+128]; best = np.full(len(q), np.inf)
        for rstart in range(0, len(reference), 1024):
            r = reference[rstart:rstart+1024]
            d2 = np.sum((q[:, None, :]-r[None, :, :])**2, axis=2)
            best = np.minimum(best, d2.min(axis=1))
        result[start:start+len(q)] = 2*radius*np.arcsin(np.clip(np.sqrt(best)/2, 0, 1))
    return result


def summary(values):
    if not len(values):
        return {"n": 0, "p50_km": None, "p95_km": None, "max_km": None}
    return {"n": len(values), "p50_km": float(np.median(values)),
            "p95_km": float(np.percentile(values, 95)), "max_km": float(values.max())}


def iou(a, b, valid):
    union = (a | b) & valid
    return float(((a & b) & valid).sum()/union.sum()) if union.any() else None


def evaluate(land, lakes, target, world_land, geometry, fringe_km=200.):
    other_land = world_land & ~target
    world_ocean, world_inland = ocean_and_inland(world_land)
    ignored = lakes | world_inland
    valid = ~ignored
    union = (land | target) & valid
    both = land & target & valid
    disagreement = (land ^ target) & valid
    labels, _ = components(union, diagonal=True, wrap=True)
    overlapping = np.unique(labels[both])
    detached = disagreement & ~np.isin(labels, overlapping)
    rest = disagreement & ~detached
    joint_ocean, _ = ocean_and_inland(land | target | other_land | ignored)
    ocean_edge = joint_ocean & adjacent(land | target)
    distances = nearest_km(sphere_points(rest, geometry), sphere_points(ocean_edge, geometry), geometry["radius_km"])
    fringe = np.zeros_like(land); fringe[rest] = distances <= fringe_km
    interior = rest & ~fringe
    candidate_ocean, _ = ocean_and_inland(land | other_land | lakes)
    # A one-pixel exclusion ring removes freshwater boundaries, not registration pixels.
    freshwater_ring = ignored | adjacent(ignored)
    coast_a = land & adjacent(candidate_ocean) & ~freshwater_ring
    coast_b = target & adjacent(world_ocean) & ~freshwater_ring
    a, b = sphere_points(coast_a, geometry), sphere_points(coast_b, geometry)
    forward = nearest_km(a, b, geometry["radius_km"])
    backward = nearest_km(b, a, geometry["radius_km"])
    report = {"iou_full_land_fixed_transform": iou(land, target, np.ones_like(land)),
              "iou_freshwater_excluded_fixed_transform": iou(land, target, valid),
              "ignored_cells_in_union": int(((land | target) & ignored).sum()),
              "fringe_threshold_km": fringe_km, "fringe_cells": int(fringe.sum()),
              "interior_cells": int(interior.sum()), "detached_cells": int(detached.sum()),
              "detail_coast_to_world_coast": summary(forward),
              "world_coast_to_detail_coast": summary(backward),
              "rest_to_joint_open_ocean": summary(distances),
              "cross_continent_overlap_cells": int((land & other_land).sum())}
    rgb = np.full((*land.shape, 3), (20, 26, 38), dtype=np.uint8)
    rgb[both] = (120, 125, 130); rgb[interior] = (215, 70, 55)
    rgb[fringe] = (235, 170, 40); rgb[detached] = (80, 200, 235)
    rgb[ignored & (land | target)] = (145, 95, 180)
    return report, rgb, union | (ignored & (land | target))


def checked_masks(path):
    sidecar = json.loads(Path(str(path)+".integrity.json").read_text())
    if path.stat().st_size != sidecar["bytes"] or sha256(path) != sidecar["sha256"]:
        raise ValueError(f"Input integrity failure: {path}")
    with np.load(path, allow_pickle=False) as z:
        land, lakes = z["land"], z["lakes"]
    for key, a in (("land", land), ("lakes", lakes)):
        stats = sidecar["stats"][key]
        if list(a.shape) != stats["shape"] or str(a.dtype) != stats["dtype"] or int(a.sum()) != stats["true"]:
            raise ValueError(f"Input stats failure: {path}:{key}")
    return land, lakes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slug", required=True)
    parser.add_argument("--project", type=Path, default=PROJECT)
    parser.add_argument("--candidate-transform", type=Path)
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    project = args.project.resolve(); model = project/"v3_new_world/modeling"
    rf1 = model/"intermediates/rf1"
    constants = project/"v3_new_world/CEAROI_V3_CONSTANTS.md"
    geometry = read_geometry(constants)
    paths = {"constants": constants, "world_mask": rf1/"c1/_world_land_red8.npy",
             "components": model/"intermediates/registration_components.json",
             "fits": model/"intermediates/rotate_fits.json",
             "masks": rf1/f"{args.slug}_rf1_masks.npz"}
    comp = json.loads(paths["components"].read_text())[args.slug]
    fit = json.loads(paths["fits"].read_text())[args.slug]
    world = np.load(paths["world_mask"], allow_pickle=False)
    # Historical target-ID convention, not a geographic distance or new canon rule.
    label_land = world.copy(); label_land[int(112/120*world.shape[0]):] = False
    labels, _ = components(label_land)
    ids = comp["world_components"]
    if not set(ids).issubset(set(np.unique(labels))):
        raise ValueError("Saved target IDs do not exist in cached world mask")
    target = np.isin(labels, ids)
    expected = comp["world_cells"] * (world.shape[1]/256) * (world.shape[0]/120)
    if abs(target.sum()-expected) > max(32, expected*.03):
        raise ValueError("Component-union area no longer matches saved target; review mask provenance")
    land, lakes = checked_masks(paths["masks"])
    baseline = baseline_transform(land, target, fit["reflect"], fit["rot"])
    transforms = {"baseline": baseline}
    if args.candidate_transform:
        candidate = Transform(**json.loads(args.candidate_transform.read_text()))
        if tuple(candidate.source_shape) != land.shape or tuple(candidate.world_shape) != world.shape:
            raise ValueError("Candidate source/world dimensions do not match")
        if candidate.reflect != baseline.reflect:
            raise ValueError("Candidate changes approved reflection")
        transforms["candidate"] = candidate
        paths["candidate_transform"] = args.candidate_transform
    stamp = datetime.now().strftime("%Y%m%dT%H%M%S_%f")
    out = args.output_dir or project/f"ChatGPT/physical_model/outputs/{stamp}_{args.slug}"
    out.mkdir(parents=True, exist_ok=False)
    report = {"_meta": f"{VERSION}: diagnostic only; fixed transforms, spherical distances; no canon changes",
              "slug": args.slug, "geometry": geometry,
              "inputs": {k: {"path": str(p.resolve()), "sha256": sha256(p)} for k, p in paths.items()},
              "script_sha256": sha256(__file__), "results": {}}
    for name, transform in transforms.items():
        placed_land = transform.apply(land); placed_lakes = transform.apply(lakes)
        stats, rgb, shown = evaluate(placed_land, placed_lakes, target, world, geometry)
        report["results"][name] = stats
        (out/f"{name}_transform.json").write_text(json.dumps(asdict(transform), indent=2), encoding="utf-8")
        y0, y1, x0, x1 = bbox(shown)
        crop = Image.fromarray(rgb[max(0,y0-10):y1+10, max(0,x0-10):x1+10])
        panel = Image.new("RGB", (max(660, crop.width), crop.height+70), (20,26,38))
        panel.paste(crop, (0,70)); draw = ImageDraw.Draw(panel)
        draw.text((8,8), f"{args.slug} / {name} / {VERSION}", fill="white")
        draw.text((8,28), "Grey agree | amber <=200 km | red interior | cyan detached", fill="white")
        draw.text((8,48), "Purple: freshwater excluded. Diagnostic pixels; not a physical-area statistic.", fill="white")
        panel.save(out/f"{name}_seams.png")
    (out/"report.json").write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
