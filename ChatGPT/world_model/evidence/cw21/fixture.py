"""A bounded bank-uplift hypothesis around the actual D02 headwater."""
import argparse
from pathlib import Path

import numpy as np

from cearoi_metric_v1 import RADIUS_KM, unit_xyz
from world_model.evidence.sq21.axis import load_join, saved, upstream_front
from world_model.evidence.sq21.correct import taper, write
from world_model.evidence.tv21.find import position
from world_model.evidence.tv21.fixtures import supported_profile

D = Path(__file__).resolve().parent
EV = D.parent
SCALES = {"half": .5, "full": 1.}
RELIEF_M = 110.


def protected_routes(reader, graph, proof, station):
    floor_y, floor_x = station["station_chart_yx"]
    origin = (reader.cy + floor_y) * reader.context_w + reader.cx + floor_x
    basin, _ = upstream_front(reader, graph, origin)
    assert basin.size == 65
    # A frozen one-cell divide and each outside donor's winning receiver keep
    # water on its original side when the only proposed movement is upward.
    fringe = np.unique(np.concatenate([basin + dy * reader.context_w + dx
        for dy in (-1, 0, 1) for dx in (-1, 0, 1)]))
    held = set(fringe.tolist()) | set(graph[fringe].tolist()) | set(saved.walk(graph, origin))
    for group in ("current_seam", "historical_seam", "immutable_exceptions", "witnesses"):
        for row in proof[group]:
            start = reader.fine_center(reader.native_id(row["origin_yx"]))
            held.update(saved.walk(graph, start))
    return np.array(sorted(held), dtype=int)


def bank_shape(reader, station, bounds):
    # The measured section is the normal to the saved channel's 500 m tangent.
    points = np.asarray(station["profile_chart_yx"])
    section = unit_xyz(*position(reader, *points[[0, 40, 80]].T))
    center = section[1]
    normal = section[2] - section[0]
    normal -= center * (normal @ center)
    normal /= np.linalg.norm(normal)
    along = np.cross(center, normal)
    y0, y1, x0, x1 = bounds
    yy, xx = np.ogrid[y0:y1, x0:x1]
    local = (unit_xyz(*position(reader, yy, xx)) - center) * (1000. * RADIUS_KM)
    across = abs(local @ normal)
    reach = abs(local @ along)
    # Physical footprint fits both fixtures. Four 50 m samples resolve the
    # bank ramp. Contact, upstream reach end and lateral rim feather to zero.
    return taper(across / 200.) * taper((2300. - across) / 300.) * taper((500. - reach) / 300.)


def apply_banks(baseline, parent, halo, fixed, weight, receivers, strength=0.):
    if strength == 0.:
        return baseline.copy(), 0
    height = halo.copy()
    field = height[1:-1, 1:-1]
    room = np.maximum(0., parent + RELIEF_M - baseline)
    field[:] = baseline + strength * weight * room
    field[fixed] = baseline[fixed]
    # A lower neighbor suffices for strict drainage. If a new pit appears,
    # reopen its saved descent, ending as soon as any lower neighbor exists.
    # Lowering a neighbor can only improve the other donors' local descent.
    h, w = field.shape
    repairs = 0
    for y0, x0 in np.ndindex(h, w):
        y, x = y0, x0
        while height[y:y+3, x:x+3].min() >= field[y, x]:
            dy, dx = receivers[y, x]
            if dy == dx == 0:
                break  # Existing sanctioned terminal, checked on independent readback.
            ty, tx = y + dy, x + dx
            assert 0 <= ty < h and 0 <= tx < w and not fixed[ty, tx]
            target = np.nextafter(field[y, x], -np.inf)
            assert target >= baseline[ty, tx]
            field[ty, tx] = target
            repairs += 1
            y, x = ty, tx
    return field.copy(), repairs


def run(root, out):
    fixtures = EV / "tv21/fixtures_r1/out"
    inventory = saved.read(EV / "tv21/checkpoint/RETENTION.json")
    pins = {r["path"]: r["sha256"] for r in inventory["files"]}
    spec = fixtures / "FIXTURES.json"
    definition = saved.read(saved.pinned(spec, pins[spec.relative_to(root).as_posix()]))
    station = definition["selected"]
    reader, terrain, proof = load_join(root)
    halo = reader.base.copy()
    halo[1:-1, 1:-1] = terrain
    graph = reader.baseline.copy()
    reader.set_local(graph, halo, (0, reader.h, 0, reader.w))
    protect = protected_routes(reader, graph, proof, station)
    cases = []
    for original in definition["cases"]:
        bounds = original["bounds"]
        y0, y1, x0, x1 = bounds
        ids = reader.chart_indices(bounds)
        next_y, next_x = np.divmod(graph[ids], reader.context_w)
        yy, xx = np.ogrid[y0:y1, x0:x1]
        receivers = np.stack([next_y-reader.cy-yy, next_x-reader.cx-xx], axis=-1)
        with np.load(saved.pinned(fixtures/original["input_file"], original["input_sha256"])) as inp:
            base, parent = inp["baseline"], inp["parent"]
            locks = np.isin(ids, protect) | inp["fixed"]
            weight = bank_shape(reader, station, bounds)
            assert np.all(weight[inp["crop_ring"]] == 0.)
            rec = dict(name=original["name"], bounds=bounds, cells=base.size, settings={})
            for label, strength in {"null": 0., **SCALES}.items():
                field, repairs = apply_banks(base, parent, inp["halo"], locks, weight, receivers, strength)
                assert np.array_equal(field[locks].view("u8"), base[locks].view("u8"))
                assert np.all(field >= base) and np.all(field <= np.maximum(base, parent+RELIEF_M))
                p = out / f"{label}_{original['name']}.npy"
                np.save(p, field, allow_pickle=False)
                profile = supported_profile(field, inp["primary_fixed"], inp["profile_chart_yx"], bounds)
                rec["settings"][label] = dict(file=p.name, sha256=saved.digest(p), measure=profile["measure"],
                    cells_changed=int(np.count_nonzero(field!=base)), strict_descent_repairs=repairs,
                    cells_above_previous_toe_ceiling=int(np.count_nonzero(field>inp["structural_ceiling_m"])),
                    max_added_m=float(np.max(field-base)))
            cases.append(rec)
    write(out/"FIXTURES.json", dict(cases=cases, source_sha256=proof["terrain"]["file_sha256"],
          settings=SCALES, bounded_only=True, attempt_27_held=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key in ("root","work","out"):
        parser.add_argument("--"+key, required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True)
    run(args.root, args.out)
