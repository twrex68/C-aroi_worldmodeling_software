"""Verify the attempt-26 wires without generating the full D09 height field."""
import argparse
import ctypes
from pathlib import Path
import shutil
import traceback

import numpy as np
from world_model import network_first
from world_model.manufactured_join import BINDINGS, fixture

from candidate import (
    D, JA, PR, FRONT, PLAIN, array_sha, call_real_plain, dispatch_saved, front_checkpoint, join_panels, module_from,
    options_for, pack, plains, read, real_fields, run_plain, sha, write,
)


class PlannedStop(Exception):
    pass


def same(left, right):
    return left.dtype == right.dtype and left.shape == right.shape and left.tobytes() == right.tobytes()


def native_minima(parent, ports):
    """Read each in-footprint D8 stencil, independently of the constructor."""
    minima = ~ports.copy()
    h, w = parent.shape
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == dy == 0:
                continue
            origin = np.s_[max(0, -dy):min(h, h-dy), max(0, -dx):min(w, w-dx)]
            neighbor = np.s_[max(0, dy):min(h, h+dy), max(0, dx):min(w, w+dx)]
            minima[origin] &= parent[origin] <= parent[neighbor]
    return minima


def null_smoke(root, archived):
    proof = {}
    for n in (193, 257):
        fields = fixture(root, n)
        frame = fields["plain_frame"]
        base = fields["base"][:, n-1:]
        native = base.astype(np.float64)
        authored, fixed, ports = (fields[key] for key in ("guides", "ctx", "ports"))
        cfg = fields["rec"]["plain"]
        _, geo = plains.district_latlon_geometry(frame, base.shape)
        noise, _ = plains.district_metric_noise(frame, cfg["seed"], cfg["targets"]["structure_hurst"])
        distance = plains.district_control_distance(authored, fixed, frame)
        opts = options_for(cfg)
        h, stages, report, _ = run_plain(native, base, authored, fixed, ports, geo, noise, distance, opts,
                                         native_repair=False)
        legacy, ls, lr = network_first.construct(base, authored & ~fixed, fixed, ports, geo, noise, distance, **opts)
        assert same(h, legacy) and report == lr and report["drains_by_construction"]
        assert stages.keys() == ls.keys() and all(same(stages[k], ls[k]) for k in ls)
        recorded = archived["manufactured"][str(n)]
        assert array_sha(h) == recorded["heights_sha256"]
        assert {key: array_sha(value) for key, value in stages.items()} == recorded["stage_sha256"]
        proof[str(n)] = dict(cells=n*n, exact_height_stages_and_constructor_report=True, sha256=array_sha(h))
    return proof


