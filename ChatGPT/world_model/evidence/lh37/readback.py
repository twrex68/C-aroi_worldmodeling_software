"""Independently check 43/32 GIS samples and downhill paths to the mapped ocean stage."""

import os
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image
from rasterio.windows import Window
from scipy import ndimage as nd

from cearoi_metric_v1 import RADIUS_KM
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
PARTITION = "v3_new_world/modeling/intermediates/rf1/partition_20260924_v17d_lp/lp_partition.npz"
PARTITION_DIGEST = "6c1a2c01bce5cd41e06374ed5f52843feb4af416e8b450ce0fa4fa474ad10ab1"
MOVES = np.array([(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1),
                  (-1, -1), (-1, 1), (1, -1), (1, 1)], np.int8)


def review_images(args, ds, lat, lon, south, east, h, w, choices):
    renders = []
    for name, (qy, qx) in choices:
        cy, cx = lat + qy * south, lon + qx * east
        r, c = ds.index(cx, cy)
        half = 165
        window = Window(max(0, c - half), max(0, r - half),
                        min(2 * half + 1, ds.width - max(0, c - half)),
                        min(2 * half + 1, ds.height - max(0, r - half)))
        ground, water = ds.read(window=window)
        dry = np.isfinite(ground)
        assert np.any(dry)
        closest = nd.distance_transform_edt(~dry, return_distances=False, return_indices=True)
        dh_y, dh_x = np.gradient(ground[tuple(closest)])
        radius_m = RADIUS_KM * 1000.
        ns = radius_m * np.radians(-south / h)
        ew = radius_m * np.radians(east / w) * np.cos(np.radians(cy))
        dh_y /= ns
        dh_x /= ew
        shade = (.7071 + .49 * (dh_x - dh_y)) / np.sqrt(1. + dh_y**2 + dh_x**2)
        factor = np.clip(.98 + 1.7 * (shade - .7071), .33, 1.28)
        image = np.clip(factor[..., None] * (170, 178, 145), 0, 255).astype("uint8")
        image[~dry] = (240, 238, 226)
        image[np.isfinite(water)] = (83, 152, 180)
        filename = f"{name}-50m-relief.jpg"
        Image.fromarray(image).save(args.out / filename, quality=93)
        renders.append(dict(image=filename, native_yx=[int(qy), int(qx)], latlon=[cy, cx],
                            span_km=[float(ns * ground.shape[0] / 1000), float(ew * ground.shape[1] / 1000)],
                            height_range_m=[float(np.nanmin(ground)), float(np.nanmax(ground))],
                            slope_p50_p90_deg=np.percentile(
                                np.degrees(np.arctan(np.hypot(dh_y[dry], dh_x[dry]))), (50, 90)).tolist()))
    return renders


