"""Exact-mask, height-free witness for sparse C2 receiver repairs after D-58."""
import argparse
from functools import lru_cache
import importlib.util
import json
from pathlib import Path

import numpy as np
from numba import njit

from cearoi_erosion_v4 import _step_len_m
from cearoi_metric_v1 import gc_km
from cearoi_s12_sheet_geom_v3 import sheet_geom
from world_model import network_first

from d09 import EVIDENCE, PREFLIGHT_SHA256, array_sha, read, sha


D8 = np.array([(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx], dtype=int)


@njit
def certify(receiver, root, usable, v0, v1, v2, v3, h, w, surface, start, room, cost):
    """Build a receiver-first traversal and recompute each path's floor, length and cost."""
    n = receiver.size
    first_child = np.full(n, -1, dtype=np.int32)
    next_child = np.full(n, -1, dtype=np.int32)
    order = np.empty(n, dtype=np.int64)
    step = np.zeros(n)
    best = np.full(n, np.inf)
    floor = np.full(n, np.inf)
    count = 0
    illegal = 0
    for node in range(n-1, -1, -1):
        parent = receiver[node]
        if root[node]:
            if parent != -1 or usable[node]:
                illegal += 1
            continue
        if parent < 0 or parent >= n or not usable[node]:
            illegal += 1
            continue
        dy, dx = parent//w-node//w, parent % w-node % w
        if abs(dy) > 1 or abs(dx) > 1 or (dy == 0 and dx == 0):
            illegal += 1
            continue
        step[node] = _step_len_m(v0, v1, v2, v3, node, dy, dx)
        if not np.isfinite(step[node]) or step[node] <= 0:
            illegal += 1
        next_child[node] = first_child[parent]
        first_child[parent] = node
    for node in range(n):
        if root[node]:
            order[count] = node
            best[node] = 0
            floor[node] = start[node]
            count += 1
    cursor = 0
    while cursor < count:
        node = order[cursor]
        child = first_child[node]
        while child >= 0:
            floor[child] = max(floor[node], surface[child])
            best[child] = best[node] + step[child]*cost[child]
            order[count] = child
            count += 1
            child = next_child[child]
        cursor += 1
    outside = np.flatnonzero(usable & np.isfinite(floor) & (floor > surface+room))
    return order[:count].copy(), step, best, floor, illegal, outside


def raw_paths(chart, plain_split, binding, ext, root, missing, h, w):
    """Follow float64 C2 physical D8 from only the omitted cells to their first existing root."""
    chart_halo = chart["parent_halo_m"]
    y0, _, x0, _ = binding["window"]
    ymin, _, xmin, _ = ext["context_half_open"]
    sy, sx = binding["subdivisions"]
    cy, cx = (y0-ymin)*sy, (x0-xmin)*sx
    metric = sheet_geom("lp", *binding["shape"])
    dy, dx = D8.T

    @lru_cache(maxsize=None)
    def raw(node):
        y, x = divmod(node, w)
        chart_x = x+plain_split
        lat_index = ymin + (cy+y-sy//2)/sy
        lon_index = xmin + (cx+chart_x-sx//2)/sx
        lat, lon = metric.latlon(lat_index, lon_index)
        near_lat, near_lon = metric.latlon(lat_index+dy/sy, lon_index+dx/sx)
        center = chart_halo[y+1, chart_x+1]
        neighbor = chart_halo[y+1+dy, chart_x+1+dx]
        score = (center-neighbor) / gc_km(lat, lon, near_lat, near_lon)
        index = int(np.argmax(score))
        ny, nx = y+int(dy[index]), x+int(dx[index])
        if score[index] <= 0:
            return None, "raw_C2_terminal_before_context_root", [y, x]
        if not (0 <= ny < h and 0 <= nx < w):
            return None, "raw_C2_exits_plain_before_context_root", [ny, nx]
        assert center > neighbor[index]
        return ny*w+nx, None, [ny, nx]

    edges = {}
    starts = []
    for initial in missing.tolist():
        node = initial
        path = [node]
        landed = None
        obstruction = None
        while not root[node]:
            target, reason, target_yx = raw(node)
            if target is None:
                obstruction = dict(reason=reason, stopped_plain_yx=list(divmod(node, w)), raw_next_plain_yx=target_yx)
                break
            path.append(target)
            node = target
        else:
            landed = list(divmod(node, w))
            edges.update(zip(path, path[1:]))
        starts.append(dict(start_plain_yx=list(divmod(initial, w)), root_plain_yx=landed,
                           path_edge_count=len(path)-1, path_sha256=array_sha(np.asarray(path, dtype="<i8")),
                           blocker=obstruction))
    return edges, starts


def execute(candidate, base32, context, ports, frame, scope, distance, cfg, chart, split, binding, ext, diagnosed):
    construct = network_first.construct
    grow_surface = network_first._grow_surface
    result = {}

    def propose(cost, root, usable, v0, v1, v2, v3, h, w, surface, start, room):
        seeded = grow_surface(cost, root, usable, v0, v1, v2, v3, h, w, surface, start, room)
        receiver, order, step, best = seeded
        if len(order) == receiver.size:
            result.update(null_path=True, proposal_succeeded=False, reason="The original seeded forest already covered this input")
            return seeded
        mask = np.ones(receiver.size, dtype=bool)
        mask[order] = False
        missing = np.flatnonzero(mask)
        assert len(missing) == diagnosed["diagnosis"]["seeded_missing_cells"] == 92
        assert array_sha(mask) == diagnosed["diagnosis"]["seeded_missing_sha256"]
        assert np.array_equal(root, context.ravel()) and np.array_equal(usable, (~context).ravel())
        edges, starts = raw_paths(chart, split, binding, ext, root, missing, h, w)
        repaired = receiver.copy()
        for a, b in edges.items():
            repaired[a] = b
        patched, patched_step, patched_best, floor, illegal, outside = certify(
            repaired, root, usable, v0, v1, v2, v3, h, w, surface, start, room, cost
        )
        changed = np.flatnonzero(receiver != repaired)
        assert set(changed.tolist()) <= edges.keys()
        successful_paths = sum(row["blocker"] is None for row in starts)
        result.update(
            null_path=False, sparse_raw_path_count=successful_paths, seed_omissions=len(missing),
            all_raw_path_edge_count=len(edges), changed_edge_count=len(changed),
            newly_linked_edge_count=int(np.count_nonzero(receiver[changed] < 0)),
            previously_linked_edges_changed=int(np.count_nonzero(receiver[changed] >= 0)),
            off_path_receivers_identical=True,
            exact_seeded_receiver_sha256=array_sha(receiver),
            exact_seeded_step_sha256=array_sha(step), exact_seeded_order_sha256=array_sha(order),
            original_room_sha256=array_sha(room), original_roots_sha256=array_sha(root),
            original_root_level_sha256=array_sha(start),
            checked_forest_cells=receiver.size, reachable_from_root=len(patched),
            outside_original_floor_room_cells=len(outside), illegal_raw_edges=illegal,
            unreachable_from_roots=receiver.size-len(patched),
            sparse_raw_paths=starts,
            first_outside_original_floor_room=[
                dict(plain_yx=list(divmod(int(cell), w)), above_ceiling_m=float(floor[cell]-surface[cell]-room[cell]))
                for cell in outside[:20]
            ],
        )
        result["proposal_succeeded"] = (
            successful_paths == len(missing) and len(patched) == receiver.size and illegal == 0 and len(outside) == 0
        )
        # Retain enough to reconstruct the exact graft, including no-op raw path edges.
        result["sparse_edges"] = [
            dict(child_plain_id=a, receiver_plain_id=b, baseline_seeded_receiver_plain_id=int(receiver[a]),
                 edge_length_m=float(patched_step[a]))
            for a, b in sorted(edges.items())
        ]
        if not result["proposal_succeeded"]:
            return seeded
        position = np.empty(receiver.size, dtype=np.int32)
        position[patched] = np.arange(receiver.size, dtype=np.int32)
        assert np.all(position[repaired[usable]] < position[usable])
        unchanged = (repaired == receiver) & ~root & ~mask
        np.testing.assert_array_equal(patched_step[unchanged], step[unchanged])
        result.update(
            every_receiver_precedes_its_donors=True,
            unchanged_receiver_lengths_bit_exact=True,
            witness_receiver_sha256=array_sha(repaired),
            witness_metric_step_sha256=array_sha(patched_step),
            witness_receiver_before_donor_order_sha256=array_sha(patched),
            witness_accumulated_floor_sha256=array_sha(floor),
        )
        return repaired, patched, patched_step, patched_best

    def network_only(*args, **kwargs):
        return construct(*args, **kwargs, network_only=True)

    network_first._grow_surface = propose
    network_first.construct = network_only
    try:
        heights, stages, report, _ = candidate.construct_plain(
            base32, np.zeros_like(context), context, ports, frame, scope, distance, cfg
        )
    finally:
        network_first._grow_surface = grow_surface
        network_first.construct = construct
    assert heights is None and stages == {} and report["heights_built"] is False
    assert report["network_only"] and report["trunks"] == []
    assert report["network_connected"] == (result["proposal_succeeded"] or result["null_path"])
    return result, report


def main(root, out):
    evidence = root / EVIDENCE
    jp = evidence/"jp21"
    rc = evidence/"rc21"
    preflight = jp/"PREFLIGHT.json"
    assert sha(preflight) == PREFLIGHT_SHA256
    pre = read(preflight)
    for rel, identity in pre["pinned"].items():
        assert sha(root/rel) == identity, rel
    assert sha(Path(network_first.__file__)) == pre["pinned"]["ChatGPT/world_model/network_first.py"]
    prep = jp/pre["prepared_file"]
    assert sha(prep) == pre["prepared_sha256"]
    diagnose_path = evidence/"fc21/d09_r1/out/D09.json"
    diagnosed = read(diagnose_path)
    assert diagnosed["preflight_sha256"] == PREFLIGHT_SHA256 and diagnosed["prepared_sha256"] == pre["prepared_sha256"]
    spec = importlib.util.spec_from_file_location("frozen_jp21_candidate", jp/"candidate.py")
    candidate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(candidate)
    assert sha(Path(candidate.plains.__file__)) == pre["pinned"]["v3_new_world/modeling/scripts/l3_plains_stage_v153.py"]
    cfg = candidate.inputs(root)["plain"]
    chart_path = rc/"chart_r2/out/CHART.npz"
    chart_info = read(rc/"chart_r2/out/CHART.json")
    base, fixed, owner = candidate.load_chart(chart_path, chart_info["chart_sha256"])
    split = pre["plain_first_col"]
    assert (owner[:, :split] == 8).all() and (owner[:, split:] == 24).all()
    with np.load(chart_path, allow_pickle=False) as arrays:
        chart = {"parent_halo_m": arrays["parent_halo_m"]}
    with np.load(prep, allow_pickle=False) as arrays:
        context, ports, distance = arrays["context"], arrays["ports"], arrays["distance_m"]
    assert np.all(context[fixed[:, split:]]) and np.all(context[ports])
    base32 = base[:, split:].astype(np.float32)
    for key, value in dict(float32_base=base32, context=context, ports=ports, distance=distance).items():
        assert array_sha(value) == diagnosed["inputs"][key+"_sha256"]
    binding = read(rc/"bind_r1/out/C2.json")
    ext = read(rc/"verify_r3/out/EXTERIOR.json")
    result, report = execute(candidate, base32, context, ports, pre["plain_frame"], pre["execution_scope"],
                             distance, cfg, chart, split, binding, ext, diagnosed)
    assert read(evidence/"fc21/CONTROL.json")["attempts_started"] == 0
    output = dict(
        schema="fc21-d09-sparse-graft-witness-v1", d09_diagnosis_sha256=sha(diagnose_path),
        preflight_sha256=PREFLIGHT_SHA256, prepared_sha256=pre["prepared_sha256"],
        verified_attempt24_input_pins=pre["pinned"], witness=result, constructor=report,
        scope=("In-memory, height-free witness on the frozen attempt-24 plain. Only walk raw C2 receivers "
               "from original omissions to existing constructor roots. The proposal adds or replaces receivers "
               "on that sparse union, preserving all off-path receivers and all original bounds. A complete seeded "
               "forest returns from the wrapper with its original objects before any graft work. The witness "
               "does not measure final strict height descent, sanctioned outlet IDs or morphology."),
        candidate_attempts_started=0, production_code_edited=False, scientific_acceptance=False,
    )
    (out/"WITNESS.json").write_text(json.dumps(output, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("root", "work", "out"):
        parser.add_argument("--"+name, required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True)
    main(args.root, args.out)
