"""Read 43/32's exact terrain mask, adjacent drawn mountain and installed context."""

import csv
import os
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.ro28.region import km, sphere
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_district_window import RF
from world_model.lp_river_meanders import TRANSFORM, TRANSFORM_SHA
from world_model.lp_ruled_terrain import RuledTerrainPatches
from world_model.lp_terrain_bindings import LPGeologyMap, checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parent
BOX = [4088, 3032, 4264, 3208]
BLOCK = (43, 32)
PATCH_ID = "OBL-D111-PATCH-43-32"
CATALOGUE = "restart/whole-LP/catalog-c83b7fb8984c/BUILD.json"
SURVEY_HASH = "0ba8c4b47e7345b354fccaf0b4e208d80f14cea317fac9e18b12df7cab534adb"
REF_HASH = "14a4da0f00781d08a03dc7971e70aba73b7f3358ba2dc44663f14784854b7d34"


def counts(values):
    kinds, totals = np.unique(values, return_counts=True)
    return dict(zip(map(str, kinds.tolist()), totals.tolist()))


def nearest_mask(transform, mask, points):
    candidates = np.argwhere(mask) + BOX[:2]
    if not len(candidates):
        return None
    distances, indices = cKDTree(sphere(transform, *candidates.T)).query(sphere(transform, *points.T))
    k = int(np.argmin(distances))
    return dict(distance_km=float(km(distances[k])), patch_yx=points[k].tolist(),
                target_yx=candidates[indices[k]].tolist())


def report_base(field, mask):
    values = field[mask]
    return [float(values.min()), float(values.max())]


def coverage_screen(store, catalogue_path):
    catalogue = load_json(catalogue_path)
    table = store / catalogue["land_coverage_table"]
    with table.open(encoding="utf-8", newline="") as stream:
        covered = list(csv.DictReader(stream))
    context = {(y, x) for y in (42, 43, 44) for x in (31, 32, 33)}
    nearby = {}
    for row in covered:
        block = tuple(map(int, row["block"].split("/")))
        if block in context:
            nearby[row["block"]] = int(row["distinct_50m_dry_samples"])
    releases = {}
    for name, report in catalogue["production_readbacks"].items():
        if not isinstance(report, dict):
            continue
        for key in ("physical_blocks", "by_block_dry", "dry_samples_by_block",
                    "contributing_dry_by_block", "blocks"):
            records = report.get(key)
            if isinstance(records, dict):
                overlap = sorted(set(nearby) & set(records))
                if overlap:
                    releases[name] = overlap
    return dict(land_coverage=file_identity(table), current_catalogue=file_identity(catalogue_path),
                neighbouring_block_dry_samples=nearby, later_readbacks_touching_these_blocks=releases)


def main(args):
    root = Path(os.environ["CEAROI_ROOT"])
    declared.require_inside("lp", BOX, root=root)
    survey = EVIDENCE / "hm33/survey_r1/out/43-32.npz"
    checked_sha(survey, SURVEY_HASH)
    controls = EVIDENCE / "xp27/patches_r1/out/PATCHES.json"
    patches = RuledTerrainPatches(load_json(controls))
    with np.load(survey) as packet:
        data = {name: packet[name] for name in packet.files}
    np.testing.assert_array_equal(data["bbox"], BOX)
    patch = data["patch"]
    rows = next(r["locator"]["yxyx_list"] for r in load_json(EVIDENCE.parent / "obligations/REGISTRY.json")["obligations"]
                if r["obligation_id"] == PATCH_ID)
    from_registry = np.zeros_like(patch)
    for a, b, c, d in rows:
        from_registry[a-BOX[0]:c-BOX[0], b-BOX[1]:d-BOX[1]] = True
    np.testing.assert_array_equal(patch, from_registry)
    from_controls = np.zeros_like(patch)
    for code, window, cells in patches.intersect(BOX):
        assert code == 2
        from_controls[window] = cells
    np.testing.assert_array_equal(patch, from_controls)
    assert patch.sum() == 1155 and np.all(data["land"][patch])
    checked_sha(root / TRANSFORM, TRANSFORM_SHA)
    tr = NativeTransform.from_json(root / TRANSFORM)
    yy, xx = np.ogrid[BOX[0]:BOX[2], BOX[1]:BOX[3]]
    geology = LPGeologyMap.load().sample(yy, xx)
    stamp = data["stamp_id"] == 233
    ink = stamp & (data["classes"] == 5)
    assert ink.any()
    stamp_yx = np.argwhere(stamp) + BOX[:2]
    ink_yx = np.argwhere(ink) + BOX[:2]
    signed_yx = np.argwhere(patch) + BOX[:2]
    authored_lones = root / (RF + "authored_lone_classes_v1.json")
    classes = load_json(authored_lones)
    margin = ndimage.binary_dilation(patch, structure=np.ones((3, 3))) & ~patch
    store = Path(load_json(POLICY)["destination"])
    catalog = store / CATALOGUE
    reference = Path(load_json(catalog)["production_readbacks"]["fjords"]["reference"])
    if not reference.is_absolute():
        reference = store / reference
    checked_sha(reference, REF_HASH)
    inland = EVIDENCE / "hm33/inland_r2/out/INLAND.json"
    inland_site = next(row for row in load_json(inland)["rows"] if row["block"] == "43/32")
    ys = slice(4128-BOX[0], 4224-BOX[0])
    xs = slice(3072-BOX[1], 3168-BOX[1])
    write(args.out / "BINDING.json", dict(
        status="PASS", registry=declared.record()["registry_sha256"], survey=file_identity(survey),
        signed_control=file_identity(controls), signed_native=int(patch.sum()),
        signed_bbox=[*signed_yx.min(axis=0).tolist(), *(signed_yx.max(axis=0)+1).tolist()],
        signed_source_classes=counts(data["classes"][patch]), signed_legacy_rough=counts(data["rough"][patch]),
        signed_geology=counts(geology[patch]), nearby_geology=counts(geology[margin]),
        block_geology=counts(geology[ys, xs]), block_legacy_rough=counts(data["rough"][ys, xs]),
        protected_basin_in_signed=int(np.sum(data["protected_basin"] & patch)),
        protected_basin_in_margin=int(np.sum(data["protected_basin"] & margin)),
        regional_plain_surrogate_m=report_base(data["base"], patch), stage_use="geographic survey only",
        stamp=dict(id=233, bounds_in_frame=[*stamp_yx.min(axis=0).tolist(), *(stamp_yx.max(axis=0)+1).tolist()],
                   centre_of_ink_yx=ink_yx.mean(axis=0).tolist(), surveyed_stamp_native=int(stamp.sum()),
                   surveyed_mountain_ink_native=int(ink.sum()), inside_d111_native=int(np.sum(stamp & patch)),
                   inside_43_32=int(stamp[ys, xs].sum()), original_mountain_classes=counts(data["classes"][stamp]),
                   nearest_stamp=nearest_mask(tr, stamp, signed_yx), nearest_original_ink=nearest_mask(tr, ink, signed_yx),
                   original_d107_geology=counts(geology[ink]), original_legacy_rough_regions=counts(data["rough"][ink]),
                   derived_source_support_m=report_base(data["source_summit_m"], ink),
                   individually_classified=classes["lp"].get("233"), classification_source=file_identity(authored_lones)),
        signed_lone_or_ambiguous_stamp_native=int(np.sum((data["stamp_id"] > 0) & patch)),
        signed_summit_support_native=int(np.sum(np.isfinite(data["source_summit_m"]) & patch)),
        installed_receiver_screen=coverage_screen(store, catalog),
        prior_marine_and_guide_screen=inland_site["contact"], prior_screen_identity=file_identity(inland),
        f3_reference=file_identity(reference)))


if __name__ == "__main__":
    dispatch(main)
