"""Inspect native ground support and land-use context around the lower Hunter lead."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import traceback
from zipfile import ZipFile

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pyproj import Transformer
import rasterio
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject, transform_geom
from rasterio.windows import Window
from scipy.ndimage import gaussian_filter

from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


SOURCE_CRS = "EPSG:28356"
LEAD = (150.6331875342, -32.4858655067)


def pin(path):
    return {"path": str(path), **file_identity(path)}


def verified(record):
    path = Path(record["path"])
    assert pin(path) == record
    return path


def native_crop(stream_receipt, center):
    archive = stream_receipt["source_archive"]
    archive_path = Path(archive["path"])
    assert file_identity(archive_path) == archive["identity"]
    ascii_receipt = stream_receipt["native_ascii"]
    native_header = ascii_receipt["header"]
    top = native_header["yllcorner"] + 5 * native_header["nrows"]
    left = native_header["xllcorner"]
    c0 = int(np.floor((center[0] - 1600 - left) / 25)) * 5
    r0 = int(np.floor((top - center[1] - 1350) / 25)) * 5
    count_x, count_y = 640, 500
    assert c0 >= 0 and r0 >= 0 and c0 + count_x <= native_header["ncols"]
    assert r0 + count_y <= native_header["nrows"]
    z = np.empty((count_y, count_x), dtype=np.float64)
    digest = hashlib.sha256()
    with ZipFile(archive_path) as package, package.open(ascii_receipt["member"]) as member:
        observed_header = {}
        for _ in range(6):
            line = member.readline()
            digest.update(line)
            key, value = line.decode("ascii").split()
            observed_header[key.lower()] = float(value)
        assert observed_header == native_header
        rows = 0
        for rows, line in enumerate(member, 1):
            digest.update(line)
            if r0 < rows <= r0 + count_y:
                values = np.fromstring(line, dtype=np.float64, sep=" ")
                assert len(values) == native_header["ncols"]
                z[rows - r0 - 1] = values[c0:c0 + count_x]
        assert rows == native_header["nrows"]
    assert digest.hexdigest() == ascii_receipt["sha256"]
    source_25m = Path(stream_receipt["path"])
    assert file_identity(source_25m) == stream_receipt["identity"]
    good = np.isfinite(z) & (z != native_header["nodata_value"])
    with rasterio.open(source_25m) as ds:
        comparison = ds.read(1, window=Window(c0 // 5, r0 // 5, count_x // 5, count_y // 5))
    supported = good.reshape(count_y // 5, 5, count_x // 5, 5).all(axis=(1, 3))
    # The retained stream worker uses a contiguous 25-sample vector per footprint.
    means = z.reshape(count_y // 5, 5, count_x // 5, 5).transpose(0, 2, 1, 3)
    reconstructed = means.reshape(count_y // 5, count_x // 5, 25).mean(axis=2).astype(np.float32)
    np.testing.assert_array_equal(np.where(supported, reconstructed, -9999), comparison)
    affine = from_origin(left + c0 * 5, top - r0 * 5, 5, 5)
    return z, good, affine, [r0, c0, r0 + count_y, c0 + count_x], int(supported.sum())


def available_vectors(round_dir):
    outputs = {}
    for name in ("wollemimap_r1", "wollemimap_r3"):
        meta = load_json(round_dir / name / "out/MAPPING.json")
        outputs.update({k: v["geojson"] for k, v in meta["sources"][0]["outputs"].items() if v.get("complete")})
    return outputs


def categorical(path, key, src, shape, transform, touched=False):
    data = load_json(path, max_bytes=100000000)
    features = [f for f in data["features"] if f["geometry"]]
    names = sorted({str(f["properties"].get(key) or "Unclassified") for f in features})
    codes = {name: i + 1 for i, name in enumerate(names)}
    shapes = [(transform_geom(src, SOURCE_CRS, f["geometry"]) if src != SOURCE_CRS else f["geometry"],
               codes[str(f["properties"].get(key) or "Unclassified")]) for f in features]
    return rasterize(shapes, out_shape=shape, transform=transform, dtype="uint16",
                     all_touched=touched, fill=0), ["No mapped feature", *names]


def cross_sample(z, affine, center, endpoints):
    world = np.asarray(endpoints, float) + center
    length = np.linalg.norm(world[1] - world[0])
    p = np.linspace(world[0], world[1], int(np.ceil(length / 5)) + 1)
    c = np.floor((p[:, 0] - affine.c) / 5).astype(int)
    r = np.floor((affine.f - p[:, 1]) / 5).astype(int)
    return z[r, c], p, r, c, float(length)


def relief(z, valid):
    lo, hi = np.percentile(z[valid], (1, 99))
    filled = np.where(valid, z, lo)
    dy, dx = np.gradient(gaussian_filter(filled, 0.6), 5)
    light = (.64 + .41 * dx + .48 * dy) / np.sqrt(1 + dx * dx + dy * dy)
    gray = np.clip(61 + 100 * light + 65 * np.clip((filled - lo) / (hi - lo), 0, 1), 0, 255)
    rgb = np.stack([gray + 9, gray + 4, gray - 9], axis=-1)
    return np.where(valid[..., None], np.clip(rgb, 0, 255), (65, 72, 76)).astype(np.uint8)


def render(out, z, valid, rgb, study, works, excluded, alluvial, joins, center, affine, probes):
    w, h = 620, 484
    banner, margin = 84, 18
    image = Image.new("RGB", (3 * w + 4 * margin, banner + h + 270), "#f2ede0")
    draw = ImageDraw.Draw(image)
    title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 24)
    regular = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 15)
    ink = "#2d352b"
    draw.text((margin, 12), "Lower Hunter foothill contact", fill=ink, font=title)
    draw.text((margin, 44), "32.4859°S, 150.6332°E   |   3.2 × 2.5 km   |   North up", fill=ink, font=regular)
    shade = relief(z, valid)
    role = shade.copy()
    role[study] = .82 * shade[study] + .18 * np.array([101, 154, 110])
    role[excluded] = .56 * shade[excluded] + .44 * np.array([235, 183, 59])
    role[alluvial] = .52 * shade[alluvial] + .48 * np.array([73, 166, 177])
    role[joins] = [167, 93, 171]
    role[works] = [210, 58, 54]
    panels = (shade, rgb, role)
    headings = ("Original 5 m ground", "Retained 50 m dated optical mosaic", "Mapped role and exclusion context")
    for index, picture in enumerate(panels):
        left = margin + index * (w + margin)
        method = Image.Resampling.BICUBIC if index == 0 else Image.Resampling.NEAREST
        image.paste(Image.fromarray(picture).resize((w, h), method), (left, banner))
        draw.text((left, banner - 24), headings[index], fill=ink, font=regular)
        for label, (endpoints, line, _, _, _, _) in probes.items():
            points = list(zip(left + (endpoints[:, 0] - affine.c) / 3200 * w,
                              banner + (affine.f - endpoints[:, 1]) / 2500 * h))
            draw.line(points, fill="#fbf8e9", width=2)
            draw.text(points[0], label, font=regular, fill="#f9f9e6", stroke_width=1, stroke_fill="#27241d")
            x = left + (center[0] - affine.c) / 3200 * w
            y = banner + (affine.f - center[1]) / 2500 * h
            draw.ellipse((x - 4, y - 4, x + 4, y + 4), fill="#f9f9e6", outline="#27241d", width=1)
        draw.line([(left, banner + h + 9), (left + 500 / 3200 * w, banner + h + 9)], fill=ink, width=2)
        draw.text((left + 104, banner + h - 1), "500 m", fill=ink, font=regular)
        label, (_, line, rows, cols, span, blocked) = list(probes.items())[index]
        x = np.linspace(left, left + w, len(line))
        lo, hi = float(np.nanmin(line)), float(np.nanmax(line))
        chart_top = banner + h + 51
        y = chart_top + (hi - line) / max(1, hi - lo) * 116
        draw.text((left, chart_top - 24), f"{label} | {span/1000:.2f} km | elevation range {lo:.0f}–{hi:.0f} m",
                  fill=ink, font=regular)
        points = list(zip(x.tolist(), y.tolist()))
        draw.line(points, fill=ink, width=2)
        for t in range(1, len(x)):
            if blocked[t] or blocked[t - 1]:
                draw.line(points[t - 1:t + 1], fill="#b44931", width=3)
    draw.text((margin, image.height - 43),
              "Orange land-use exclusions | red mapped works or excluded profile segments | green previously eligible role support | blue mapped alluvium | purple map joins",
              fill=ink, font=regular)
    image.save(out / "HUNTER_NATIVE.png")


def run(out):
    evidence = out.parents[2]
    previous = evidence / "rb49"
    lead = load_json(evidence / "mw61/hunter_r1/out/HUNTER_GEOMORPHIC_CONTEXT.json")["sectors"]["wollemi_hunter"]
    assert tuple(lead["map_locators"][1][1:]) == LEAD
    center = Transformer.from_crs("EPSG:4326", SOURCE_CRS, always_xy=True).transform(*LEAD)
    assert declared.record()["declaration"]["kind"] == "earth_reference_data"
    stream = previous / "nswstream_r3/out/READBACK.json"
    z, valid, affine, window, count25 = native_crop(load_json(stream), center)
    meta = load_json(previous / "wollemiobs_r2/out/EVIDENCE.json")
    optical = verified(meta["optical"])
    context = verified({**meta["source_grid"]["identity"], "path": meta["source_grid"]["path"]})
    support_file = previous / "wollemiqual_r2/out/ROLE_SUPPORT.npz"
    with rasterio.open(context) as ds:
        ctx_affine = ds.transform
    with rasterio.open(optical) as ds:
        assert ds.transform == ctx_affine
        rgb = np.zeros((ds.count, *z.shape), dtype=np.uint8)
        for index, band in enumerate(rgb, 1):
            reproject(rasterio.band(ds, index), band, dst_transform=affine, dst_crs=SOURCE_CRS,
                      resampling=Resampling.nearest)
    available = rgb[3] > 0
    colors = np.moveaxis(rgb[:3], 0, -1)
    colors[~available] = [65, 72, 76]
    masks = {}
    with np.load(support_file) as support:
        for key in ("observed_mapped_ground", "map_join", "source_owner", "landscape_code"):
            values = np.zeros(z.shape, dtype="uint8")
            reproject(support[key].astype("uint8"), values, src_transform=ctx_affine, src_crs=SOURCE_CRS,
                      dst_transform=affine, dst_crs=SOURCE_CRS, resampling=Resampling.nearest)
            masks[key] = values
    vectors = available_vectors(previous)
    works = np.zeros_like(valid)
    works_counts = {}
    for name in ("roads", "fire_trails", "railways", "runways"):
        mask, _ = categorical(verified(vectors[name]), name, "EPSG:4326", z.shape, affine, touched=True)
        works_counts[name] = int(np.count_nonzero(mask))
        works |= mask > 0
    land, land_names = categorical(verified(vectors["land_use_2017"]), "Secondary",
                                  "EPSG:4326", z.shape, affine)
    nat = np.isin(land, [i for i, name in enumerate(land_names) if name.startswith(("1.", "2.1."))])
    excluded = ~nat
    georec = load_json(evidence / "mw61/regional_r1/out/REGIONAL_PRIMARY.json")["surface"]["source"]
    geo, geo_names = categorical(verified(georec), "unit_name", SOURCE_CRS, z.shape, affine)
    alluvial = np.isin(geo, [i for i, name in enumerate(geo_names) if "alluv" in name.lower()])
    joins = masks["map_join"] > 0
    receipt = {
        "scope": "Retained-source audit, not a new source approval or calibration",
        "lead_lon_lat": LEAD, "stage": "evidence for internal visual assessment",
        "native_grid_m": 5, "a_h_d": "AHD71 per retained source metadata",
        "window_native_yxyx": window, "native_shape": z.shape, "native_valid_cells": int(valid.sum()),
        "native_archive": load_json(stream)["source_archive"], "stream_receipt": pin(stream),
        "native_crc_and_member_digest_exact": True, "averaged_25m_exact": True,
        "supported_25m_cells": count25, "works_cells": works_counts,
        "mapped_alluvium_native_cells": int(alluvial.sum()),
        "regional_map_join_native_cells": int(joins.sum()),
        "source_owners": dict(Counter(map(int, masks["source_owner"].flat))),
        "available_dated_optical_native_cells": int(available.sum()),
        "optical_effective_support_m": 50,
        "land_use_2017": {land_names[int(k)]: int(v) for k, v in Counter(map(int, land.flat)).items()},
        "mapped_surface_geology": {geo_names[int(k)]: int(v) for k, v in Counter(map(int, geo.flat)).items()},
        "prior_eligible_role_50m_footprint_native_cell_count": int(np.count_nonzero(masks["observed_mapped_ground"])),
        "source_use": "No new allowance, fine calibration or raw patch export",
        "inputs": [pin(support_file), pin(optical), pin(context), georec, *vectors.values()],
    }
    in_profile = {"A": ((-1000, 310), (1000, -260)), "B": ((-820, -830), (940, 720)),
                  "C": ((-1020, -260), (920, 620))}
    probes = {}
    section_receipts = {}
    for key, positions in in_profile.items():
        values, xy, r, c, span = cross_sample(z, affine, center, positions)
        values = np.where(valid[r, c], values, np.nan)
        blocked = excluded[r, c] | works[r, c] | joins[r, c] | ~valid[r, c] | ~available[r, c]
        probes[key] = (xy[[0, -1]], values, r, c, span, blocked)
        section_receipts[key] = {
            "ends_epsg_28356_m": xy[[0, -1]].tolist(), "length_m": span,
            "sampling": "nearest original cell marched at <=5m along each mapped transect",
            "samples": len(values), "excluded_samples": int(blocked.sum()),
            "native_invalid": int(np.count_nonzero(~valid[r, c])),
            "join": int(np.count_nonzero(joins[r, c])), "mapped_works": int(np.count_nonzero(works[r, c])),
            "eligible_alluvium_samples": int(np.count_nonzero(alluvial[r, c] & ~blocked)),
            "land_use": {land_names[int(k)]: int(v) for k, v in Counter(map(int, land[r, c])).items()},
            "geology": {geo_names[int(k)]: int(v) for k, v in Counter(map(int, geo[r, c])).items()},
        }
    receipt["probe_sections"] = section_receipts
    render(out, z, valid, colors, masks["observed_mapped_ground"] > 0, works, excluded, alluvial,
           joins, center, affine, probes)
    receipt["visual_observation"] = pin(out / "HUNTER_NATIVE.png")
    (out / "READBACK.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("root", "work", "out"):
        parser.add_argument("--" + flag, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir()
    try:
        run(args.out)
    except Exception:
        (args.out / "FAILURE.txt").write_text(traceback.format_exc(), encoding="utf-8")
        raise