def bounded(root, work, prior, fields, front, pinned):
    fixture_root = PR/"baseline_r1/out"
    repair_root = PR/"repair_r2/out"
    manifest = read(fixture_root/"FIXTURES.json")
    receipts = {r["name"]: r for r in read(repair_root/"REPAIR.json")["cases"]}
    auditor_path = PR/"verify.py"
    pinned[auditor_path.relative_to(root).as_posix()] = sha(auditor_path)
    audit = module_from(auditor_path, "bounded_pr21_independent_verifier")
    prior_audit = read(PR/"verify_r2/out/VERIFY.json")
    assert prior_audit["status"] == "BOUNDED_REPAIR_VERIFIED"
    assert manifest["constructor_options"] == options_for(fields["cfg"])
    binding = fields["binding"]
    ext_path = D.parent/"rc21/verify_r3/out/OUTSIDE.npz"
    with np.load(ext_path, allow_pickle=False) as archive:
        exterior_origin = archive["native_origin"]
    result = {}
    for case in manifest["cases"]:
        name = case["name"]
        source_path = fixture_root/case["input"]
        received_path = repair_root/receipts[name]["receipt"]
        assert sha(source_path) == case["input_sha256"] and sha(received_path) == receipts[name]["sha256"]
        source, received = pack(source_path), read(received_path)
        for key, value in case["arrays_sha256"].items():
            assert array_sha(source[key]) == value
        height_path = repair_root/received["height_file"]
        limits_path = repair_root/received["limits_file"]
        assert sha(height_path) == received["height_sha256"] and sha(limits_path) == received["limits_sha256"]
        for path in (source_path, received_path, height_path, limits_path):
            pinned[path.relative_to(root).as_posix()] = sha(path)
        expected, limits = np.load(height_path, allow_pickle=False), pack(limits_path)
        y0, y1, x0, x1 = case["bounds"]
        fixed = source["context"]
        native, base = source["parent"], source["base"]
        ports = source["ports"]
        geo = {key: source[key] for key in ("gyy", "gxy", "gyx", "gxx", "area_km2")}
        # Fixture-only panel assembly smoke. D02 is a slice of the reused
        # checkpoint, and the bounded D09 is its independent eastern sample.
        west = front[y0:y1, fields["split"]-78:fields["split"]]
        west_fixed = fields["fixed"][y0:y1, fields["split"]-78:fields["split"]]
        c2_join = np.column_stack((fields["base"][y0:y1, fields["split"]-78:fields["split"]], native))
        controls = np.column_stack((west_fixed, fixed))

        def east_job():
            height, stages, report, graft = run_plain(
                native, base, np.zeros_like(fixed), fixed, ports, geo, source["noise"], source["distance_m"],
                manifest["constructor_options"], crop_reference=source["raw_reference"]
            )
            assert same(height, expected) and report == received["constructor"] and graft["bounded_forest"] == received["forest"]
            assert same(stages["lower_m"], limits["lower"]) and same(stages["upper_m"], limits["upper"])
            return height, dict(native_float64_output=True, secondary_delta_applied=False, repair=report["native_pit_repair"]), {}

        jobs = {FRONT: lambda: (west, dict(reused_attempt=25), {}), PLAIN: east_job}

        def dispatch(case_name, order, **options):
            journal = work/f"{name}_{case_name}"
            journal.mkdir(exist_ok=True)
            panels, receipts, built = dispatch_saved(journal, jobs, order=order, **options)
            return join_panels(panels, c2_join, controls), panels, receipts, built

        forward, panels, receipts_a, built_a = dispatch("forward", (FRONT, PLAIN))
        reverse, _, receipts_b, built_b = dispatch("reverse", (PLAIN, FRONT))
        assert built_a == [FRONT, PLAIN] and built_b == [PLAIN, FRONT] and same(forward, reverse)
        assert receipts_a[PLAIN]["sha256"] == receipts_b[PLAIN]["sha256"] == received["height_sha256"]

        def interrupt(before):
            assert before == FRONT
            raise PlannedStop

        try:
            dispatch("restart", (FRONT, PLAIN), on_saved=interrupt)
        except PlannedStop:
            pass
        else:
            raise AssertionError("Saved-front interruption did not occur")
        resumed, _, receipts_restart, rebuilt = dispatch("restart", (PLAIN, FRONT), resume=True)
        assert rebuilt == [PLAIN] and same(resumed, forward)
        assert all(receipts_restart[k]["sha256"] == receipts_a[k]["sha256"] for k in jobs)

        exits = {int(cell): dict(target_chart_yx=target.tolist(), terminal_context_id=int(terminal))
                 for cell, target, terminal in zip(source["exit_local_ids"], source["exit_chart_target_yx"],
                                                   source["exit_terminal_context_ids"])}
        lo, hi, cut, raise_ = audit.inward_limits(base, fixed, source["distance_m"], fields["cfg"])
        metrics = list(audit.position_metrics(binding, source["bounds"], fields["split"], exterior_origin))
        independent = audit.inspect_native(panels[PLAIN], source, lo, hi, cut, raise_, metrics, exits,
                                           (y0, x0+fields["split"]))
        routing = independent["float64"]["routing"]
        assert independent["passed"] and routing["verified_declared_exit_arcs"] == len(exits)
        assert prior_audit["bounded_fixtures"][name]["repaired"]["passed"]
        result[name] = dict(
            cells=base.size, reproduced_npy_sha256=receipts_a[PLAIN]["sha256"],
            physical_all_cells_to_declared_outlet=routing["every_origin_served"], declared_exits_reproduced=len(exits),
            constructor_report_exact=True, bound_arrays_exact=True,
            two_orders_bit_exact=True, restart_bit_exact=True, rebuilt_after_interruption=rebuilt,
            returned_native_float64_without_secondary_delta=True,
        )
    return result


def preflight(root, work, out):
    approval = read(D/"APPROVAL.json")
    assert approval["decision"] == "D-62" and approval["attempt"] == 26 and approval["execution_authorized"]
    assert (approval["attempts"], approval["layouts"], approval["automatic_retries"]) == (1, 1, 0)
    assert approval["approved_fixed_perimeter_exceptions"] == 2 and approval["owned_seconds"] == [600, 180, 120]
    assert approval["cpus"] == 4 and approval["numerical_threads"] == 1
    control = read(D/"CONTROL.json")
    assert control["attempts_started"] == 0 and control["layouts_started"] == 0
    scope_path = (D/approval["scope"]).resolve()
    assert scope_path == PR/"APPROVAL_SCOPE.json" and sha(scope_path) == approval["scope_sha256"]
    scope, prior = read(scope_path), read(JA/"PREFLIGHT.json")
    assert scope["postconditions"]["approved_perimeter_exceptions"] == [
        {"origin": [4102, 3734], "sink": [4104, 3732]}, {"origin": [4112, 3734], "sink": [4113, 3734]}
    ]
    assert scope["postconditions"]["actual_crossing_of_prescribed_donor"] == [[2856, 389], [2856, 390]]
    pinned = dict(prior["pinned"], **scope["basis_sha256"])
    for path in (D/"APPROVAL.json", scope_path, D/"candidate.py", D/"preflight.py", D/"run_job.ps1",
                 PR/"fixtures.py", PR/"repair.py"):
        pinned[path.relative_to(root).as_posix()] = sha(path)
    for path, identity in BINDINGS.values():
        pinned[path.as_posix()] = identity
    for rel, expected in pinned.items():
        assert sha(root/rel) == expected, rel
    disk = shutil.disk_usage(root).free
    assert disk >= approval["min_free_bytes"]+approval["output_bytes_from_existing"]
    memory = (ctypes.c_uint64*8)()
    ctypes.cast(memory, ctypes.POINTER(ctypes.c_ulong))[0] = ctypes.sizeof(memory)
    assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory)) and memory[2] >= approval["memory_bytes"]
    ledger = read(D.parent/"LP_R04_20261025/repair25_approved_cycle_20261101.json")
    assert (ledger["candidate_attempts_used"], ledger["candidate_attempts_max"]) == (25, 26)
    assert ledger["production_focused_plan_20261106"]["allowance_replacement_20261108"]["close_20261109"]["new_output_bytes_remaining"] >= approval["output_bytes_from_existing"]

    fields = real_fields(root, prior)
    assert list(fields["base"].shape) == scope["shape"]
    assert int(fields["fixed"].sum()) == scope["postconditions"]["fixed_float64_samples"]
    front_file, front_receipt, front = front_checkpoint(fields, scope, prior)
    smoke = bounded(root, work, prior, fields, front, pinned)
    null = null_smoke(root, read(PR/"repair_r2/out/NULL.json"))
    height, stages, report, graft = call_real_plain(fields, network_only=True)
    authority = scope["d09"]["forest"]
    assert height is None and stages == {} and report["network_connected"]
    assert graft["graft"] and report["connected_cells"] == authority["expected_covered_cells"]
    for result, wanted in (
        ("witness_receiver_sha256", "expected_receiver_sha256"),
        ("witness_metric_step_sha256", "expected_metric_step_sha256"),
        ("witness_receiver_before_donor_order_sha256", "expected_receiver_before_donor_order_sha256"),
    ):
        assert graft[result] == authority[wanted]
    missing = native_minima(fields["native"], fields["ports"])
    assert not missing.any()
    rounded = native_minima(fields["base32"], fields["ports"])
    assert int(rounded.sum()) == 1575 and int(np.count_nonzero(rounded & fields["context"])) == 324
    assert read(D/"CONTROL.json")["attempts_started"] == 0
    write(out/"PREFLIGHT.json", dict(
        prior, passed=True, decision="D-62", attempt=26, pinned=pinned, candidate_sha256=sha(D/"candidate.py"),
        bounded_native_dispatch=smoke, null_transport=null, exact_d09_height_free=dict(constructor=report, graft=graft),
        front_checkpoint=dict(sha256=sha(front_file), fixed_cells=front_receipt["fixed_cells"],
                              guide_reference_sha256=front_receipt["reference_receiver_sha256"], recarved=False),
        native_nonport_check=dict(native_no_lower_neighbor=0, nonports=int(np.count_nonzero(~fields["ports"])),
                                  ports=int(fields["ports"].sum()), float32_nonport_minima=int(rounded.sum()),
                                  float32_fixed_nonport_minima=int(np.count_nonzero(rounded & fields["context"]))),
        candidate_attempts_started=0, real_generation=False, free_bytes=disk, available_memory_bytes=int(memory[2]),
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
