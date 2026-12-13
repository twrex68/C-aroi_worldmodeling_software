"""Carve 50 m tributaries and the drawn mountain over one shared receiving field."""

import os
import tempfile
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

from world_model.evidence.ht35.landform import fine_fields
from world_model.evidence.ph37 import efficient_field, lone
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

from world_model.evidence.lh37.binding import HERE
from world_model.evidence.lh37 import curve_bounds
from world_model.evidence.lh37.ordinary_shore import refine
from world_model.evidence.lh37.plan import BOX

SECTORS = 8
PARALLEL_FIELD_SHA = "c64bdbd1ffefc43b157feb118149abb6d5809af768f20f632e4ef02f8ecc2ef7"


def plan_and_geography(store):
    report = load_json(HERE / "plan_r1/out/PLAN.json")
    source = store / report["geography"]
    if file_identity(source) != report["geography_identity"]:
        raise ValueError("The protected geography restart has changed")
    return report, source


def partition(geography):
    box = geography["bbox"]
    coords = np.argwhere(geography["dry"] | geography["marine"]) + box[:2]
    local = tuple((coords - box[:2]).T)
    return coords, geography["marine"][local]


def fine_samples(field, local, row, col):
    return nd.map_coordinates(field, [local[0] + row, local[1] + col], order=1)


def check_coastal_geometry(root, out, coords, marine, step, ny, nx):
    witnesses = coords[marine]
    lo, hi = witnesses.min(axis=0) - 4, witnesses.max(axis=0) + 5
    active = np.all((coords >= lo) & (coords < hi), axis=1)
    checks = []
    for h, w in [(ny, nx), (2 * ny + 1, 2 * nx + 1)]:
        probe = np.broadcast_to(np.where(marine[active], 0., 12.)[:, None, None],
                               (int(active.sum()), h, w)).copy()
        _, coast = refine(root, probe, coords[active], marine[active], step, seed=43324679)
        checks.append(dict(subdivision=[h, w], **coast))
    write(out / "SHORE_GEOMETRY.json", dict(status="PASS", trials=checks))


def main(args):
    data_root = Path(os.environ["CEAROI_ROOT"])
    declared.require_inside("lp", BOX.tolist(), root=data_root)
    policy = load_json(POLICY)
    store = Path(policy["destination"])
    plan, source = plan_and_geography(store)
    with np.load(source) as f:
        data = {name: f[name] for name in f.files}
    box = data["bbox"]
    declared.require_inside("lp", box.tolist(), root=data_root)
    coords, marine = partition(data)
    ny, nx = map(int, data["subdivision"])
    parity_record = HERE / "pruning_r1/out/BOUNDS.json"
    parity = load_json(parity_record)
    assert parity["status"] == "PASS" and all(f["exact_height"] for f in parity["fixtures"])
    assert parity["bounded_code"] == file_identity(Path(curve_bounds.__file__))
    assert parity["input_geometry"] == plan["geography_identity"]
    accelerated_record = HERE.parent / "ph37/timing_r2/out/EFFICIENCY.json"
    accelerated = load_json(accelerated_record)
    assert accelerated["status"] == "PASS" and accelerated["actual"]["point_count"] == 52245
    assert all(r["exact_height_and_distance"] for r in accelerated["checks"])
    parallel_identity = file_identity(Path(efficient_field.__file__))
    assert parallel_identity["sha256"] == PARALLEL_FIELD_SHA
    parallel_proof = file_identity(accelerated_record)
    source_sector = load_json(HERE / "carve_r1/out/CARVED.json")
    assert source_sector["plan"] == plan["geography_identity"] and source_sector["sector"] == 0
    key = source_sector["key"]
    prior = sorted(HERE.glob("carve_r*/out/CARVED.json"))
    finished = {record["sector"] for record in map(load_json, prior) if record["key"] == key}
    sector = next(index for index in range(SECTORS) if index not in finished)
    if sector == 4:
        check_coastal_geometry(data_root, args.out, coords, marine, data["step"], ny, nx)
    boundaries = np.linspace(0, len(coords), SECTORS + 1).astype(int)
    indices = np.arange(boundaries[sector], boundaries[sector + 1])
    no_ice = np.zeros_like(data["hill_weight"])
    step = data["step"]
    original_evaluator = curve_bounds._evaluate
    curve_bounds._evaluate = efficient_field.contribution
    try:
        with curve_bounds.conservative_curve_bounds():
            z, _, network_summary, network = fine_fields(
                coords, marine, data["hill_weight"], data["rough_weight"], no_ice, data["ordinary"],
                data["coast"], step, box, ny, nx, indices,
            )
    finally:
        curve_bounds._evaluate = original_evaluator
    seat = plan["seat"]
    shape = lone.LoneShape(center_yx_km=tuple(np.array(seat["native_core_yx"]) * step),
                           axes_km=tuple(seat["axes_km"]), bearing_rad=seat["bearing_rad"],
                           peak_m=seat["effective_core_target_m"], tier_cap_m=seat["effective_tier_cap_m"],
                           seed=43032233)
    row, col = np.indices((ny, nx), dtype=float)
    row = (row + .5) / ny - .5
    col = (col + .5) / nx - .5
    uplift = data["regional"] - data["ordinary"]
    stamp_in = data["distance_to_core_ink"]
    relief_min, relief_max = np.inf, -np.inf
    for index, target in zip(indices, z):
        if marine[index]:
            continue
        q = coords[index]
        loc = q - box[:2]
        bg = fine_samples(data["regional"], loc, row, col)
        target += fine_samples(uplift, loc, row, col)
        if data["signed"][tuple(loc)]:
            # Leave a small numerical margin for subtle strict drainage grades.
            np.clip(target, bg - 99.4, bg + 99.4, out=target)
            relief_min = min(relief_min, float(np.min(target - bg)))
            relief_max = max(relief_max, float(np.max(target - bg)))
        if stamp_in[tuple(loc)] >= -3.5:
            clearance = fine_samples(stamp_in, loc, row, col)
            target[:] = lone.seated_lone(shape, (q[0] + row) * step[0], (q[1] + col) * step[1],
                                         target, clearance)
    assert np.isfinite(z).all() and np.all(z[~marine[indices]] > 0)
    release_key = f"lone-hills-43-32-{key}-part-{sector + 1:02}"
    directory = f"restart/lone-hills/43-32-{key}"
    name = f"{directory}/pregrade-{sector + 1:02}.npz"
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp = Path(folder)
        payload = tmp / "pregrade.npz"
        np.savez_compressed(payload, index=indices, coords=coords[indices], height=z)
        ident = file_identity(payload)
        files = {name: (payload, ident)}
        channel_name = None
        if sector == 0:
            channels = tmp / "valleys.npz"
            np.savez_compressed(channels, start_yx_km=network[0], end_yx_km=network[1], start_bed_m=network[2],
                                end_bed_m=network[3], start_area_age_development_width_depth=network[4],
                                end_area_age_development_width_depth=network[5])
            channel_name = f"drainage/lone-hills/43-32-{key}/curved-valley-supports-before-uplift.npz"
            files[channel_name] = (channels, file_identity(channels))
        receipt = publish(store, release_key, files, dict(source=plan["geography_identity"], sector=sector,
                          total=SECTORS, seat=seat, network=network_summary,
                          exact_evaluator_parity=file_identity(parity_record), parallel_evaluator=parallel_identity,
                          parallel_parity=parallel_proof), policy, tmp)
    write(args.out / "CARVED.json", dict(status="PASS", key=key, plan=plan["geography_identity"], sector=sector,
          total=SECTORS, first=int(indices[0]), end=int(indices[-1] + 1), release=receipt, restart=name,
          identity=ident, curved_supports=channel_name, min_m=float(z.min()), max_m=float(z.max()),
          exact_evaluator_parity=file_identity(parity_record), parallel_parity=parallel_proof,
          signed_difference_m=[relief_min, relief_max] if np.isfinite(relief_min) else None))


if __name__ == "__main__":
    dispatch(main)
