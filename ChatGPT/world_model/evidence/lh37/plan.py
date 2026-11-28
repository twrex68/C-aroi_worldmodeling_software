"""Find a marine approach and seat the original mountain on the LP-8 margin."""

import csv
import hashlib
import os
import tempfile
from pathlib import Path

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from cearoi_metric_v1 import RADIUS_KM, plains_height_m
from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.hd35.survey import course
from world_model.evidence.ro28.region import RANGES, ROUGH, km, sphere
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_district_window import INPUTS, RF, grid_window
from world_model.lp_level_plain_bindings import AcceptedPlains
from world_model.lp_mega_rivers import REFERENCE, native_window
from world_model.lp_production_store import publish
from world_model.lp_river_meanders import TRANSFORM, TRANSFORM_SHA
from world_model.lp_terrain_bindings import LPGeologyMap, checked_sha
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import file_identity, load_json

from world_model.evidence.lh37.binding import CATALOGUE, HERE, SURVEY_HASH

BOX = np.array([3875, 2450, 5010, 3380])
MARINE_WITNESS = np.array([4678, 2916])
OUTFALL_GUARDS = (
    "OBL-R43-1",
    "OBL-R127-1-Lishan",
    "OBL-R127-1-L5",
    "OBL-R128-1-Lishan",
    "OBL-R128-1-L4",
)


def paint(mask, box):
    top, left = np.maximum(box[:2], BOX[:2]) - BOX[:2]
    bottom, right = np.minimum(box[2:], BOX[2:]) - BOX[:2]
    if bottom > top and right > left:
        mask[top:bottom, left:right] = True


def occupied_blocks(store, catalogue):
    with (store / catalogue["land_coverage_table"]).open(encoding="utf-8", newline="") as stream:
        occupied = {row["block"] for row in csv.DictReader(stream) if int(row["distinct_50m_dry_samples"])}
    for report in catalogue["production_readbacks"].values():
        if isinstance(report, dict):
            for key in ("physical_blocks", "by_block_dry", "dry_samples_by_block", "contributing_dry_by_block", "blocks"):
                if isinstance(report.get(key), dict):
                    occupied.update(v for v in report[key] if v.count("/") == 1 and all(s.isdigit() for s in v.split("/")))
    mask = np.zeros(BOX[2:] - BOX[:2], bool)
    for block in occupied:
        y, x = np.array(block.split("/"), int) * 96
        paint(mask, (y, x, y + 96, x + 96))
    return mask


def metric_distance(mask, step):
    return nd.distance_transform_edt(~mask, sampling=step)


def eased(value):
    t = np.clip(value, 0., 1.)
    return t * t * (3. - 2. * t)


def source_seat(data_root, survey, stamp, rough, distances, regional, step):
    """Bind the geometric stamp core and carry its relative rise onto the new base."""
    inner = nd.distance_transform_edt(stamp, sampling=step)
    core = np.unravel_index(np.argmax(inner), inner.shape)
    core_native = np.array(core) + BOX[:2]
    survey_rc = tuple(core_native - survey["bbox"][:2])
    source_summit = float(survey["source_summit_m"][survey_rc])
    source_base = float(survey["base"][survey_rc])
    area_metadata = load_json(data_root / (RF + "ranges_20260918_v3/lp_ranges.json"))
    tiers = load_json(data_root / (RF + "lone_tier_thresholds_v1.json"))
    normalized = int(stamp.sum()) / float(area_metadata["characteristic_stamp_px"])
    tier = next((name for name, key in (("extreme", "q95"), ("large", "q85"), ("moderate", "q60"))
                 if normalized >= tiers[key]), "normal")
    caps = load_json(data_root / (RF + "authored_lone_classes_v1.json"))["tiers_cap_m"]
    assert rough[core] == 8 and np.isfinite(source_summit)
    lift = float(regional[core]) - source_base
    assert lift > 0
    points = (np.argwhere(stamp) - np.array(core)) * step
    eigenvalues, basis = np.linalg.eigh(np.cov(points.T))
    assert np.all(eigenvalues > 0)
    major = basis[:, 1]
    # Axes reflect the mapped shoulder widths. Clamp the maximum axis to keep the core
    # strong enough for the R151 summit, while the signed stamp still sets the edge taper.
    axes = 2.16 * np.sqrt(eigenvalues[::-1])
    if .39 * np.sqrt(np.prod(axes)) > inner[core]:
        axes *= inner[core] / (.39 * np.sqrt(np.prod(axes)))
    return dict(id=233, native_core_yx=core_native.tolist(), normalized_ink_area=float(normalized),
                source_summit_m=source_summit, source_regional_base_m=source_base,
                constructed_regional_base_m=float(regional[core]), bed_lift_m=lift,
                effective_core_target_m=source_summit + lift, tier=tier, source_tier_cap_m=caps[tier],
                effective_tier_cap_m=min(8424., caps[tier] + lift),
                interior_at_core_km=float(inner[core]), axes_km=axes.tolist(),
                bearing_rad=float(np.arctan2(major[1], major[0]))), inner - distances


