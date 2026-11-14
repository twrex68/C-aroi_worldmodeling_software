"""One fixed-forest quadratic oracle, then measured float32 feasibility repair.

Uses exactly the 33x33 grid/request from diagnose_selection.py. There is one
project_requested call and one Clarabel solve, no parameter search. The QP is
an independent small analytical oracle, not a proposed scalable terrain solver.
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
    started = time.perf_counter()
    report = dict(schema="fixed-forest-quadratic-oracle-v1", passed=False, stage="setup",
                  real_terrain_generated=False, saved_terrain=False, new_layouts=0,
                  scientific_acceptance=False, grid_designs=1, production_change=False)
    try:
        work.mkdir()
        os.environ["NUMBA_CACHE_DIR"] = str(work / "n")
        for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
            os.environ[name] = "1"
        sys.path[:0] = [str(root / "ChatGPT"), str(root / "v3_new_world/modeling/scripts")]
        import numpy as np
        import clarabel
        import scipy
        from scipy import sparse
        from world_model.drainage_contracts import project_requested, _select_witness
        from world_model.tests.test_witness_construction import raw_oracle

        def checkpoint(stage):
            report["stage"] = stage
            report["elapsed_worker_seconds"] = time.perf_counter() - started
            write_json(out / "DIAGNOSIS.json", report)

        def finite_number(value):
            return float(value) if value is not None and np.isfinite(value) else None

        # Kept identical to the grid design in diagnose_selection.py.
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
        assert raw_oracle(base, ports) == base.size
        historical, lo, hi, receiver, drops, meta = project_requested(base, wish, fixed, ports, geometry,
            down_m=down_m, up_m=up_m, minimum_grade=grade)
        count = base.size
        edge_ids = np.flatnonzero(receiver >= 0)
        parents = receiver[edge_ids]
        order = np.argsort(-historical.ravel().astype(float), kind="stable")
        historical_again = _select_witness(wish.ravel(), lo.ravel(), hi.ravel(), receiver, order, drops)
        np.testing.assert_array_equal(historical_again.reshape(base.shape), historical)
        sy, sx = np.divmod(edge_ids, n)
        ty, tx = np.divmod(parents, n)
        assert np.all(np.maximum(abs(sy - ty), abs(sx - tx)) == 1)
        lengths = np.hypot((ty - sy) * spacing_m, (tx - sx) * spacing_m)
        origin_fall = base.ravel()[edge_ids].astype(float) - base.ravel()[parents]
        physical_drop = np.where(origin_fall > 0.0,
            np.minimum(grade * lengths, 0.5 * origin_fall), grade * lengths)
        np.testing.assert_allclose(drops[edge_ids], physical_drop, rtol=1e-14, atol=1e-14)

        def identity(array):
            return dict(shape=list(array.shape), dtype=str(array.dtype),
                        sha256=hashlib.sha256(array.tobytes(order="C")).hexdigest())

        report.update(fixture=dict(shape=[n, n], cells=int(count), spacing_m=spacing_m,
            origin_formula="100 + .02*(32-y) + .01*(32-x), float32",
            original_request_formula="origin + 2*sin(2*pi*x/16)*sin(2*pi*y/16), float32; fixed cells exact",
            fixed_boundary=True, ports="entire east column and south row", down_m=down_m,
            up_m=up_m, minimum_grade=grade, bound_violation_cells=0),
            projector_calls=1, same_original_request=True, same_forest=True,
            same_closed_intervals=True, same_physical_drops=True,
            historical_reselection_bit_exact=True, projection_metadata=meta,
            identities={name: identity(array) for name, array in
                (("origin", base), ("request", wish), ("fixed", fixed), ("ports", ports),
                 ("lower", lo), ("upper", hi), ("receiver", receiver), ("drops", drops))})
        checkpoint("historical_forest_verified")

        # Solve in float64 displacement variables u = z - request. Then
        # .5*u'*(2I)*u is exactly sum((z-request)**2), without cancellation
        # between large absolute heights in the objective. A*u+s=b uses
        # equalities for singleton intervals and nonnegative remaining slack.
        request64 = wish.ravel().astype(np.float64)
        lower64, upper64 = lo.ravel().astype(np.float64), hi.ravel().astype(np.float64)
        singleton = np.flatnonzero(lower64 == upper64)
        free = np.flatnonzero(lower64 < upper64)
        neq, nfree, nedge = len(singleton), len(free), len(edge_ids)
        eq_matrix = sparse.coo_matrix((np.ones(neq), (np.arange(neq), singleton)), shape=(neq, count)).tocsc()
        lower_matrix = sparse.coo_matrix((-np.ones(nfree), (np.arange(nfree), free)), shape=(nfree, count)).tocsc()
        upper_matrix = -lower_matrix
        edge_matrix = sparse.coo_matrix((np.tile([1.0, -1.0], nedge),
            (np.repeat(np.arange(nedge), 2), np.column_stack((parents, edge_ids)).ravel())),
            shape=(nedge, count)).tocsc()
        A = sparse.vstack((eq_matrix, lower_matrix, upper_matrix, edge_matrix), format="csc")
        b = np.concatenate((lower64[singleton] - request64[singleton],
                            request64[free] - lower64[free], upper64[free] - request64[free],
                            request64[edge_ids] - request64[parents] - drops[edge_ids]))
        P = sparse.eye(count, dtype=np.float64, format="csc") * 2.0
        q = np.zeros(count, np.float64)
        cones = [clarabel.ZeroConeT(neq), clarabel.NonnegativeConeT(2 * nfree + nedge)]
        settings = clarabel.DefaultSettings()
        settings.verbose = False
        settings.max_threads = 1
        settings.direct_solve_method = "qdldl"
        settings.max_iter = 200
        settings.time_limit = 20.0
        settings.tol_feas = 1e-10
        settings.tol_gap_abs = 1e-10
        settings.tol_gap_rel = 1e-10
        report["solver"] = dict(name="Clarabel", version=clarabel.__version__, scipy_version=scipy.__version__,
            objective="unweighted sum((z-original_float32_request)**2)", variables="float64 displacement from request",
            variables_count=int(count), equality_rows=neq, inequality_rows=2 * nfree + nedge,
            matrix_nonzeros=int(A.nnz), hessian_nonzeros=int(P.nnz), calls=1,
            maximum_iterations=200, time_limit_seconds=20.0, max_threads=1, direct_solve_method="qdldl",
            tol_feas=1e-10, tol_gap_abs=1e-10, tol_gap_rel=1e-10,
            independent_height_audit_tolerance_m=1e-7)
        checkpoint("quadratic_oracle_prepared")
        solver = clarabel.DefaultSolver(P, q, A, b, cones, settings)
        solution = solver.solve()
        report["solver"].update(status=str(solution.status), iterations=int(solution.iterations),
            solve_time_seconds=finite_number(solution.solve_time),
            reported_primal_objective_m2=finite_number(solution.obj_val),
            reported_dual_objective_m2=finite_number(solution.obj_val_dual),
            reported_primal_residual=finite_number(solution.r_prim),
            reported_dual_residual=finite_number(solution.r_dual))
        checkpoint("quadratic_oracle_returned")
        assert str(solution.status) == "Solved", ("Quadratic oracle did not solve", str(solution.status))
        displacement = np.asarray(solution.x, dtype=np.float64)
        slack = np.asarray(solution.s, dtype=np.float64)
        dual = np.asarray(solution.z, dtype=np.float64)
        assert np.isfinite(displacement).all() and np.isfinite(slack).all() and np.isfinite(dual).all()
        optimum64 = (request64 + displacement).reshape(base.shape)
        independent_objective = float(np.dot(displacement, displacement))
        actual_slack = b - A @ displacement
        report["solver"].update(independent_objective_m2=independent_objective,
            independent_primal_equation_residual_inf=float(np.max(abs(A @ displacement + slack - b))),
            independent_equality_residual_inf=float(np.max(abs(actual_slack[:neq]))),
            independent_inequality_violation_inf=float(max(0.0, -np.min(actual_slack[neq:]))),
            independent_dual_equation_residual_inf=float(np.max(abs(2.0 * displacement + A.T @ dual))),
            minimum_inequality_dual=float(np.min(dual[neq:])),
            maximum_inequality_complementarity=float(np.max(abs(slack[neq:] * dual[neq:]))))

        def violations(field):
            z = field.astype(float)
            f = z.ravel()
            fall = f[edge_ids] - f[parents]
            return dict(maximum_closed_lower_violation_m=float(max(0.0, np.max(lo - z))),
                maximum_closed_upper_violation_m=float(max(0.0, np.max(z - hi))),
                maximum_raw_lower_violation_m=float(max(0.0, np.max(raw_lower - z))),
                maximum_raw_upper_violation_m=float(max(0.0, np.max(z - raw_upper))),
                maximum_fixed_error_m=float(np.max(abs(z[fixed] - base[fixed]))),
                maximum_witness_drop_deficit_m=float(max(0.0, np.max(drops[edge_ids] - fall))),
                negative_or_zero_witness_edges=int(np.count_nonzero(fall <= 0.0)),
                closed_bound_violating_cells=int(np.count_nonzero((z < lo) | (z > hi))),
                witness_drop_violating_edges=int(np.count_nonzero(fall < drops[edge_ids])))

        float64_violations = violations(optimum64)
        report["float64_oracle_checks"] = float64_violations
        checkpoint("quadratic_oracle_audited")
        assert all(value <= 1e-7 for key, value in float64_violations.items() if key.startswith("maximum_"))
        float64_reached = raw_oracle(optimum64, ports)
        assert float64_reached == count
        report["float64_oracle_checks"]["raw_oracle_reached_cells"] = float64_reached
        historical_error = historical.ravel().astype(float) - request64
        historical_objective = float(np.dot(historical_error, historical_error))
        assert independent_objective <= historical_objective + 1e-7 * max(1.0, historical_objective)

        # Convert once, then use the historical selector only to recover exact
        # representable feasibility in the unchanged closed intervals/forest.
        rounded = optimum64.astype(np.float32)
        repaired = _select_witness(rounded.ravel(), lo.ravel(), hi.ravel(), receiver, order, drops).reshape(base.shape)
        checks = {}
        for name, field in (("historical", historical), ("quadratic_float32_feasible", repaired)):
            check = violations(field)
            assert all(value == 0 for value in check.values()), (name, check)
            reached = ports.ravel().copy()
            for node in np.argsort(field.ravel(), kind="stable"):
                if receiver[node] >= 0:
                    reached[node] = reached[receiver[node]]
            assert reached.all()
            check.update(fixed_controls_exact=True, all_raw_bounds_exact=True, all_closed_bounds_exact=True,
                all_witness_drops_exact=True, independent_physical_drop_check=True, physical_metric_units="metres",
                witness_reached_cells=int(reached.sum()), raw_oracle_reached_cells=raw_oracle(field, ports),
                universal_0_005_grade_claim=False)
            checks[name] = check
        rounding_delta = rounded.astype(float) - optimum64
        repair_delta = repaired.astype(float) - rounded.astype(float)
        total_delta = repaired.astype(float) - optimum64
        report["representability"] = dict(rounded_before_repair_violations=violations(rounded),
            rounded_maximum_absolute_error_m=float(np.max(abs(rounding_delta))),
            rounded_rms_error_m=float(np.sqrt(np.mean(rounding_delta ** 2))),
            repair_changed_cells=int(np.count_nonzero(repair_delta)),
            repair_maximum_absolute_adjustment_m=float(np.max(abs(repair_delta))),
            repair_mean_adjustment_m=float(repair_delta.mean()),
            repair_rms_adjustment_m=float(np.sqrt(np.mean(repair_delta ** 2))),
            total_maximum_absolute_departure_from_float64_m=float(np.max(abs(total_delta))),
            total_rms_departure_from_float64_m=float(np.sqrt(np.mean(total_delta ** 2))),
            exact_feasibility_checks=checks, rounding_repairs_are_separate_from_solver_objective=True)

        editable = ~fixed
        def statistics(field):
            z = field.astype(float)
            perturbation = z[editable] - base[editable].astype(float)
            residual = z[editable] - wish[editable].astype(float)
            all_residual = z - wish.astype(float)
            dy, dx = np.gradient(z, spacing_m, spacing_m)
            slope = np.degrees(np.arctan(np.hypot(dy, dx)))[editable]
            return dict(cells=int(editable.sum()), height_mean_m=float(z[editable].mean()),
                height_variance_m2=float(z[editable].var()), mean_bias_from_request_m=float(residual.mean()),
                mean_shift_from_origin_m=float(perturbation.mean()), demeaned_perturbation_variance_m2=float(perturbation.var()),
                demeaned_perturbation_rms_m=float(perturbation.std()),
                demeaned_error_from_request_rms_m=float(residual.std()),
                request_rmse_m=float(np.sqrt(np.mean(residual ** 2))),
                request_squared_error_all_cells_m2=float(np.sum(all_residual ** 2)),
                maximum_error_from_request_m=float(np.max(abs(residual))),
                slope_p50_deg=float(np.median(slope)), slope_p90_deg=float(np.percentile(slope, 90)),
                slope_mean_deg=float(slope.mean()))

        stats = {name: statistics(field) for name, field in (("origin", base), ("original_request", wish),
                 ("historical", historical), ("quadratic_float64", optimum64), ("quadratic_float32_feasible", repaired))}
        report.update(passed=True, statistics=stats,
            comparison=dict(historical_squared_error_m2=historical_objective,
                quadratic_float64_squared_error_m2=independent_objective,
                quadratic_float32_squared_error_m2=stats["quadratic_float32_feasible"]["request_squared_error_all_cells_m2"],
                historical_minus_quadratic_float32_rmse_m=stats["historical"]["request_rmse_m"] - stats["quadratic_float32_feasible"]["request_rmse_m"],
                quadratic_minus_historical_slope_p50_deg=stats["quadratic_float32_feasible"]["slope_p50_deg"] - stats["historical"]["slope_p50_deg"],
                quadratic_minus_historical_demeaned_variance_m2=stats["quadratic_float32_feasible"]["demeaned_perturbation_variance_m2"] - stats["historical"]["demeaned_perturbation_variance_m2"]),
            source_sha256={str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest() for path in
                (Path(__file__).resolve(), root / "ChatGPT/world_model/drainage_contracts.py",
                 root / "ChatGPT/world_model/evidence/ib14/diagnose_selection.py")},
            retained_arrays=False, scalable_solver_claim=False,
            limitations=["The optimum is for one unchanged forest and closed error-bracket intervals, not all possible drainage forests.",
                "The float64 solve has explicitly measured numerical residuals; exact float32 feasibility is established separately.",
                "Lower squared error, lower bias, or larger slope/variance does not establish morphology or fine-detail acceptance.",
                "No real-frame constructor, production integration, scalable solver, new terrain, or layout is authorized by this oracle."])
        checkpoint("complete")
    except BaseException as exc:
        report.update(passed=False, elapsed_worker_seconds=time.perf_counter() - started,
                      exception_type=type(exc).__name__, exception=str(exc))
        write_json(out / "DIAGNOSIS.json", report)
        write_json(out / "FAILURE.json", dict(passed=False, stage=report["stage"],
            exception_type=type(exc).__name__, exception=str(exc), elapsed_worker_seconds=report["elapsed_worker_seconds"]))
        (out / "FAILURE.txt").write_text(traceback.format_exc(), encoding="utf-8")
        raise


if __name__ == "__main__":
    main()
