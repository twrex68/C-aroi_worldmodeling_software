"""Measure and, only with qualified support, sharpen a connected D02 fixture."""
import argparse
import importlib.util
from pathlib import Path
import traceback

import numpy as np

from cearoi_metric_v1 import RADIUS_KM, gc_km, unit_xyz
from cearoi_s12_sheet_geom_v3 import sheet_geom


D = Path(__file__).resolve().parent
EV = D.parent
EVIDENCE = Path("ChatGPT/world_model/evidence")
SOURCE_SHA256 = "e81ee1142873a202361877eb1f3068c376ae78f946bf25a1c07955041d7b503d"
PREFLIGHT_SHA256 = "448c84dcf1ef8c0c37903e3dd8b9c249f40899d2571cbdfbbad1b0b87ced9fe5"
SQ_SHARPEN_SHA256 = "419947d87573f31f2c2eeaf40207b37dcbcaa725f2cec13cd0163f44ad472dbe"
ALLOWED = {"A": .65, "B": 1.0}
RADIUS = 475.
HALF_LENGTH = 1500.
MARGINS = {"small": 18, "large": 40}


def module_from(file, name):
    recipe = importlib.util.spec_from_file_location(name, file)
    module = importlib.util.module_from_spec(recipe)
    recipe.loader.exec_module(module)
    return module


shaping = module_from(EV/"sq21/correct.py", "prior_bounded_d02_sharpener")
sections = module_from(EV/"jp21/sections.py", "d02_tv21_sections")
read, sha, write, array_sha = shaping.read, shaping.sha, shaping.write, shaping.array_sha


def resolve(root, value):
    file = Path(value)
    if file.is_absolute():
        result = file.resolve()
    elif (root/file).is_file():
        result = (root/file).resolve()
    else:
        result = (D/file).resolve()
    result.relative_to(root)
    return result