def main(args):
    data_root = Path(os.environ["CEAROI_ROOT"])
    declared.require_inside("lp", BOX.tolist(), root=data_root)
    model = HERE.parents[1]
    store = Path(load_json(POLICY)["destination"])
    policy = load_json(POLICY)
    catalog_path = store / CATALOGUE
    catalog = load_json(catalog_path)
    partition = data_root / INPUTS["partition"][0]
    checked_sha(partition, INPUTS["partition"][1])
    cl = grid_window(partition, "cls", BOX)
    lake = grid_window(partition, "lake_id", BOX)
    ranges = grid_window(data_root / RANGES, "range_id", BOX)
    rough = grid_window(data_root / ROUGH, "region_id", BOX)
    checked_sha(data_root / TRANSFORM, TRANSFORM_SHA)
    tr = NativeTransform.from_json(data_root / TRANSFORM)
    step = np.asarray(tr.mean_step_km(float(tr.latlon(4310, 3000)[0])))
    y, x = np.ogrid[BOX[0]:BOX[2], BOX[1]:BOX[3]]
    geology = LPGeologyMap.load().sample(y, x)
    source_file = HERE.parent / "hm33/survey_r1/out/43-32.npz"
    checked_sha(source_file, SURVEY_HASH)
    with np.load(source_file) as f:
        survey = {key: f[key] for key in ("bbox", "patch", "base", "stamp_id", "source_summit_m")}
    patch = np.zeros(cl.shape, bool)
    stamp = np.zeros_like(patch)
    place = tuple(slice(a - start, b - start)
                  for a, b, start in zip(survey["bbox"][:2], survey["bbox"][2:], BOX[:2]))
    patch[place] = survey["patch"]
    stamp[place] = survey["stamp_id"] == 233
    assert not (stamp & patch).any() and patch.sum() == 1155 and stamp.sum() == 4716
    assert np.all(cl[patch] == 12) and np.all(cl[stamp] == 5)
    # Preserve the actual regional name bindings and existing build footprints.
    registry = Registry(str(data_root))
    locators = {row["obligation_id"]: row["locator"] for row in registry.rows}
    guards = np.zeros_like(patch)
    sl = np.s_[BOX[0]:BOX[2], BOX[1]:BOX[3]]
    for obligation in OUTFALL_GUARDS:
        guards |= registry.locator_mask(locators[obligation])[sl]
    del registry
    guide = native_window(model.parents[1], REFERENCE, BOX.tolist())[0]["mega_river_guide"] != 0
    guard_guide = nd.binary_dilation(guide, iterations=6)
    level, _ = AcceptedPlains().window(BOX.tolist())
    held = (ranges > 0) | (geology > 0) | (lake > 0) | guards | guard_guide
    held |= occupied_blocks(store, catalog) | level["accepted_level_plain"].astype(bool)
    assert not np.any(held & (patch | stamp)), "Another authored or installed footprint meets the mountain or its signed apron"
    plain = (cl == 12) & (rough == 0) & ~held
    upland = ((cl == 12) | (cl == 6) | stamp) & (rough == 8) & ~held
    assert np.all(plain[patch]) and np.all(upland[stamp])
    labels, _ = nd.label((cl <= 1) & (lake == 0))
    marine_id = int(labels[tuple(MARINE_WITNESS - BOX[:2])])
    assert marine_id > 0
    sea = labels == marine_id
    beach = sea & ~held & nd.binary_dilation(plain)
    clearance = nd.distance_transform_edt(plain, sampling=step)
    price = 1. + 2.5 * np.exp(-clearance / 8.)
    r = course(plain, beach, patch, price, *step)
    ry, rx = np.unravel_index(r, plain.shape)
    route = np.zeros_like(patch)
    route[ry[:-1], rx[:-1]] = True
    from_patch = metric_distance(patch, step)
    from_stamp = metric_distance(stamp, step)
    around_route = metric_distance(route, step) <= 5.0
    connected_low = plain & (around_route | (from_patch <= 6.) | (from_stamp <= 5.))
    local_upland = upland & ((from_stamp <= 14.) | (from_stamp + from_patch <= 129.))
    land = connected_low | local_upland
    contacts = beach & nd.binary_dilation(land)
    components, _ = nd.label(land | contacts)
    selected = int(components[ry[-1], rx[-1]])
    assert selected > 0 and np.all(components[patch | stamp] == selected)
    land &= components == selected
    contacts &= components == selected
    assert not (land & held).any() and np.all(land[patch | stamp])
    # Regional plain height is calculated from the actual local sea, independently
    # followed by a smooth outward taper from the separately ruled LP-8 base.
    shore_yx = np.argwhere(sea & nd.binary_dilation(~sea)) + BOX[:2]
    kdt = cKDTree(sphere(tr, *shore_yx.T))
    coast = km(kdt.query(sphere(tr, *np.broadcast_arrays(y, x)))[0])
    ordinary = plains_height_m(coast) * np.minimum(coast / 90., 1.)
    from_upland = metric_distance(rough == 8, step)
    plateau = 914.4 + (1524. - 914.4) * eased((x - 3060.) / 224.)
    w = np.where(rough == 8, 1., eased(1. - from_upland / 67.))
    regional = ordinary + w * (plateau - ordinary)
    seat, signed_distance = source_seat(data_root, survey, stamp, rough, from_stamp, regional, step)
    coords = np.argwhere(land | contacts)
    lo = np.maximum(coords.min(axis=0) - 3, 0)
    hi = np.minimum(coords.max(axis=0) + 4, np.array(land.shape))
    cut = np.s_[lo[0]:hi[0], lo[1]:hi[1]]
    bbox = np.r_[lo + BOX[:2], hi + BOX[:2]]
    latitude, longitude = np.array(tr.latlon(0, 0))
    south, east = np.array(tr.latlon(1, 1)) - [latitude, longitude]
    ny = int(np.ceil(RADIUS_KM * 1000 * abs(np.radians(south)) / 50)) | 1
    max_east = RADIUS_KM * 1000 * abs(np.radians(east)) * np.max(np.cos(np.radians(tr.latlon(coords[:, 0] + BOX[0] + .5, 0)[0])))
    nx = int(np.ceil(max_east / 50)) | 1
    path = np.column_stack((ry, rx)) + BOX[:2]
    xyz = sphere(tr, *path.T)
    route_km = float(km(np.linalg.norm(np.diff(xyz, axis=0), axis=1)).sum())
    key = hashlib.sha256((file_identity(Path(__file__))["sha256"] + file_identity(catalog_path)["sha256"] +
                          declared.record()["registry_sha256"]).encode()).hexdigest()[:12]
    plan_name = f"restart/lone-hills/43-32-{key}/geography.npz"
    with tempfile.TemporaryDirectory(dir=args.work) as temp:
        work = Path(temp)
        packet = work / "geography.npz"
        np.savez_compressed(packet, bbox=bbox, dry=land[cut], marine=contacts[cut], signed=patch[cut],
                            source_stamp=stamp[cut], distance_to_core_ink=signed_distance[cut].astype("float32"),
                            lp8=(rough[cut] == 8), rough_weight=w[cut].astype("float32"),
                            regional=regional[cut].astype("float32"), coast=coast[cut].astype("float32"),
                            hill_weight=np.exp(-(from_patch[cut] / 5.8)**2).astype("float32"),
                            ordinary=ordinary[cut].astype("float32"), native_course=path, step=step,
                            subdivision=[ny, nx], transform=[latitude, longitude, south, east])
        ident = file_identity(packet)
        receipt = publish(store, f"lone-hills-43-32-geography-{key}", {plan_name: (packet, ident)},
                          dict(scope="Exact geographic plan for a candidate 50 m terrain release", seat=seat,
                               marine_witness=MARINE_WITNESS.tolist(), route_terminal=path[-1].tolist()), policy, work)
    write(args.out / "PLAN.json", dict(status="PASS", registry=declared.record()["registry_sha256"],
          plan_key=key, source=file_identity(source_file), catalogue=file_identity(catalog_path), geography=plan_name,
          geography_identity=ident, release=receipt, bbox=bbox.tolist(), dry_native=int(land.sum()),
          signed_native=int(patch.sum()), stamp_native=int(stamp.sum()), lp8_native=int((land & (rough == 8)).sum()),
          marine_native=int(contacts.sum()), route_geodesic_polyline_km=route_km, native_course_vertices=len(path),
          route_terminal=path[-1].tolist(), stage_m=0., seat=seat, subdivision=[ny, nx],
          dry_hill_regional_mean_m=[float(regional[patch].min()), float(regional[patch].max())],
          exact_route_protection=dict(named_catchments=0, ranges=0, signed_megariver_six_cell_guard=0,
                                      painted_geology=0, existing_counted_land=0)))


if __name__ == "__main__":
    dispatch(main)
