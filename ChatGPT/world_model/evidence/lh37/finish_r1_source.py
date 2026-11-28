"""Join the 43/32 sectors, retain the single high summit, and verify strict marine drainage."""

import hashlib
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

from cearoi_metric_v1 import RADIUS_KM
from world_model.evidence.ht35.landform import neighbors
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

from world_model.evidence.lh37.carve import SECTORS, fine_samples, partition, plan_and_geography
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
    wet, coast = refine(root, raw, coords, marine, geo["step"], seed=43324679)
    shore_proof = HERE / "shore_r1/out/SHORE_GEOMETRY.json"
    shore_baseline = load_json(shore_proof)
    assert shore_baseline["status"] == "PASS"
    at_pitch = next(v for v in shore_baseline["trials"] if v["subdivision"] == [ny, nx])
    assert coast == {k: v for k, v in at_pitch.items() if k != "subdivision"}
    valid = np.ones(raw.shape, bool)
    nearby = neighbors(coords)
    final = routing.fill(raw, valid, wet, nearby, ns, ew)
    code = routing.direction(final, valid, wet, nearby, ns, ew)
    assert np.isfinite(final).all() and np.all(code[~wet] > 0) and np.all(code[wet] == 0)
    np.testing.assert_array_equal(final[wet], 0.)
    assert np.all(final[~wet] > 0)
    point = tuple(plan["seat"]["native_core_yx"])
    core_index = np.flatnonzero(np.all(coords == point, axis=1)).item()
    core_location = (core_index, ny // 2, nx // 2)
    peak = float(final[core_location])
    assert abs(peak - plan["seat"]["effective_core_target_m"]) < 1.e-8
    assert peak == final.max() and np.count_nonzero(final >= peak) == 1
    local = coords - geo["bbox"][:2]
    signed = geo["signed"][tuple(local.T)]
    stamp = geo["source_stamp"][tuple(local.T)]
    assert signed.sum() == 1155 and stamp.sum() == 4716
    assert not np.any(wet[signed | stamp])
    row, col = np.indices((ny, nx), dtype=float)
    row = (row + .5) / ny - .5
    col = (col + .5) / nx - .5
    plus = np.array([final[k] - fine_samples(geo["regional"], local[k], row, col)
                     for k in np.flatnonzero(signed)])
    added = final - raw
    summaries = dict(
        dry=int(np.count_nonzero(~wet)), wet=int(wet.sum()), signed=int(signed.sum() * ny * nx),
        stamp=int(stamp.sum() * ny * nx), summit_m=peak, tied_summits=0,
        min_marine_stage_m=float(final[wet].min()), max_marine_stage_m=float(final[wet].max()),
        signed_residual_min_max_m=[float(plus.min()), float(plus.max())],
        signed_final_fill_over_1m=int(np.sum(added[signed] > 1.)),
        mountain_final_fill_over_1m=int(np.sum(added[stamp] > 1.)),
        maximum_final_fill_m=float(added.max()), max_cell_m=float(max(ns, ew.max())),
    )
    if plus.min() < -100. or plus.max() > 100.:
        write(args.out / "GRADE_FAILURE.json", summaries)
        raise ValueError("The local terrain exceeds the R19 hill relief envelope after drainage")
    key = hashlib.sha256((parts[0]["key"] + file_identity(Path(__file__))["sha256"]).encode()).hexdigest()[:12]
    prefix = f"lone-hills/43-32-{key}"
    name = f"restart/{prefix}/terrain-and-drainage.npz"
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp = Path(folder)
        p = tmp / "terrain-and-drainage.npz"
        np.savez_compressed(p, coords=coords, height=final, codes=code, signed=signed, source_stamp=stamp,
                            marine=marine, wet=wet, transform=geo["transform"], subdivision=[ny, nx], moves=MOVES)
        ident = file_identity(p)
        receipt = publish(store, f"lone-hills-43-32-terrain-drainage-{key}", {name: (p, ident)},
                          dict(geography=plan["geography_identity"], source_parts=[v["release"] for v in parts],
                               grade=summaries, peak=plan["seat"], coastline=coast, marine_stage_m=0.,
                               shore_check=file_identity(shore_proof),
                               shoreline_source=file_identity(HERE / "ordinary_shore.py")), policy, tmp)
    write(args.out / "TERRAIN.json", dict(status="PASS", key=key, prefix=prefix, release=receipt,
          restart=name, restart_identity=ident, geo=plan["geography"], geo_identity=plan["geography_identity"],
          curved_supports=parts[0]["curved_supports"], statistics=summaries, summit=plan["seat"], coastline=coast,
          registry=declared.record()["registry_sha256"]))


if __name__ == "__main__":
    dispatch(main)