def verify_shore(ds, p, h, w, summary):
    source_lo, source_hi = np.array(summary["source_window"]).reshape(2, 2)
    included = np.all((p >= source_lo + 2) & (p < source_hi - 2), axis=1)
    tl = p[included].min(axis=0)
    br = p[included].max(axis=0) + 1
    start = (tl - p.min(axis=0)) * [h, w]
    size = (br - tl) * [h, w]
    ground, water = ds.read(window=Window(start[1], start[0], size[1], size[0]))
    ocean = np.isfinite(water)
    dry = np.isfinite(ground)
    assert not np.any(ocean & dry)
    face_ns = (ocean[:-1] & dry[1:]) | (dry[:-1] & ocean[1:])
    face_ew = (ocean[:, :-1] & dry[:, 1:]) | (dry[:, :-1] & ocean[:, 1:])
    native_rows = np.arange(1, len(ground)) % h == 0
    native_cols = np.arange(1, ground.shape[1]) % w == 0
    total_edges = int(face_ns.sum() + face_ew.sum())
    matched_edges = int(face_ns[native_rows].sum() + face_ew[:, native_cols].sum())
    assert total_edges == summary["refined_coast_edges"]["dry_wet_faces"]
    assert matched_edges == summary["refined_coast_edges"]["native_boundary_faces"]
    assert matched_edges < summary["baseline_square_edges"]["native_boundary_faces"]
    alignments = list(face_ns[native_rows]) + list(face_ew[:, native_cols].T)
    largest = 0
    for line in alignments:
        transitions = np.flatnonzero(np.diff(np.r_[False, line, False]))
        if len(transitions):
            largest = max(largest, int(np.max(transitions[1::2] - transitions[::2])))
    assert largest < min(h, w)
    assert largest == summary["refined_coast_edges"]["longest_native_boundary_run_fine_cells"]
    labels, _ = nd.label(ocean)
    ocean_at = (np.array(summary["original_marine_centres"]) - tl) * [h, w] + [h // 2, w // 2]
    islands = np.unique(labels[tuple(ocean_at.T)])
    assert np.all(islands > 0) and np.isin(labels[ocean], islands).all()
    return dict(fine_dry_wet_faces=total_edges, native_boundary_coincident=matched_edges,
                fraction_native_boundary_coincident=matched_edges / total_edges,
                longest_native_boundary_run_fine_cells=largest, stage_m=float(water[ocean].max()),
                marine_component_count=len(islands))


def trace_to_stage(coords, index, z, codes, wet, ns, ew, start):
    ny, nx = z.shape[-2:]
    k, row, col = start
    beginning = int(k)
    distance = 0.
    count = 0
    while not wet[k, row, col]:
        direction = int(codes[k, row, col])
        a, b = MOVES[direction]
        vr, vc = row + a, col + b
        down = index[tuple(coords[k] + (vr // ny, vc // nx))]
        assert z[k, row, col] > z[down, vr % ny, vc % nx]
        distance += np.hypot(a * ns, b * (ew[k] + ew[down]) / 2.)
        k, row, col = down, vr % ny, vc % nx
        count += 1
    return dict(start_native_yx=coords[beginning].tolist(), native_receiver_yx=coords[k].tolist(),
                fine_receiver_rc=[int(row), int(col)], stage_m=float(z[k, row, col]),
                fine_steps=count, path_km=float(distance / 1000.))


def main(args):
    root = Path(os.environ["CEAROI_ROOT"])
    declared.require_inside("lp", [3875, 2450, 5010, 3380], root=root)
    store = Path(load_json(POLICY)["destination"])
    exported = load_json(HERE / "export_r3/out/PUBLISHED.json")
    proof = load_json(HERE / "finish_r5/out/TERRAIN.json")
    release = store / exported["release"]["manifest"]
    assert file_identity(release)["sha256"] == exported["release"]["sha256"]
    for path, identity in load_json(release)["files"].items():
        assert file_identity(store / path) == identity
    restart = store / proof["restart"]
    assert file_identity(restart) == proof["restart_identity"]
    geo = store / proof["geo"]
    assert file_identity(geo) == proof["geo_identity"]
    with np.load(restart) as f:
        p, z, code, is_signed, marine, wet, stamp = (
            f[k] for k in ("coords", "height", "codes", "signed", "marine", "wet", "source_stamp")
        )
        h, w = map(int, f["subdivision"])
        lat, lon, south, east = map(float, f["transform"])
        np.testing.assert_array_equal(f["moves"], MOVES)
    with np.load(geo) as data:
        box = data["bbox"]
        declared.require_inside("lp", box.tolist(), root=root)
        local = tuple((p - box[:2]).T)
        np.testing.assert_array_equal(marine, data["marine"][local])
        np.testing.assert_array_equal(~marine, data["dry"][local])
        np.testing.assert_array_equal(is_signed, data["signed"][local])
        np.testing.assert_array_equal(stamp, data["source_stamp"][local])
        region_mean = data["regional"]
        course = data["native_course"]
    partition = root / PARTITION
    assert file_identity(partition)["sha256"] == PARTITION_DIGEST
    with np.load(partition) as source:
        points = tuple(p.T)
        source_classes = source["cls"][points]
        source_lakes = source["lake_id"][points]
    assert np.all(source_classes[marine] <= 1) and np.all(source_lakes == 0)
    assert np.all(source_classes[~marine] >= 4)
    assert np.all(source_classes[is_signed] == 12) and np.all(source_classes[stamp] == 5)
    assert np.all(wet[:, h // 2, w // 2] == marine)
    assert np.all(z[wet] == 0.) and np.isfinite(z).all()
    assert np.all((code[~wet] > 0) & (code[~wet] < 9)) and np.all(code[wet] == 0)
    qmap = {tuple(q): i for i, q in enumerate(p)}
    radius = RADIUS_KM * 1000.
    dx, dy = east / w, south / h
    ns = radius * np.radians(-dy)
    ew = radius * np.radians(dx) * np.cos(np.radians(lat + p[:, 0] * south))
    r, c = np.indices((h, w))
    min_drop = np.inf
    signed_low, signed_high = np.inf, -np.inf
    for k in np.flatnonzero((~wet).any(axis=(1, 2))):
        q = p[k]
        table = np.array([[qmap.get((q[0] + i, q[1] + j), -1) for j in (-1, 0, 1)] for i in (-1, 0, 1)])
        best = np.zeros((h, w))
        expected = np.zeros((h, w), np.uint8)
        for i, (a, b) in enumerate(MOVES[1:], 1):
            rr, cc = r + a, c + b
            target = table[rr // h + 1, cc // w + 1]
            okay = target >= 0
            if a and b:
                okay &= (table[rr // h + 1, c // w + 1] >= 0) & (table[r // h + 1, cc // w + 1] >= 0)
            safe = np.maximum(0, target)
            drop = z[k] - z[safe, rr % h, cc % w]
            slope = drop / np.hypot(a * ns, b * (ew[k] + ew[safe]) / 2.)
            improve = okay & (slope > best)
            expected[improve] = i
            best[improve] = slope[improve]
            chosen = code[k] == i
            assert np.all(okay[chosen]) and np.all(drop[chosen] > 0.)
            if np.any(chosen):
                min_drop = min(min_drop, float(drop[chosen].min()))
        expected[wet[k]] = 0
        np.testing.assert_array_equal(code[k], expected)
        if is_signed[k]:
            base = nd.map_coordinates(region_mean, [local[0][k] + (r + .5) / h - .5,
                                                    local[1][k] + (c + .5) / w - .5], order=1)
            signed_low = min(signed_low, float((z[k] - base).min()))
            signed_high = max(signed_high, float((z[k] - base).max()))
    assert -100. <= signed_low <= signed_high <= 100.
    point = tuple(proof["summit"]["native_core_yx"])
    peak_k = qmap[point]
    assert stamp[peak_k] and abs(z[peak_k, h // 2, w // 2] - proof["summit"]["effective_core_target_m"]) < 1.e-8
    assert np.count_nonzero(z >= z[peak_k, h // 2, w // 2]) == 1
    tile_info = load_json(store / exported["tile_geometry"])
    checked_dry = checked_wet = 0
    loaded = set()
    for tile in tile_info["tiles"]:
        path = (store / exported["terrain"]).parent / tile["name"]
        top, bottom = np.array(tile["native_top"]), np.array(tile["native_bottom"])
        selected = np.flatnonzero(np.all((p >= top) & (p < bottom), axis=1))
        with rasterio.open(path) as ds:
            assert ds.count == 2 and ds.crs and np.isclose(ds.transform.a, dx) and np.isclose(ds.transform.e, dy)
            expected_origin = [lon + (top[1] - .5) * east, lat + (top[0] - .5) * south]
            np.testing.assert_allclose([ds.transform.c, ds.transform.f], expected_origin, rtol=0., atol=1.e-10)
            np.testing.assert_array_equal([ds.height, ds.width], (bottom - top) * [h, w])
            ground, water = ds.read()
            mask = np.zeros(ground.shape, bool)
            for k in selected:
                assert k not in loaded
                y, x = (p[k] - top) * [h, w]
                sl = np.s_[y:y+h, x:x+w]
                mask[sl] = True
                assert np.isnan(ground[sl][wet[k]]).all() and np.all(water[sl][wet[k]] == 0.)
                assert np.isnan(water[sl][~wet[k]]).all()
                np.testing.assert_array_equal(ground[sl][~wet[k]], z[k][~wet[k]])
                checked_wet += int(wet[k].sum())
                checked_dry += int((~wet[k]).sum())
                loaded.add(k)
            assert np.isnan(ground[~mask]).all() and np.isnan(water[~mask]).all()
    assert len(loaded) == len(p)
    assert checked_dry == exported["dry_samples"] and checked_wet == exported["marine_stage_samples"]
    upper = lat + (p[:, 0, None] - .5) * south + np.arange(h) * dy
    fine_area = RADIUS_KM**2 * np.radians(dx) * (np.sin(np.radians(upper)) - np.sin(np.radians(upper + dy)))
    dry_rows = w - wet.sum(axis=2)
    dry_area = float((dry_rows * fine_area).sum())
    assert abs(dry_area - exported["dry_area_km2"]) < 1.e-6
    for label, record in exported["physical_blocks"].items():
        owner = np.array(label.split("/"), int)
        where = np.all(p // 96 == owner, axis=1)
        assert int(dry_rows[where].sum()) == record["samples"]
        assert abs(record["area_km2"] - (dry_rows[where] * fine_area[where]).sum()) < 1.e-6
    raise_details = dict(samples_raised_over_25m=0, samples_raised_over_100m=0)
    greatest = (-np.inf, None)
    raw_reports = [load_json(path) for path in HERE.glob("carve_r*/out/CARVED.json")]
    assert sorted(report["sector"] for report in raw_reports) == list(range(8))
    for source in raw_reports:
        original = store / source["restart"]
        assert file_identity(original) == source["identity"]
        with np.load(original) as data:
            indices = data["index"]
            np.testing.assert_array_equal(p[indices], data["coords"])
            raised = z[indices] - data["height"]
        raise_details["samples_raised_over_25m"] += int(np.count_nonzero(raised > 25.))
        raise_details["samples_raised_over_100m"] += int(np.count_nonzero(raised > 100.))
        i, rr, cc = np.unravel_index(np.argmax(raised), raised.shape)
        if raised[i, rr, cc] > greatest[0]:
            greatest = float(raised[i, rr, cc]), (int(indices[i]), rr, cc)
    biggest, top_pixel = greatest
    raise_details.update(maximum_increase_above_uncorrected_pregrade_m=biggest,
                         native_yx=p[top_pixel[0]].tolist(), fine_rc=list(map(int, top_pixel[1:])))
    signed_points = p[is_signed]
    middle = signed_points[np.argmin(np.linalg.norm(signed_points - [4143, 3093], axis=1))]
    paths = {
        "original_summit": trace_to_stage(p, qmap, z, code, wet, ns, ew, (peak_k, h // 2, w // 2)),
        "signed_hills": trace_to_stage(p, qmap, z, code, wet, ns, ew, (qmap[tuple(middle)], h // 2, w // 2)),
    }
    with rasterio.open(store / exported["terrain"]) as ds:
        coast_verification = verify_shore(ds, p, h, w, proof["coastline"])
        renders = review_images(args, ds, lat, lon, south, east, h, w, [
            ("drawn-core", point), ("northwestern-flank", (4191, 3120)),
            ("lp8-to-ruled-hills", (4152, 3093)), ("signed-hill-country", middle),
            ("foreland-outlet", (4148, 3069)),
            ("downstream-valley", course[len(course) // 2]), ("receiving-shore", course[-2]),
            ("western-ravines", (4221, 3117)), ("largest-original-shift", p[top_pixel[0]]),
            ("remaining-largest-fill", proof["statistics"]["largest_fill_native_yx"]),
        ])
    write(args.out / "CHECK.json", dict(
        status="PASS", registry=declared.record()["registry_sha256"], dry_samples=checked_dry,
        dry_area_km2=dry_area, physical_blocks=exported["physical_blocks"],
        exact_50m_gis_tiles=len(tile_info["tiles"]), signed_dry_samples=int(is_signed.sum()) * h * w,
        original_stamp_dry_samples=int(stamp.sum()) * h * w, summit=proof["summit"],
        exact_marine_stage_samples=checked_wet, exact_stage_m=0., shoreline=coast_verification,
        compare_to_first_model=raise_details, mountain_fill=proof["statistics"],
        all_dry_reach_mapped_ocean=checked_dry, minimum_valid_drop_m=min_drop,
        proof="Every dry elevation has a strictly lower physical D8 receiver and only mapped marine cells have no receiver.",
        signed_residual_range_m=[signed_low, signed_high], terrain=exported["terrain"], witnesses=paths,
        release=exported["release"]["manifest"], previews=renders,
    ))


if __name__ == "__main__":
    dispatch(main)
