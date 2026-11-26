"""Bounded D09 attempt-25 mechanism reproductions on immutable C2 crops."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback

import numpy as np
import cearoi_metric_v1 as metric
import l3_plains_stage_v153 as plains
from cearoi_s12_sheet_geom_v3 import sheet_geom
from world_model import network_first
from world_model.manufactured_join import BINDINGS, FORM, inputs


EVIDENCE = Path("ChatGPT/world_model/evidence")
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent/"fc21"))
from witness import certify


FROZEN_PREFLIGHT = "9771b15f03a9a2b3367a24be0e23dd185e86bfa5ac71a97902ece6a0b59e0543"
FROZEN_REFUSAL = "d4f07fe81cda74bea31ab45cfc500988611015650d783018c30f2231c08c9e22"
CROPS = {"east_small": [1710, 2110, 540, 780], "east_large": [1500, 2150, 380, 780]}
D8 = tuple((dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)
GEOMETRY = ("gyy", "gxy", "gyx", "gxx", "area_km2")


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def array_sha(array):
    return hashlib.sha256(np.ascontiguousarray(array).view(np.uint8)).hexdigest()


def write(path, record):
    path.write_text(json.dumps(record, indent=2, allow_nan=False)+"\n", encoding="utf8")


def pack(path, names=None):
    with np.load(path, allow_pickle=False) as data:
        return {key: data[key] for key in (names or data.files)}


def chart_crop(halo, ext, binding, bounds, split):
    """Reconstruct original raw physical D8 and immutable external exit labels."""
    y0, y1, x0, x1 = bounds
    x0, x1 = x0+split, x1+split
    h, w = y1-y0, x1-x0
    a, _, b, _ = binding["window"]
    sy, sx = binding["subdivisions"]
    ymin, xmin = map(int, ext["native_origin"])
    cy, cx = (a-ymin)*sy, (b-xmin)*sx
    geo = sheet_geom("lp", *binding["shape"])
    iy, ix = np.ogrid[:h, :w]
    fy, fx = iy+y0, ix+x0
    ny, nx = ymin+(cy+fy-sy//2)/sy, xmin+(cx+fx-sx//2)/sx
    lat, lon = geo.latlon(ny, nx)
    center = halo[y0+1:y1+1, x0+1:x1+1]
    best = np.zeros((h, w))
    ry, rx = np.broadcast_arrays(fy, fx)
    ry, rx = ry.copy(), rx.copy()
    for dy, dx in D8:
        neighbor = halo[y0+1+dy:y1+1+dy, x0+1+dx:x1+1+dx]
        rate = (center-neighbor)/metric.gc_km(lat, lon, *geo.latlon(ny+dy/sy, nx+dx/sx))
        wins = rate > best
        np.copyto(ry, fy+dy, where=wins)
        np.copyto(rx, fx+dx, where=wins)
        best[wins] = rate[wins]
    inside = (y0 <= ry) & (ry < y1) & (x0 <= rx) & (rx < x1)
    links = (ry-y0)*w+rx-x0
    reference = np.where(inside & (best > 0), links, -1).astype(np.int32)
    outside = np.flatnonzero(~inside)
    crop_terminal = ext["sink_for_crop"][y0:y1, x0:x1]
    exits = dict(exit_local_ids=outside, exit_chart_target_yx=np.column_stack((ry.ravel()[outside], rx.ravel()[outside])),
                 exit_terminal_context_ids=crop_terminal.ravel()[outside])
    return reference, best == 0, exits, crop_terminal


def immutable_inputs(root, out):
    evidence = root/EVIDENCE
    ja, jp, rc = (evidence/name for name in ("ja21", "jp21", "rc21"))
    preflight, refusal_path = ja/"PREFLIGHT.json", ja/"candidate_r1/out/D09_REFUSAL.json"
    assert sha(preflight) == FROZEN_PREFLIGHT and sha(refusal_path) == FROZEN_REFUSAL
    pre, refused = read(preflight), read(refusal_path)
    assert refused["blocked"] == 93 and refused["provisional_height_saved"] is False
    pin = {preflight.relative_to(root).as_posix(): FROZEN_PREFLIGHT,
           refusal_path.relative_to(root).as_posix(): FROZEN_REFUSAL}

    def checked(path, expected=None):
        relative = path.relative_to(root).as_posix()
        expected = pre["pinned"][relative] if expected is None else expected
        assert sha(path) == expected, relative
        pin[relative] = expected
        return path

    assert sha(Path(network_first.__file__)) == pre["pinned"]["ChatGPT/world_model/network_first.py"]
    checked(Path(network_first.__file__))
    checked(Path(plains.__file__))
    checked(Path(metric.__file__))
    for relative in ("v3_new_world/modeling/scripts/cearoi_s12_sheet_geom_v3.py",
                     "v3_new_world/modeling/scripts/cearoi_erosion_v4.py",
                     "ChatGPT/world_model/evidence/fc21/witness.py"):
        checked(root/relative)
    for path, identity in BINDINGS.values():
        checked(root/path, identity)
    base = pack(checked(rc/"chart_r2/out/CHART.npz"), ("parent_halo_m", "fixed", "owner", "sanctioned"))
    prepare = pack(checked(jp/pre["prepared_file"], pre["prepared_sha256"]))
    binding = read(checked(rc/"bind_r1/out/C2.json"))
    ext = pack(checked(rc/"verify_r3/out/OUTSIDE.npz"), ("sink_for_crop", "native_origin", "full_shape"))
    origin = np.load(checked(root/binding["sources"]["sinks"]["path"]), mmap_mode="r", allow_pickle=False)
    split, frame = pre["plain_first_col"], pre["plain_frame"]
    assert (base["owner"][:, split:] == 24).all()
    cfg = inputs(root)["plain"]
    targets = cfg["targets"]
    options = dict(plains.NETWORK_FIRST_PLAINS_FORMS[FORM])
    relief = targets["relief_1km_mw_m"]
    design = float(options.pop("design_over_relief_target"))*relief
    options.update(targets=targets, max_raise_m=2.*relief, max_lower_m=1.55*relief,
                   taper_m=cfg["taper_m"], design_relief_m=design)
    # Noise and metric only are evaluated for the original frame. No original
    # district heights or full-plain constructor are calculated here.
    noise, noise_info = plains.district_metric_noise(frame, cfg["seed"], targets["structure_hurst"],
                                                     execution_scope=pre["execution_scope"])
    _, geometry = plains.district_latlon_geometry(frame, prepare["context"].shape)
    cases = []
    sy, sx = binding["subdivisions"]
    ymin, xmin = map(int, ext["native_origin"])
    for name, bounds in CROPS.items():
        y0, y1, x0, x1 = bounds
        region = np.s_[y0:y1, x0:x1]
        chart = np.s_[y0:y1, x0+split:x1+split]
        halo = base["parent_halo_m"][y0:y1+2, x0+split:x1+split+2]
        parent = halo[1:-1, 1:-1]
        assert parent.size <= 262144
        primary = base["fixed"][chart]
        original_context, original_ports = (prepare[key][region] for key in ("context", "ports"))
        ring = np.zeros(parent.shape, dtype=bool)
        ring[[0, -1], :] = True
        ring[:, [0, -1]] = True
        context = original_context | ring
        ref, actual_sinks, exits, terminals = chart_crop(base["parent_halo_m"], ext, binding, bounds, split)
        sanctioned = base["sanctioned"][chart]
        assert np.array_equal(actual_sinks, sanctioned)
        iy, ix = np.divmod(exits["exit_terminal_context_ids"], int(ext["full_shape"][1]))
        assert ((iy % sy == sy//2) & (ix % sx == sx//2)).all()
        assert origin[ymin+iy//sy, xmin+ix//sx].all()
        ports = sanctioned.copy()
        ports.ravel()[exits["exit_local_ids"]] = True
        assert np.all(context[ports]) and np.all(context[primary]) and ports.any()
        result = dict(bounds=np.array(bounds, dtype=np.int64), parent=parent, base=parent.astype(np.float32),
                      halo=halo, primary_fixed=primary, crop_ring=ring, original_context=original_context,
                      original_ports=original_ports, context=context, ports=ports, sanctioned_local=sanctioned,
                      distance_m=prepare["distance_m"][region], raw_reference=ref, noise=noise[region],
                      baseline_terminal_context_ids=terminals, **exits)
        result.update({key: geometry[key][region] for key in GEOMETRY})
        path = out/f"INPUT_{name}.npz"
        np.savez_compressed(path, **result)
        cases.append(dict(name=name, bounds=bounds, cells=parent.size, input=path.name, input_sha256=sha(path),
                          original_context_cells=int(original_context.sum()), fixed_crop_ring_cells=int(ring.sum()),
                          in_crop_sanctioned_sinks=int(sanctioned.sum()), sealed_exits=len(exits["exit_local_ids"]),
                          arrays_sha256={key: array_sha(value) for key, value in result.items()}))
    manifest = dict(schema="pr21-d09-bounded-inputs-v1", cases=cases, source_sha256=pin,
                    full_plain_frame=frame, full_chart_split=split, seed=cfg["seed"], constructor_options=options,
                    noise_geometry=noise_info, candidate_attempts_started=0, full_real_generation=False,
                    known_attempt25_failure=dict(blocked=93, provisional_height_retained=False),
                    crop_boundary=("Use the original unmodified C2 ring as additional local fixed context. "
                                   "Preserve the original taper distances and all original fixed controls. Ports are "
                                   "sanctioned local C2 sinks and exact frozen C2 arcs leaving that ring. The original "
                                   "sealed exterior gives each such arc's terminal under the fixture boundary condition."),
                    location_scope=("Two nested samples near the eastern control collar and the earlier recorded "
                                    "network omissions. Their pit coordinates are bounded reproductions, with "
                                    "no assertion they identify any of the 93 unretained full-panel pit routes."))
    write(out/"FIXTURES.json", manifest)
    return manifest


def crop_forest(grow, raw, observations):
    """Allow the normal constructor to reach its height stages on a bounded crop."""
    def run(cost, root, usable, v0, v1, v2, v3, h, w, surface, start, room):
        baseline = grow(cost, root, usable, v0, v1, v2, v3, h, w, surface, start, room)
        receiver, order, _, _ = baseline
        if len(order) == receiver.size:
            observations.append(dict(seed_covered=len(order), graft=False))
            return baseline
        repaired = receiver.copy()
        mask = np.ones(receiver.size, dtype=bool)
        mask[order] = False
        missing = np.flatnonzero(mask)
        c2 = raw.ravel()
        edges = {}
        for first in missing:
            cell = int(first)
            while not root[cell] and cell not in edges:
                target = int(c2[cell])
                if target < 0 or len(edges) >= receiver.size:
                    observations.append(dict(seed_covered=len(order), graft=False, reason="raw C2 route stopped before root"))
                    return baseline
                edges[cell] = target
                cell = target
        for src, dst in edges.items():
            repaired[src] = dst
        ordered, step, best, _, illegal, outside = certify(
            repaired, root, usable, v0, v1, v2, v3, h, w, surface, start, room, cost
        )
        valid = illegal == 0 and not outside.size and len(ordered) == receiver.size
        observations.append(dict(seed_covered=len(order), missing=len(missing), graft=valid, raw_path_edges=len(edges),
                                 reached=len(ordered), invalid_edges=int(illegal), floor_limit_violations=len(outside),
                                 receiver_sha256=array_sha(repaired)))
        if valid:
            return repaired, ordered, step, best
        return baseline
    return run


def trace_breach(before, after, routing, roots, pits, upper, lower, shape):
    """Replay observed breach operations independently for individual pit records."""
    z = before.copy().ravel()
    lo, hi = lower.ravel(), upper.ravel()
    to = routing.ravel()
    fixed = roots.ravel()
    width = shape[1]
    rows = []
    xy = lambda cell: list(divmod(int(cell), width)) if cell >= 0 else None
    for start in pits.tolist():
        node = start
        edits = []
        stopper = None
        for _ in range(z.size):
            dst = int(to[node])
            if fixed[node] or dst < 0:
                outcome = "blocked_at_root_or_missing_receiver"
                stopper = dict(cell=xy(node), receiver=xy(dst), source_m=float(z[node]))
                break
            if z[dst] < z[node]:
                outcome = "accepted_existing_drop"
                stopper = dict(cell=xy(node), receiver=xy(dst), source_m=float(z[node]), receiver_m=float(z[dst]))
                break
            if fixed[dst]:
                outcome = "blocked_at_fixed_receiver"
                stopper = dict(cell=xy(node), receiver=xy(dst), source_m=float(z[node]), receiver_m=float(z[dst]))
                break
            target = np.nextafter(z[node], np.float32(-np.inf))
            edits.append(dict(cell=xy(dst), before_m=float(z[dst]), after_m=float(target),
                              lower_m=float(lo[dst]), breaks_lower=bool(target < lo[dst])))
            z[dst] = target
            node = dst
        else:
            raise ValueError("Unexpected cycle in bounded breach witness")
        sy, sx = xy(start)
        nearby = before[max(0, sy-1):sy+2, max(0, sx-1):sx+2].copy()
        nearby[min(1, sy), min(1, sx)] = np.inf
        target = np.nextafter(nearby.min(), np.float32(np.inf))
        rows.append(dict(pit=xy(start), height_m=float(before.ravel()[start]), lift_needed_m=float(target),
                         upper_m=float(hi[start]), lift_blocked_at_start=bool(target > hi[start]),
                         status=outcome, stop=stopper, edits=edits))
    assert np.array_equal(z.view(np.uint32), after.ravel().view(np.uint32))
    return rows


def attempt(module, source, options, *, repair=False):
    original_grow, original_lift, original_breach = module._grow_surface, module._lift_pits, module._breach
    observation, lifts = [], []
    snapshots = {}
    result, stages, report, error = None, {}, {}, None
    shape = source["base"].shape
    geometry = {key: np.ascontiguousarray(source[key]) for key in GEOMETRY}

    def lift(z, upper, pits, h, w):
        count, held = original_lift(z, upper, pits, h, w)
        lifts.append(dict(pits=len(pits), lifted=int(count), held=int(held)))
        return count, held

    def breach(z, parent, roots, pits):
        before = z.copy().reshape(shape)
        returned = original_breach(z, parent, roots, pits)
        snapshots.update(before=before, after=z.copy().reshape(shape), routing_parent=parent.copy().reshape(shape),
                         is_root=roots.copy().reshape(shape), pits=pits.copy(), returned=[int(v) for v in returned])
        return returned

    module._grow_surface = crop_forest(original_grow, source["raw_reference"], observation)
    module._lift_pits, module._breach = lift, breach
    try:
        opts = dict(options)
        if repair:
            opts["pit_repair_parent_m"] = source["parent"]
        result, stages, report = module.construct(
            source["base"], np.zeros(shape, dtype=bool), source["context"], source["ports"],
            geometry, source["noise"], source["distance_m"], **opts
        )
        if snapshots:
            snapshots.update(upper=stages["upper_m"], lower=stages["lower_m"])
    except ValueError as caught:
        error = dict(type=type(caught).__name__, reason=str(caught))
        tb = caught.__traceback__
        while tb is not None:
            frame = tb.tb_frame
            if frame.f_code is module.construct.__code__:
                error["constructor_line"] = tb.tb_lineno
                state = frame.f_locals
                for key in ("order", "hill_order", "ramp_order", "pits"):
                    if key in state:
                        error[key+"_cells"] = len(state[key])
                if snapshots:
                    snapshots.update(upper=state["upper"].copy().reshape(shape), lower=state["lower"].copy().reshape(shape))
            tb = tb.tb_next
    finally:
        module._grow_surface = original_grow
        module._lift_pits, module._breach = original_lift, original_breach
    return result, stages, report, error, observation, lifts, snapshots


def run_cases(root, input_dir, out, manifest, *, repair):
    module, prefix = network_first, "BASELINE"
    if repair:
        from world_model import network_first_v2
        module, prefix = network_first_v2, "REPAIR"
    summary = []
    identity = sha(Path(module.__file__))
    if not repair:
        assert identity == manifest["source_sha256"]["ChatGPT/world_model/network_first.py"]
    for case in manifest["cases"]:
        name = case["name"]
        path = input_dir/case["input"]
        assert sha(path) == case["input_sha256"]
        source = pack(path)
        for key, wanted in case["arrays_sha256"].items():
            assert array_sha(source[key]) == wanted, (name, key)
        z, stages, report, error, forest, lifts, state = attempt(
            module, source, manifest["constructor_options"], repair=repair
        )
        proof = dict(name=name, mode=prefix, input_path=case["input"], input_sha256=case["input_sha256"],
                     bounds=case["bounds"], cells=case["cells"], source_sha256=identity,
                     returned_height=z is not None, constructor=report, error=error, forest=forest, lift_calls=lifts,
                     candidate_attempts_started=0, original_pit_coordinates_known=False)
        if state:
            counts = state.pop("returned")
            file = out/f"{prefix}_{name}_BREACH.npz"
            np.savez_compressed(file, **state)
            routes = trace_breach(state["before"], state["after"], state["routing_parent"], state["is_root"],
                                  state["pits"], state["upper"], state["lower"], source["base"].shape)
            blocked = sum(row["status"].startswith("blocked") for row in routes)
            edits = sum(len(row["edits"]) for row in routes)
            assert [edits, blocked] == counts
            y0, _, x0, _ = case["bounds"]
            for row in routes:
                row["pit_plain_yx"] = [row["pit"][0]+y0, row["pit"][1]+x0]
            proof["observed_breach"] = dict(
                state_file=file.name, state_sha256=sha(file), pits=len(routes), blocked_routes=blocked,
                lowering_operations=edits, below_lower_before=int(np.count_nonzero(state["before"] < state["lower"])),
                below_lower_after=int(np.count_nonzero(state["after"] < state["lower"])),
                above_upper_after=int(np.count_nonzero(state["after"] > state["upper"])),
                per_pit_routes=routes, independent_replay_bit_exact=True,
            )
        if z is not None:
            assert z.dtype == (np.float64 if repair else np.float32)
            fixed = source["context"]
            expected = source["parent"] if repair else source["base"]
            fixed_exact = z[fixed].tobytes() == expected[fixed].tobytes()
            file = out/f"{prefix}_{name}_HEIGHT.npy"
            np.save(file, z, allow_pickle=False)
            proof.update(height_file=file.name, height_sha256=sha(file), fixed_bit_exact=fixed_exact)
            file = out/f"{prefix}_{name}_LIMITS.npz"
            np.savez_compressed(file, lower=stages["lower_m"], upper=stages["upper_m"])
            proof.update(limits_file=file.name, limits_sha256=sha(file))
        receipt = out/f"{prefix}_{name}.json"
        write(receipt, proof)
        summary.append(dict(name=name, receipt=receipt.name, sha256=sha(receipt), returned_height=z is not None,
                            blocked_routes=proof.get("observed_breach", {}).get("blocked_routes"), error=error))
    write(out/f"{prefix}.json", dict(schema="pr21-d09-crop-run-v1", mode=prefix, cases=summary,
                                     constructor_sha256=identity, candidate_attempts_started=0, full_real_generation=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for field in ("root", "work", "out"):
        parser.add_argument("--"+field, type=Path, required=True)
    parser.add_argument("--mode", choices=("baseline", "repair"), default="baseline")
    parser.add_argument("--baseline-dir", type=Path)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True)
    try:
        root = args.root.resolve()
        if args.mode == "repair":
            source_dir = args.baseline_dir or D/"baseline_r1/out"
            manifest = read(source_dir/"FIXTURES.json")
        else:
            source_dir = args.out
            manifest = immutable_inputs(root, source_dir)
        run_cases(root, source_dir, args.out, manifest, repair=args.mode == "repair")
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise
