"""Owned pooling verification: fixed small oracles, then one abstract scale case.

No real terrain, images, searches, production edits, or large sparse QP.
Targets are never pre-clipped: every objective uses original desired values.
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
    p = argparse.ArgumentParser()
    for name in ("root", "work", "out"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    root = a.root.resolve(strict=True)
    work, out = a.work.resolve(), a.out.resolve()
    if work == out or work.exists() or out.exists():
        raise ValueError("Distinct fresh owned work/output directories required")
    work.relative_to(root)
    out.relative_to(root)
    out.mkdir()
    started = time.perf_counter()
    report = dict(schema="pooling-independent-oracles-v1", passed=False, stage="setup", cases=[],
                  small_checks_passed=False, real_terrain_generated=False, saved_terrain=False,
                  new_layouts=0, scientific_acceptance=False, production_change=False)
    try:
        work.mkdir()
        os.environ["NUMBA_CACHE_DIR"] = str(work / "n")
        for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
            os.environ[name] = "1"
        D = Path(__file__).resolve().parent
        sys.path[:0] = [str(D), str(root / "ChatGPT"), str(root / "v3_new_world/modeling/scripts")]
        import numpy as np
        import clarabel
        from scipy import sparse
        import pooling_prototype as prototype
        from world_model.drainage_contracts import project_requested, _close_witness_intervals, _select_witness
        from world_model.tests.test_witness_construction import raw_oracle

        def checkpoint(stage):
            report["stage"] = stage
            report["elapsed_worker_seconds"] = time.perf_counter() - started
            write_json(out / "VERIFY.json", report)

        def audit(z, lo, hi, receiver, drops, fixed, fixed_values, tolerance):
            z = np.asarray(z, dtype=float).ravel()
            ids = np.flatnonzero(receiver >= 0)
            fall = z[ids] - z[receiver[ids]]
            values = dict(lower_violation_m=float(max(0., np.max(lo-z))),
                upper_violation_m=float(max(0., np.max(z-hi))),
                witness_deficit_m=float(max(0., np.max(drops[ids]-fall))),
                fixed_error_m=float(np.max(abs(z[fixed]-fixed_values[fixed]))) if fixed.any() else 0.)
            assert all(v <= tolerance for v in values.values()), values
            assert np.all(fall > 0.)
            reached = receiver < 0
            for node in np.argsort(z, kind="stable"):
                if receiver[node] >= 0:
                    reached[node] = reached[receiver[node]]
            assert reached.all()
            values.update(reached_cells=int(reached.sum()), witness_edges=int(ids.size), tolerance_m=tolerance,
                          minimum_witness_drop_margin_m=float(np.min(fall-drops[ids])))
            return values

        def oracle(desired, lo, hi, receiver, drops):
            target = desired.astype(float)
            count = len(target)
            singleton = np.flatnonzero(lo == hi)
            free = np.flatnonzero(lo < hi)
            ids = np.flatnonzero(receiver >= 0)
            neq, nf, ne = len(singleton), len(free), len(ids)
            eq = sparse.coo_matrix((np.ones(neq), (np.arange(neq), singleton)), shape=(neq, count)).tocsc()
            lower = sparse.coo_matrix((-np.ones(nf), (np.arange(nf), free)), shape=(nf, count)).tocsc()
            edge = sparse.coo_matrix((np.tile([1., -1.], ne),
                (np.repeat(np.arange(ne), 2), np.column_stack((receiver[ids], ids)).ravel())), shape=(ne, count)).tocsc()
            A = sparse.vstack((eq, lower, -lower, edge), format="csc")
            b = np.concatenate((lo[singleton].astype(float)-target[singleton],
                target[free]-lo[free], hi[free].astype(float)-target[free],
                target[ids]-target[receiver[ids]]-drops[ids]))
            cones = []
            if neq:
                cones.append(clarabel.ZeroConeT(neq))
            cones.append(clarabel.NonnegativeConeT(2*nf+ne))
            settings = clarabel.DefaultSettings()
            settings.verbose = False
            settings.max_threads = 1
            settings.direct_solve_method = "qdldl"
            settings.max_iter = 200
            settings.time_limit = 10.
            settings.tol_feas = settings.tol_gap_abs = settings.tol_gap_rel = 1e-10
            solver = clarabel.DefaultSolver(2.*sparse.eye(count, format="csc"), np.zeros(count), A, b, cones, settings)
            sol = solver.solve()
            finite = lambda v: float(v) if np.isfinite(v) else None
            meta = dict(status=str(sol.status), iterations=int(sol.iterations), solve_time_seconds=finite(sol.solve_time),
                        primal_residual=finite(sol.r_prim), dual_residual=finite(sol.r_dual))
            report["current_solver"] = meta
            checkpoint(report["stage"] + "_oracle_returned")
            assert str(sol.status) == "Solved", meta
            u, slack, dual = map(lambda v: np.asarray(v, float), (sol.x, sol.s, sol.z))
            assert np.isfinite(u).all() and np.isfinite(slack).all() and np.isfinite(dual).all()
            residual = b-A@u
            meta.update(objective_m2=float(np.dot(u, u)), reported_objective_m2=float(sol.obj_val),
                dual_objective_m2=float(sol.obj_val_dual),
                independent_primal_equation_inf=float(np.max(abs(A@u+slack-b))),
                independent_dual_equation_inf=float(np.max(abs(2.*u+A.T@dual))),
                independent_equality_inf=float(np.max(abs(residual[:neq]))) if neq else 0.,
                independent_inequality_violation_inf=float(max(0., -np.min(residual[neq:]))))
            assert meta["independent_equality_inf"] <= 1e-7
            assert meta["independent_inequality_violation_inf"] <= 1e-7
            assert meta["independent_primal_equation_inf"] <= 1e-7
            assert meta["independent_dual_equation_inf"] <= 1e-6
            return target+u, meta

        def verify(name, desired, rawlo, rawhi, receiver, drops, known, fixed, *, closed=False, expected=None):
            report["current_case"] = name
            checkpoint("checking_"+name)
            order = np.argsort(-known.astype(float), kind="stable")
            lo, hi = (rawlo.copy(), rawhi.copy()) if closed else _close_witness_intervals(rawlo, rawhi, receiver, order, drops)
            assert np.all(lo <= hi)
            audit(known, lo, hi, receiver, drops, fixed, known, 0.)
            before = time.perf_counter()
            pooled, merges = prototype._least_squares_forest(desired, lo, hi, receiver, order, drops)
            pooling_seconds = time.perf_counter()-before
            pooled_checks = audit(pooled, lo, hi, receiver, drops, fixed, known, 1e-9)
            optimum, oracle_meta = oracle(desired, lo, hi, receiver, drops)
            oracle_checks = audit(optimum, lo, hi, receiver, drops, fixed, known, 1e-7)
            target = desired.astype(float)
            cumulative = np.zeros(len(desired), float)
            for node in order[::-1]:
                if receiver[node] >= 0:
                    cumulative[node] = cumulative[receiver[node]]+drops[node]
            edge_ids = np.flatnonzero(receiver >= 0)
            offset_residual = cumulative[edge_ids]-cumulative[receiver[edge_ids]]-drops[edge_ids]
            pooled_obj = float(np.sum((pooled-target)**2))
            oracle_obj = float(np.sum((optimum-target)**2))
            value_error = float(np.max(abs(pooled-optimum)))
            objective_error = abs(pooled_obj-oracle_obj)
            objective_tolerance = 1e-7 + 5e-9*max(1., abs(oracle_obj))
            row = dict(name=name, cells=len(desired), roots=int(np.count_nonzero(receiver < 0)), fixed_cells=int(fixed.sum()),
                pooling_seconds=pooling_seconds, merges=int(merges), pooled_objective_m2=pooled_obj,
                oracle_objective_m2=oracle_obj, maximum_value_difference_m=value_error,
                objective_difference_m2=objective_error, value_comparison_tolerance_m=2e-4,
                objective_comparison_tolerance_m2=objective_tolerance, oracle=oracle_meta,
                pooled_float64_checks=pooled_checks, oracle_float64_checks=oracle_checks,
                active_lower_cells=int(np.count_nonzero(abs(pooled-lo) < 1e-8)),
                active_upper_cells=int(np.count_nonzero(abs(pooled-hi) < 1e-8)),
                maximum_cumulative_offset_m=float(cumulative.max()),
                maximum_cumulative_offset_edge_residual_m=float(np.max(abs(offset_residual))),
                original_targets_outside_closed_bounds=int(np.count_nonzero((target < lo) | (target > hi))))
            report["cases"].append(row)
            checkpoint("compared_"+name)
            assert value_error <= 2e-4, ("pooling differs from independent optimum", name, row)
            assert objective_error <= objective_tolerance, ("pooling objective differs", name, row)
            if expected is not None:
                np.testing.assert_allclose(pooled, expected, rtol=0., atol=1e-12)
                row["explicit_expected_m"] = list(expected)
            rounded = pooled.astype(np.float32)
            repaired = _select_witness(rounded, lo, hi, receiver, order, drops)
            row["float32_checks"] = audit(repaired, lo, hi, receiver, drops, fixed, known, 0.)
            assert np.all(repaired >= rawlo) and np.all(repaired <= rawhi)
            row["rounding_maximum_error_m"] = float(np.max(abs(rounded.astype(float)-pooled)))
            row["repair_maximum_adjustment_m"] = float(np.max(abs(repaired.astype(float)-rounded)))
            row["repair_changed_cells"] = int(np.count_nonzero(repaired != rounded))
            row["passed"] = True
            checkpoint("verified_"+name)
            return pooled, repaired, row

        # Positive physical drops are restored after a transformed isotonic
        # counterexample: targets (10,0), bounds [0,1]/[0,10] have optimum (1,1).
        receiver = np.array([-1, 0], np.int32)
        drops = np.array([0., .25])
        verify("upper_bound_original_sum_counterexample", np.array([10., .25], np.float32),
            np.array([0., .25], np.float32), np.array([1., 10.25], np.float32), receiver, drops,
            np.array([0., .25], np.float32), np.zeros(2, bool), expected=[1., 1.25])
        verify("lower_bound_original_sum_counterexample", np.array([0., -9.75], np.float32),
            np.array([-10., -.75], np.float32), np.array([0., .25], np.float32), receiver, drops,
            np.array([-1., -.75], np.float32), np.zeros(2, bool), expected=[-1., -.75])

        # Forty fixed arithmetic cases, not an adaptive or random search.
        for case in range(40):
            count = 6+case % 9
            receiver = np.full(count, -1, np.int32)
            kind = case % 3
            for i in range(1, count):
                if kind == 0:
                    receiver[i] = i-1
                elif kind == 1:
                    receiver[i] = (i-1)//2
                elif i % 5:
                    start = (i//5)*5
                    receiver[i] = start+(i-start-1)//2
            ids = np.arange(count)
            drops = .125*(1+(ids+case) % 5)
            drops[receiver < 0] = 0.
            known = np.empty(count, np.float32)
            for i in range(count):
                known[i] = 20.+.5*(i//5) if receiver[i] < 0 else known[receiver[i]]+2*drops[i]+.5+.125*(i % 3)
            fixed = receiver < 0
            interior = [i for i in range(count) if receiver[i] >= 0 and np.any(receiver == i)]
            if interior:
                fixed[interior[case % len(interior)]] = True
            lo = (known-.25*(1+(ids*3+case) % 9)).astype(np.float32)
            hi = (known+.25*(1+(ids*5+case*2) % 11)).astype(np.float32)
            lo[fixed] = hi[fixed] = known[fixed]
            desired = (known+.5*((ids*11+case*7) % 31-15)).astype(np.float32)
            desired[fixed] = known[fixed]
            verify("tiny_%02d_%s" % (case, ("chain", "branch", "multi_root")[kind]), desired,
                   lo, hi, receiver, drops.astype(float), known, fixed)

        # Identical physical grid/request to diagnose_selection.py; unchanged
        # historical project_requested chooses the sole forest and intervals.
        n = 33
        y, x = np.mgrid[:n, :n]
        base = (100.+.02*(n-1-y)+.01*(n-1-x)).astype(np.float32)
        fixed = np.ones(base.shape, bool)
        fixed[1:-1, 1:-1] = False
        ports = np.zeros_like(fixed)
        ports[-1, :] = True
        ports[:, -1] = True
        wish = (base.astype(float)+2.*np.sin(2.*np.pi*x/16.)*np.sin(2.*np.pi*y/16.)).astype(np.float32)
        wish[fixed] = base[fixed]
        geometry = {k: np.full(base.shape, v) for k, v in dict(gyy=.05, gxy=0., gyx=0., gxx=.05).items()}
        historical, lo, hi, receiver, drops, meta = project_requested(base, wish, fixed, ports, geometry,
            down_m=4., up_m=4., minimum_grade=.005)
        pooled, repaired, row = verify("physical_grid_33", wish.ravel(), lo.ravel(), hi.ravel(), receiver, drops,
            historical.ravel(), fixed.ravel(), closed=True)
        ids = np.flatnonzero(receiver >= 0)
        sy, sx = np.divmod(ids, n)
        ty, tx = np.divmod(receiver[ids], n)
        lengths = np.hypot((ty-sy)*50., (tx-sx)*50.)
        fall = base.ravel()[ids].astype(float)-base.ravel()[receiver[ids]]
        expected_drop = np.where(fall > 0., np.minimum(.005*lengths, .5*fall), .005*lengths)
        np.testing.assert_allclose(drops[ids], expected_drop, rtol=1e-14, atol=1e-14)
        assert np.array_equal(repaired.reshape(base.shape)[fixed], base[fixed])
        assert np.all(abs(repaired.astype(float)-base.ravel()) <= 4.)
        row["physical_raw_oracle_reached_cells"] = raw_oracle(repaired.reshape(base.shape), ports)
        row["historical_raw_oracle_reached_cells"] = raw_oracle(historical, ports)
        row["projection_metadata"] = meta
        def grid_stats(field):
            z = field.reshape(base.shape).astype(float)
            mask = ~fixed
            delta = z[mask]-base[mask]
            error = z[mask]-wish[mask]
            gy, gx = np.gradient(z, 50., 50.)
            slope = np.degrees(np.arctan(np.hypot(gy, gx)))[mask]
            return dict(mean_bias_m=float(error.mean()), demeaned_variance_m2=float(delta.var()),
                        rmse_m=float(np.sqrt(np.mean(error**2))), slope_p50_deg=float(np.median(slope)),
                        slope_p90_deg=float(np.percentile(slope, 90)))
        row["grid_statistics"] = {name: grid_stats(z) for name, z in
            (("historical", historical), ("pooling_float64", pooled), ("pooling_float32_feasible", repaired))}
        assert len(report["cases"]) == 43 and all(row["passed"] for row in report["cases"])
        report["small_checks_passed"] = True
        checkpoint("all_small_oracles_passed")

        # One abstract binary forest scale census. There is no physical raster,
        # no QP, no terrain artifact, and no repeat or alternate scale design.
        count = 262144
        ids = np.arange(count)
        receiver = ((ids-1)//2).astype(np.int32)
        receiver[0] = -1
        drops = .125+.03125*(ids % 4)
        drops[0] = 0.
        known = np.empty(count, np.float32)
        known[0] = 0.
        for i in range(1, count):
            known[i] = known[receiver[i]]+2*drops[i]+.125
        fixed = np.zeros(count, bool)
        fixed[::16384] = True
        lo, hi = known-2., known+2.
        lo[fixed] = hi[fixed] = known[fixed]
        desired = (known.astype(float)+3.*np.sin(ids*.015625)).astype(np.float32)
        desired[fixed] = known[fixed]
        order = np.argsort(-known.astype(float), kind="stable")
        lo, hi = _close_witness_intervals(lo, hi, receiver, order, drops)
        audit_offset = np.zeros(count, float)
        for node in order[::-1]:
            if receiver[node] >= 0:
                audit_offset[node] = audit_offset[receiver[node]]+drops[node]
        checkpoint("scale_inputs_prepared")
        scale_started = time.perf_counter()
        pooled, merges = prototype._least_squares_forest(desired, lo, hi, receiver, order, drops)
        pooling_seconds = time.perf_counter()-scale_started
        continuous_checks = audit(pooled, lo, hi, receiver, drops, fixed, known, 1e-9)
        rounded = pooled.astype(np.float32)
        repaired = _select_witness(rounded, lo, hi, receiver, order, drops)
        final_checks = audit(repaired, lo, hi, receiver, drops, fixed, known, 0.)
        # Named allocation census from the inspected prototype, not an RSS or
        # complete peak bound. NumPy temporaries and native runtime are separate.
        prototype_arrays = {name: 8*count for name in ("offset", "sums", "lo", "hi", "value")}
        prototype_arrays.update({name: 4*count for name in ("count", "representative", "frontier", "left", "right", "rank")})
        prototype_arrays["heap_spine_stack"] = 64*4
        caller_arrays = {name: array.nbytes for name, array in
            (("ids", ids), ("receiver", receiver), ("drops", drops), ("known_feasible", known),
             ("fixed", fixed), ("lower", lo), ("upper", hi), ("desired", desired), ("order", order),
             ("independent_cumulative_offset", audit_offset),
             ("pooled_result", pooled), ("rounded_result", rounded), ("repaired_result", repaired))}
        report["scale"] = dict(cells=count, design="one abstract balanced binary forest", sparse_qp_run=False,
            pooling_seconds=pooling_seconds, total_post_preparation_seconds=time.perf_counter()-scale_started,
            merges=int(merges), continuous_checks=continuous_checks, float32_checks=final_checks,
            named_prototype_workspace_bytes=prototype_arrays, named_prototype_workspace_total_bytes=sum(prototype_arrays.values()),
            returned_float64_result_bytes=8*count, named_caller_array_bytes=caller_arrays,
            named_prototype_plus_return_coexisting_bytes=72*count+256,
            maximum_cumulative_offset_m=float(audit_offset.max()),
            maximum_cumulative_offset_edge_residual_m=float(np.max(abs(audit_offset[1:]-audit_offset[receiver[1:]]-drops[1:]))),
            named_caller_array_total_bytes=sum(caller_arrays.values()), linear_named_workspace_bytes_per_node=64,
            complete_memory_bound=False, measured_rss=False, jit_warmed_by_small_checks=True,
            rounding_maximum_error_m=float(np.max(abs(rounded.astype(float)-pooled))),
            repair_maximum_adjustment_m=float(np.max(abs(repaired.astype(float)-rounded))))
        report.update(passed=True, hypothesis_failures=[], no_large_sparse_solver=True,
            source_sha256={str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest() for path in
                (Path(__file__).resolve(), D/"pooling_prototype.py", root/"ChatGPT/world_model/drainage_contracts.py")},
            limitations=["Small oracle agreement is numerical evidence, not a proof for every forest.",
                "The single scale case is abstract and does not measure complete real-frame performance or memory.",
                "Float32 correction preserves feasibility; no exact float32 optimum is claimed.",
                "Morphology and scientific acceptance remain separate from least-squares fitting."])
        checkpoint("complete")
    except BaseException as exc:
        report.update(passed=False, elapsed_worker_seconds=time.perf_counter()-started,
                      exception_type=type(exc).__name__, exception=str(exc),
                      hypothesis_failures=[dict(stage=report["stage"], case=report.get("current_case"), error=str(exc))])
        write_json(out/"VERIFY.json", report)
        write_json(out/"FAILURE.json", dict(passed=False, stage=report["stage"], case=report.get("current_case"),
            exception_type=type(exc).__name__, exception=str(exc), elapsed_worker_seconds=report["elapsed_worker_seconds"]))
        (out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf-8")
        raise


if __name__ == "__main__":
    main()
