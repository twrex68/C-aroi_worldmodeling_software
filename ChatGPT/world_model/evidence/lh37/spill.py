"""Locate the LP-8 contact saddles responsible for excessive post-carve ponding."""

import os
from pathlib import Path

import numpy as np

from world_model.evidence.ht35.landform import neighbors
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import load_json

from world_model.evidence.lh37.carve import fine_samples, partition, plan_and_geography
from world_model.evidence.lh37.finish import condition_outgoing_datum, dimensions, MOVES, refine, reopen_pregrade, routing
from world_model.evidence.lh37.plan import BOX


def route_points(z, raw, flowing, coords, first):
    h, w = raw.shape[1:]
    index = {tuple(q): n for n, q in enumerate(coords)}
    trail = []
    k, y, x = first
    while True:
        trail.append((k, y, x))
        d = int(flowing[k, y, x])
        if d == 0:
            return trail
        yy, xx = np.array((y, x)) + MOVES[d]
        k = index[tuple(coords[k] + [yy // h, xx // w])]
        y, x = yy % h, xx % w
        assert z[k, y, x] < z[trail[-1]]


def main(args):
    root = Path(os.environ["CEAROI_ROOT"])
    declared.require_inside("lp", BOX.tolist(), root=root)
    store = Path(load_json(POLICY)["destination"])
    plan, source = plan_and_geography(store)
    declared.require_inside("lp", plan["bbox"], root=root)
    with np.load(source) as f:
        geo = {name: f[name] for name in f.files}
    coords, marine = partition(geo)
    ny, nx = map(int, geo["subdivision"])
    raw, _ = reopen_pregrade(store, plan, coords, ny, nx)
    row, col = np.indices((ny, nx), dtype=float)
    row = (row + .5) / ny - .5
    col = (col + .5) / nx - .5
    if args.out.parent.name == "spill_r3":
        raw, _ = condition_outgoing_datum(raw, coords, marine, geo, 32., row, col)
    wet, _ = refine(root, raw, coords, marine, geo["step"], seed=43324679)
    ns, ew = dimensions(coords, geo["transform"], ny, nx)
    valid = np.ones(raw.shape, bool)
    adjacent = neighbors(coords)
    original_fill = routing.fill(raw, valid, wet, adjacent, ns, ew)
    direction = routing.direction(original_fill, valid, wet, adjacent, ns, ew)
    delta = original_fill - raw
    local = coords - geo["bbox"][:2]
    signed = geo["signed"][tuple(local.T)]
    rank = []
    for k in np.flatnonzero(signed):
        dev = original_fill[k] - fine_samples(geo["regional"], local[k], row, col)
        y, x = np.unravel_index(np.argmax(dev), dev.shape)
        rank.append((float(dev[y, x]), int(k), int(y), int(x)))
    rank.sort(reverse=True)
    selected = []
    for i in (0, 40, 160, 300):
        excess, k, y, x = rank[i]
        path = route_points(original_fill, raw, direction, coords, (k, y, x))
        xyz = tuple(np.asarray(path).T)
        raw_axis = raw[xyz]
        influence = np.argmax(raw_axis)
        mark = coords[path[influence][0]].tolist()
        summary = [dict(native_yx=coords[path[j][0]].tolist(), fine_rc=list(map(int, path[j][1:])),
                        raw_m=float(raw_axis[j]), raised_m=float(original_fill[path[j]]))
                   for j in np.linspace(0, len(path) - 1, 17).astype(int)]
        selected.append(dict(rank=i, source_native=coords[k].tolist(), residual_m=excess, fill_m=float(delta[k, y, x]),
                             highest_raw_point_on_grade_route_native=mark, highest_raw_path_m=float(raw_axis.max()),
                             highest_raw_point_fine_rc=list(map(int, path[influence][1:])),
                             fine_steps=len(path) - 1, first_raw_m=float(raw[k, y, x]), fill_route=summary))
    coordinate_index = {tuple(q): n for n, q in enumerate(coords)}
    path = geo["native_course"]
    by_route = np.array([coordinate_index[tuple(p)] for p in path])
    coarse = [dict(index=int(i), native_yx=path[i].tolist(), min_m=float(raw[k].min()),
                   max_m=float(raw[k].max()), fill_m=float(delta[k].max()),
                   plain_mean_m=float(geo["regional"][tuple(path[i] - geo["bbox"][:2])]))
              for i, k in enumerate(by_route)]
    ordered = sorted(coarse, key=lambda item: item["fill_m"], reverse=True)
    write(args.out / "SPILL.json", dict(status="PASS", raised_signed_native_over_limit_count=sum(v[0] > 100 for v in rank),
           signed_cells=selected, basin_fill_over_100m_total=int(np.sum(delta > 100.)),
           route_head=coarse[:20], route_downstream=coarse[20::18], route_worst_fill=ordered[:15]))


if __name__ == "__main__":
    dispatch(main)
