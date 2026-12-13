"""Join the 43/32 sectors, retain the single high summit, and verify strict marine drainage."""

import hashlib
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

from cearoi_metric_v1 import RADIUS_KM
from world_model.evidence.ht35.landform import neighbors
from world_model.evidence.ph37.lone import LoneShape
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

from world_model.evidence.lh37.carve import SECTORS, fine_samples, partition, plan_and_geography
from world_model.evidence.lh37.foreland import fit, guide
from world_model.evidence.lh37 import mountain_relief, mountain_spills
from world_model.evidence.lh37.ordinary_shore import refine
from world_model.evidence.lh37.plan import BOX, HERE

sys.path.insert(0, str(HERE.parent / "hm33"))
from world_model.evidence.ht35 import routing  # noqa: E402

MOVES = np.array([(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1),
                  (-1, -1), (-1, 1), (1, -1), (1, 1)], np.int8)


def dimensions(coords, transform, ny, nx):
    latitude, _, south, east = transform
    radius = RADIUS_KM * 1000.
    ns = radius * np.radians(-south / ny)
    ew = radius * np.radians(east / nx) * np.cos(np.radians(latitude + coords[:, 0] * south))
    return ns, ew


def reopen_pregrade(store, plan, coords, ny, nx):
    candidates = [load_json(p) for p in HERE.glob("carve_r*/out/CARVED.json")]
    parts = sorted((p for p in candidates if p["plan"] == plan["geography_identity"]),
                   key=lambda item: item["sector"])
    assert [p["sector"] for p in parts] == list(range(SECTORS))
    assert len({p["key"] for p in parts}) == 1
    raw = np.empty((len(coords), ny, nx), np.float64)
    covered = np.zeros(len(coords), bool)
    for part in parts:
        name = store / part["restart"]
        assert file_identity(name) == part["identity"]
        with np.load(name) as f:
            index = f["index"]
            assert not np.any(covered[index])
            np.testing.assert_array_equal(f["coords"], coords[index])
            raw[index] = f["height"]
            covered[index] = True
    assert np.all(covered)
    return raw, parts


def fade_mask(geo, reach_km):
    owned_upland = (geo["dry"] & geo["lp8"]) | geo["signed"]
    distance = nd.distance_transform_edt(~owned_upland, sampling=geo["step"])
    transition = np.clip((distance - 4.) / reach_km, 0., 1.)
    return transition**2 * (3. - 2. * transition), owned_upland


def condition_outgoing_datum(raw, coords, marine, geo, reach_km, row, col):
    """Fade incidental raised-bed support beyond the actual mountain and hills being joined."""
    local = coords - geo["bbox"][:2]
    transition, owned_upland = fade_mask(geo, reach_km)
    excess = (geo["regional"] - geo["ordinary"]) * transition
    conditioned = raw.copy()
    largest = 0.
    changed = 0
    for i in np.flatnonzero(~marine):
        offset = fine_samples(excess, local[i], row, col)
        conditioned[i] -= offset
        largest = max(largest, float(offset.max()))
        changed += int(np.count_nonzero(offset))
    keep = owned_upland[tuple(local.T)]
    np.testing.assert_array_equal(conditioned[keep], raw[keep])
    assert np.all(conditioned[~marine] > 0.)
    return conditioned, dict(fade_span_km=reach_km, fixed_support_inner_km=4.,
                             terrain_positions_affected=changed, largest_offset_m=largest)


def revise_massif(raw, coords, geo, plan, row, col):
    local = coords - geo["bbox"][:2]
    step = geo["step"]
    support = geo["distance_to_core_ink"]
    seat = plan["seat"]
    shape = LoneShape(center_yx_km=tuple(np.array(seat["native_core_yx"]) * step),
                      axes_km=tuple(seat["axes_km"]), bearing_rad=seat["bearing_rad"],
                      peak_m=seat["effective_core_target_m"], tier_cap_m=seat["effective_tier_cap_m"], seed=43032233)
    active = np.flatnonzero(support[tuple(local.T)] >= -3.5)
    changed = 0
    largest = 0.
    for k in active:
        q = coords[k]
        y = (q[0] + row) * step[0]
        x = (q[1] + col) * step[1]
        clearance = fine_samples(support, local[k], row, col)
        old = raw[k]
        new = mountain_relief.revise_original(shape, y, x, old, clearance)
        changed += int(np.count_nonzero(old != new))
        largest = max(largest, float(np.max(np.abs(new - old))))
        raw[k] = new
    assert np.isfinite(raw).all() and np.count_nonzero(raw == shape.peak_m) == 1
    assert raw.max() == shape.peak_m
    return dict(source=file_identity(Path(mountain_relief.__file__)), touched_native_tiles=len(active),
                altered_samples=changed, largest_absolute_change_m=largest)


def main(args):
    root = Path(os.environ["CEAROI_ROOT"])
    declared.require_inside("lp", BOX.tolist(), root=root)
    policy = load_json(POLICY)
    store = Path(policy["destination"])
    plan, source = plan_and_geography(store)
    declared.require_inside("lp", plan["bbox"], root=root)
    with np.load(source) as f:
        geo = {name: f[name] for name in f.files}
    coords, marine = partition(geo)
    ny, nx = map(int, geo["subdivision"])
    ns, ew = dimensions(coords, geo["transform"], ny, nx)
    assert max(ns, ew.max()) <= 50.
    raw, parts = reopen_pregrade(store, plan, coords, ny, nx)
    shore_proof = HERE / "shore_r1/out/SHORE_GEOMETRY.json"
    shore_baseline = load_json(shore_proof)
    assert shore_baseline["status"] == "PASS"
    at_pitch = next(v for v in shore_baseline["trials"] if v["subdivision"] == [ny, nx])
    valid = np.ones(raw.shape, bool)
    nearby = neighbors(coords)
    point = tuple(plan["seat"]["native_core_yx"])
    core_index = np.flatnonzero(np.all(coords == point, axis=1)).item()
    core_location = (core_index, ny // 2, nx // 2)
    local = coords - geo["bbox"][:2]
    signed = geo["signed"][tuple(local.T)]
    stamp = geo["source_stamp"][tuple(local.T)]
    assert signed.sum() == 1155 and stamp.sum() == 4716
    row, col = np.indices((ny, nx), dtype=float)
    row = (row + .5) / ny - .5
    col = (col + .5) / nx - .5
    mountain = revise_massif(raw, coords, geo, plan, row, col)
    signed_mean = np.array([fine_samples(geo["regional"], local[k], row, col) for k in np.flatnonzero(signed)])
    outwash_span_km = 32.
    foundation, datum = condition_outgoing_datum(raw, coords, marine, geo, outwash_span_km, row, col)
    marine_mask, coast = refine(root, foundation, coords, marine, geo["step"], seed=43324679)
    assert coast == {k: v for k, v in at_pitch.items() if k != "subdivision"}
    first_grade = routing.fill(foundation, valid, marine_mask, nearby, ns, ew)
    first_directions = routing.direction(first_grade, valid, marine_mask, nearby, ns, ew)
    centerline, branch = guide(coords, first_grade, first_directions, signed, signed_mean, geo["step"], MOVES)
    del first_grade, first_directions
    transition, _ = fade_mask(geo, outwash_span_km)
    carried_lift = (geo["regional"] - geo["ordinary"]) * (1. - transition)
    trials = []
    selection = None
    for width_km in (.9, 1.8):
        candidate, branch_fit = fit(foundation, coords, marine, marine_mask, geo, carried_lift,
                                    centerline, width_km, row, col)
        wet = marine_mask
        assert not np.any(wet[signed | stamp])
        final = routing.fill(candidate, valid, wet, nearby, ns, ew)
        code = routing.direction(final, valid, wet, nearby, ns, ew)
        assert np.isfinite(final).all() and np.all(code[~wet] > 0) and np.all(code[wet] == 0)
        np.testing.assert_array_equal(final[wet], 0.)
        assert np.all(final[~wet] > 0.)
        peak = float(final[core_location])
        assert abs(peak - plan["seat"]["effective_core_target_m"]) < 1.e-8
        assert peak == final.max() and np.count_nonzero(final >= peak) == 1
        plus = final[signed] - signed_mean
        added = final - candidate
        summaries = dict(
            dry=int(np.count_nonzero(~wet)), wet=int(wet.sum()), signed=int(signed.sum() * ny * nx),
            stamp=int(stamp.sum() * ny * nx), summit_m=peak, tied_summits=0,
            min_marine_stage_m=float(final[wet].min()), max_marine_stage_m=float(final[wet].max()),
            signed_residual_min_max_m=[float(plus.min()), float(plus.max())],
            signed_final_fill_over_1m=int(np.sum(added[signed] > 1.)),
            mountain_final_fill_over_1m=int(np.sum(added[stamp] > 1.)),
            mountain_final_fill_over_25m=int(np.sum(added[stamp] > 25.)),
            mountain_final_fill_over_100m=int(np.sum(added[stamp] > 100.)),
            mountain_maximum_final_fill_m=float(added[stamp].max()),
            all_final_fill_over_1m=int(np.sum(added > 1.)),
            maximum_final_fill_m=float(added.max()), max_cell_m=float(max(ns, ew.max())),
            full_d8_valid=True, datum=datum, foreland_fit=branch_fit,
        )
        trials.append(summaries)
        if -100. <= plus.min() and plus.max() <= 100.:
            quality = (summaries["signed_final_fill_over_1m"], summaries["all_final_fill_over_1m"])
            if selection is None or quality < selection[0]:
                selection = quality, final, code, wet, coast, summaries, candidate
    write(args.out / "FORELAND_TRIALS.json", dict(trials=trials, traced_branch=branch,
                                                comparison="R19 relief and strict D8 to fixed original marine stage"))
    if selection is None:
        raise ValueError("Neither curved foreland outlet preserves R19")
    _, initial, first_code, wet, coast, summaries, candidate = selection
    del selection, raw, foundation, added, final, code
    basin_origins, ponding = mountain_spills.locate_pools(candidate, initial, coords, stamp)
    uncut = initial - candidate
    allowed = (geo["distance_to_core_ink"][tuple(local.T)] > -3.5) & ~signed & ~marine
    cuts = mountain_spills.trace_cuts(candidate, initial, first_code, coords, wet, allowed,
                                     basin_origins, ns, ew, MOVES)
    if not cuts:
        raise ValueError("No preliminary filled hollow has an available cut through unprotected terrain")
    spill_results = []
    spill_choice = None
    for width_scale in (.90, 1.18):
        terraced, width_metrics = mountain_spills.round_outlets(
            candidate, coords, geo, cuts, allowed, row, col, width_scale, ~allowed, geo["step"])
        final = routing.fill(terraced, valid, wet, nearby, ns, ew)
        code = routing.direction(final, valid, wet, nearby, ns, ew)
        plus = final[signed] - signed_mean
        added = final - terraced
        local_added = added[stamp]
        result = summaries.copy()
        top = np.unravel_index(np.argmax(added), added.shape)
        result.update(signed_residual_min_max_m=[float(plus.min()), float(plus.max())],
                      signed_final_fill_over_1m=int(np.sum(added[signed] > 1.)),
                      all_final_fill_over_1m=int(np.sum(added > 1.)),
                      mountain_final_fill_over_1m=int(np.sum(local_added > 1.)),
                      mountain_final_fill_over_25m=int(np.sum(local_added > 25.)),
                      mountain_final_fill_over_100m=int(np.sum(local_added > 100.)),
                      mountain_maximum_final_fill_m=float(np.max(local_added)),
                      maximum_final_fill_m=float(added[top]), largest_fill_native_yx=coords[top[0]].tolist(),
                      summit_m=float(final[core_location]), outlet_refinement=width_metrics)
        assert np.isfinite(final).all() and np.all(code[~wet] > 0) and np.all(code[wet] == 0)
        assert np.all(final[wet] == 0.) and np.all(final[~wet] > 0.)
        peak = final[core_location]
        assert abs(peak - plan["seat"]["effective_core_target_m"]) < 1.e-8
        assert peak == final.max() and np.count_nonzero(final >= peak) == 1
        spill_results.append(result)
        if -100. <= plus.min() and plus.max() <= 100.:
            quality = (result["mountain_final_fill_over_25m"], result["mountain_maximum_final_fill_m"])
            if spill_choice is None or quality < spill_choice[0]:
                spill_choice = quality, final, code, result
    write(args.out / "MOUNTAIN_SPILLS.json", dict(
        trials=spill_results, ponding=ponding, previous_mountain_max_fill_m=float(np.max(uncut[stamp])),
        previous_mountain_filled_over_25m=int(np.sum(uncut[stamp] > 25.)),
        previous_mountain_filled_over_100m=int(np.sum(uncut[stamp] > 100.)),
        module=file_identity(Path(mountain_spills.__file__)),
    ))
    if spill_choice is None:
        raise ValueError("The selective spill cuts cannot preserve R19")
    _, final, code, summaries = spill_choice
    key = hashlib.sha256((parts[0]["key"] + file_identity(Path(__file__))["sha256"] +
                          mountain["source"]["sha256"] + file_identity(Path(mountain_spills.__file__))["sha256"]
                          ).encode()).hexdigest()[:12]
    prefix = f"lone-hills/43-32-{key}"
    name = f"restart/{prefix}/terrain-and-drainage.npz"
    guide_name = f"drainage/{prefix}/foreland-branch-controls.npz"
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp = Path(folder)
        p = tmp / "terrain-and-drainage.npz"
        np.savez_compressed(p, coords=coords, height=final, codes=code, signed=signed, source_stamp=stamp,
                            marine=marine, wet=wet, transform=geo["transform"], subdivision=[ny, nx], moves=MOVES)
        ident = file_identity(p)
        q = tmp / "foreland-branch.npz"
        np.savez_compressed(q, yx_km=centerline, width_km=summaries["foreland_fit"]["foreland_half_width_km"],
                            scope_km=outwash_span_km, step_km=geo["step"])
        outputs = {name: (p, ident), guide_name: (q, file_identity(q))}
        receipt = publish(store, f"lone-hills-43-32-terrain-drainage-{key}", outputs,
                          dict(geography=plan["geography_identity"], source_parts=[v["release"] for v in parts],
                               grade=summaries, foreland_trials=trials, peak=plan["seat"], coastline=coast, marine_stage_m=0.,
                               foreland_branch=guide_name, mountain=mountain,
                               mountain_spills=file_identity(args.out / "MOUNTAIN_SPILLS.json"),
                               shore_check=file_identity(shore_proof),
                               shoreline_source=file_identity(HERE / "ordinary_shore.py")), policy, tmp)
    write(args.out / "TERRAIN.json", dict(status="PASS", key=key, prefix=prefix, release=receipt,
          restart=name, restart_identity=ident, geo=plan["geography"], geo_identity=plan["geography_identity"],
          curved_supports=parts[0]["curved_supports"], statistics=summaries, summit=plan["seat"], coastline=coast,
          foreland_branch=guide_name, mountain=mountain,
          registry=declared.record()["registry_sha256"]))


if __name__ == "__main__":
    dispatch(main)
