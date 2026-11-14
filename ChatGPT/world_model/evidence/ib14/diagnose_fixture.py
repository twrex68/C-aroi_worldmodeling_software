"""One owned analytical comparison; no real terrain or image is produced.

Reuse project_requested unchanged and the existing test raw_oracle. The second
request is explicitly nearest per-cell bounded guidance, not the original
request. Independently enumerate D8 edges in metres to prove its feasibility.
There is one deterministic fixture and exactly two projection calls, no sweep.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import traceback


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    for name in ("root", "work", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    work, out = args.work.resolve(), args.out.resolve()
    if work == out or work.exists() or out.exists():
        raise ValueError("Distinct fresh work and output directories required")
    work.relative_to(root)
    out.relative_to(root)
    out.mkdir()
    report = dict(schema="initialization-outlier-fixture-v1", passed=False,
                  stage="setup", real_terrain_generated=False, saved_terrain=False,
                  new_layouts=0, scientific_acceptance=False, deterministic_designs=1)
    started = time.perf_counter()
    try:
        work.mkdir()
        os.environ["NUMBA_CACHE_DIR"] = str(work / "n")
        for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
            os.environ[name] = "1"
        sys.path[:0] = [str(root / "ChatGPT"), str(root / "v3_new_world/modeling/scripts")]
        import numpy as np
        from world_model.drainage_contracts import project_requested
        from world_model.tests.test_witness_construction import raw_oracle

        def checkpoint(stage):
            report["stage"] = stage
            report["elapsed_worker_seconds"] = time.perf_counter() - started
            write_json(out / "DIAGNOSIS.json", report)

        # A southward low-gradient plane with transverse sinusoidal relief.
        # Every unmodified cell has a strict southward descent to a fixed port.
        # The high outlier is on the ridge crest, allowing a diagonal bypass
        # from its northern neighbor without changing any physical control.
        n = 33
        y, x = np.mgrid[:n, :n]
        spacing_m = 50.0
        grade = 0.005
        base = (100.0 + 0.02 * (n - 1 - y) + 0.01 * (n - 1 - x)
                + 2.0 * np.sin(2.0 * np.pi * x / (n - 1))).astype(np.float32)
        fixed = np.ones(base.shape, bool)
        fixed[1:-1, 1:-1] = False
        ports = np.zeros_like(fixed)
        ports[-1, :] = True
        ports[:, -1] = True
        geometry = {name: np.full(base.shape, value, dtype=float) for name, value in
                    dict(gyy=0.05, gxy=0.0, gyx=0.0, gxx=0.05).items()}
        outlier_yx = (16, 8)
        down_m = up_m = 4.0
        wish = base.copy()
        wish[outlier_yx] = np.float32(float(base[outlier_yx]) + 100.0)

        # Compute feasible float32 interval endpoints independently of the
        # production rounding helper, including exact fixed singleton controls.
        raw_lower = base.astype(float) - down_m
        raw_upper = base.astype(float) + up_m
        lower, upper = raw_lower.astype(np.float32), raw_upper.astype(np.float32)
        too_low = lower.astype(float) < raw_lower
        too_high = upper.astype(float) > raw_upper
        lower[too_low] = np.nextafter(lower[too_low], np.float32(np.inf))
        upper[too_high] = np.nextafter(upper[too_high], np.float32(-np.inf))
        lower[fixed] = upper[fixed] = base[fixed]
        bounded_wish = np.minimum(np.maximum(wish, lower), upper)
        assert np.count_nonzero(wish != base) == 1
        assert np.count_nonzero(bounded_wish != base) == 1
        assert np.array_equal(bounded_wish[fixed], base[fixed])
        assert np.all(bounded_wish.astype(float) >= raw_lower)
        assert np.all(bounded_wish.astype(float) <= raw_upper)

        def physical_oracle(field):
            """Choose admissible D8 edges independently, then prove reachability.

            Unlike the producer this uses no flood, heap, interval closure or
            supplied forest. Positive falls make ascending heights an independent
            dependency order. The origin-based grade fallback is explicit.
            """
            receiver = np.full(field.size, -1, np.int64)
            falls, required, lengths = [], [], []
            adaptive = 0
            for yy in range(n):
                for xx in range(n):
                    if ports[yy, xx]:
                        continue
                    candidates = []
                    for py in range(max(0, yy - 1), min(n, yy + 2)):
                        for px in range(max(0, xx - 1), min(n, xx + 2)):
                            if (yy, xx) == (py, px):
                                continue
                            length = float(np.hypot((py - yy) * spacing_m, (px - xx) * spacing_m))
                            origin_fall = float(base[yy, xx]) - float(base[py, px])
                            drop = grade * length
                            if origin_fall > 0.0:
                                drop = min(drop, 0.5 * origin_fall)
                            actual = float(field[yy, xx]) - float(field[py, px])
                            if actual > 0.0 and actual >= drop:
                                candidates.append((float(field[py, px]), py * n + px, actual, drop, length))
                    assert candidates, ("no physically admissible neighbor", yy, xx)
                    _, parent, actual, drop, length = min(candidates)
                    receiver[yy * n + xx] = parent
                    falls.append(actual)
                    required.append(drop)
                    lengths.append(length)
                    adaptive += int(drop < grade * length - 1e-12)
            reached = ports.ravel().copy()
            for node in np.argsort(field.ravel(), kind="stable"):
                if receiver[node] >= 0:
                    reached[node] = reached[receiver[node]]
            assert reached.all(), "Independent physical forest failed to reach declared ports"
            assert raw_oracle(field, ports) == field.size
            return dict(cells=int(field.size), reached_cells=int(reached.sum()),
                        edges=len(falls), fixed_cells=int(fixed.sum()), ports=int(ports.sum()),
                        physical_edge_units="metres", minimum_actual_fall_m=float(min(falls)),
                        minimum_required_drop_m=float(min(required)),
                        minimum_drop_margin_m=float(np.min(np.asarray(falls) - required)),
                        minimum_actual_grade=float(np.min(np.asarray(falls) / lengths)),
                        fallback_edges=adaptive, universal_0_005_grade_claim=False,
                        independent_d8_reachability=True, existing_raw_oracle_passed=True)

        editable = ~fixed
        away = editable & (np.maximum(abs(y - outlier_yx[0]), abs(x - outlier_yx[1])) > 2)
        masks = dict(editable=editable, away_from_outlier_5x5=away)

        def statistics(field):
            z = field.astype(float)
            dy, dx = np.gradient(z, spacing_m, spacing_m)
            slope = np.degrees(np.arctan(np.hypot(dy, dx)))
            result = {}
            for name, mask in masks.items():
                delta = z[mask] - base[mask].astype(float)
                residual = z[mask] - bounded_wish[mask].astype(float)
                result[name] = dict(cells=int(mask.sum()), height_mean_m=float(z[mask].mean()),
                    height_variance_m2=float(z[mask].var()),
                    mean_displacement_from_origin_m=float(delta.mean()),
                    displacement_rms_m=float(np.sqrt(np.mean(delta * delta))),
                    demeaned_displacement_rms_m=float(delta.std()),
                    mean_residual_from_bounded_request_m=float(residual.mean()),
                    demeaned_residual_from_bounded_request_rms_m=float(residual.std()),
                    slope_mean_deg=float(slope[mask].mean()),
                    slope_p50_deg=float(np.median(slope[mask])),
                    slope_p90_deg=float(np.percentile(slope[mask], 90)))
            return result

        report.update(fixture=dict(shape=[n, n], cells=int(base.size), spacing_m=spacing_m,
            origin_formula="100 + 0.02*(32-y) + 0.01*(32-x) + 2*sin(2*pi*x/32), float32",
            fixed_boundary=True, ports="entire east column and south row", outlier_yx=list(outlier_yx),
            outlier_request_increase_m=float(wish[outlier_yx]) - float(base[outlier_yx]),
            down_m=down_m, up_m=up_m, minimum_grade=grade,
            maximum_unavoidable_per_cell_request_error_m=float(np.max(abs(wish.astype(float) - bounded_wish))),
            bounded_guidance_is_original_request=False, bound_clipping_changed_cells=1),
            source_sha256={str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in (Path(__file__).resolve(), root / "ChatGPT/world_model/drainage_contracts.py",
                             root / "ChatGPT/world_model/tests/test_witness_construction.py")},
            controls_shared_by_both_calls=True,
            baseline_oracle=physical_oracle(base), bounded_request_oracle=physical_oracle(bounded_wish),
            input_statistics=dict(origin=statistics(base), original_request=statistics(wish),
                                  bounded_request=statistics(bounded_wish)))
        checkpoint("independent_bounded_request_proved")

        results = {}
        for name, request in (("original_high_outlier", wish), ("nearest_per_cell_bounded", bounded_wish)):
            field, lo, hi, receiver, drops, meta = project_requested(base, request, fixed, ports, geometry,
                down_m=down_m, up_m=up_m, minimum_grade=grade)
            assert np.array_equal(field[fixed], base[fixed])
            assert np.all(field.astype(float) >= raw_lower)
            assert np.all(field.astype(float) <= raw_upper)
            assert np.all((field >= lo) & (field <= hi))
            ids = np.flatnonzero(receiver >= 0)
            sy, sx = np.divmod(ids, n)
            ty, tx = np.divmod(receiver[ids], n)
            assert np.all(np.maximum(abs(sy - ty), abs(sx - tx)) == 1)
            lengths = np.hypot((ty - sy) * spacing_m, (tx - sx) * spacing_m)
            origin_fall = base.ravel()[ids].astype(float) - base.ravel()[receiver[ids]]
            expected_drop = np.where(origin_fall > 0.0,
                np.minimum(grade * lengths, 0.5 * origin_fall), grade * lengths)
            # Different metre/kilometre hypot evaluation orders can differ by
            # roundoff. This comparison does not relax actual height descent.
            np.testing.assert_allclose(drops[ids], expected_drop, rtol=1e-14, atol=1e-14)
            fall = field.ravel()[ids].astype(float) - field.ravel()[receiver[ids]]
            assert np.all(fall >= drops[ids])
            physical = physical_oracle(field)
            results[name] = field
            report.setdefault("projections", {})[name] = dict(metadata=meta,
                bounds_and_fixed_controls_pass=True, returned_interval_pass=True,
                independent_physical_oracle=physical, statistics=statistics(field),
                supplied_witness_edges=int(ids.size), supplied_witness_physical_drop_check=True,
                supplied_witness_minimum_drop_margin_m=float(np.min(fall - drops[ids])),
                supplied_witness_origin_uphill_or_flat_edges=int(np.count_nonzero(origin_fall <= 0)),
                changed_from_this_request_cells=int(np.count_nonzero(field != request)),
                maximum_error_from_this_request_m=float(np.max(abs(field.astype(float) - request))),
                exact_bounded_request=bool(np.array_equal(field, bounded_wish)))
            checkpoint("completed_" + name)

        original_result = results["original_high_outlier"]
        bounded_result = results["nearest_per_cell_bounded"]
        delta = original_result.astype(float) - bounded_result.astype(float)
        comparison = {}
        for name, mask in masks.items():
            d = delta[mask]
            comparison[name] = dict(changed_cells=int(np.count_nonzero(d)),
                changed_fraction=float(np.mean(d != 0)), mean_difference_m=float(d.mean()),
                maximum_absolute_difference_m=float(np.max(abs(d))),
                difference_rms_m=float(np.sqrt(np.mean(d * d))), demeaned_difference_rms_m=float(d.std()))
        bounded_exact = np.array_equal(bounded_result, bounded_wish)
        assert bounded_exact, "Independently feasible float32 bounded request was not returned exactly"
        reproduced = bool(np.any(delta[away] != 0))
        report.update(passed=True, comparison=comparison, hypothesis_a_coupling_reproduced=reproduced,
            bounded_request_returned_exactly=True,
            interpretation=("The single infeasible outlier changes unrelated cells under the original guidance; "
                            "the same projector exactly preserves the independently feasible bounded guidance."
                            if reproduced else
                            "This one outlier fixture does not reproduce changes away from the outlier. "
                            "Retain this non-discriminating result; no automatic variant or sweep was run."),
            limitations=["The pair changes request guidance only; physical controls, bounds and grade are identical.",
                "This is an analytical coupling diagnostic, not a repair or a real-frame morphology result.",
                "It does not separate every effect of flood forest choice from subsequent root-first selection.",
                "RMS including a nonzero mean is not a fine-detail retention measure.",
                "The real-frame bracket may exceed its unavoidable per-cell bound floor; clipping alone is not proved sufficient."],
            retained_arrays=False, projection_calls=2)
        checkpoint("complete")
    except BaseException as exc:
        report.update(passed=False, elapsed_worker_seconds=time.perf_counter() - started,
                      exception_type=type(exc).__name__, exception=str(exc))
        write_json(out / "DIAGNOSIS.json", report)
        write_json(out / "FAILURE.json", dict(passed=False, stage=report["stage"],
                   exception_type=type(exc).__name__, exception=str(exc),
                   elapsed_worker_seconds=report["elapsed_worker_seconds"]))
        (out / "FAILURE.txt").write_text(traceback.format_exc(), encoding="utf-8")
        raise


if __name__ == "__main__":
    main()