def axis_coordinates(geom, bindings, yy, xx):
    y0, _, x0, _ = bindings["window"]
    sy, sx = bindings["subdivisions"]
    return geom.latlon(y0+(yy-sy//2)/sy, x0+(xx-sx//2)/sx)


def sample(field, primary, chart_yx, bounds):
    """Bilinear D02 samples and exact active source contributors."""
    y0, y1, x0, x1 = bounds
    xy = np.asarray(chart_yx, dtype=np.float64)
    xy = np.where(np.abs(xy-np.rint(xy)) <= 1e-7, np.rint(xy), xy)
    k = np.floor(xy).astype(int)
    fy, fx = (xy-k).T
    values = np.zeros(len(xy))
    count = np.zeros(len(xy), dtype=np.int64)
    touches_fixed = np.zeros(len(xy), dtype=bool)
    touches_open = np.zeros(len(xy), dtype=bool)
    cells = []
    for dy, wy in ((0, 1.-fy), (1, fy)):
        for dx, wx in ((0, 1.-fx), (1, fx)):
            yy, xx = (k+np.array([dy, dx])).T
            weights = wy*wx
            used = weights > 0
            assert (y0 <= yy[used]).all() and (yy[used] < y1).all()
            assert (x0 <= xx[used]).all() and (xx[used] < x1).all()
            lives = (yy[used]-y0, xx[used]-x0)
            values[used] += weights[used]*field[lives]
            count[used] += 1
            touches_fixed[used] |= primary[lives]
            touches_open[used] |= ~primary[lives]
            cells.extend(np.column_stack((yy[used], xx[used])).tolist())
    assert np.all(count) and np.isfinite(values).all()
    return values, touches_fixed, touches_open, cells


def supported_profile(field, primary, chart_yx, bounds):
    z, fixed, editable, _ = sample(field, primary, chart_yx, bounds)
    report = sections.add_row(z)
    report["support"] = {}
    for half in (1000, 2000):
        band = np.abs(sections.OFFSETS) <= half
        report["support"][str(half)] = dict(
            samples=int(band.sum()), complete_d02_support=True,
            touching_primary_fixed=int(np.count_nonzero(band & fixed)),
            all_contributors_fixed=int(np.count_nonzero(band & ~editable)),
        )
    return report


def axis_projection(geom, binding, path, station):
    """Short, ordered part of the actual upstream spine in a local metric plane."""
    rows, cols = path.T
    lat, lon = axis_coordinates(geom, binding, rows, cols)
    xyz = unit_xyz(lat, lon)
    hit = np.flatnonzero(np.all(path == station, axis=1))
    assert hit.size == 1
    idx = int(hit[0])
    distance = np.r_[0., np.cumsum(1000.*gc_km(lat[:-1], lon[:-1], lat[1:], lon[1:]))]
    assert np.all(np.diff(distance) > 0)
    centered = distance-distance[idx]
    low, high = max(float(centered[0]), -HALF_LENGTH), min(float(centered[-1]), HALF_LENGTH)
    assert low <= -250 and high >= 250
    inside = (low < centered) & (centered < high)
    positions = np.r_[low, centered[inside], high]
    line = np.column_stack([np.interp(positions, centered, xyz[:, k]) for k in range(3)])
    line /= np.linalg.norm(line, axis=1)[:, None]
    center = xyz[idx]
    angle = np.radians(lon[idx])
    east = np.array([-np.sin(angle), np.cos(angle), 0.])
    north = np.cross(center, east)
    axes = np.column_stack((east, north))
    return line@axes*(1000.*RADIUS_KM), positions, center, axes, path[inside]


def weights_for(geom, binding, bounds, spine):
    y0, y1, x0, x1 = bounds
    line, arc, _, xy, _ = spine
    yy, xx = np.ogrid[y0:y1, x0:x1]
    coord = unit_xyz(*axis_coordinates(geom, binding, yy, xx))@xy*(1000.*RADIUS_KM)
    best = np.full(coord.shape[:2], np.inf)
    location = np.zeros(coord.shape[:2])
    for a, b, start, end in zip(line, line[1:], arc, arc[1:]):
        delta = b-a
        relative = coord-a
        frac = np.clip((relative@delta)/(delta@delta), 0., 1.)
        squared = np.sum((relative-frac[:, :, None]*delta)**2, axis=2)
        wins = squared < best
        best[wins] = squared[wins]
        location[wins] = start+(end-start)*frac[wins]
    cross = np.sqrt(best)
    across = np.where(cross < RADIUS, .5*(1.+np.cos(np.pi*cross/RADIUS)), 0.)
    along = shaping.taper((location-arc[0])/-arc[0])*shaping.taper((arc[-1]-location)/arc[-1])
    return np.ascontiguousarray(along*across)


def depth_envelope(before, floor, ceiling):
    off = sections.OFFSETS
    lowest = floor[np.abs(off) < 400].min()
    results = {}
    for half in (1000, 2000):
        band = np.abs(off) <= half
        shoulders = (band & (off <= -.75*half), band & (off >= .75*half))
        base_shoulder = min(float(np.median(before[side])) for side in shoulders)
        ceiling_shoulder = min(float(np.median(ceiling[side])) for side in shoulders)
        results[str(half)] = dict(
            cut_only_optimistic_max_incision_m=float(base_shoulder-lowest),
            structural_envelope_optimistic_max_incision_m=float(ceiling_shoulder-lowest),
            lowest_allowed_floor_m=float(lowest),
        )
    return results


def comparison(scope, station):
    active = scope.get("active_settings", {})
    if not active:
        return {}
    assert isinstance(active, dict) and len(active) <= 2
    assert all(key in ALLOWED and value == ALLOWED[key] for key, value in active.items())
    assert scope["correction_required"] and scope["qualified_reference"]
    matched = scope["comparison"]
    assert matched, "Active correction requires a qualified matched-profile comparison"
    for span, values in matched.items():
        base = station["measure"][span]
        assert base["status"] == "measured" and values["matched_structural_geometry"]
        assert base["width_m"] > values["reference_width_m"] and base["incision_m"] < values["reference_incision_m"], (
            "A single sharpening lever requires evidence that the measured profile is both wider and shallower", span
        )
    return active


def generate(root, out):
    owner_scope = D/"FIXTURE_SCOPE.json"
    scope = read(owner_scope)
    station_file = resolve(root, scope["station_file"])
    assert sha(station_file) == scope["station_sha256"]
    inputs = {owner_scope: sha(owner_scope), station_file: scope["station_sha256"]}
    if scope.get("reference_file"):
        reference_file = resolve(root, scope["reference_file"])
        assert sha(reference_file) == scope["reference_sha256"]
        inputs[reference_file] = scope["reference_sha256"]
        structural_file=resolve(root,scope["structural_file"])
        assert sha(structural_file)==scope["structural_sha256"]
        inputs[structural_file]=scope["structural_sha256"]
    else:
        assert not scope.get("active_settings") and not scope.get("qualified_reference")
    if scope.get("structural_file"):
        structural_file = resolve(root, scope["structural_file"])
        assert sha(structural_file) == scope["structural_sha256"]
        inputs[structural_file] = scope["structural_sha256"]
    station_document = read(station_file)
    assert station_document["terrain_sha256"] == SOURCE_SHA256
    station = station_document.get("selected")
    disposition = dict(correction_required=scope.get("correction_required", False),
                       reference_qualified=scope.get("qualified_reference", False), reason=scope.get("correction_reason"),
                       attempts_started=0, full_real_generation=False, attempt_27_held=True)
    if station is None:
        assert not scope.get("active_settings")
        write(out/"FIXTURES.json", dict(status="NO_CONNECTED_MEASURABLE_D02_STATION", cases=[], **disposition))
        return
    assert station_document["passed"]
    settings = comparison(scope, station)
    pin = {"jn21/PREFLIGHT.json": PREFLIGHT_SHA256, "jn21/candidate_r1/out/TERRAIN.npy": SOURCE_SHA256,
           "sq21/correct.py": SQ_SHARPEN_SHA256}
    for relative, expected in pin.items():
        path = EV/relative
        assert sha(path) == expected, relative
        inputs[path] = expected
    pre = read(EV/"jn21/PREFLIGHT.json")
    for relative in (
        EVIDENCE/"rc21/chart_r2/out/CHART.npz", EVIDENCE/"rc21/bind_r1/out/C2.json",
        EVIDENCE/"rc21/verify_r3/out/OUTSIDE.npz",
        Path("v3_new_world/modeling/scripts/cearoi_metric_v1.py"),
        Path("v3_new_world/modeling/scripts/cearoi_s12_sheet_geom_v3.py"),
        Path("v3_new_world/modeling/scripts/cearoi_erosion_v4.py"),
    ):
        path = root/relative
        pin = pre["pinned"][relative.as_posix()]
        assert sha(path) == pin
        inputs[path] = pin
    section_code = EV/"jp21/sections.py"
    inputs[section_code] = sha(section_code)
    terrain = np.load(EV/"jn21/candidate_r1/out/TERRAIN.npy", mmap_mode="r", allow_pickle=False)
    assert terrain.dtype == np.float64 and terrain.shape == (2925, 1170)
    with np.load(EV/"rc21/chart_r2/out/CHART.npz", allow_pickle=False) as chart:
        original_halo, primary, owner = chart["parent_halo_m"], chart["fixed"], chart["owner"]
    parent = original_halo[1:-1, 1:-1]
    halo = original_halo.copy()
    halo[1:-1, 1:-1] = terrain
    bound = read(EV/"rc21/bind_r1/out/C2.json")
    geom = sheet_geom("lp", *bound["shape"])
    yx = np.asarray(station["profile_chart_yx"], dtype=np.float64)
    assert yx.shape == (81, 2) and np.isfinite(yx).all()
    source_region = [0, terrain.shape[0], 0, pre["plain_first_col"]]
    segment_width = pre["plain_first_col"]
    _, _, _, active_cells = sample(terrain[:, :segment_width], primary[:, :segment_width], yx, source_region)
    footprint = np.asarray(active_cells)
    spine = None
    if settings:
        spine = axis_projection(geom, bound, np.asarray(station["spine_chart_yx"]), station["station_chart_yx"])
        footprint = np.vstack((footprint, spine[-1]))
    corners = np.array([footprint.min(axis=0), footprint.max(axis=0)+1])
    cases = []
    small = None
    for size, rim in MARGINS.items():
        y0, x0 = np.maximum(corners[0]-rim, 0)
        y1, x1 = np.minimum(corners[1]+rim, [terrain.shape[0], segment_width])
        bounds = [int(v) for v in (y0, y1, x0, x1)]
        region = np.s_[y0:y1, x0:x1]
        baseline, c2, fixed = terrain[region].copy(), parent[region].copy(), primary[region].copy()
        assert (owner[region] == 8).all() and baseline.size <= 262144 and (baseline >= c2).all()
        ring = np.zeros_like(fixed)
        ring[[0, -1], :] = True
        ring[:, [0, -1]] = True
        locks = fixed | ring
        if x1 == segment_width:
            assert np.array_equal(baseline[:, -1].view(np.uint64), c2[:, -1].view(np.uint64))
        before = supported_profile(baseline, fixed, yx, bounds)
        max_profile_error = float(np.max(np.abs(np.asarray(before["elev_m"])-station["profile_elev_m"])))
        assert max_profile_error < 1e-8
        for half, observed in station["measure"].items():
            current = before["measure"][half]
            assert current["status"] == observed["status"]
            for key in ("width_m", "incision_m", "floor_offset_m"):
                if key in observed:
                    assert abs(current[key]-observed[key]) < 1e-8
        yy, xx = np.ogrid[y0:y1, x0:x1]
        toe = 1000.*gc_km(*axis_coordinates(geom, bound, yy, xx),
                           *axis_coordinates(geom, bound, yy, segment_width-1))
        if x1 == segment_width:
            toe[:, -1] = 0.
        lower, upper = shaping.altitude_bounds(c2, baseline, locks, toe, 8000., 110.)
        weights = weights_for(geom, bound, bounds, spine) if settings else np.zeros(baseline.shape)
        weights[locks] = 0.
        record = dict(name=size, bounds=bounds, cells=baseline.size, baseline_profile=before,
                      original_c2_profile=supported_profile(c2, fixed, yx, bounds), settings={},
                      compared_profile_samples=81, maximum_original_profile_error_m=max_profile_error)
        envelopes = [sample(a, fixed, yx, bounds)[0] for a in (baseline, lower, upper)]
        record["optimistic_incision_headroom"] = depth_envelope(*envelopes)
        file = out/f"INPUT_{size}.npz"
        arrays = dict(
            bounds=np.asarray(bounds, dtype=np.int64), parent=c2, baseline=baseline, primary_fixed=fixed, fixed=locks,
            crop_ring=ring, halo=halo[y0:y1+2, x0:x1+2].copy(), profile_chart_yx=yx,
            cut_floor_m=lower, structural_ceiling_m=upper, corridor_weight=weights,
        )
        np.savez_compressed(file, **arrays)
        record.update(input_file=file.name, input_sha256=sha(file),
                      input_array_sha256={key: array_sha(value) for key, value in arrays.items()})
        null, report = shaping.sharpen(baseline, lower, locks, weights)
        assert null.tobytes() == baseline.tobytes()
        null_file = out/f"NULL_{size}.npy"
        np.save(null_file, null, allow_pickle=False)
        record["null"] = dict(file=null_file.name, sha256=sha(null_file), array_sha256=array_sha(null),
                              bit_exact=True, report=report)
        corrected = {}
        for name, amount in settings.items():
            changed, metrics = shaping.sharpen(baseline, lower, locks, weights, amount)
            assert (changed >= c2).all() and (changed <= baseline).all()
            assert changed[locks].tobytes() == baseline[locks].tobytes()
            saved = out/f"SETTING_{name}_{size}.npy"
            np.save(saved, changed, allow_pickle=False)
            revised = supported_profile(changed, fixed, yx, bounds)
            proof = shaping.compare(before, revised)
            record["settings"][name] = dict(
                file=saved.name, sha256=sha(saved), sha256_array=array_sha(changed),
                profile=revised, morphology_comparison=proof, cut_report=metrics,
            )
            corrected[name] = changed
        if small is None:
            small = bounds, null, corrected
        else:
            s, snull, scorrected = small
            crop = np.s_[s[0]-y0:s[1]-y0, s[2]-x0:s[3]-x0]
            assert null[crop].tobytes() == snull.tobytes()
            for name, z in corrected.items():
                record["settings"][name]["smaller_overlap_bit_exact"] = z[crop].tobytes() == scorrected[name].tobytes()
        cases.append(record)
    assert read(D/"CONTROL.json")["attempts_started"] == 0
    write(out/"FIXTURES.json", dict(
        schema="tv21-connected-d02-bounded-fixtures-v1",
        status="BOUNDED_SETTINGS_SAVED" if settings else "EXACT_BOUNDED_NULL_SAVED",
        iterated_settings=settings, cases=cases, selected=station, **disposition,
        inputs={path.relative_to(root).as_posix(): sha256 for path, sha256 in inputs.items()},
        fixture_boundary=("Each crop fixes the original ring. Independently route an inserted field into the "
                          "unchanged attempt-26 join and its pinned exterior continuation."),
        correction_design=("For an authorized setting only, release a fraction of existing uplift along the "
                           "measured upstream spine. Use a 475 m cosine across the spine and taper end-to-end "
                           "within 1,500 m of the station; back off cuts for strict local D8. Native C2 is the floor."),
        depth_bound_scope=("Optimistic independent shoulder and floor choices, with no geometric coupling. "
                           "The bound supplies no authority to raise shoulders or cut below C2."),
    ))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for key in ("root", "work", "out"):
        p.add_argument("--"+key, type=Path, required=True)
    a = p.parse_args()
    a.out.mkdir(exist_ok=True)
    try:
        generate(a.root.resolve(), a.out)
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise
