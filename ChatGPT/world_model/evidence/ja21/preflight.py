"""Bounded prelaunch proof for the exact attempt-25 panel adapter."""
import argparse
import ctypes
from pathlib import Path
import shutil
import traceback

import numpy as np
from world_model.manufactured_join import BINDINGS, fixture

from candidate import (
    D, FC, JP, RC, FORM, FRONT, PLAIN, array_sha, carve_front, dispatch_saved, front_geometry, front_options,
    join_panels, overrides, pack, plains, prior_candidate, read, real_inputs, reference_d8, run_front,
    run_plain, sha, write,
)


def scope_for(frame):
    east, north, _ = plains.district_metric_chart(frame)
    shape = frame["H"], frame["W"]
    _, metric = plains.district_latlon_geometry(frame, shape)
    pitch = 1000.*min(np.hypot(metric["gyy"], metric["gxy"]).min(),
                      np.hypot(metric["gyx"], metric["gxx"]).min())
    auxiliary = [int(np.ceil(np.ptp(axis)/pitch+2.))+3 for axis in (north, east)]
    scope = dict(metric_frame=frame, main_shape=list(shape), chart_shape=auxiliary)
    plains.district_execution_limits(shape, frame, scope)
    return scope


def array_exact(left, right):
    assert left.dtype == right.dtype and left.shape == right.shape
    assert left.tobytes() == right.tobytes()


def bounded_front(root, pre, chart, binding, guide, rec):
    manifest = read(FC/"fixtures_r1/out/WINDOWS.json")
    routing = read(FC/"verify_r1/out/VERIFY.json")
    options = front_options(rec)
    old = np.load(JP/"candidate_r1/out/FRONT.npy", mmap_mode="r", allow_pickle=False)
    base = chart["parent_halo_m"][1:-1, 1:-1]
    result = {}
    for case in manifest["cases"]:
        name, bounds = case["name"], case["bounds"]
        y0, y1, x0, x1 = bounds
        pos = np.s_[y0:y1, x0:x1]
        saved = pack(FC/"fixtures_r1/out"/case["file"])
        assert saved["bounds"].tolist() == bounds
        front, report = run_front(chart, binding, pre, options, bounds, fixture_ring=True)
        array_exact(front, saved["height"])
        toe, valley = front_geometry(pre, base.shape, bounds)
        null = carve_front(base[pos], toe, valley, chart["fixed"][pos], None, options)
        array_exact(null, old[pos])
        proof = routing["cases"][name]
        for key in ("primary_fixed_bit_exact", "outer_ring_bit_exact", "zero_local_unintended_sinks",
                    "all_fixture_cells_reach_sanctioned_sinks", "historical_l8_sink_identities", "witnesses", "exceptions"):
            assert proof["gates"][key]
        result[name] = dict(exact_cells=front.size, null_v1_bit_exact=True, source_sha256=case["sha256"],
                            checked_source_routing_gates=True, report=report)
    bounds = guide["bounds"]
    path = root/guide["fixture_artifact"]
    saved = pack(path)
    front, report = run_front(chart, binding, pre, options, bounds, guide=guide, fixture_ring=True)
    assert guide["status"] == "GUIDE_PASSED" and guide["verification"]["all_listed_gates_pass"]
    assert report["reference_receiver_sha256"] == guide["guided_reference_sha256"]
    array_exact(front, saved["height"])
    result["guided_all_seam"] = dict(exact_cells=front.size, source_sha256=sha(path), report=report,
                                     all_independent_routing_gates_carried=True)

    split = pre["plain_first_col"]
    full_bounds = [0, base.shape[0], 0, split]
    full = reference_d8(chart["parent_halo_m"], binding, full_bounds, chart["sanctioned"][:, :split])
    guided = overrides(full, full_bounds, guide)
    assert np.count_nonzero(full != guided) == 7
    fixed = chart["fixed"][:, :split].copy()
    fixed[:, -1] = True  # Already zero nominal uplift at the full toe.
    assert fixed[guided < 0].all()
    links = np.flatnonzero(guided.ravel() >= 0)
    receiver = guided.ravel()[links]
    front_base = base[:, :split].ravel()
    assert np.all(front_base[links] > front_base[receiver])
    fy, fx = np.divmod(links, split)
    ty, tx = np.divmod(receiver, split)
    assert (np.abs(fy-ty) <= 1).all() and (np.abs(fx-tx) <= 1).all()
    result["full_front_reference_only"] = dict(guide_edges=7, sha256=array_sha(guided), height_built=False,
                                                roots=int(np.count_nonzero(guided < 0)))
    return result


class PlannedStop(Exception):
    pass


def dispatch_smoke(root, work, prior):
    reports = {}
    for n in (193, 257):
        data = fixture(root, n)
        base = data["base"].astype(np.float64)
        stage = data["front_fixed"]
        cfg = data["rec"]["plain"]
        context, authored, ports = (data[key] for key in ("ctx", "guides", "ports"))
        frame = data["plain_frame"]
        scope = scope_for(frame)
        distance = plains.district_control_distance(authored, context, frame)
        west, east = base[:, :n], base[:, n-1:]
        reference = np.arange(n*n, dtype=np.int32).reshape(n, n) + 1
        reference[:, -1] = -1
        plain_expected, expected_stages, expected_report = plains.carve_reference_district_network_first_form(
            east.astype(np.float32), authored, context, ports, dict(cfg["targets"]),
            seed=cfg["seed"], taper_m=cfg["taper_m"], enabled=True, metric_frame=frame,
            construction=dict(form=FORM, raise_relief_factor=2., max_lower_m=1.55*cfg["targets"]["relief_1km_mw_m"])
        )
        expected = prior.apply_carver_delta(east, plain_expected, authored | context)
        fixed = np.column_stack((stage[:, :-1], context | authored))

        def west_job():
            height = carve_front(west, data["toe"], data["valley"], stage, reference, front_options(data["rec"]))
            array_exact(height[:, -1], east[:, 0])
            return height[:, :-1], {}, {}

        def east_job():
            height, stages, report, _, graft = run_plain(prior, east, authored, context, ports, frame, scope,
                                                        distance, cfg)
            array_exact(height, expected)
            assert report == expected_report["constructor"] and not graft["graft"]
            assert graft["complete_calls_returned_unchanged"] > 0
            for key in expected_stages.keys() - {"receiver", "forest_receiver"}:
                array_exact(stages[key], expected_stages[key])
            array_exact(stages["receiver"], expected_stages["forest_receiver"])
            return height, dict(graft=graft), {"PLAIN_STAGES.npz": stages}

        jobs = {FRONT: west_job, PLAIN: east_job}

        def simulate(name, order, *, resume=False, on_saved=None):
            journal = work/f"{n}_{name}"
            journal.mkdir(exist_ok=True)
            panels, receipts, built = dispatch_saved(journal, jobs, order=order, resume=resume, on_saved=on_saved)
            return join_panels(panels, base, fixed), receipts, built

        normal = FRONT, PLAIN
        reversed_order = PLAIN, FRONT
        a, ra, built_a = simulate("forward", normal)
        b, rb, built_b = simulate("reverse", reversed_order)
        array_exact(a, b)
        assert built_a == list(normal) and built_b == list(reversed_order)
        assert all(ra[k]["sha256"] == rb[k]["sha256"] for k in jobs)

        def stop_after_save(district):
            assert district == FRONT
            raise PlannedStop

        try:
            simulate("restart", normal, on_saved=stop_after_save)
        except PlannedStop:
            pass
        else:
            raise AssertionError("Requested smoke interruption did not occur")
        fresh, rr, rebuilt = simulate("restart", reversed_order, resume=True)
        assert rebuilt == [PLAIN]
        array_exact(fresh, a)
        assert all(ra[k]["sha256"] == rr[k]["sha256"] for k in jobs)
        reports[str(n)] = dict(joined_cells=a.size, terrain_sha256=array_sha(a), orders=[list(normal), list(reversed_order)],
                               recovered_components=[FRONT], rebuilt_components=rebuilt, null_plain=True,
                               constructor_and_all_stages_bit_exact=True)
    return reports


def preflight(root, work, out):
    approval = read(D/"APPROVAL.json")
    assert approval["decision"] == "D-60" and approval["attempt"] == 25 and approval["execution_authorized"]
    assert approval["automatic_retries"] == 0 and approval["approved_fixed_perimeter_exceptions"] == 2
    assert approval["attempts"] == approval["layouts"] == 1
    assert approval["owned_seconds"] == [600, 180, 120] and approval["cpus"] == 4 and approval["numerical_threads"] == 1
    control = read(D/"CONTROL.json")
    assert control["attempts_started"] == 0 and control["layouts_started"] == 0
    scope_path = (D/approval["scope"]).resolve()
    assert scope_path == FC/"APPROVAL_SCOPE.json" and sha(scope_path) == approval["scope_sha256"]
    scope = read(scope_path)
    post = scope["postconditions"]
    assert post["approved_perimeter_exceptions"] == [
        {"origin": [4102, 3734], "sink": [4104, 3732]}, {"origin": [4112, 3734], "sink": [4113, 3734]}
    ]
    assert post["actual_crossing_of_prescribed_donor"] == [[2856, 389], [2856, 390]]
    pre = read(JP/"PREFLIGHT.json")
    pinned = dict(pre["pinned"], **scope["basis_sha256"])
    prepared = JP/pre["prepared_file"]
    pinned[prepared.relative_to(root).as_posix()] = pre["prepared_sha256"]
    for name in (D/"APPROVAL.json", scope_path, D/"candidate.py", D/"preflight.py", D/"run_job.ps1",
                 FC/"fixtures.py", FC/"diagnose.py", FC/"d09.py", JP/"candidate_r1/out/FRONT.json"):
        pinned[name.relative_to(root).as_posix()] = sha(name)
    source_meta = read(JP/"candidate_r1/out/FRONT.json")
    pinned[(JP/"candidate_r1/out/FRONT.npy").relative_to(root).as_posix()] = source_meta["sha256"]
    for path, identity in BINDINGS.values():
        pinned[path.as_posix()] = identity
    for relative, expected in pinned.items():
        assert sha(root/relative) == expected, relative
    windows = read(FC/"fixtures_r1/out/WINDOWS.json")
    for case in windows["cases"]:
        path = FC/"fixtures_r1/out"/case["file"]
        assert sha(path) == case["sha256"]
        pinned[path.relative_to(root).as_posix()] = case["sha256"]
    disk = shutil.disk_usage(root).free
    assert disk >= approval["min_free_bytes"]+approval["output_bytes_from_existing"]
    memory = (ctypes.c_uint64*8)()
    ctypes.cast(memory, ctypes.POINTER(ctypes.c_ulong))[0] = ctypes.sizeof(memory)
    assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory)) and memory[2] >= approval["memory_bytes"]
    ledger = read(D.parent/"LP_R04_20261025/repair25_approved_cycle_20261101.json")
    assert (ledger["candidate_attempts_used"], ledger["candidate_attempts_max"]) == (24, 25)
    assert ledger["production_focused_plan_20261106"]["allowance_replacement_20261108"]["close_20261109"]["new_output_bytes_remaining"] >= approval["output_bytes_from_existing"]

    chart, arrays, binding, guide, witness, diagnosed, rec = real_inputs(root, pre)
    assert [int(d) for d in chart["fixed"].shape] == scope["shape"]
    assert int(chart["fixed"].sum()) == post["fixed_float64_samples"]
    assert guide["guided_reference_sha256"] == scope["d02_proposed_authority"]["seam_guide"]["fixture_reference_sha256"]
    prior = prior_candidate()
    bounded = bounded_front(root, pre, chart, binding, guide, rec)
    smoke = dispatch_smoke(root, work, prior)
    split = pre["plain_first_col"]
    base = chart["parent_halo_m"][1:-1, 1+split:-1]
    ctx, ports, distance = (arrays[k] for k in ("context", "ports", "distance_m"))
    for name, data in dict(float32_base=base.astype(np.float32), context=ctx, ports=ports, distance=distance).items():
        assert array_sha(data) == diagnosed["inputs"][name+"_sha256"]
    _, _, network_report, _, graft = run_plain(
        prior, base, np.zeros_like(ctx), ctx, ports, pre["plain_frame"], pre["execution_scope"],
        distance, rec["plain"], witness=witness, diagnosed=diagnosed, network_only=True,
    )
    authority = scope["d09_proposed_authority"]
    assert graft["graft"] and network_report["connected_cells"] == authority["expected_covered_cells"]
    assert graft["witness_receiver_sha256"] == authority["expected_receiver_sha256"]
    assert graft["witness_metric_step_sha256"] == authority["expected_metric_step_sha256"]
    assert graft["witness_receiver_before_donor_order_sha256"] == authority["expected_receiver_before_donor_order_sha256"]
    assert read(D/"CONTROL.json")["attempts_started"] == 0
    write(out/"PREFLIGHT.json", dict(
        pre, passed=True, decision="D-60", attempt=25, pinned=pinned, candidate_sha256=sha(D/"candidate.py"),
        dispatch_and_restart=smoke, fixtures=bounded, exact_d09_height_free=dict(constructor=network_report, graft=graft),
        available_memory_bytes=int(memory[2]), free_bytes=disk, candidate_attempts_started=0, real_generation=False,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("root", "work", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True)
    try:
        preflight(args.root.resolve(), args.work, args.out)
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise
