"""One bounded D02 routing guide for the prescribed native donor."""
import argparse
from pathlib import Path

import numpy as np
from cearoi_metric_v1 import gc_km
import l3_plains_stage_v153 as plains
from world_model import collision_front_v2 as producer
from world_model.manufactured_join import inputs

from d09 import EVIDENCE, PREFLIGHT_SHA256, array_sha
from diagnose import read, sha, write
from fixtures import reference_d8
from verify import D8, Readback, pack


BOUNDS = [0, 2925, 312, 390]
DONOR = (2857, 370)


def get_inputs(root):
    evidence = root / EVIDENCE
    jp = evidence/"jp21"
    rc = evidence/"rc21"
    fc = evidence/"fc21"
    preflight = jp/"PREFLIGHT.json"
    assert sha(preflight) == PREFLIGHT_SHA256
    pre = read(preflight)
    registry = {preflight.relative_to(root).as_posix(): PREFLIGHT_SHA256}

    def checked(path, expected=None):
        rel = path.relative_to(root).as_posix()
        expected = pre["pinned"][rel] if expected is None else expected
        assert sha(path) == expected, rel
        registry[rel] = expected
        return path

    bound = read(checked(rc/"bind_r1/out/C2.json"))
    scope = read(checked(rc/"APPROVAL_SCOPE.json"))
    chart = pack(checked(rc/"chart_r2/out/CHART.npz"))
    ext = pack(checked(rc/"verify_r3/out/OUTSIDE.npz"))
    native = pack(checked(rc/"bind_r1/out/NATIVE.npz"))
    src = bound["sources"]
    readback = Readback(bound, native, chart, ext, checked(root/src["parent"]["path"]),
                        checked(root/src["sinks"]["path"]), scope)
    windows = fc/"fixtures_r1/out/WINDOWS.json"
    verified = fc/"verify_r1/out/VERIFY.json"
    manifest = read(windows)
    registry[windows.relative_to(root).as_posix()] = sha(windows)
    registry[verified.relative_to(root).as_posix()] = sha(verified)
    producer_file = Path(producer.__file__)
    checked(producer_file, manifest["producer"])
    prototype = np.load(checked(jp/"candidate_r1/out/FRONT.npy", manifest["saved_d02"]),
                        mmap_mode="r", allow_pickle=False)
    assert manifest["source_chart"] == registry[(rc/"chart_r2/out/CHART.npz").relative_to(root).as_posix()]
    assert read(verified)["cases"]["all_seam"]["gates"]["prescribed_donor_sink_restored"] is False
    for module in ("cearoi_metric_v1.py", "cearoi_s12_sheet_geom_v3.py", "l3_plains_stage_v153.py"):
        checked(root/"v3_new_world/modeling/scripts"/module)
    return pre, bound, scope, chart, ext, readback, prototype, registry


def eastward_guide(base, upper_front, readback, required_terminal):
    """Search only the donor and native receiver footprints, with C2 stage on the path."""
    y_start = DONOR[0] - readback.sy//2
    y_end = y_start + readback.sy
    min_x, entry_x = DONOR[1], readback.split
    offset = BOUNDS[2]
    sealed_labels = readback.exterior["sink_for_crop"]
    receiving_rows = [y for y in range(y_start, y_end) if sealed_labels[y, entry_x] == required_terminal]
    reachable = {(y, entry_x) for y in receiving_rows}
    step_choice = {}
    reviews = {}
    eligible_edges = 0

    def latlon(y, x):
        y = readback.ymin + (readback.cy+y-readback.sy//2)/readback.sy
        x = readback.xmin + (readback.cx+x-readback.sx//2)/readback.sx
        return readback.geom.latlon(y, x)

    for x in range(entry_x-1, min_x-1, -1):
        for y in range(y_start, y_end):
            neighbors = np.asarray([(y+dy, x+dx) for dy, dx in D8])
            ny, nx = neighbors.T
            length = 1000.*gc_km(*latlon(y, x), *latlon(ny, nx))
            lower = base[ny, nx]
            upper = lower.copy()
            front = nx < entry_x
            upper[front] = upper_front[ny[front], nx[front]-offset]
            competitor_rate_at_ceiling = (base[y, x]-upper)/length
            best = []
            audit = []
            for index, (dy, dx) in enumerate(D8):
                target_y = y+dy
                if dx != 1 or not y_start <= target_y < y_end:
                    continue
                target = (target_y, x+1)
                rate = (base[y, x]-lower[index])/length[index]
                blockers = []
                for other_index, other_rate in enumerate(competitor_rate_at_ceiling):
                    if other_index == index:
                        continue
                    if other_rate > rate or (other_rate == rate and other_index < index):
                        raise_more = base[y, x] - rate*length[other_index] - upper[other_index]
                        blockers.append(dict(
                            competing_chart_yx=neighbors[other_index].tolist(),
                            headroom_shortfall_m=float(max(0., raise_more)),
                            headroom_from_C2_m=float(upper[other_index]-lower[other_index]),
                            competing_rate_at_ceiling=float(other_rate),
                        ))
                viable = rate > 0 and not blockers
                eligible_edges += viable
                leads_to_target = target in reachable
                if viable and leads_to_target:
                    best.append((float(rate), -index, target))
                audit.append(dict(target=list(target), planned_drop_m=float(base[y, x]-lower[index]),
                                  planned_rate=float(rate), blockers=blockers, feasible_at_headroom=viable,
                                  eligible_suffix=leads_to_target))
            reviews[(y, x)] = audit
            if best:
                rate, _, target = max(best)
                step_choice[(y, x)] = target
                reachable.add((y, x))
    reachable_from_donor = {DONOR}
    blocked = []
    for x in range(min_x, entry_x):
        for y in range(y_start, y_end):
            node = y, x
            if node not in reachable_from_donor:
                continue
            for edge in reviews[node]:
                target = tuple(edge["target"])
                if edge["feasible_at_headroom"]:
                    reachable_from_donor.add(target)
                elif len(blocked) < 100:
                    blocked.append(dict(source=list(node), **edge))
    stats = dict(
        donor_chart_yx=list(DONOR), east_entry_col=entry_x, permitted_chart_rows_half_open=[y_start, y_end],
        plain_entries_to_required_sink=[[y, entry_x] for y in receiving_rows],
        relaxed_edges_admitted=int(eligible_edges), nodes_with_admitted_suffix=len(reachable),
        donor_relaxed_reachable_states=len(reachable_from_donor),
        donor_allowed_eastward_steps=reviews[DONOR],
        first_100_blocked_edges_on_donor_reachable_frontier=blocked,
    )
    if DONOR not in reachable:
        return None, stats
    path = [DONOR]
    while path[-1][1] < entry_x:
        path.append(step_choice[path[-1]])
    return path, stats


def generate(root, out):
    pre, bound, scope, chart, ext, readback, prototype, registry = get_inputs(root)
    y0, y1, x0, x1 = BOUNDS
    assert x1 == pre["plain_first_col"] == readback.split
    base = chart["parent_halo_m"][1:-1, 1:-1]
    crop = np.s_[y0:y1, x0:x1]
    parent = base[crop]
    hold = chart["fixed"][crop].copy()
    hold[[0, -1], :] = True
    hold[:, [0, -1]] = True
    assert (chart["owner"][crop] == 8).all() and parent.size <= 262144
    cfg = inputs(root)["contact"]
    geom, _ = plains.district_latlon_geometry(pre["full_frame"], base.shape)
    y, x = np.ogrid[y0:y1, x0:x1]
    lat, lon = geom.latlon(y, x)
    toe = 1000.*gc_km(lat, lon, *geom.latlon(y, x1-1))
    toe[:, -1] = 0.
    valley = np.minimum.reduce([1000.*gc_km(lat, lon, *geom.latlon(row, x)) for row in pre["front_axis_rows"]])
    args = dict(width_m=1000.*cfg["width_km"][0], wavelength_m=1000.*cfg["front"]["fabric_wavelength_km"],
                relief_m=cfg["front"]["fabric_amp_m"], enabled=True)
    baseline_reference = reference_d8(chart["parent_halo_m"], bound, BOUNDS, chart["sanctioned"][crop])
    reference = baseline_reference.copy()
    donor_local = DONOR[0]-y0, DONOR[1]-x0
    assert hold[donor_local] and reference[donor_local] >= 0
    reference[donor_local] = -1
    ceiling = producer.carve_front_on_parent(parent, toe, valley, hold, reference_receiver=reference, **args)
    assert np.all(ceiling >= parent) and np.array_equal(ceiling[hold].view(np.uint64), parent[hold].view(np.uint64))
    obligation = scope["required_candidate"]["specific_seam_to_restore"]
    origin = readback.native_id(obligation["donor_yx"])
    assert readback.point(readback.fine_center(origin))["chart_yx"] == list(DONOR)
    target = readback.fine_center(readback.native_id(obligation["native_target_yx"]))
    assert readback.sink_info(target)["status"] == "sanctioned_sink"
    assert ext["sink_for_crop"][2856, 390] == target and ext["sink_for_crop"][2857, 390] != target
    path, stats = eastward_guide(base, ceiling, readback, target)
    output = dict(
        schema="fc21-d02-prescribed-donor-guide-v1", inputs=registry, bounds=BOUNDS,
        original_reference_sha256=array_sha(baseline_reference),
        analytical_reference_without_donor_outgoing_sha256=array_sha(reference),
        analytical_competitor_headroom_sha256=array_sha(ceiling-parent),
        original_producer_settings=args, obligation=obligation, dag=stats,
        candidate_attempts_started=0, full_real_attempt=False, scientific_acceptance=False,
        model_scope=("Use the v2 headroom with the fixed focal donor edge temporarily omitted, then plan one "
                     "zero-uplift eastward C2 path to a sealed desired D09 receiving cell. This headroom field "
                     "is analytical and is never saved as terrain. Failure rejects this one bounded setting."),
    )
    assert read(root/EVIDENCE/"fc21/CONTROL.json")["attempts_started"] == 0
    if path is None:
        output.update(status="NO_ADMITTED_GUIDE", final_fixture_built=False, guides_evaluated=0)
        write(out/"GUIDE.json", output)
        return
    reference = baseline_reference.copy()
    width = parent.shape[1]
    overrides = []
    for source, destination in zip(path, path[1:]):
        sy, sx = source
        ty, tx = destination
        addr = (sy-y0, sx-x0)
        proposed = -1 if tx == x1 else (ty-y0)*width+tx-x0
        original = int(reference[addr])
        reference[addr] = proposed
        if original != proposed:
            overrides.append(dict(source_chart_yx=list(source), receiver_chart_yx=list(destination),
                                  original_local_receiver_id=original, guided_local_receiver_id=proposed))
    chosen = [list(point) for point in path]
    output.update(guides_evaluated=1, guided_reference_sha256=array_sha(reference),
                  sparse_overrides=overrides, guide_chart_path=chosen)
    try:
        result = producer.carve_front_on_parent(parent, toe, valley, hold, reference_receiver=reference, **args)
    except ValueError as error:
        output.update(status="GUIDE_PRODUCER_REFUSED", final_fixture_built=False, reason=str(error))
        write(out/"GUIDE.json", output)
        return
    file = out/"guided_all_seam.npz"
    np.savez_compressed(file, height=result, bounds=np.asarray(BOUNDS, dtype=np.int64))
    saved = pack(file)
    verification = readback.fixture(file, saved, BOUNDS, prototype)
    actual = verification["prescribed_donor"]["fixture_path"]
    confirmed = [point["chart_yx"] for point in actual[:len(chosen)]]
    diff = next((i for i, (a, b) in enumerate(zip(chosen, confirmed)) if a != b), None)
    meets_guide = confirmed == chosen
    path_front = np.asarray(path[:-1])
    h_choice = saved["height"][path_front[:, 0]-y0, path_front[:, 1]-x0]
    path_at_c2 = np.array_equal(h_choice.view(np.uint64), base[path_front[:, 0], path_front[:, 1]].view(np.uint64))
    passes = verification["all_listed_gates_pass"] and meets_guide and path_at_c2
    output.update(
        status="GUIDE_PASSED" if passes else "GUIDE_FIXTURE_FAILED", final_fixture_built=True,
        raw_readback_follows_guide=meets_guide, front_guide_at_exact_C2_height=path_at_c2,
        first_guide_departure=None if diff is None else dict(index=diff, expected=chosen[diff], actual=confirmed[diff]),
        verification=verification,
    )
    write(out/"GUIDE.json", output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for field in ("root", "work", "out"):
        parser.add_argument("--"+field, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True)
    generate(args.root.resolve(), args.out)
