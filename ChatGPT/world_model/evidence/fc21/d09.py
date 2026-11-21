"""Height-free replay and floor-bound reachability proof for the D-58 plain."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
from numba import njit
from scipy import ndimage
from world_model import network_first

from cearoi_erosion_v4 import D8_DX, D8_DY, _heap_pop, _heap_push


EVIDENCE = Path("ChatGPT/world_model/evidence")
PREFLIGHT_SHA256 = "1d1a53d8b445c7c3d9ab539bf85d20221d496a07e8be4de115ab9e509661c1e2"
D8 = np.ones((3, 3), dtype=bool)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def array_sha(array):
    return hashlib.sha256(np.ascontiguousarray(array).view(np.uint8)).hexdigest()


@njit
def forest_floor(receiver, order, surface, start):
    """Recover the routing floors carried by the returned seeded forest."""
    floor = np.full(surface.size, np.inf)
    for cell in order:
        parent = receiver[cell]
        floor[cell] = start[cell] if parent < 0 else max(floor[parent], surface[cell])
    return floor


@njit
def minimum_floor(root, usable, h, w, surface, start, room):
    """Use a monotone priority flood to find all paths admitted by the same bounds.

    Route floor cannot fall on extension. When a child is first admitted from
    the lowest unexpanded floor, any later parent can offer only an equal or
    higher floor. If that first proposal is blocked, later proposals cannot
    help. Root levels are fixed and roots are still only starting points.
    """
    floor = np.full(surface.size, np.inf)
    heap_floor = np.empty(surface.size)
    heap_cell = np.empty(surface.size, np.int32)
    size = 0
    for cell in range(surface.size):
        if root[cell]:
            floor[cell] = start[cell]
            size = _heap_push(heap_floor, heap_cell, size, start[cell], cell)
    while size:
        level, parent, size = _heap_pop(heap_floor, heap_cell, size)
        py, px = divmod(parent, w)
        for dy, dx in zip(D8_DY, D8_DX):
            y, x = py + dy, px + dx
            if not (0 <= y < h and 0 <= x < w):
                continue
            child = y * w + x
            if not usable[child] or np.isfinite(floor[child]):
                continue
            proposal = max(level, surface[child])
            if proposal <= surface[child] + room[child]:
                floor[child] = proposal
                size = _heap_push(heap_floor, heap_cell, size, proposal, child)
    return floor


@njit
def missing_frontier(root, h, w, surface, room, floor):
    """Best one-step excess at each unreached cell next to a reached cell."""
    excess = np.full(surface.size, np.inf)
    from_root = np.full(surface.size, np.inf)
    for cell in range(surface.size):
        if np.isfinite(floor[cell]):
            continue
        y, x = divmod(cell, w)
        ceiling = surface[cell] + room[cell]
        for dy, dx in zip(D8_DY, D8_DX):
            py, px = y + dy, x + dx
            if not (0 <= py < h and 0 <= px < w):
                continue
            parent = py * w + px
            gap = max(floor[parent], surface[cell]) - ceiling
            excess[cell] = min(excess[cell], gap)
            if root[parent]:
                from_root[cell] = min(from_root[cell], gap)
    return excess, from_root


def gap_summary(gaps, width, taper_limited):
    finite = np.isfinite(gaps)
    count = int(finite.sum())
    result = {
        "cells": count,
        "admissible_at_same_parent_floor": int(np.count_nonzero(gaps <= 0)),
        "taper_limited_cells": int(np.count_nonzero(finite & taper_limited)),
        "relief_share_cap_cells": int(np.count_nonzero(finite & ~taper_limited)),
    }
    if count:
        row, col = divmod(int(gaps.argmin()), width)
        result.update(
            minimum_gap_m=float(gaps.min()),
            median_gap_m=float(np.median(gaps[finite])),
            maximum_gap_m=float(gaps[finite].max()),
            minimum_gap_cell=[row, col],
        )
    return result


def component_summary(editable, root, missing):
    labels, count = ndimage.label(editable, structure=D8)
    sizes = np.bincount(labels.ravel(), minlength=count + 1)
    adjacent = editable & ndimage.binary_dilation(root, structure=D8)
    touches_root = np.bincount(labels[adjacent], minlength=count + 1)[1:] > 0
    missing_counts = np.bincount(labels[missing], minlength=count + 1)[1:]
    return {
        "editable_components_8_neighbor": int(count),
        "components_without_root_contact": int(np.count_nonzero(~touches_root)),
        "cells_in_components_without_root_contact": int(sizes[1:][~touches_root].sum()),
        "largest_editable_component_cells": int(sizes[1:].max()),
        "editable_cells_adjacent_to_root": int(adjacent.sum()),
        "components_with_seeded_missing_cells": int(np.count_nonzero(missing_counts)),
        "components_entirely_missing_from_seeded_forest": int(np.count_nonzero(missing_counts == sizes[1:])),
    }


def diagnose(root, usable, h, w, surface, start, room, receiver, order, relief_cap):
    seeded_floor = forest_floor(receiver, order, surface, start)
    seeded_missing = ~np.isfinite(seeded_floor)
    assert int(seeded_missing.sum()) == surface.size - len(order)
    assert np.all(usable[seeded_missing]) and np.all(np.isfinite(seeded_floor[root]))
    least_floor = minimum_floor(root, usable, h, w, surface, start, room)
    absolute_missing = ~np.isfinite(least_floor)
    assert np.all(least_floor[~seeded_missing] <= seeded_floor[~seeded_missing])
    assert not np.any(absolute_missing & ~seeded_missing)
    seeded_gap, root_gap = missing_frontier(root, h, w, surface, room, seeded_floor)
    least_gap, _ = missing_frontier(root, h, w, surface, room, least_floor)
    assert not np.any(seeded_gap <= 0) and not np.any(least_gap <= 0)
    taper_limited = room < relief_cap
    shape = h, w
    return {
        "editable_cells": int(usable.sum()),
        "root_cells": int(root.sum()),
        "seeded_missing_cells": int(seeded_missing.sum()),
        "seeded_missing_sha256": array_sha(seeded_missing),
        "seeded_missing_reachable_under_same_bounds": int(np.count_nonzero(seeded_missing & ~absolute_missing)),
        "minimum_floor_connected_cells": int(np.count_nonzero(~absolute_missing)),
        "minimum_floor_missing_cells": int(absolute_missing.sum()),
        "minimum_floor_missing_sha256": array_sha(absolute_missing),
        "editable_topology": component_summary(usable.reshape(shape), root.reshape(shape), seeded_missing.reshape(shape)),
        "routing_room_relief_cap_m": relief_cap,
        "seeded_missing_next_to_root": gap_summary(root_gap, w, taper_limited),
        "seeded_missing_next_to_any_connected_cell": gap_summary(seeded_gap, w, taper_limited),
        "minimum_floor_missing_next_to_any_connected_cell": gap_summary(least_gap, w, taper_limited),
    }


def replay(candidate, base, context, ports, frame, scope, distance, cfg):
    construct = network_first.construct
    grow_surface = network_first._grow_surface
    captures = []
    bound_settings = {}

    def forest(cost, root, usable, v0, v1, v2, v3, h, w, surface, start, room):
        result = grow_surface(cost, root, usable, v0, v1, v2, v3, h, w, surface, start, room)
        captures.append((root, usable, h, w, surface, start, room, result[0], result[1]))
        return result

    def network_only(*args, **kwargs):
        bound_settings.update(kwargs)
        return construct(*args, **kwargs, network_only=True)

    network_first._grow_surface = forest
    network_first.construct = network_only
    try:
        heights, stages, report, noise_info = candidate.construct_plain(
            base, np.zeros_like(context), context, ports, frame, scope, distance, cfg
        )
    finally:
        network_first._grow_surface = grow_surface
        network_first.construct = construct

    assert heights is None and stages == {}
    assert report["network_only"] and report["heights_built"] is False
    assert report["network_connected"] is False and report["trunks"] == []
    assert len(captures) == 1
    captured = captures[0]
    assert np.array_equal(captured[0], context.ravel())
    assert np.array_equal(captured[1], (~context).ravel())
    relief_cap = bound_settings.get("channel_relief_share", .25) * bound_settings["design_relief_m"]
    proof = diagnose(*captured, relief_cap)
    assert proof["seeded_missing_cells"] == base.size - report["connected_cells"]
    return report, noise_info, bound_settings, proof


def main(root, out):
    jp = root / EVIDENCE / "jp21"
    rc = root / EVIDENCE / "rc21"
    preflight_path = jp / "PREFLIGHT.json"
    assert sha(preflight_path) == PREFLIGHT_SHA256
    pre = read(preflight_path)
    assert pre["passed"]
    for rel, expected in pre["pinned"].items():
        assert sha(root / rel) == expected, rel
    assert sha(Path(network_first.__file__)) == pre["pinned"]["ChatGPT/world_model/network_first.py"]
    prep = jp / pre["prepared_file"]
    assert sha(prep) == pre["prepared_sha256"]
    spec = importlib.util.spec_from_file_location("frozen_jp21_candidate", jp / "candidate.py")
    candidate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(candidate)
    assert sha(Path(candidate.plains.__file__)) == pre["pinned"]["v3_new_world/modeling/scripts/l3_plains_stage_v153.py"]

    from world_model.manufactured_join import BINDINGS

    cfg = candidate.inputs(root)["plain"]
    chart_record = read(rc / "chart_r2/out/CHART.json")
    base, fixed, owner = candidate.load_chart(rc / "chart_r2/out/CHART.npz", chart_record["chart_sha256"])
    split = pre["plain_first_col"]
    assert (owner[:, :split] == 8).all() and (owner[:, split:] == 24).all()
    with np.load(prep, allow_pickle=False) as arrays:
        context, ports, distance = arrays["context"], arrays["ports"], arrays["distance_m"]
    assert np.all(context[fixed[:, split:]]) and np.all(context[ports])
    base32 = base[:, split:].astype(np.float32)
    report, noise_info, settings, proof = replay(
        candidate, base32, context, ports, pre["plain_frame"], pre["execution_scope"], distance, cfg
    )
    next_check = (
        "Test deterministic lower-floor alternative labels on a bounded manufactured fixture under the same limits "
        "and compare coverage with the frozen seeded forest before considering any height work."
        if proof["minimum_floor_missing_cells"] == 0 else
        "Trace the lowest blocked frontier on a bounded manufactured witness. A different route or seed alone "
        "cannot complete coverage under these exact roots, floor law and bounds."
    )
    result = {
        "schema": "fc21-d09-network-diagnosis-v1",
        "preflight_sha256": PREFLIGHT_SHA256,
        "prepared_sha256": pre["prepared_sha256"],
        "verified_d58_pins": pre["pinned"],
        "verified_join_input_pins": {str(path): digest for path, digest in BINDINGS.values()},
        "frozen_stage": {"form": candidate.FORM, "seed": cfg["seed"], "settings": settings},
        "inputs": {
            "frame": pre["plain_frame"],
            "execution_scope": pre["execution_scope"],
            "shape": list(base32.shape),
            "float32_base_sha256": array_sha(base32),
            "context_sha256": array_sha(context),
            "ports_sha256": array_sha(ports),
            "distance_sha256": array_sha(distance),
            "port_cells": int(ports.sum()),
            "noise": noise_info,
        },
        "constructor": report,
        "diagnosis": proof,
        "proof_scope": (
            "The seeded replay is the original attempt's actual forest call with a height-free return. "
            "The minimum-floor proof retains the same D8 grid, roots, per-cell room, and propagated-floor rule. "
            "It changes only the priority in the independent proof and saves no terrain. Feasible floor coverage "
            "alone does not establish strict descent, outlet identity, channel stages, or plain morphology."
        ),
        "candidate_attempts_started": 0,
        "next_height_free_check": next_check,
    }
    (out / "D09.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("root", "work", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True)
    main(args.root, args.out)
