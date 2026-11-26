"""Bounded D02 corridor sharpening on the saved attempt-26 native surface."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import traceback

import numpy as np
from numba import njit

from cearoi_erosion_v4 import D8_DX, D8_DY, _heap_pop, _heap_push
from cearoi_metric_v1 import gc_km
from cearoi_s12_sheet_geom_v3 import sheet_geom


EVIDENCE = Path("ChatGPT/world_model/evidence")
PREFLIGHT_SHA256 = "448c84dcf1ef8c0c37903e3dd8b9c249f40899d2571cbdfbbad1b0b87ced9fe5"
VERIFY_SHA256 = "b201ced9648fef5085b95b48afb7a9432be4eebfd6908c9c96b69a9cb91dad96"
GENERATION_SHA256 = "f63596451befe37909640c848341b701369b7f11e44521f60a6f296a6c4e9af8"
AXIS_SHA256 = "75bbc0beb6c35b6de09a6fa776ba476fa9b78e811a4699cc8b08a633e0711818"
SETTINGS = {"A": .65, "B": 1.0}
SIZES = {"small": (80, 72), "large": (112, 46)}
CORRIDOR_RADIUS_M = 475.
CORRIDOR_CENTER_OFFSET_M = 100.
CORRIDOR_FIRST_COL, CORRIDOR_LAST_COL = 96, 372


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def array_sha(array):
    return hashlib.sha256(np.ascontiguousarray(array).view(np.uint8)).hexdigest()


def write(path, record):
    path.write_text(json.dumps(record, indent=2, allow_nan=False)+"\n", encoding="utf8")


@njit
def retain_descending_cut(old, desired):
    """Find the deepest feasible cut under the requested envelope and frozen rim.

    Grow backward from unchanged cells in ascending height order. Once a new
    sample has a lower neighbor, no later processed neighbor can give it a
    lower admissible height. The saved surface is the upper bound everywhere.
    Unchanged cells keep their original downhill neighbor because no cell is
    raised. New receiver choices are left to independent physical D8 readback.
    """
    h, w = old.shape
    old, desired = old.ravel(), desired.ravel()
    result = np.full(old.size, np.inf)
    heap_value = np.empty(old.size, dtype=np.float64)
    heap_cell = np.empty(old.size, dtype=np.int32)
    count = 0
    for here in range(old.size):
        if desired[here] == old[here]:
            result[here] = old[here]
            count = _heap_push(heap_value, heap_cell, count, old[here], here)
    while count:
        below, donor, count = _heap_pop(heap_value, heap_cell, count)
        y, x = divmod(donor, w)
        for dy, dx in zip(D8_DY, D8_DX):
            ty, tx = y+dy, x+dx
            if not (0 <= ty < h and 0 <= tx < w):
                continue
            there = ty*w+tx
            if np.isfinite(result[there]):
                continue
            stage = max(desired[there], np.nextafter(below, np.inf))
            if stage <= old[there]:
                result[there] = stage
                count = _heap_push(heap_value, heap_cell, count, stage, there)
    return result.reshape((h, w))


def taper(t):
    t = np.clip(t, 0., 1.)
    return t*t*(3.-2.*t)


def altitude_bounds(parent, baseline, fixed, toe, width_m, relief):
    """Actual cut floor and optimistic nominal structural ceiling for profiling."""
    floor = parent.copy()
    floor[fixed] = baseline[fixed]
    coarse32 = parent.astype(np.float32)
    uplift = relief*taper(toe/width_m)
    without_incising32 = (coarse32.astype(np.float64)+uplift).astype(np.float32)
    ceiling = np.maximum(baseline, parent+(without_incising32.astype(np.float64)-coarse32))
    ceiling[fixed] = baseline[fixed]
    return floor, ceiling


def corridor(geo, binding, bounds, axis_row, station_col, *, active):
    """Fixed narrow transverse footprint with physical smooth taper toward both ends."""
    y0, y1, x0, x1 = bounds
    ny, _, nx, _ = binding["window"]
    sy, sx = binding["subdivisions"]
    rows = ny+(np.arange(y0, y1)[:, None]-sy//2)/sy
    cols = nx+(np.arange(x0, x1)[None, :]-sx//2)/sx
    center_y = ny+(axis_row-sy//2)/sy
    lat, lon = geo.latlon(rows, cols)
    axis_lat, axis_lon = geo.latlon(center_y, cols)
    cross = np.sign(rows-center_y)*1000.*gc_km(axis_lat, axis_lon, lat, lon)
    toe_lon = nx+(389-sx//2)/sx
    toe = 1000.*gc_km(lat, lon, *geo.latlon(rows, toe_lon))
    toe[:, -1] = 0.
    north_start = nx+(CORRIDOR_FIRST_COL-sx//2)/sx
    north_end = nx+(CORRIDOR_LAST_COL-sx//2)/sx
    section_col = nx+(station_col-sx//2)/sx
    span_left = 1000.*gc_km(*geo.latlon(rows, north_start), *geo.latlon(rows, section_col))
    span_right = 1000.*gc_km(*geo.latlon(rows, section_col), *geo.latlon(rows, north_end))
    along_left = np.sign(cols-north_start)*1000.*gc_km(*geo.latlon(rows, north_start), lat, lon)
    along_right = np.sign(north_end-cols)*1000.*gc_km(lat, lon, *geo.latlon(rows, north_end))
    along = taper(along_left/span_left)*taper(along_right/span_right)
    offset = np.abs(cross-CORRIDOR_CENTER_OFFSET_M)
    transverse = np.where(offset < CORRIDOR_RADIUS_M, .5*(1.+np.cos(np.pi*offset/CORRIDOR_RADIUS_M)), 0.)
    weights = np.ascontiguousarray(along*transverse)
    if not active:
        weights.fill(0.)
    return cross, toe, weights


def sharpen(baseline, cut_floor, fixed, weights, strength=None):
    """One optional share of existing uplift, returned as a native float64 field."""
    if strength is None:
        return baseline.copy(), dict(changed_cells=0, raised_from_desired_cells=0, null=True)
    assert 0. < strength <= 1.
    desired = np.maximum(cut_floor, baseline-strength*weights*(baseline-cut_floor))
    np.copyto(desired, baseline, where=fixed | (weights == 0.))
    if np.array_equal(desired, baseline):
        return baseline.copy(), dict(changed_cells=0, raised_from_desired_cells=0, null=False)
    result = retain_descending_cut(np.ascontiguousarray(baseline), np.ascontiguousarray(desired))
    assert np.isfinite(result).all()
    assert np.all(result >= desired) and np.all(result <= baseline)
    assert np.array_equal(result[fixed].view(np.uint64), baseline[fixed].view(np.uint64))
    return result, dict(changed_cells=int(np.count_nonzero(result != baseline)),
                        raised_from_desired_cells=int(np.count_nonzero(result > desired)), null=False,
                        maximum_cut_m=float(np.max(baseline-result)),
                        maximum_requested_cut_m=float(np.max(baseline-desired)))


def profiles(section, cross, datum, column):
    data = np.interp(section.OFFSETS, cross[:, column], datum[:, column])
    return section.add_row(data)


def headroom(section, cross, floor, ceiling, col, fixed):
    off = section.OFFSETS
    lo = np.interp(off, cross[:, col], floor[:, col])
    hi = np.interp(off, cross[:, col], ceiling[:, col])
    fixed_profile = fixed[:, col]
    matched = {}
    for span in (1000, 2000):
        within = np.abs(off) <= span
        left = np.median(hi[within & (off <= -.75*span)])
        right = np.median(hi[within & (off >= .75*span)])
        shoulder = float(min(left, right))
        possible_floor = float(lo[np.abs(off) < 400].min())
        matched[str(span)] = dict(optimistic_max_incision_m=shoulder-possible_floor, structural_shoulder_m=shoulder,
                                  lowest_allowed_floor_m=possible_floor,
                                  fixed_source_samples=int(np.count_nonzero((np.abs(cross[:, col]) <= span) & fixed_profile)))
    return matched


def compare(before, after):
    verdict = {}
    for span, initial in before["measure"].items():
        result = after["measure"][span]
        matched = initial["status"] == "measured" and result["status"] == "measured"
        narrower = bool(matched and result["width_m"] < initial["width_m"])
        deeper = bool(matched and result["incision_m"] > initial["incision_m"])
        verdict[span] = dict(baseline_status=initial["status"], corrected_status=result["status"],
                             narrower=narrower, deeper=deeper, both=narrower and deeper)
    return verdict


def generate(root, out):
    evidence = root/EVIDENCE
    jn = evidence/"jn21"
    source = jn/"candidate_r1/out"
    fixed_pins = {jn/"PREFLIGHT.json": PREFLIGHT_SHA256, jn/"verify_r1/out/VERIFY.json": VERIFY_SHA256,
                  source/"GENERATION.json": GENERATION_SHA256}
    for path, expected in fixed_pins.items():
        assert sha(path) == expected, path
    pre, verified, receipt = (read(path) for path in fixed_pins)
    axis_path = evidence/"sq21/axis_r1/out/AXIS.json"
    assert sha(axis_path) == AXIS_SHA256
    axes = read(axis_path)
    assert axes["attempt26_terrain_sha256"] == receipt["terrain_sha256"]
    fixed_pins[axis_path] = AXIS_SHA256
    assert verified["passed"] and verified["attempt"] == 26
    assert receipt["d02"]["width_m"] == 8000 and receipt["d02"]["relief_m"] == 110
    selected = {
        source/"TERRAIN.npy": receipt["terrain_sha256"], source/"FRONT.npy": receipt["front_sha256"],
        evidence/"rc21/chart_r2/out/CHART.npz": None, evidence/"rc21/bind_r1/out/C2.json": None,
        evidence/"rc21/verify_r3/out/OUTSIDE.npz": None,
        evidence/"fq21/measure_r1/out/MEASURES.json": None,
        root/"v3_new_world/modeling/scripts/cearoi_metric_v1.py": None,
        root/"v3_new_world/modeling/scripts/cearoi_s12_sheet_geom_v3.py": None,
        root/"v3_new_world/modeling/scripts/cearoi_erosion_v4.py": None,
    }
    for path, expected in selected.items():
        identity = pre["pinned"][path.relative_to(root).as_posix()] if expected is None else expected
        assert sha(path) == identity, path
        fixed_pins[path] = identity
    section_path = evidence/"jp21/sections.py"
    fixed_pins[section_path] = sha(section_path)
    spec = importlib.util.spec_from_file_location("existing_d02_sections", section_path)
    section = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(section)
    baseline = np.load(source/"TERRAIN.npy", mmap_mode="r", allow_pickle=False)
    front = np.load(source/"FRONT.npy", mmap_mode="r", allow_pickle=False)
    split = pre["plain_first_col"]
    assert baseline.dtype == np.float64 and baseline.shape == (2925, 1170) and split == 390
    assert baseline[:, :split].tobytes() == front.tobytes()
    with np.load(evidence/"rc21/chart_r2/out/CHART.npz", allow_pickle=False) as archive:
        parent, fixed_native, owner = archive["parent_halo_m"][1:-1, 1:-1], archive["fixed"], archive["owner"]
    binding = read(evidence/"rc21/bind_r1/out/C2.json")
    geo = sheet_geom("lp", *binding["shape"])
    records = []
    sizes = {}
    for axis, measured in zip(("north", "south"), verified["d02"]["candidate"]["profiles"]):
        axis_row, column = measured["axis_chart_row"], measured["station_chart_col"]
        assert (axis_row, column) == {"north": (382, 234), "south": (2542, 227)}[axis]
        for size, (radius, start_col) in SIZES.items():
            name = f"{axis}_{size}"
            bounds = [axis_row-radius, axis_row+radius+1, start_col, split]
            y0, y1, x0, x1 = bounds
            crop = np.s_[y0:y1, x0:x1]
            z, c2, fixed = baseline[crop].copy(), parent[crop].copy(), fixed_native[crop].copy()
            assert z.size <= 262144 and (owner[crop] == 8).all() and np.all(z >= c2)
            ring = np.zeros(z.shape, dtype=bool)
            ring[[0, -1], :] = True
            ring[:, [0, -1]] = True
            hold = fixed | ring
            cross, toe, weights = corridor(geo, binding, bounds, axis_row, column, active=axis == "south")
            assert (weights[ring] == 0.).all() and cross[0, column-x0] < -2000 < 2000 < cross[-1, column-x0]
            floor, ceiling = altitude_bounds(c2, z, hold, toe, receipt["d02"]["width_m"], receipt["d02"]["relief_m"])
            archive = out/f"INPUT_{name}.npz"
            arrays = dict(bounds=np.array(bounds, dtype=np.int64), parent=c2, baseline=z, fixed=hold,
                          primary_fixed=fixed, crop_ring=ring, halo=baseline[y0-1:y1+1, x0-1:x1+1].copy(),
                          cut_floor_m=floor, structural_ceiling_m=ceiling, corridor_weight=weights,
                          axis_row=np.array(axis_row, dtype=np.int64), station_col=np.array(column, dtype=np.int64))
            np.savez_compressed(archive, **arrays)
            null, null_report = sharpen(z, floor, hold, weights)
            assert null.dtype == np.float64 and null.tobytes() == z.tobytes()
            before = profiles(section, cross, z, column-x0)
            assert np.array_equal(before["elev_m"], measured["elev_m"])
            for span in ("1000", "2000"):
                assert before["measure"][span] == measured["measure"][span]
            case = dict(name=name, axis=axis, size=size, bounds=bounds, axis_chart_row=axis_row,
                        station_chart_col=column, parent_chart_custody=True, input_file=archive.name,
                        input_sha256=sha(archive), arrays_sha256={key: array_sha(val) for key, val in arrays.items()},
                        null_bit_exact=True, null_sha256=array_sha(null), null_report=null_report, baseline_profile=before,
                        pre_carve_profile=profiles(section, cross, c2, column-x0),
                        headroom=headroom(section, cross, floor, ceiling, column-x0, hold),
                        primary_fixed_cells=int(fixed.sum()), fixture_ring_cells=int(ring.sum()),
                        cells=z.size, settings={})
            for span, bound in case["headroom"].items():
                medians = [r["summary"][span]["incision_m"][1] for r in verified["d02"]["screening_references"]]
                minimum = min(medians)
                bound.update(shallowest_screening_reference_median_m=minimum,
                             deficit_to_shallowest_reference_median_m=max(0., minimum-bound["optimistic_max_incision_m"]))
            route = axes["witnesses"][axis]["saved_routing"]
            assert not route["in_connected_front_catchment"]
            case["hydraulic_witness_supported"] = route["in_connected_front_catchment"]
            case["distance_to_actual_seam_catchment_m"] = route["minimum_catchment_distance_m"]
            for label, strength in SETTINGS.items():
                revised, settings_report = sharpen(z, floor, hold, weights, strength)
                assert np.all(revised >= c2) and np.array_equal(revised[hold].view(np.uint64), z[hold].view(np.uint64))
                if axis == "north":
                    assert revised.tobytes() == z.tobytes()
                file = out/f"SETTING_{label}_{name}.npy"
                np.save(file, revised, allow_pickle=False)
                after = profiles(section, cross, revised, column-x0)
                case["settings"][label] = dict(file=file.name, sha256=sha(file), array_sha256=array_sha(revised),
                                               profile=after, profile_comparison=compare(before, after),
                                               no_below_c2_cells=True, controls_bit_exact=True, report=settings_report)
                if size == "small":
                    sizes[(axis, label)] = (bounds, revised)
                else:
                    b, smaller = sizes[(axis, label)]
                    overlap = revised[b[0]-y0:b[1]-y0, b[2]-x0:b[3]-x0]
                    case["settings"][label]["small_large_overlap_bit_exact"] = overlap.tobytes() == smaller.tobytes()
            records.append(case)
    assert read(evidence/"sq21/CONTROL.json")["attempts_started"] == 0
    write(out/"CORRECT.json", dict(
        schema="sq21-bounded-d02-corridor-v1", window_cases=records, settings=SETTINGS,
        source_sha256={path.relative_to(root).as_posix(): identity for path, identity in fixed_pins.items()},
        operator=dict(mode="release a share of existing structural uplift in a fixed tapered corridor",
                      scope="southern prototype profile only, outside its actual seam catchment",
                      center_offset_m=CORRIDOR_CENTER_OFFSET_M,
                      radius_m=CORRIDOR_RADIUS_M, taper_longitude_columns=[CORRIDOR_FIRST_COL, CORRIDOR_LAST_COL],
                      lower_bound="original C2 at each editable pixel",
                      upper_bound="saved attempt-26 at each pixel",
                      lower_neighbor_policy="Keep unchanged cells. Clip cuts to the deepest requested height admitting a strict local D8 drop."),
        profile_contract="Frozen straight witnesses at original station columns, original 50 m offsets, both 2 and 4 km full spans.",
        boundary_condition="Integrate one candidate window into the hash-bound saved attempt-26 join. All other terrain and pinned exterior are unchanged.",
        maximum_depth_bound="Pointwise C2 lower height and nominal unincised structural uplift ceiling, fixed where required. No flow or half-width coupling is assumed. The bound is deliberately optimistic.",
        candidate_attempts_started=0, full_front_built=False, science_accepted=False,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key in ("root", "work", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True)
    try:
        generate(args.root.resolve(), args.out)
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise
