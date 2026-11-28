"""Refine 16/25's remaining pools on the immutable revised mountain and apron."""

import hashlib
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy import ndimage

from world_model.evidence.ht35.landform import neighbors
from world_model.evidence.lh37 import mountain_spills
from world_model.evidence.lh37.ordinary_shore import refine
from world_model.evidence.lm37.mountain_relief_v1 import revise_original
from world_model.evidence.ph37.lone import LoneShape
from world_model.evidence.ro28.region import RANGES, ROUGH
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_district_window import grid_window
from world_model.lp_production_store import publish
from world_model.lp_terrain_bindings import LPGeologyMap
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "lm37"
BOX = [1530, 1411, 2042, 2505]
MOVES = np.array([(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1),
                  (-1, -1), (-1, 1), (1, -1), (1, 1)], np.int8)
sys.path.insert(0, str(HERE.parent / "hm33"))
from world_model.evidence.ht35.routing import fill, direction  # noqa: E402


def check_guards(root, coords, assumed):
    selected = tuple((coords - BOX[:2]).T)
    assert not grid_window(root / RANGES, "range_id", BOX)[selected].any()
    assert not grid_window(root / ROUGH, "region_id", BOX)[selected].any()
    assert not LPGeologyMap.load().sample(*coords.T).any()
    registry = Registry(str(root))
    matches = {r["obligation_id"]: r["locator"] for r in registry.rows if r["status"] == "CURRENT"}
    for key in assumed:
        assert not registry.locator_mask(matches[key])[tuple(coords.T)].any(), key
    return dict(range=0, rough_region=0, d107_geology=0, basin_guard_hits=0, checked_basin_rows=len(assumed))


def reopen(store, plan, coords, shape):
    records = sorted((load_json(path) for path in SOURCE.glob("build_r*/out/BUILT.json")),
                     key=lambda item: item["sector"])
    assert [v["sector"] for v in records] == list(range(8))
    assert len({v["key"] for v in records}) == 1
    raw = np.empty(shape)
    present = np.zeros(len(coords), bool)
    for row in records:
        assert row["plan"] == plan["geography_identity"]
        path = store / row["restart"]
        assert file_identity(path) == row["identity"]
        with np.load(path) as part:
            i = part["index"]
            np.testing.assert_array_equal(part["coords"], coords[i])
            assert not np.any(present[i])
            raw[i] = part["height"]
            present[i] = True
    assert present.all() and np.isfinite(raw).all()
    return raw, [item["identity"] for item in records]


def summary(added, check):
    z = added[check]
    return dict(over_1m=int(np.sum(z > 1.)), over_10m=int(np.sum(z > 10.)),
                over_25m=int(np.sum(z > 25.)), over_50m=int(np.sum(z > 50.)),
                percentiles_90_99_max_m=np.percentile(z, [90, 99, 100]).tolist())


def main(args):
    root = Path(os.environ["CEAROI_ROOT"])
    declared.require_inside("lp", BOX, root=root)
    policy = load_json(POLICY)
    store = Path(policy["destination"])
    plan = load_json(SOURCE / "plan_r2/out/PLAN.json")
    previous = load_json(SOURCE / "finish_r2/out/FINISHED.json")
    assert previous["plan"] == plan["geography_identity"]
    assert file_identity(store / plan["geography"]) == plan["geography_identity"]
    assert file_identity(store / previous["restart"]) == previous["identity"]
    with np.load(store / plan["geography"]) as data:
        geo = {name: data[name] for name in data.files}
    with np.load(store / previous["restart"]) as data:
        source = {name: data[name] for name in data.files}
    box = geo["bbox"]
    declared.require_inside("lp", box.tolist(), root=root)
    coords, wet = source["coords"], source["wet"]
    old = source["height"]
    old_code = source["codes"]
    h, w = map(int, source["subdivision"])
    local = tuple((coords - box[:2]).T)
    np.testing.assert_array_equal(coords, np.argwhere(geo["dry"] | geo["marine"]) + box[:2])
    signed, stamp, marine = (geo[key][local] for key in ("signed", "source_stamp", "marine"))
    assert signed.sum() == 4944 and stamp.sum() == 3707 and not np.any(signed & stamp)
    np.testing.assert_array_equal(signed, source["signed"])
    np.testing.assert_array_equal(stamp, source["source_stamp"])
    guards = check_guards(root, coords[~marine], plan["exact_guard_rows"])
    raw, provenance = reopen(store, plan, coords, old.shape)
    step = geo["step"]
    seat = plan["seat"]
    shape = LoneShape(tuple(np.array(seat["native_core_yx"]) * step), tuple(seat["axes_km"]),
                      seat["bearing_rad"], seat["effective_core_target_m"], seat["effective_tier_cap_m"], 16250106)
    row, col = np.indices((h, w), dtype=float)
    row = (row + .5) / h - .5
    col = (col + .5) / w - .5
    for k in np.flatnonzero((geo["distance_to_core_ink"][local] >= -3.5) & ~marine):
        y, x = coords[k]
        a, b = coords[k] - box[:2]
        edge = ndimage.map_coordinates(geo["distance_to_core_ink"], [a + row, b + col], order=1)
        raw[k] = revise_original(shape, (y + row) * step[0], (x + col) * step[1], raw[k], edge)
    core = tuple(previous["summit_index"])
    raw[core] = seat["effective_core_target_m"]
    expected_wet, shore = refine(root, raw, coords, marine, step, seed=16250106)
    np.testing.assert_array_equal(wet, expected_wet)
    assert shore == previous["shore"]
    near = neighbors(coords)
    valid = np.ones(raw.shape, bool)
    latitude, _, south, east = source["transform"]
    ns = 10512070. * np.radians(-south / h)
    ew = 10512070. * np.radians(east / w) * np.cos(np.radians(latitude + coords[:, 0] * south))
    replay = fill(raw, valid, wet, near, ns, ew)
    np.testing.assert_array_equal(replay, old)
    np.testing.assert_array_equal(direction(replay, valid, wet, near, ns, ew), old_code)
    del replay
    focal = geo["signed"] | geo["source_stamp"]
    distance = ndimage.distance_transform_edt(~focal, sampling=step)[local]
    pool_area = (distance <= 2.5) & ~marine
    allowed = (distance <= 8.) & ~marine
    geo["regional"] = geo["ordinary"]
    origins, pockets = mountain_spills.locate_pools(raw, old, coords, pool_area)
    cuts = mountain_spills.trace_cuts(raw, old, old_code, coords, wet, allowed, origins, ns, ew, MOVES)
    assert cuts and all(allowed[k] and (k, r, c) != core for k, r, c in cuts)
    baseline = old - raw
    readouts = []
    chosen = None
    for width in (.90, 1.18):
        preferred, cut_stats = mountain_spills.round_outlets(raw, coords, geo, cuts, allowed, row, col,
                                                             width, ~allowed, step)
        final = fill(preferred, valid, wet, near, ns, ew)
        codes = direction(final, valid, wet, near, ns, ew)
        assert np.isfinite(final).all() and np.all(final[~wet] > 0.) and np.all(final[wet] == 0.)
        assert np.all(codes[~wet] > 0) and not np.any(codes[wet])
        assert np.all(final <= old) and final[core] == seat["effective_core_target_m"] == final.max()
        assert final.max() <= seat["effective_tier_cap_m"] and np.count_nonzero(final == final.max()) == 1
        added = final - preferred
        peak_local = np.unravel_index(np.argmax(np.where(pool_area[:, None, None], added, -1.)), added.shape)
        evidence = dict(width=width, fill_everywhere=summary(added, ~wet), fill_stamp=summary(added, stamp),
                        fill_signed=summary(added, signed), fill_local=summary(added, pool_area),
                        largest_local_pool_native=coords[peak_local[0]].tolist(), cuts=cut_stats)
        readouts.append(evidence)
        quality = (evidence["fill_local"]["over_25m"], evidence["fill_local"]["over_10m"])
        if chosen is None or quality < chosen[0]:
            chosen = quality, final, codes, evidence
    _, final, codes, selected = chosen
    old_local = np.unravel_index(np.argmax(np.where(pool_area[:, None, None], baseline, -1.)), baseline.shape)
    former = dict(fill_everywhere=summary(baseline, ~wet), fill_stamp=summary(baseline, stamp),
                  fill_signed=summary(baseline, signed), fill_local=summary(baseline, pool_area),
                  largest_local_pool_native=coords[old_local[0]].tolist())
    method = file_identity(Path(mountain_spills.__file__))
    key = hashlib.sha256(str([previous["identity"], file_identity(Path(__file__)), method, selected["width"]]).encode()).hexdigest()[:12]
    name = f"restart/lone-mountain/16-25-ls45-{key}/terrain-and-drainage.npz"
    drainage = f"drainage/lone-mountain/16-25-ls45-{key}/bounded-spill-outlets.npz"
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp = Path(folder)
        packet = tmp / "terrain-and-drainage.npz"
        np.savez_compressed(packet, **dict(source, height=final, codes=codes))
        controls = tmp / "bounded-spill-outlets.npz"
        address = np.array(list(cuts), dtype=np.int32)
        np.savez_compressed(controls, native_yx=coords[address[:, 0]], fine_rc=address[:, 1:],
                            incision_depth_m=np.array(list(cuts.values())), outlet_width_scale=selected["width"])
        identities = {name: (packet, file_identity(packet)), drainage: (controls, file_identity(controls))}
        metadata = dict(original=previous["identity"], plan=plan["geography_identity"], original_build_parts=provenance,
                        method=method, settings=readouts, selected=selected, basin_checks=guards, exact_terrain_replay=True)
        receipt = publish(store, f"16-25-ls45-bounded-spill-{key}", identities, metadata, policy, tmp)
        assert all(file_identity(store / p) == identity for p, (_, identity) in identities.items())
    write(args.out / "CANDIDATE.json", dict(status="PASS_PHYSICAL", key=key, restart=name, identity=identities[name][1],
          drainage=drainage, release=receipt, source=previous["identity"], plan=plan["geography_identity"],
          peak_m=seat["effective_core_target_m"], peak_index=list(core), tier_cap_m=seat["effective_tier_cap_m"],
          dry_samples=int(np.sum(~wet)), original_ocean_stage_samples=int(wet.sum()), old=former, selected=selected,
          trials=readouts, pools=pockets, basin_checks=guards, original_replayed_bit_exact=True,
          all_native_centres_exact=True, maximum_cell_m=float(max(ns, ew.max()))))


if __name__ == "__main__":
    dispatch(main)
