"""Independent D-65 readback of a size-matched reference and the two LP fixtures."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import statistics
import sys
import traceback

D = Path(__file__).resolve().parent
EVIDENCE = Path("ChatGPT/world_model/evidence")
JOIN = "e81ee1142873a202361877eb1f3068c376ae78f946bf25a1c07955041d7b503d"
PRE = "448c84dcf1ef8c0c37903e3dd8b9c249f40899d2571cbdfbbad1b0b87ced9fe5"
FIXTURES = "081ed61122b78860901205a2f9a713a56c797f178b86b625bf509a828722543f"
STATION = "9e88d63f4f7f1e7518de4c8931d6567926961c7424a2eb32312a28ab67ec6693"
TV_READBACK = "c7e972c837b0fb8acfe8605886c51d85ac5fb0c7e450c9e47e35b6e57ef958cc"
D8 = tuple((dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)


def read(file):
    return json.loads(file.read_text(encoding="utf-8-sig"))


def sha(file):
    with file.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def pin(file, expected):
    assert sha(file) == expected, file
    return file


def array_sha(value):
    return hashlib.sha256(np.ascontiguousarray(value).tobytes()).hexdigest()


def measure(values, half):
    values = np.asarray(values, dtype=float)
    span = np.flatnonzero(np.abs(OFFSETS) <= half)
    if not np.isfinite(values[span]).all():
        return dict(status="incomplete_numeric_support")
    floor_search = [i for i in span if abs(OFFSETS[i]) <= 400]
    floor = min(floor_search, key=lambda i: values[i])
    if abs(OFFSETS[floor]) == 400:
        return dict(status="uncertain_axis_at_search_limit")
    shoulder = [[int(i) for i in span if sign*OFFSETS[i] >= .75*half] for sign in (-1, 1)]
    depth = min(statistics.median(values[band]) for band in shoulder) - values[floor]
    if depth <= 0:
        return dict(status="no_bilateral_relief")
    height = values[floor]+depth/2
    edges, locations = [], []
    for side in (-1, 1):
        near = floor
        for far in range(floor+side, int(span[0]-1 if side < 0 else span[-1]+1), side):
            if values[far] >= height:
                edges.append(sorted((near, far)))
                distance = (height-values[near])/(values[far]-values[near])*(OFFSETS[far]-OFFSETS[near])
                locations.append(float(OFFSETS[near]+distance))
                break
            near = far
    if len(locations) < 2:
        return dict(status="open_section")
    return dict(status="measured", width_m=locations[1]-locations[0], incision_m=float(depth),
                floor_offset_m=float(OFFSETS[floor]), floor_index=int(floor), bank_brackets=edges,
                bank_offsets_m=locations, shoulder_indices=shoulder)


def compare_metrics(reopened, reported):
    assert reopened["status"] == reported["status"]
    if reopened["status"] == "measured":
        for kind in ("width_m", "incision_m", "floor_offset_m"):
            assert abs(reopened[kind]-reported[kind]) < 1e-7, (kind, reopened[kind], reported[kind])


def bilinear(field, points, bounds, owner):
    y0, y1, x0, x1 = bounds
    def evaluate(point):
        y, x = point
        terms = []
        for yy in {math.floor(y), math.ceil(y)}:
            for xx in {math.floor(x), math.ceil(x)}:
                assert y0 <= yy < y1 and x0 <= xx < x1 and owner[yy, xx] == 8
                terms.append(float(field[yy-y0, xx-x0])*(1.-abs(y-yy))*(1.-abs(x-xx)))
        return math.fsum(terms)
    return np.asarray([evaluate(row) for row in points])


def lp_fixtures(root, target):
    ev = root/EVIDENCE
    tv = ev/"tv21"
    fdir = tv/"fixtures_r1/out"
    manifest = read(pin(fdir/"FIXTURES.json", FIXTURES))
    station = read(pin(tv/"find_r1/out/VALLEY.json", STATION))["selected"]
    assert station == manifest["selected"] and station["station_chart_yx"] == [2542, 374]
    existing = read(pin(tv/"verify_r1/out/VERIFY.json", TV_READBACK))
    assert existing["passed"] and existing["verified_source"] == JOIN
    parent_pins = read(pin(ev/"jn21/PREFLIGHT.json", PRE))["pinned"]
    terrain = np.load(pin(ev/"jn21/candidate_r1/out/TERRAIN.npy", JOIN), mmap_mode="r", allow_pickle=False)
    frozen = {}
    for rel in ("rc21/chart_r2/out/CHART.npz", "rc21/bind_r1/out/C2.json"):
        file = ev/rel
        frozen[rel] = pin(file, parent_pins[file.relative_to(root).as_posix()])
    with np.load(frozen["rc21/chart_r2/out/CHART.npz"], allow_pickle=False) as chart:
        parent, owner, primary = chart["parent_halo_m"][1:-1, 1:-1], chart["owner"], chart["fixed"]
    binding = read(frozen["rc21/bind_r1/out/C2.json"])
    sy, sx = binding["subdivisions"]
    ybase, _, xbase, _ = binding["window"]
    transform = "v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json"
    geo = NativeTransform.from_json(pin(root/transform, parent_pins[transform]))
    assert list(geo.source) == binding["shape"]
    points = station["profile_chart_yx"]
    output = []
    smaller = None
    for case in manifest["cases"]:
        bounds = case["bounds"]
        y0, y1, x0, x1 = bounds
        region = np.s_[y0:y1, x0:x1]
        archive = pin(fdir/case["input_file"], case["input_sha256"])
        saved = pin(fdir/case["null"]["file"], case["null"]["sha256"])
        with np.load(archive, allow_pickle=False) as packed:
            arrays = {key: packed[key] for key in packed.files}
        assert all(array_sha(field) == case["input_array_sha256"][key] for key, field in arrays.items())
        z = np.load(saved, allow_pickle=False)
        c2 = parent[region]
        ring = np.zeros(z.shape, bool)
        ring[[0, -1], :] = ring[:, [0, -1]] = True
        locked = ring | primary[region]
        assert arrays["bounds"].tolist() == bounds and z.dtype == np.float64 and z.size <= 262144
        assert z.tobytes() == arrays["baseline"].tobytes() == terrain[region].tobytes()
        assert arrays["parent"].tobytes() == c2.tobytes()
        assert arrays["fixed"].tobytes() == locked.tobytes() and np.array_equal(arrays["profile_chart_yx"], points)
        if smaller is None:
            smaller = bounds, z
        else:
            (a, b, c, d), earlier = smaller
            assert earlier.tobytes() == z[a-y0:b-y0, c-x0:d-x0].tobytes()
        floor = np.where(locked, z, c2)
        y, x = np.ogrid[y0:y1, x0:x1]
        native_y, native_x = ybase+(y-sy//2)/sy, xbase+(x-sx//2)/sx
        toe = 1000.*gc_km(*geo.latlon(native_y, native_x), *geo.latlon(native_y, xbase+(389-sx//2)/sx))
        taper = np.clip(toe/8000., 0., 1.)
        c32 = c2.astype(np.float32)
        max_uplift = (c32.astype(float)+110.*taper*taper*(3.-2.*taper)).astype(np.float32).astype(float)-c32
        ceiling = np.where(locked, z, np.maximum(z, c2+max_uplift))
        assert np.array_equal(arrays["cut_floor_m"], floor)
        np.testing.assert_allclose(arrays["structural_ceiling_m"], ceiling, rtol=0, atol=1e-12)
        vals, original_c2, lower, upper = [bilinear(field, points, bounds, owner) for field in (z, c2, floor, ceiling)]
        np.testing.assert_allclose(vals, station["profile_elev_m"], rtol=0, atol=1e-8)
        results = {}
        for half in (1000, 2000):
            key = str(half)
            m = measure(vals, half)
            compare_metrics(m, case["baseline_profile"]["measure"][key])
            parent_measure = measure(original_c2, half)
            compare_metrics(parent_measure, case["original_c2_profile"]["measure"][key])
            min_floor = float(lower[abs(OFFSETS) < 400].min())
            cut_cap = min(statistics.median(vals[i]) for i in m["shoulder_indices"])-min_floor
            structural_cap = min(statistics.median(upper[i]) for i in m["shoulder_indices"])-min_floor
            cap = case["optimistic_incision_headroom"][key]
            assert abs(cut_cap-cap["cut_only_optimistic_max_incision_m"]) < 1e-7
            assert abs(structural_cap-cap["structural_envelope_optimistic_max_incision_m"]) < 1e-7
            comparison = None
            if target and target.get(key, {}).get("status") == "measured":
                match = target[key]
                comparison = dict(lp_minus_earth_width_m=m["width_m"]-match["width_m"],
                                  lp_minus_earth_incision_m=m["incision_m"]-match["incision_m"],
                                  earth_incision_minus_current_structural_ceiling_m=match["incision_m"]-structural_cap)
            results[key] = dict(measure=m, original_c2_measure=parent_measure,
                                visible_earth_comparison=comparison, cut_only_incision_ceiling_m=cut_cap,
                                current_structural_incision_ceiling_m=structural_cap)
        output.append(dict(name=case["name"], cells=z.size, fixed_and_ring_cells=int(locked.sum()), bounds=bounds,
                           input_sha256=case["input_sha256"], null_height_sha256=case["null"]["sha256"],
                           null_and_saved_controls_bit_exact=True, results=results))
    assert len(output) == 2
    return dict(cases=output, matched_original_overlap_bit_exact=True, original_join_sha256=JOIN,
                prior_independent_verified_routes=existing["cases"][0]["route_check"],
                physical_lp_catchment_area_km2=existing["contributing_at_station"]["d02_area_km2"])


def receivable(z):
    """Independent, strict projected D8 with lexicographic ties."""
    h, w = z.shape
    rim = np.pad(z, 1, constant_values=np.nan)
    index = np.arange(z.size, dtype=np.int32).reshape(z.shape)
    receiver = np.full(z.shape, -1, dtype=np.int32)
    best = np.zeros(z.shape)
    for dy, dx in D8:
        grade = (z-rim[1+dy:h+1+dy, 1+dx:w+1+dx])/math.hypot(dy, dx)
        improve = grade > best
        receiver[improve] = index[improve]+dy*w+dx
        best[improve] = grade[improve]
    return receiver


def catchment(z, origin, known_receiver=None):
    """Walk the donor tree at the specified stage and test its border/void exposure."""
    ny, nx = z.shape
    receiver = receivable(z).ravel() if known_receiver is None else known_receiver
    y, x = origin
    assert 0 <= y < ny and 0 <= x < nx and np.isfinite(z[y, x])
    waiting = [y*nx+x]
    cells = []
    boundary, unknown = [], []
    empty = ~np.isfinite(z)
    while waiting:
        node = waiting.pop()
        cells.append(node)
        y, x = divmod(node, nx)
        touches_edge = touches_gap = False
        for dy, dx in D8:
            iy, ix = y+dy, x+dx
            if not (0 <= iy < ny and 0 <= ix < nx):
                touches_edge = True
                continue
            touches_gap |= bool(empty[iy, ix])
            other = iy*nx+ix
            if receiver[other] == node:
                waiting.append(other)
        if touches_edge:
            boundary.append(node)
        if touches_gap:
            unknown.append(node)
    assert len(cells) == len(set(cells))
    return dict(cells=len(cells), window_edge_donors=len(boundary), neighbors_of_unknown_dem_cells=len(unknown),
                catchment_touches_unknown=bool(boundary or unknown), connected_id_sha256=array_sha(np.array(sorted(cells), dtype=np.int64)))


def dem_base(dataset, r0, r1, c0, c1):
    z = dataset.read(1, window=Window(c0, r0, c1-c0, r1-r0), masked=True)
    valid = (~np.ma.getmaskarray(z)) & np.isfinite(z.data) & ~np.isin(z.data, [-9999., -32768., -32767.])
    return np.where(valid, z.data, np.nan).astype(float)


def earth_watershed(dem, bounds, origin):
    r0, r1, c0, c1 = bounds
    assert (r1-r0) * (c1-c0) <= 6_250_000
    assert r0 % 2 == c0 % 2 == 0 and (r1-r0)%2 == (c1-c0)%2 == 0
    y, x = origin
    assert (y-r0)%2 == (x-c0)%2 == 0
    with rasterio.open(dem) as dataset:
        assert dataset.res == (25., 25.) and dataset.transform.b == dataset.transform.d == 0
        z = dem_base(dataset, *bounds)
    ny, nx = z.shape
    coarse = z.reshape(ny//2, 2, nx//2, 2).mean(axis=(1, 3))
    result = catchment(coarse, ((y-r0)//2, (x-c0)//2))
    result["projected_50m_area_km2"] = result["cells"]*.0025
    return result, coarse, z


def source_measurement(dem, profiles):
    """Re-open every declared 50 m sample independently from its four source pixels."""
    elevations, footprints = [], []
    with rasterio.open(dem) as dataset:
        assert dataset.res == (25., 25.)
        for row in profiles:
            point = row["exact_projected_xy"]
            if row["dem_25m_origin_row_col"] is None:
                assert row["elevation_m"] is None
                elevations.append(None)
                footprints.append(None)
                continue
            rr, cc = dataset.index(*point)
            rr, cc = 2*(rr//2), 2*(cc//2)
            assert row["dem_25m_origin_row_col"] == [rr, cc]
            box = dataset.window_bounds(Window(cc, rr, 2, 2))
            np.testing.assert_allclose(box, row["contributing_25m_cell_bbox"], rtol=0., atol=1e-8)
            vals = dem_base(dataset, rr, rr+2, cc, cc+2)
            assert vals.shape == (2, 2)
            elevation = float(vals.sum()/4.) if np.isfinite(vals).all() else None
            assert elevation == row["elevation_m"]
            elevations.append(elevation)
            footprints.append(box)
    return elevations, footprints


def native_sensitivity(dem, recorded, profile, custody, root):
    window = recorded["window_raw_25m_half_open"]
    with rasterio.open(dem) as source:
        z = dem_base(source, *window)
    r0, _, c0, _ = window
    receivers = receivable(z).ravel()
    rows = []
    for case in recorded["all_four_25m_groups"]:
        y, x = case["raw_25m_yx"]
        result = catchment(z, (y-r0, x-c0), receivers)
        assert result["cells"] == case["upstream_cells"]
        assert result["catchment_touches_unknown"] == case["catchment_has_unknown_donors"]
        value = int(receivers[(y-r0)*z.shape[1]+x-c0])
        ry, rx = divmod(value, z.shape[1])
        nxt = [ry+r0, rx+c0] if value >= 0 else None
        assert nxt == case["receiver_yx"]
        rows.append(dict(result, raw_25m_yx=[y, x], receiver_yx=nxt, area_km2=result["cells"]*.000625))
    actual = [min(r["area_km2"] for r in rows), max(r["area_km2"] for r in rows)]
    assert np.array_equal(actual, recorded["four_cell_range_km2"])
    dominant = None
    if "dominant_mapped_arm_origin" in recorded:
        dominant = verify_native_arm(dem, z, window, receivers, rows, recorded, profile, custody, root)
    return dict(all_four_original_cells=rows, verified_area_range_km2=actual, dominant_mapped_arm_origin=dominant,
                owner_within_factor_two_original=recorded["owner_within_factor_two"])


def verify_native_arm(dem, z, bounds, receiver, rows, recorded, profile, custody, root):
    """Audit the 25m origin chosen by physical route continuity and donor count."""
    r0, _, c0, _ = bounds
    width = z.shape[1]
    role = profile["structural_role_evidence"]
    mapped = role["first_downstream_mapped_structural_crossing"]
    certify = readback_tools(root)
    with rasterio.open(dem) as ds:
        arm = {tuple(i//2 for i in ds.index(*point)) for point in role["route_witness_from_upper_to_lower_en"][1:8]}
        tx = ds.transform
    parts, _ = provider_lines(dem, mapped, custody, root, certify)
    honoring = []
    for observed, expected in zip(rows, recorded["all_four_25m_groups"]):
        y,x = observed["raw_25m_yx"]
        local = (y-r0)*width+x-c0
        route = [local]
        run = 0.
        if not observed["catchment_touches_unknown"]:
            while receiver[route[-1]] >= 0 and run < 2400.:
                parent = int(receiver[route[-1]])
                ay, ax = divmod(route[-1], width)
                by, bx = divmod(parent, width)
                run += 25.*math.hypot(by-ay, bx-ax)
                route.append(parent)
        yy, xx = np.divmod(route, width)
        joined = bool(len(route)>1 and arm.intersection(zip((yy+r0)//2, (xx+c0)//2)))
        assert joined == expected["reaches_coarse_outgoing_arm"]
        observed["reaches_coarse_outgoing_arm"] = joined
        found = None
        if joined:
            coords = np.column_stack(tx*(xx+c0+.5, yy+r0+.5))
            np.testing.assert_allclose(coords, expected["route_witness_en"], rtol=0., atol=1e-8)
            found = intersections(coords, parts, 1800.)
        assert bool(found) == expected["crosses_same_named_front"]
        observed["crosses_same_named_front"] = bool(found)
        if found:
            hit = expected["mapped_crossing"]
            np.testing.assert_allclose(found["xy"], hit["xy"], rtol=0., atol=1e-7)
            assert found["route_segment_index"] == hit["route_segment_index"]
            assert hit["mapped_feature_id"] == mapped["mapped_feature_id"]
            observed["actual_25m_route_crossing_projected_en"] = found["xy"]
            honoring.append(observed)
    dominant = min(honoring, key=lambda row: (-row["cells"], row["raw_25m_yx"]), default=None)
    chosen = recorded["dominant_mapped_arm_origin"]
    assert (dominant is None) == (chosen is None)
    if chosen:
        assert dominant["raw_25m_yx"] == chosen["raw_25m_yx"] and dominant["cells"] == chosen["upstream_cells"]
    return dominant


def intersections(path, features, limit):
    hits = []
    for step, (a,b) in enumerate(zip(path, path[1:])):
        track = b-a
        for feature in features:
            c,d = feature[:-1], feature[1:]
            trace = d-c
            determinant = track[0]*trace[:,1]-track[1]*trace[:,0]
            safe = abs(determinant)>1e-9
            r = c-a
            s = np.divide(r[:,0]*trace[:,1]-r[:,1]*trace[:,0], determinant,
                          out=np.full(len(trace), np.nan), where=safe)
            t = np.divide(r[:,0]*track[1]-r[:,1]*track[0], determinant,
                          out=np.full(len(trace), np.nan), where=safe)
            for k in np.flatnonzero((0 <= s) & (s <= 1) & (0 <= t) & (t <= 1)):
                point = a+s[k]*track
                if np.linalg.norm(point-path[0]) <= limit:
                    hits.append((step, float(s[k]), point.tolist()))
    if not hits:
        return None
    step, fraction, point = min(hits)
    return dict(route_segment_index=step, fraction=fraction, xy=point)


def readback_tools(root):
    sq = root/EVIDENCE/"sq21"
    name = root/EVIDENCE/"tv21/sources.py"
    spec = importlib.util.spec_from_file_location("bounded_offline_source_readback", name)
    core = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(core)
    sys.path.insert(0, str(sq))
    try:
        from references import LOCAL, shape_records, vector_response
    finally:
        sys.path.pop(0)
    core.LOCAL, core.shape_records, core.vector_response = LOCAL, shape_records, vector_response
    return core


def independent_maps(root, dem, profile, records):
    """Reuse the tested offline raw-map reader on the one pinned selected section."""
    core = readback_tools(root)
    values, footprint = core.raw_dem(dem, profile, profile["observations"])
    identity = {}
    layers = core.audit_layers(root, profile, records, footprint, identity)
    local_water, local_holds = core.expand_local(root, profile, footprint, identity)
    grade = core.audit_metrics(values, profile, layers, local_water, local_holds)
    return layers, local_water, local_holds, grade, {file.relative_to(root).as_posix(): value for file, value in identity.items()}


def selected_support(metrics, rows, by_layer, local_water, local_holds):
    result = {}
    def observation(i):
        flags = {}
        for key, layer in by_layer.items():
            if layer["touches"][i]:
                flags[key] = dict(role=layer["role"], ids=sorted(layer["ids"][i]))
        row = rows[i]
        ry, rx = row["dem_25m_origin_row_col"]
        return dict(offset_m=row["offset_m"], elevation_m=row["elevation_m"],
                    raw_contributors_yx=[[ry+dy, rx+dx] for dy in (0, 1) for dx in (0, 1)], mapped=flags,
                    earlier_water_or_hold=bool(local_water[i] or local_holds[i]))
    for half, data in metrics.items():
        if data["status"] != "measured":
            continue
        floor = observation(data["floor_index"])
        banks = [[observation(i) for i in side] for side in data["bank_brackets"]]
        should = [[observation(i) for i in side] for side in data["shoulder_indices"]]
        result[half] = dict(floor=floor, left_and_right_half_depth_brackets=banks,
                            left_and_right_outer_shoulders=should)
    return result


def route_geometry(dem, z, bounds, profile, origin):
    """Independently verify tangent paths and the exact 50 m sample positions."""
    r0, _, c0, _ = bounds
    h, w = z.shape
    receiver = receivable(z).ravel()
    offsets = np.asarray([r["offset_m"] for r in profile["observations"]])
    assert np.array_equal(offsets, OFFSETS)
    station = np.asarray(profile["station_en"])
    direction = np.asarray(profile["tangent_downstream_en"])
    across = np.asarray(profile["section_cross_en"])
    np.testing.assert_allclose(direction@across, 0., atol=1e-10, rtol=0.)
    np.testing.assert_allclose([np.linalg.norm(direction), np.linalg.norm(across)], [1., 1.], atol=1e-10, rtol=0.)
    points = station+offsets[:, None]*across
    np.testing.assert_allclose(points, [r["exact_projected_xy"] for r in profile["observations"]], atol=1e-8, rtol=0.)
    donor = np.asarray(profile["upstream_tangent_node_en"])
    downstream = np.asarray(profile["downstream_tangent_node_en"])
    assert np.array_equal(donor[0], downstream[0])
    complete = profile["structural_role_evidence"]["route_witness_from_upper_to_lower_en"]
    with rasterio.open(dem) as ds:
        assert ds.crs.to_string() == profile["source_crs"]
        midpoint = np.array(ds.transform*(origin[1]+1., origin[0]+1.))
        np.testing.assert_allclose(midpoint, station, atol=1e-8, rtol=0.)
        def index(point):
            y, x = ds.index(*point)
            y50,x50 = (y-r0)//2, (x-c0)//2
            assert 0 <= y50 < h and 0 <= x50 < w
            return y50*w+x50
        for p, q in list(zip(donor[1:], donor))+list(zip(downstream, downstream[1:])):
            assert receiver[index(p)] == index(q)
        for p, q in zip(complete, complete[1:]):
            assert receiver[index(p)] == index(q)

    def exact_end(line):
        dist = np.r_[0., np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
        assert dist[-2] < 250. <= dist[-1]
        return np.array([np.interp(250., dist, line[:, k]) for k in range(2)])

    tangent = exact_end(downstream)-exact_end(donor)
    np.testing.assert_allclose(tangent/np.linalg.norm(tangent), direction, atol=1e-10, rtol=0.)
    return dict(independent_native_station_center=True, hydraulic_tangent_250m_each_side=True,
                strict_projected_D8_path_verified=True, tangent_step_count=len(donor)+len(downstream)-2,
                additional_selected_route_steps=len(complete)-1,
                sample_spacing_m=50, both_spans_reopened=True)


def provider_lines(dem, crossing, custody, root, source_tools):
    point, river, trace = (np.asarray(crossing[k]) for k in ("xy", "river_segment_en", "trace_segment_en"))
    provider = [rec for rec in custody if rec["layer"] == crossing["layer"]]
    assert provider
    footprint = source_tools.indexed_footprints(dem, np.vstack((point, trace, river)))
    parts, actual_sources = [], []
    for record in provider:
        file = pin(root/record["archive"], record["sha256"])
        if record["layer"].casefold().endswith(".shp"):
            raw, crs, _ = source_tools.archive_layer(file, {"mapped_layer": "source/"+record["layer"]}, footprint)
        else:
            body = read(file)
            raw = body.get("features", [])
            crs = (body.get("crs") or {}).get("properties", {}).get("name")
            assert crs
        for feature in raw:
            if str(feature["id"]) != str(crossing["mapped_feature_id"]):
                continue
            assert feature["properties"] == crossing["properties"]
            description = source_tools.plain_word(" ".join(str(v) for v in feature["properties"].values()))
            if any(term in description for term in ("chevauchement frontal", "chevauchement au front",
                                                    "frontal thrust", "outer thrust")):
                type_from_provider = "explicit_outer_front"
            elif any(term in description for term in ("faille ou chevauch", "fault or thrust")):
                type_from_provider = "ambiguous_fault_or_thrust"
            else:
                assert any(term in description for term in ("chevauch", "thrust", "faille inverse", "reverse"))
                type_from_provider = "typed_thrust_or_reverse"
            archived_role = crossing["role"]
            assert type_from_provider == archived_role or (
                archived_role == "typed_thrust_or_reverse" and "chevauchement au front" in description
            )
            parts.extend(source_tools.lines(transform_geom(crs, footprint.crs, feature["geometry"])))
            actual_sources.append(record["archive"])
    assert parts
    return parts, actual_sources


def exact_crossing(dem, bounded, z, selected, custody, root):
    if not selected:
        return None
    crossing = selected[0] if isinstance(selected, list) else selected
    point, river, trace = (np.asarray(crossing[k]) for k in ("xy", "river_segment_en", "trace_segment_en"))
    r0, _, c0, _ = bounded
    h, w = z.shape
    with rasterio.open(dem) as ds:
        def index(p):
            y, x = ds.index(*p)
            yy,xx = (y-r0)//2, (x-c0)//2
            assert 0 <= yy < h and 0 <= xx < w
            return yy*w+xx
        graph = receivable(z).ravel()
        a, b = [index(p) for p in river]
        assert graph[a] == b
    for a, b in (river, trace):
        direction = b-a
        distance = float(np.dot(point-a, direction)/(direction@direction))
        assert -1e-10 <= distance <= 1.+1e-10
        np.testing.assert_allclose(a+distance*direction, point, rtol=0., atol=1e-7)
    parts, actual_sources = provider_lines(dem, crossing, custody, root, readback_tools(root))
    assert any(np.allclose(part[i:i+2], trace, rtol=0., atol=1e-8) for part in parts for i in range(len(part)-1))
    return dict(original_hydraulic_crossing=True, mapped_segment_verified=True, mapped_sources=actual_sources,
                mapped_feature_id=crossing["mapped_feature_id"], registered_provider_role_claim=crossing["role"],
                exact_intersection_projected_en=point.tolist())


def selected_reference(root, search, evidence, scope=None):
    explicit = None
    if scope:
        explicit = scope.get("candidate_id", scope.get("id"))
        witness_file = root/scope["witness_file"]
        native_basis = read(pin(witness_file, scope["witness_sha256"]))
        if explicit is None and isinstance(native_basis, dict):
            explicit = native_basis.get("candidate_id")
        if explicit is None:
            [identified] = [w["candidate_id"] for w in evidence["witnesses"]
                            if w["station_en"] == scope["station_en"]]
            explicit = identified
    ranked = explicit or search["qualifier"] or search["one_site_acquisition_candidate"]
    if not ranked and evidence["witnesses"]:
        # Diagnostic-only fallback when no observation merits acquisition.
        options = sorted(evidence["witnesses"], key=lambda w: (w["ranking"], w["candidate_id"]))
        preferred = [w for w in options if all(s["measurement"]["status"] == "measured" for s in w["span_reports"])]
        ranked = (preferred or options)[0]["candidate_id"]
    if not ranked:
        return None, {}
    [profile] = [item for item in evidence["witnesses"] if item["candidate_id"] == ranked]
    if scope:
        assert profile["station_en"] == scope["station_en"]
        assert profile["projected_epsg"] == scope["projected_epsg"]
    site = next(item for item in search["sites"] if item["site"] == profile["site"])
    dem = pin(root/profile["source_dem"], profile["source_dem_sha256"])
    assert (root/site["dem"]).resolve() == dem.resolve()
    assert site["dem_sha256"] == profile["source_dem_sha256"]
    bounds, origin = profile["working_raw_25m_half_open"], profile["raw_source_25m_yx"]
    basin, coarse, _ = earth_watershed(dem, bounds, origin)
    assert basin["cells"] == profile["projected_50m_cells"]
    assert basin["projected_50m_area_km2"] == profile["projected_50m_catchment_km2"]
    assert not basin["catchment_touches_unknown"] and not profile["catchment_has_unknown_donors"]
    native = native_sensitivity(dem, profile["native_25m_sensitivity"], profile, site["structural_inputs"], root)
    sections, _ = source_measurement(dem, profile["observations"])
    tangent = route_geometry(dem, coarse, bounds, profile, origin)
    layers, water, holds, audited_grade, source_ids = independent_maps(root, dem, profile, profile["consultation"])
    raw_metrics = {}
    floor_basins = {}
    for span in profile["span_reports"]:
        half = span["half_span_m"]
        calculated = measure(sections, half)
        compare_metrics(calculated, span["measurement"])
        if calculated["status"] == "measured":
            offset = calculated["floor_index"]
            expected = profile["observations"][offset]["dem_25m_origin_row_col"]
            assert expected == span["physical_statistic_floor"]["source_raw25_origin_yx"]
            assert (expected == origin) == span["physical_statistic_floor"]["same_50m_group_as_catchment_station"]
            y0, _, x0, _ = bounds
            floor_catchment = basin if expected == origin else catchment(coarse, ((expected[0]-y0)//2, (expected[1]-x0)//2))
            assert floor_catchment["cells"] == span["physical_statistic_floor"]["contributing_50m_cells"]
            floor_basins[str(half)] = dict(floor_catchment, raw_source_25m_origin_yx=expected,
                                           projected_50m_area_km2=floor_catchment["cells"]*.0025)
        raw_metrics[str(half)] = calculated
    role = profile["structural_role_evidence"]
    crossing = exact_crossing(dem, bounds, coarse, role["first_mapped_structural_crossing"],
                              site["structural_inputs"], root)
    mapped = selected_support(raw_metrics, profile["observations"], layers, water, holds)
    front = role["first_downstream_mapped_structural_crossing"]
    own = role["route_witness_from_upper_to_lower_en"].index(profile["station_en"])
    after = [row for row in role["structural_crossings"] if row["route_segment_index"] >= own]
    assert front == min(after, key=lambda r: (r["route_segment_index"], r["route_segment_fraction"]), default=None)
    downstream = (crossing if front == role["first_mapped_structural_crossing"] else
                  exact_crossing(dem, bounds, coarse, front, site["structural_inputs"], root))
    typed = bool(downstream and downstream["registered_provider_role_claim"] == "explicit_outer_front")
    bank_side = {}
    if typed:
        line = np.asarray(front["trace_segment_en"])
        along = line[1]-line[0]
        station = np.asarray(profile["station_en"])-line[0]
        sign = float(along[0]*station[1]-along[1]*station[0])
        for span, raw in raw_metrics.items():
            if raw["status"] != "measured":
                continue
            indices = [raw["floor_index"], *[i for bank in raw["bank_brackets"] for i in bank]]
            locations = np.array([profile["observations"][i]["exact_projected_xy"] for i in indices])-line[0]
            side = along[0]*locations[:,1]-along[1]*locations[:,0]
            bank_side[span] = dict(same_side_as_station=bool(np.all(sign*side>0.)),
                                   signed_relative_offsets_m=(side/np.linalg.norm(along)).tolist())
        for saved in role.get("same_side_banks_by_span", []):
            if saved is None:
                continue
            half = str(saved["span_m"]//2)
            actual = bank_side[half]
            assert actual["same_side_as_station"] == saved["same_side_as_station"]
            np.testing.assert_allclose(actual["signed_relative_offsets_m"][1:], saved["bracket_signed_distances_m"],
                                       rtol=0., atol=1e-8)
    calibrated = bool(profile["qualified_both_spans"] and typed and search["qualifier"] == profile["candidate_id"]
                      and all(grade["dry_structural_qualified"] for grade in audited_grade))
    status = "QUALIFIED_REFERENCE_CHECKED" if calibrated else "DIAGNOSTIC_SECTIONS_ONLY"
    case = dict(
        status=status, candidate_id=ranked, site=profile["site"], source_dem=profile["source_dem"],
        selected_by_native_scope=bool(explicit), original_search_status=search["status"],
        original_selected_candidate_qualified=profile["qualified_both_spans"],
        source_dem_sha256=profile["source_dem_sha256"], source_crs=profile["source_crs"],
        raw_measurement_samples=len(sections),
        exact_sampling=all(x is not None for x in sections), projected_bounded_catchment=basin,
        native_25m_placement_sensitivity=native, tangent=tangent, local_structural_role=role["role"],
        independently_reopened_first_mapped_crossing=crossing,
        independently_reopened_first_downstream_crossing=downstream,
        first_explicit_front_floor_and_bank_relation=bank_side,
        measurement_spans=raw_metrics, actual_metric_contributors=mapped,
        statistical_floor_catchments_by_half_span=floor_basins,
        independently_reopened_grade=audited_grade,
        exact_role_and_exclusion_source_sha256=source_ids, missing_support=profile["missing_support"],
        archived_grade_and_vetoes=[dict(full_span_m=s["full_span_m"], dry_structural_qualified=s["dry_structural_qualified"],
                                       exclusions=s["vetoes"]) for s in profile["span_reports"]],
    )
    return case, raw_metrics


def verify(root, out):
    scope_file = D/"NATIVE_SCOPE.json"
    native_scope = read(scope_file) if scope_file.exists() else None
    paths = []
    for p in D.glob("search_r*/out/SEARCH.json"):
        receipt = D/(p.parent.parent.name+"_owner.result.json")
        if receipt.exists() and read(receipt)["state"] == "WORKER_EXITED":
            paths.append((int(p.parent.parent.name.rsplit("_r", 1)[1]), p))
    assert paths, "No completed catchment reference search to audit"
    _, search_path = max(paths)
    if native_scope:
        specified = (root/native_scope["witness_file"]).resolve()
        archived = specified.with_name("SEARCH.json")
        if specified.name == "WITNESSES.json":
            assert archived in [p for _, p in paths]
            search_path = archived
    search = read(search_path)
    witness_path = pin(search_path.parent/"WITNESSES.json", search["witness_file_sha256"])
    for item in search["basis"]:
        pin(root/item["path"], item["sha256"])
    earth, target = selected_reference(root, search, read(witness_path), native_scope)
    fixtures = lp_fixtures(root, target)
    if earth:
        lp_area = fixtures["physical_lp_catchment_area_km2"]
        earth["projected_50m_to_lp_area_ratio"] = earth["projected_bounded_catchment"]["projected_50m_area_km2"]/lp_area
        earth["native_25m_area_ratio_range"] = [
            area/lp_area for area in earth["native_25m_placement_sensitivity"]["verified_area_range_km2"]
        ]
    report = dict(
        schema="cv21-size-matched-earth-and-lp-audit-v1", independent_review_complete=True,
        search_sha256=sha(search_path), witness_metadata_sha256=sha(witness_path),
        native_scope_sha256=sha(scope_file) if native_scope else None,
        earth_reference=earth, lp=fixtures,
        comparison_scope=("Diagnostic measurements unless the source is independently shape- and role-qualified. "
                          "No DEM surface evidence here identifies unobserved wet-bed elevations."),
        attempts_started=0, no_real_generation=True, attempt_27_held=True,
    )
    assert read(D/"CONTROL.json")["attempts_started"] == 0
    def scalar(value):
        if isinstance(value,np.generic):
            return value.item()
        raise TypeError(type(value).__name__)
    (out/"CHECK.json").write_text(json.dumps(report, indent=2, allow_nan=False, default=scalar)+"\n", encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key in ("root", "work", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True)
    try:
        import numpy as np
        import rasterio
        from rasterio.warp import transform_geom
        from rasterio.windows import Window
        from cearoi_metric_v1 import gc_km
        from cearoi_native_geom_v1 import NativeTransform

        OFFSETS = np.arange(-2000., 2001., 50.)
        verify(args.root.resolve(), args.out)
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise
