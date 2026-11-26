"""Run opt-in v2 and compare its null path with the retained v1 captures."""
import argparse
from pathlib import Path
import traceback

import numpy as np
from world_model import network_first, network_first_v2, pit_drainage
from world_model.manufactured_join import FORM, fixture
import l3_plains_stage_v153 as plains

from fixtures import D, array_sha, attempt, pack, read, run_cases, sha, write


def manufactured_null(root):
    proofs = {}
    for n in (193, 257):
        case = fixture(root, n)
        frame = case["plain_frame"]
        base = case["base"][:, n-1:]
        authored, context, ports = (case[key] for key in ("guides", "ctx", "ports"))
        cfg = case["rec"]["plain"]
        targets = cfg["targets"]
        relief = targets["relief_1km_mw_m"]
        options = dict(plains.NETWORK_FIRST_PLAINS_FORMS[FORM])
        design = relief * options.pop("design_over_relief_target")
        noise, _ = plains.district_metric_noise(frame, cfg["seed"], targets["structure_hurst"])
        _, geometry = plains.district_latlon_geometry(frame, base.shape)
        distance = plains.district_control_distance(authored, context, frame)
        args = base, authored & ~context, context, ports, geometry, noise, distance
        kwargs = dict(targets=targets, max_raise_m=2.*relief, max_lower_m=1.55*relief,
                      taper_m=cfg["taper_m"], design_relief_m=design, **options)
        a, a_stages, a_report = network_first.construct(*args, **kwargs)
        b, b_stages, b_report = network_first_v2.construct(*args, **kwargs)
        assert a.dtype == b.dtype == np.float32 and a.tobytes() == b.tobytes()
        assert a_report == b_report and a_report["drains_by_construction"]
        assert set(a_stages) == set(b_stages)
        for key, array in a_stages.items():
            other = b_stages[key]
            assert array.shape == other.shape and array.dtype == other.dtype and array.tobytes() == other.tobytes()
        proofs[str(n)] = dict(cells=n*n, heights_sha256=array_sha(a), constructor_report_exact=True,
                               stage_sha256={key: array_sha(value) for key, value in a_stages.items()})
    return proofs


def paired_null(root, input_dir, out, manifest):
    original_pin = manifest["source_sha256"]["ChatGPT/world_model/network_first.py"]
    assert sha(Path(network_first.__file__)) == original_pin
    baseline_run = read(input_dir/"BASELINE.json")
    cases = {}
    for row in baseline_run["cases"]:
        name, receipt = row["name"], input_dir/row["receipt"]
        assert sha(receipt) == row["sha256"]
        saved = read(receipt)
        assert saved["source_sha256"] == original_pin
        input_file = input_dir/saved["input_path"]
        assert sha(input_file) == saved["input_sha256"]
        source = pack(input_file)
        z, _, report, error, forest, lifts, snapshot = attempt(
            network_first_v2, source, manifest["constructor_options"]
        )
        assert forest == saved["forest"] and lifts == saved["lift_calls"]
        assert (z is not None) == saved["returned_height"] and report == saved["constructor"]
        assert (error or {}).get("reason") == (saved["error"] or {}).get("reason")
        captured = saved.get("observed_breach")
        assert bool(snapshot) == bool(captured)
        if captured:
            file = input_dir/captured["state_file"]
            assert sha(file) == captured["state_sha256"]
            frozen = pack(file)
            counts = snapshot.pop("returned")
            assert counts == [captured["lowering_operations"], captured["blocked_routes"]]
            assert set(snapshot) == set(frozen)
            for key in snapshot:
                assert snapshot[key].dtype == frozen[key].dtype and snapshot[key].shape == frozen[key].shape
                assert snapshot[key].tobytes() == frozen[key].tobytes()
        if z is not None:
            file = input_dir/saved["height_file"]
            assert sha(file) == saved["height_sha256"]
            assert z.dtype == np.float32 and z.tobytes() == np.load(file, allow_pickle=False).tobytes()
        cases[name] = dict(original_receipt_sha256=row["sha256"], null_refusal_reason=(error or {}).get("reason"),
                           null_returns_height=z is not None, frozen_breach_arrays_exact=bool(captured),
                           counts_and_constructor_reporting_exact=True)
    write(out/"NULL.json", dict(schema="pr21-d09-v2-null-pair-v1", cases=cases, manufactured=manufactured_null(root),
                                original_constructor_sha256=original_pin,
                                opt_in_constructor_sha256=sha(Path(network_first_v2.__file__)),
                                pit_implementation_sha256=sha(Path(pit_drainage.__file__))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("root", "work", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    parser.add_argument("--baseline-dir", type=Path, default=D/"baseline_r1/out")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True)
    try:
        manifest = read(args.baseline_dir/"FIXTURES.json")
        paired_null(args.root.resolve(), args.baseline_dir, args.out, manifest)
        run_cases(args.root.resolve(), args.baseline_dir, args.out, manifest, repair=True)
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise
