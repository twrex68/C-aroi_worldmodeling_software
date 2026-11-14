"""Bounded coordinate-symmetry diagnosis; exactly 32 small projector calls.

Reuse the unchanged requested projector and the two frozen fixture designs.
Save original and transformed primitives for a separately written readback.
No terrain producer, real field, optimization sweep, rendering or repair.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import time
import traceback


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser()
    for name in ("root", "work", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    work, out = args.work.resolve(), args.out.resolve()
    assert work != out and not work.exists() and not out.exists()
    work.relative_to(root); out.relative_to(root)
    out.mkdir(); work.mkdir()
    started = time.perf_counter()
    report = dict(schema="analytical-path-symmetry-v1", passed=False,
        real_terrain_generated=False, production_code_changed=False, layouts=0,
        scientific_acceptance=False, optimality_claim=False, fixture_designs=2,
        projector_calls=0, raw_certificate_calls=0, fixtures=[], transforms=[],
        cases=[], avoidability_witnesses=[],
        comparison_support="All fixture cells, equal weight; fixed controls included and exact.",
        transform_definition="T(a)=fliplr(rot90(a,k)) when reflect, otherwise rot90(a,k). id_map[new_y,new_x] is the original flat cell ID.",
        physical_drop_rule="At the original child: min(0.005*physical_length, half the positive origin fall), or 0.005*physical_length if the origin fall is nonpositive.",
        limitations=["These two predetermined small analytical fixtures do not qualify real morphology or full LP production.",
            "A least-level certificate and its arbitrarily selected parent forest are separate objects.",
            "Coordinate symmetry comparisons are not the rejected reversed height-selection traversal.",
            "Feasible lower SSE with no worse maximum error proves only avoidability for that saved pair, not global or float32 optimality."])
    arrays = {}
    try:
        os.environ["NUMBA_CACHE_DIR"] = str(work / "numba")
        for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
            os.environ[name] = "1"
        sys.path[:0] = [str(root / "ChatGPT"), str(root / "v3_new_world/modeling/scripts")]
        import numpy as np
        from world_model.drainage_contracts import project_requested, _interval_flood
        from world_model.tests.test_requested_construction import fixture as transverse_fixture

        source_paths = [Path(__file__).resolve(),
            root / "ChatGPT/world_model/drainage_contracts.py",
            root / "ChatGPT/world_model/contracts.py",
            root / "ChatGPT/world_model/tests/test_requested_construction.py",
            root / "ChatGPT/world_model/tests/test_witness_construction.py",
            root / "ChatGPT/world_model/evidence/ib14/diagnose_fixture.py",
            root / "v3_new_world/modeling/scripts/cearoi_erosion_v4.py",
            Path(__file__).with_name("RUNBOOK.md")]
        report["source_sha256"] = {p.relative_to(root).as_posix(): sha(p) for p in source_paths}
        names = ("gyy", "gxy", "gyx", "gxx")
        directions = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]

        def put(prefix, fields):
            keys = {}
            for name, value in fields.items():
                key = prefix + "_" + name
                assert key not in arrays
                arrays[key] = np.array(value, copy=True)
                keys[name] = key
            return keys

        def transformed(array, k, reflect):
            value = np.rot90(array, k)
            return np.ascontiguousarray(np.fliplr(value) if reflect else value)

        def restore(array, id_map):
            result = np.empty(array.size, dtype=array.dtype)
            result[id_map.ravel()] = array.ravel()
            return result.reshape(id_map.shape)

        def restore_forest(receiver, id_map):
            index = id_map.ravel(); local = receiver.ravel(); result = np.full(index.size, -1, np.int32)
            edge = local >= 0
            result[index[edge]] = index[local[edge]]
            return result.reshape(id_map.shape)

        def edge_length(geometry, child, dy, dx):
            # Km-first sqrt matches the documented metric primitive while this
            # independent expression does not call the producer's edge helper.
            north = dy * geometry["gyy"].ravel()[child] + dx * geometry["gyx"].ravel()[child]
            east = dy * geometry["gxy"].ravel()[child] + dx * geometry["gxx"].ravel()[child]
            return math.sqrt(float(north * north + east * east)) * 1000.0

        def physical_drop(base, geometry, child, parent, grade):
            w = base.shape[1]; y, x = divmod(child, w); py, px = divmod(parent, w)
            length = edge_length(geometry, child, py-y, px-x)
            fall = float(base.ravel()[child]) - float(base.ravel()[parent])
            return min(grade * length, 0.5 * fall) if fall > 0 else grade * length

        def independently_rounded(base, fixed, down, up):
            raw_lo = base.astype(float) - down; raw_hi = base.astype(float) + up
            raw_lo[fixed] = raw_hi[fixed] = base[fixed]
            lo, hi = raw_lo.astype(np.float32), raw_hi.astype(np.float32)
            below = lo.astype(float) < raw_lo; above = hi.astype(float) > raw_hi
            lo[below] = np.nextafter(lo[below], np.float32(np.inf))
            hi[above] = np.nextafter(hi[above], np.float32(-np.inf))
            assert np.all(lo <= hi)
            return raw_lo, raw_hi, lo, hi

        def validate(field, lower, upper, receiver, drops, fixture):
            base, fixed, ports, geometry, down, up, grade = fixture
            assert field.dtype == lower.dtype == upper.dtype == np.float32
            assert all(v.shape == base.shape for v in (field, lower, upper, receiver, drops))
            assert all(np.isfinite(v).all() for v in (field, lower, upper, drops))
            assert np.array_equal(field[fixed], base[fixed])
            assert np.array_equal(lower[fixed], base[fixed]) and np.array_equal(upper[fixed], base[fixed])
            assert np.all(field.astype(float) >= base.astype(float)-down)
            assert np.all(field.astype(float) <= base.astype(float)+up)
            assert np.all(lower.astype(float) >= base.astype(float)-down)
            assert np.all(upper.astype(float) <= base.astype(float)+up)
            assert np.all(lower <= field) and np.all(field <= upper)
            r, d, z = receiver.ravel(), drops.ravel(), field.ravel()
            assert np.all((r >= -1) & (r < base.size))
            assert np.array_equal(r < 0, ports.ravel()) and np.all(d[ports.ravel()] == 0)
            histogram = {str(direction): 0 for direction in directions}
            minimum_margin = math.inf
            for child in np.flatnonzero(r >= 0):
                parent = int(r[child]); y, x = divmod(int(child), base.shape[1]); py, px = divmod(parent, base.shape[1])
                assert max(abs(py-y), abs(px-x)) == 1
                required = physical_drop(base, geometry, int(child), parent, grade)
                assert required > 0 and d[child] > 0
                assert math.isclose(float(d[child]), required, rel_tol=1e-14, abs_tol=1e-14)
                fall = float(z[child])-float(z[parent])
                assert fall >= d[child] and fall >= required
                minimum_margin = min(minimum_margin, fall-required)
                histogram[str((py-y, px-x))] += 1
            reached = ports.ravel().copy()
            for child in np.argsort(z, kind="stable"):
                if r[child] >= 0:
                    reached[child] = reached[r[child]]
            assert reached.all()
            return dict(cells=base.size, edges=int(np.count_nonzero(r >= 0)), reached_cells=int(reached.sum()),
                fixed_cells=int(fixed.sum()), minimum_drop_margin_m=minimum_margin, direction_counts=histogram)

        def transformed_geometry(geometry, original_y, original_x, k, reflect):
            yy = transformed(original_y, k, reflect); xx = transformed(original_x, k, reflect)
            jacobian = np.array([[yy[1,0]-yy[0,0], yy[0,1]-yy[0,0]],
                                 [xx[1,0]-xx[0,0], xx[0,1]-xx[0,0]]], np.int32)
            offset = np.array([yy[0,0], xx[0,0]], np.int32)
            ny, nx = np.indices(yy.shape)
            assert np.array_equal(yy, offset[0]+jacobian[0,0]*ny+jacobian[0,1]*nx)
            assert np.array_equal(xx, offset[1]+jacobian[1,0]*ny+jacobian[1,1]*nx)
            assert abs(round(float(np.linalg.det(jacobian)))) == 1
            original = {name: transformed(geometry[name], k, reflect) for name in names}
            changed = dict(gyy=original["gyy"]*jacobian[0,0]+original["gyx"]*jacobian[1,0],
                gxy=original["gxy"]*jacobian[0,0]+original["gxx"]*jacobian[1,0],
                gyx=original["gyy"]*jacobian[0,1]+original["gyx"]*jacobian[1,1],
                gxx=original["gxy"]*jacobian[0,1]+original["gxx"]*jacobian[1,1])
            return changed, jacobian, offset

        def enumerate_parents(level, receiver, lower, upper, fixture, prefix):
            base, fixed, ports, geometry, down, up, grade = fixture
            h, w = base.shape; offsets = [0]; ids = []; drops = []; extensions = []
            minimum = np.full(base.size, np.inf, np.float32)
            for child in range(base.size):
                if ports.ravel()[child]:
                    minimum[child] = lower.ravel()[child]; offsets.append(len(ids)); continue
                y, x = divmod(child, w)
                for dy, dx in directions:
                    py, px = y+dy, x+dx
                    if not (0 <= py < h and 0 <= px < w):
                        continue
                    parent = py*w+px; drop = physical_drop(base, geometry, child, parent, grade)
                    exact = float(level.ravel()[parent])+drop; rounded = np.float32(exact)
                    if float(rounded) < exact:
                        rounded = np.nextafter(rounded, np.float32(np.inf))
                    if rounded <= level.ravel()[parent]:
                        rounded = np.nextafter(level.ravel()[parent], np.float32(np.inf))
                    extension = max(lower.ravel()[child], rounded)
                    if extension <= upper.ravel()[child]:
                        minimum[child] = min(minimum[child], extension)
                        if extension == level.ravel()[child]:
                            ids.append(parent); drops.append(drop); extensions.append(extension)
                offsets.append(len(ids))
                assert int(receiver.ravel()[child]) in ids[offsets[-2]:offsets[-1]]
                assert minimum[child] == level.ravel()[child]
            offsets = np.asarray(offsets, np.int32); counts = np.diff(offsets).reshape(base.shape)
            assert np.all(counts[~ports] >= 1) and np.all(counts[ports] == 0)
            keys = put(prefix, dict(parent_offsets=offsets, parent_ids=np.asarray(ids, np.int32),
                parent_drop=np.asarray(drops, float), parent_extension=np.asarray(extensions, np.float32),
                parent_count=counts, minimum_extension=minimum.reshape(base.shape)))
            return {name+"_key": key for name, key in keys.items()} | dict(
                cells_with_multiple_equal_level_parents=int(np.count_nonzero(counts > 1)),
                equal_level_parent_choices=len(ids), alternative_parent_choices=int(np.maximum(counts-1, 0).sum()),
                all_minimum_extensions_equal_certificate=True,
                scope="Original orientation raw-interval least-level certificate; all valid D8 parents independently enumerated.")

        base9, wish9, fixed9, ports9, geom9 = transverse_fixture()
        y33, x33 = np.mgrid[:33, :33]
        base33 = (100.0+0.02*(32-y33)+0.01*(32-x33)+2.0*np.sin(2.0*np.pi*x33/32)).astype(np.float32)
        fixed33 = np.ones(base33.shape, bool); fixed33[1:-1,1:-1] = False
        ports33 = np.zeros_like(fixed33); ports33[-1,:] = True; ports33[:,-1] = True
        geom33 = {name: np.full(base33.shape, value, float) for name, value in
                  dict(gyy=.05, gxy=0., gyx=0., gxx=.05).items()}
        wish33 = base33.copy(); wish33[16,8] = np.float32(float(base33[16,8])+100.)
        designs = [("f9", base9, wish9, fixed9, ports9, geom9, 3., 0.),
                   ("f33", base33, wish33, fixed33, ports33, geom33, 4., 4.)]

        for fixture_key, base, wish, fixed, ports, geometry, down, up in designs:
            grade = .005; fixture = (base, fixed, ports, geometry, down, up, grade)
            raw_lower, raw_upper, lower, upper = independently_rounded(base, fixed, down, up)
            fixture_fields = put(fixture_key, dict(base=base, request=wish, fixed=fixed, ports=ports,
                raw_lower=raw_lower, raw_upper=raw_upper, rounded_lower=lower, rounded_upper=upper))
            fixture_row = dict(key=fixture_key, **{name+"_key": key for name, key in fixture_fields.items()},
                geometry_keys=put(fixture_key+"_geometry", geometry), shape=list(base.shape),
                down_m=down, up_m=up, grade=grade, request_fixed_controls_exact=True,
                design=("Unmodified 9x9 transverse-trough test fixture; no extra fixed interior anchor or outlet-height change."
                        if fixture_key == "f9" else "33x33 plane plus sine; exactly one +100 m float32 request outlier at (16,8)."))
            assert np.array_equal(wish[fixed], base[fixed])
            report["fixtures"].append(fixture_row)
            yy, xx = np.indices(base.shape); original_ids = np.arange(base.size, dtype=np.int32).reshape(base.shape)
            original_certificate = None; references = {}
            for k in range(4):
                for reflect in (False, True):
                    transform_key = fixture_key+"_r"+str(k)+"_f"+str(int(reflect))
                    id_map = transformed(original_ids, k, reflect)
                    new_geometry, jacobian, offset = transformed_geometry(geometry, yy, xx, k, reflect)
                    transformed_step_count = 0
                    for new_child in range(base.size):
                        y, x = divmod(new_child, base.shape[1]); child = int(id_map.ravel()[new_child])
                        for dy, dx in directions:
                            py, px = y+dy, x+dx
                            if not (0 <= py < base.shape[0] and 0 <= px < base.shape[1]):
                                continue
                            old_step = jacobian @ np.array([dy, dx], np.int32)
                            assert edge_length(new_geometry, new_child, dy, dx) == edge_length(geometry, child, *old_step)
                            transformed_step_count += 1
                    new_base = transformed(base, k, reflect); new_fixed = transformed(fixed, k, reflect)
                    new_ports = transformed(ports, k, reflect)
                    new_lower = transformed(lower, k, reflect); new_upper = transformed(upper, k, reflect)
                    certificate, cr, order, cd = _interval_flood(new_base.ravel(), new_lower.ravel(), new_upper.ravel(),
                        new_ports.ravel(), tuple(new_geometry[name].ravel() for name in names), *base.shape, grade)
                    report["raw_certificate_calls"] += 1
                    assert len(order) == base.size and np.array_equal(np.sort(order), np.arange(base.size))
                    certificate_fields = dict(level=restore(certificate, id_map), receiver=restore_forest(cr, id_map),
                        drop=restore(cd, id_map), order=id_map.ravel()[order])
                    validate(certificate_fields["level"], lower, upper, certificate_fields["receiver"], certificate_fields["drop"], fixture)
                    if original_certificate is None:
                        original_certificate = certificate_fields
                        fixture_row["certificate_parent_enumeration"] = enumerate_parents(
                            certificate_fields["level"], certificate_fields["receiver"], lower, upper, fixture, fixture_key+"_parents")
                    level_delta = certificate_fields["level"].astype(float)-original_certificate["level"]
                    transform_row = dict(key=transform_key, fixture=fixture_key, k=k, reflect=reflect,
                        id_map_key=put(transform_key, dict(id_map=id_map))["id_map"],
                        jacobian=jacobian.tolist(), offset=offset.tolist(),
                        geometry_keys=put(transform_key+"_geometry", new_geometry), all_metric_steps_checked=transformed_step_count,
                        certificate_keys=put(transform_key+"_certificate", certificate_fields),
                        certificate_transformed_keys=put(transform_key+"_certificate_transformed", dict(
                            level=certificate.reshape(base.shape), receiver=cr.reshape(base.shape), drop=cd.reshape(base.shape), order=order)),
                        certificate_level_difference_cells=int(np.count_nonzero(level_delta)),
                        maximum_certificate_level_difference_m=float(np.max(abs(level_delta))),
                        certificate_receiver_change_cells=int(np.count_nonzero(certificate_fields["receiver"] != original_certificate["receiver"])))
                    report["transforms"].append(transform_row)
                    for request_kind, request in (("null", base), ("incompatible", wish)):
                        case_id = fixture_key+"_"+request_kind+"_r"+str(k)+"_f"+str(int(reflect))
                        result, lo, hi, receiver, drops, metadata = project_requested(new_base,
                            transformed(request, k, reflect), new_fixed, new_ports, new_geometry,
                            down_m=down, up_m=up, minimum_grade=grade, selection="bounded_tree_l2")
                        report["projector_calls"] += 1
                        local = dict(height=result, lower=lo, upper=hi, receiver=receiver.reshape(base.shape), drop=drops.reshape(base.shape))
                        mapped = {name: restore(value, id_map) for name, value in local.items() if name != "receiver"}
                        mapped["receiver"] = restore_forest(receiver, id_map)
                        physical = validate(mapped["height"], mapped["lower"], mapped["upper"], mapped["receiver"], mapped["drop"], fixture)
                        if request_kind == "null":
                            assert np.array_equal(mapped["height"], base)
                        assert metadata["selection"] == "bounded_tree_l2"
                        assert metadata["exact_optimizer"] is False and metadata["selection_exact_float32_optimizer"] is False
                        residual = mapped["height"].astype(float)-request.astype(float)
                        displacement = mapped["height"].astype(float)-base.astype(float)
                        if request_kind not in references:
                            references[request_kind] = mapped
                        reference = references[request_kind]
                        height_delta = mapped["height"].astype(float)-reference["height"]
                        stats = dict(sse=float(np.sum(residual*residual)), mean_bias_m=float(residual.mean()),
                            maximum_request_error_m=float(np.max(abs(residual))),
                            mean_displacement_m=float(displacement.mean()),
                            height_difference_cells=int(np.count_nonzero(height_delta)),
                            maximum_height_difference_m=float(np.max(abs(height_delta))),
                            receiver_change_cells=int(np.count_nonzero(mapped["receiver"] != reference["receiver"])),
                            direction_counts=physical["direction_counts"])
                        assert stats["maximum_request_error_m"] == metadata["maximum_request_error_m"]
                        report["cases"].append(dict(id=case_id, fixture=fixture_key, request_kind=request_kind, k=k,
                            reflect=reflect, transform_key=transform_key, keys=put(case_id, mapped),
                            transformed_keys=put(case_id+"_transformed", local), stats=stats, physical=physical,
                            metadata=metadata, null_bit_exact=(request_kind == "null"),
                            statistics_reference_case=fixture_key+"_"+request_kind+"_r0_f0"))
                        with (out / "PROGRESS.jsonl").open("a", encoding="utf-8") as stream:
                            stream.write(json.dumps(dict(case=case_id, completed_calls=report["projector_calls"]))+"\n")
                        print(case_id, flush=True)

        assert report["projector_calls"] == len(report["cases"]) == 32
        assert report["raw_certificate_calls"] == len(report["transforms"]) == 16
        for worse in report["cases"]:
            for better in report["cases"]:
                if (better["fixture"], better["request_kind"]) != (worse["fixture"], worse["request_kind"]):
                    continue
                bs, ws = better["stats"], worse["stats"]
                if bs["sse"] < ws["sse"] and bs["maximum_request_error_m"] <= ws["maximum_request_error_m"]:
                    report["avoidability_witnesses"].append(dict(fixture=better["fixture"], request_kind=better["request_kind"],
                        better_case=better["id"], worse_case=worse["id"], sse_reduction=ws["sse"]-bs["sse"],
                        better_maximum_request_error_m=bs["maximum_request_error_m"],
                        worse_maximum_request_error_m=ws["maximum_request_error_m"],
                        identical_controls_caps_and_physical_drop_rule=True, both_complete_forests_verified=True))
        for rel, digest in report["source_sha256"].items():
            assert sha(root / rel) == digest
        np.savez_compressed(out / "ARRAYS.npz", **arrays)
        report.update(passed=True, arrays_sha256=sha(out / "ARRAYS.npz"), arrays_bytes=(out / "ARRAYS.npz").stat().st_size,
            array_fields=len(arrays), raw_array_bytes=sum(value.nbytes for value in arrays.values()),
            all_nulls_bit_exact=True,
            all_raw_certificate_levels_coordinate_invariant=all(row["certificate_level_difference_cells"] == 0 for row in report["transforms"]),
            cases_with_height_differences=sum(row["stats"]["height_difference_cells"] > 0 for row in report["cases"]),
            cases_with_receiver_differences=sum(row["stats"]["receiver_change_cells"] > 0 for row in report["cases"]),
            avoidability_found=bool(report["avoidability_witnesses"]),
            outcome=("At least one saved feasible pair has lower SSE and no worse maximum request error."
                     if report["avoidability_witnesses"] else "No avoidability witness was found in these predetermined cases; this outcome does not establish optimality."),
            worker_seconds=time.perf_counter()-started)
        write_json(out / "REPORT.json", report)
    except BaseException:
        failure = traceback.format_exc()
        (out / "FAILURE.txt").write_text(failure, encoding="utf-8")
        if arrays:
            np.savez_compressed(out / "ARRAYS.npz", **arrays)
            report["arrays_sha256"] = sha(out / "ARRAYS.npz")
        report.update(passed=False, failure=failure, worker_seconds=time.perf_counter()-started)
        write_json(out / "REPORT.json", report)
        raise


if __name__ == "__main__":
    main()
