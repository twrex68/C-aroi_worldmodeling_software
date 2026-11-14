"""Owned analytical comparison of two selectors on the same feasible forest.

No original-request clipping change is tested here. The historical projector
supplies one forest and its closed intervals; both selectors use that exact
request, forest, intervals and drop vector. The leaf-first prototype is local
to this evidence worker, not a production change or real terrain constructor.
"""
import argparse
import hashlib
import itertools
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
    report = dict(schema="fixed-forest-selection-diagnostic-v1", passed=False, stage="setup",
                  real_terrain_generated=False, saved_terrain=False, new_layouts=0,
                  scientific_acceptance=False, branch_designs=1, grid_designs=1,
                  original_request_guidance_changed=False)
    started = time.perf_counter()
    try:
        work.mkdir()
        os.environ["NUMBA_CACHE_DIR"] = str(work / "n")
        for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
            os.environ[name] = "1"
        sys.path[:0] = [str(root / "ChatGPT"), str(root / "v3_new_world/modeling/scripts")]
        import numpy as np
        from world_model.drainage_contracts import project_requested, _select_witness
        from world_model.tests.test_witness_construction import raw_oracle

        def checkpoint(stage):
            report["stage"] = stage
            report["elapsed_worker_seconds"] = time.perf_counter() - started
            write_json(out / "DIAGNOSIS.json", report)

        def downward_endpoint(child, drop):
            # Independent scalar float32 rounding, without production helpers.
            exact = float(child) - float(drop)
            endpoint = np.float32(exact)
            if float(endpoint) > exact:
                endpoint = np.nextafter(endpoint, np.float32(-np.inf))
            if endpoint >= child:
                endpoint = np.nextafter(np.float32(child), np.float32(-np.inf))
            return endpoint

        def leaf_first(desired, lower, upper, receiver, drops, feasible):
            """Greatest feasible field below the interval-clipped request.

            At a node, all upstream children have already constrained its
            ceiling. Lowering its parent then propagates that ceiling downstream.
            Closed lower intervals certify this never crosses a lower bound.
            """
            wish = np.asarray(desired, dtype=np.float32).ravel()
            lo, hi = lower.ravel(), upper.ravel()
            order = np.argsort(-feasible.ravel().astype(float), kind="stable")
            position = np.empty(len(order), np.int64)
            position[order] = np.arange(len(order))
            edge = receiver >= 0
            assert np.all(position[np.flatnonzero(edge)] < position[receiver[edge]])
            result = np.minimum(np.maximum(wish, lo), hi)
            clipped = result.copy()
            updates = 0
            for node in order:
                parent = int(receiver[node])
                if parent < 0:
                    continue
                ceiling = downward_endpoint(result[node], drops[node])
                if result[parent] > ceiling:
                    result[parent] = ceiling
                    updates += 1
                assert result[parent] >= lo[parent], ("closed lower bound lost", int(node), parent)
            assert np.all((result >= lo) & (result <= hi))
            assert np.all(result <= clipped)
            assert np.all(result[edge].astype(float) - result[receiver[edge]] >= drops[edge])
            return result.reshape(desired.shape), clipped.reshape(desired.shape), order, updates

        def check_forest(field, receiver, drops, lo, hi, fixed, fixed_values):
            f = field.ravel()
            edge = receiver >= 0
            assert np.all((f >= lo.ravel()) & (f <= hi.ravel()))
            assert np.array_equal(f[fixed.ravel()], fixed_values.ravel()[fixed.ravel()])
            fall = f[edge].astype(float) - f[receiver[edge]]
            assert np.all(fall >= drops[edge])
            assert np.all(fall > 0.0)
            reached = receiver < 0
            for node in np.argsort(f.astype(float), kind="stable"):
                if receiver[node] >= 0:
                    reached[node] = reached[receiver[node]]
            assert reached.all()
            return dict(cells=int(f.size), witness_edges=int(edge.sum()), reached_cells=int(reached.sum()),
                        fixed_cells=int(fixed.sum()), bounds_exact=True, fixed_controls_exact=True,
                        all_witness_drops_pass=True, minimum_witness_drop_margin_m=float(np.min(fall - drops[edge])))

        # Explicit mathematical branching forest. These abstract nodes are not
        # assigned invented D8 geometry; physical edges are checked on the grid.
        receiver = np.array([-1, 0, 1, 1, 2], np.int32)
        drops = np.array([0.0, 1.0, 1.0, 1.0, 1.0])
        lo = np.array([0.0, 1.0, 2.0, 2.0, 3.0], np.float32)
        hi = np.array([0.0, 8.0, 9.0, 9.0, 10.0], np.float32)
        request = np.array([0.0, 8.0, 3.0, 5.0, 5.0], np.float32)
        known_feasible = np.array([0.0, 2.0, 4.0, 6.0, 8.0], np.float32)
        fixed = np.array([True, False, False, False, False])
        order = np.argsort(-known_feasible, kind="stable")
        old = _select_witness(request, lo, hi, receiver, order, drops)
        new, clipped, _, updates = leaf_first(request, lo, hi, receiver, drops, old)
        np.testing.assert_array_equal(old, [0.0, 8.0, 9.0, 9.0, 10.0])
        np.testing.assert_array_equal(new, [0.0, 2.0, 3.0, 5.0, 5.0])
        np.testing.assert_array_equal(new[2:], request[2:])
        old_check = check_forest(old, receiver, drops, lo, hi, fixed, known_feasible)
        new_check = check_forest(new, receiver, drops, lo, hi, fixed, known_feasible)

        # Independent exhaustive integer lattice, with neither forest traversal
        # nor rounding helper. Its partial-order greatest point must be new.
        ranges = [range(int(lo[i]), int(clipped[i]) + 1) for i in range(len(lo))]
        feasible_points = []
        examined = 0
        for point in itertools.product(*ranges):
            examined += 1
            if all(point[i] - point[int(receiver[i])] >= drops[i] for i in range(1, len(point))):
                feasible_points.append(point)
        lattice = np.asarray(feasible_points, dtype=np.float32)
        assert lattice.size > 0
        np.testing.assert_array_equal(lattice.max(axis=0), new)
        assert np.all(lattice <= new)
        assert np.any(np.all(lattice == new, axis=1))
        report["branch"] = dict(receiver=receiver.tolist(), drops_m=drops.tolist(), lower_m=lo.tolist(),
            upper_m=hi.tolist(), request_m=request.tolist(), historical_root_first_m=old.tolist(),
            leaf_first_m=new.tolist(), historical_checks=old_check, leaf_checks=new_check,
            upstream_requested_cells_preserved=3, historical_upstream_raises_m=(old[2:] - request[2:]).tolist(),
            downstream_cut_m=float(request[1] - new[1]), leaf_parent_updates=updates,
            exhaustive_integer_lattice_examined=examined, exhaustive_integer_lattice_feasible=int(len(lattice)),
            lattice_greatest_point_matches=True, lattice_is_not_all_float32_assignments=True,
            mathematical_forest_only=True, root_first_upstream_raise_reproduced=True)
        checkpoint("branch_and_discrete_oracle_complete")

        # A single small grid: unchanged low-gradient plane, one deterministic
        # 2D sinusoidal request with pits, no high outlier or amplitude search.
        n = 33
        y, x = np.mgrid[:n, :n]
        spacing_m = 50.0
        grade = 0.005
        down_m = up_m = 4.0
        base = (100.0 + 0.02 * (n - 1 - y) + 0.01 * (n - 1 - x)).astype(np.float32)
        fixed = np.ones(base.shape, bool)
        fixed[1:-1, 1:-1] = False
        ports = np.zeros_like(fixed)
        ports[-1, :] = True
        ports[:, -1] = True
        wish = (base.astype(float) + 2.0 * np.sin(2.0 * np.pi * x / 16.0)
                * np.sin(2.0 * np.pi * y / 16.0)).astype(np.float32)
        wish[fixed] = base[fixed]
        geometry = {name: np.full(base.shape, value, dtype=float) for name, value in
                    dict(gyy=0.05, gxy=0.0, gyx=0.0, gxx=0.05).items()}
        raw_lower, raw_upper = base.astype(float) - down_m, base.astype(float) + up_m
        assert np.all((wish.astype(float) >= raw_lower) & (wish.astype(float) <= raw_upper))
        pits = sum(1 for yy in range(n) for xx in range(n) if not ports[yy, xx]
                   and not any(wish[py, px] < wish[yy, xx]
                       for py in range(max(0, yy - 1), min(n, yy + 2))
                       for px in range(max(0, xx - 1), min(n, xx + 2))))
        assert pits > 0, "The declared sinusoidal pit fixture has no raw sink"
        assert raw_oracle(base, ports) == base.size
        historical, lo, hi, receiver, drops, meta = project_requested(base, wish, fixed, ports, geometry,
            down_m=down_m, up_m=up_m, minimum_grade=grade)
        selected, clipped, order, updates = leaf_first(wish, lo, hi, receiver, drops, historical)
        # Reordering incomparable nodes cannot change the historical selector.
        historical_again = _select_witness(wish.ravel(), lo.ravel(), hi.ravel(), receiver, order, drops)
        np.testing.assert_array_equal(historical_again.reshape(base.shape), historical)

        ids = np.flatnonzero(receiver >= 0)
        sy, sx = np.divmod(ids, n)
        ty, tx = np.divmod(receiver[ids], n)
        assert np.all(np.maximum(abs(sy - ty), abs(sx - tx)) == 1)
        lengths = np.hypot((ty - sy) * spacing_m, (tx - sx) * spacing_m)
        origin_fall = base.ravel()[ids].astype(float) - base.ravel()[receiver[ids]]
        expected_drop = np.where(origin_fall > 0.0,
            np.minimum(grade * lengths, 0.5 * origin_fall), grade * lengths)
        np.testing.assert_allclose(drops[ids], expected_drop, rtol=1e-14, atol=1e-14)
        physical = {}
        for name, field in (("historical", historical), ("leaf_first", selected)):
            checked = check_forest(field, receiver, drops, lo, hi, fixed, base)
            assert np.all((field.astype(float) >= raw_lower) & (field.astype(float) <= raw_upper))
            checked.update(raw_oracle_reached_cells=raw_oracle(field, ports), physical_metric_units="metres",
                           independent_physical_drop_check=True, universal_0_005_grade_claim=False)
            physical[name] = checked

        editable = ~fixed
        def statistics(field):
            z = field.astype(float)
            displacement = z[editable] - base[editable].astype(float)
            residual = z[editable] - wish[editable].astype(float)
            dy, dx = np.gradient(z, spacing_m, spacing_m)
            slope = np.degrees(np.arctan(np.hypot(dy, dx)))[editable]
            return dict(cells=int(editable.sum()), height_mean_m=float(z[editable].mean()),
                height_variance_m2=float(z[editable].var()), mean_shift_from_origin_m=float(displacement.mean()),
                perturbation_variance_m2=float(displacement.var()),
                perturbation_rms_m=float(np.sqrt(np.mean(displacement * displacement))),
                demeaned_perturbation_rms_m=float(displacement.std()),
                mean_error_from_original_request_m=float(residual.mean()),
                demeaned_error_from_original_request_rms_m=float(residual.std()),
                maximum_error_from_original_request_m=float(np.max(abs(residual))),
                raised_from_original_request_cells=int(np.count_nonzero(residual > 0.0)),
                lowered_from_original_request_cells=int(np.count_nonzero(residual < 0.0)),
                exact_original_request_cells=int(np.count_nonzero(residual == 0.0)),
                slope_mean_deg=float(slope.mean()), slope_p50_deg=float(np.median(slope)),
                slope_p90_deg=float(np.percentile(slope, 90)))

        comparison = historical.astype(float) - selected.astype(float)
        assert np.all(comparison >= 0.0), "Root-first no longer bounds the leaf-first field from above"
        report["grid"] = dict(shape=[n, n], cells=int(base.size), spacing_m=spacing_m,
            origin_formula="100 + .02*(32-y) + .01*(32-x), float32",
            original_request_formula="origin + 2*sin(2*pi*x/16)*sin(2*pi*y/16), float32; fixed cells exact",
            original_request_raw_sinks=pits, bound_violation_cells=0,
            fixed_boundary=True, ports="entire east column and south row", down_m=down_m, up_m=up_m,
            minimum_grade=grade, projector_calls=1, projection_metadata=meta,
            same_request=True, same_forest=True, same_closed_intervals=True, same_witness_drops=True,
            historical_reselection_bit_exact=True, leaf_parent_updates=updates,
            interval_clip_changed_request_cells=int(np.count_nonzero(clipped != wish)),
            leaf_above_interval_clipped_request_cells=int(np.count_nonzero(selected > clipped)),
            physical_checks=physical,
            statistics={name: statistics(field) for name, field in
                (("origin", base), ("original_request", wish), ("interval_clipped_request", clipped),
                 ("historical_root_first", historical), ("leaf_first", selected))},
            changed_selector_cells=int(np.count_nonzero(comparison)),
            mean_historical_minus_leaf_m=float(comparison[editable].mean()),
            maximum_historical_minus_leaf_m=float(comparison.max()),
            root_first_upward_selection_relative_to_leaf_reproduced=bool(np.any(comparison[editable] > 0.0)))
        report.update(passed=True, source_sha256={str(path.relative_to(root)):
            hashlib.sha256(path.read_bytes()).hexdigest() for path in
            (Path(__file__).resolve(), root / "ChatGPT/world_model/drainage_contracts.py",
             root / "ChatGPT/world_model/tests/test_witness_construction.py")},
            retained_arrays=False, prototype_integrated=False,
            limitations=["The original request is passed unchanged to the historical projector; this does not combine the outlier-guidance experiment.",
                "The leaf prototype is greatest only below the interval-clipped request on this fixed forest, not globally optimal over other forests.",
                "Closed intervals can themselves force a cell above the original request; leaf-first does not prove no original-request raises.",
                "Lower mean or greater demeaned variation alone is not evidence of retained fine detail or accepted morphology.",
                "No real-frame repair, saved terrain, layout, or scientific acceptance is claimed."])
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
