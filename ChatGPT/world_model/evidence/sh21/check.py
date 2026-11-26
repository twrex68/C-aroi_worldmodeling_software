"""Independent saved-file check of native ownership, marine support and connectivity.

REUSE CHECK: the fixture calls the legacy stitch accumulator and tile writer.
This reader uses an independent lattice-area sum, component labels and an
analytic cross-break section; it never calls the fixture or its constructor.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy import ndimage
import cearoi_metric_v1 as planet


def inspect_tile(path, record):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == record["file_sha256"]
    with np.load(path, allow_pickle=False) as archive:
        meta = json.loads(str(archive["_meta"]))
        f = {key: archive[key] for key in archive.files if key != "_meta"}
    n, _ = meta["native_shape"]
    blocked = meta["strait_blocked"]
    assert record["tile_id"] == f"{n}_{'closed' if blocked else 'open'}"
    ids, classes, z = f["land_id"], f["native_class"], f["land_height_m"]
    wet, fresh, dry = classes == 0, classes == 2, classes == 4
    assert ids.shape == classes.shape == z.shape == (n, n)
    assert np.array_equal(ids == 0, wet) and np.isin(classes, [0, 2, 4]).all()
    assert fresh.sum() == 1 and np.array_equal(np.isnan(z), wet)
    assert np.all(z[fresh] == 1.5) and np.all(z[(ids == 11) & dry] == 9)
    assert np.all(z[ids == 12] == 9) and np.all(z[ids == 31] == 7)
    components, _ = ndimage.label(ids > 0, np.ones((3, 3), bool))
    island = np.argwhere(ids == 31)
    assert island.shape == (1, 2) and np.sum(components == components[tuple(island[0])]) == 1
    # Test the real connectivity question across the entire chart, including its boundaries.
    routes = {}
    for connectivity, structure in ((4, ndimage.generate_binary_structure(2, 1)), (8, np.ones((3, 3)))):
        labels, count = ndimage.label(wet, structure)
        reaches = bool(labels[0, 0] == labels[-1, -1] != 0)
        assert reaches == (not blocked) and count == (2 if blocked else 1)
        routes[connectivity] = reaches

    # Independent spherical strip areas, reduced by reshape (the builder uses the stitch kernel).
    angular_step = meta["dlat_deg"]
    edges = np.deg2rad(meta["lat_n"] - np.arange(n + 1) * angular_step)
    weights = np.broadcast_to((np.sin(edges[:-1]) - np.sin(edges[1:]))[:, None], wet.shape)
    def summed(a):
        return a.reshape(n//5, 5, n//5, 5).sum(axis=(1, 3))
    errors = []
    for name, mask in (("f_ocean", wet), ("f_lake", fresh), ("f_dry", dry)):
        errors.append(float(abs(f[name] - summed(weights * mask) / summed(weights)).max()))
    assert max(errors) < 1e-10 and np.max(abs(f["f_ocean"] + f["f_lake"] + f["f_dry"] - 1)) < 1e-12

    shelf, basin = f["shelf_bed_m"], f["basin_bed_m"]
    split = meta["break_row"]
    assert shelf.shape == (n//5, n//5) and basin.shape == (n//20, n//20)
    support = np.isfinite(shelf).repeat(5, 0).repeat(5, 1)
    deep = np.isfinite(basin).repeat(20, 0).repeat(20, 1)
    assert np.all((support.astype(int)+deep.astype(int))[wet] == 1)
    assert np.array_equal(np.isfinite(shelf), (summed(wet) > 0) & (np.arange(n//5)[:, None] < split//5))
    assert not deep[:split].any() and deep[split:].all()
    assert np.all(shelf[np.isfinite(shelf)] < 0) and np.all(basin[np.isfinite(basin)] < 0)
    # Linear extrapolation from each side to the same physical interface face.
    a, b = split//5, split//20
    shelf_face = 1.5*shelf[a-1] - .5*shelf[a-2]
    basin_face = (1.5*basin[b] - .5*basin[b+1]).repeat(4)
    mismatch = float(abs(shelf_face-basin_face).max())
    dy_m = np.deg2rad(angular_step) * planet.RADIUS_KM * 1000
    dx_max = np.deg2rad(meta["dlon_deg"]) * planet.RADIUS_KM * 1000 * np.cos(edges[-1])
    assert max(dy_m, dx_max) <= 50 and mismatch < 1e-10
    np.testing.assert_allclose(shelf_face, -8 - .002*split*dy_m, atol=1e-10, rtol=0)
    c = tuple(island[0] // 5)
    assert 0 < f["f_dry"][c] < .5
    return f, dict(route_by_neighbors=routes, one_cell_island=True, freshwater_stage_m=float(z[fresh][0]),
                   max_fraction_error=max(errors), shelf_to_basin_face_mismatch_m=mismatch,
                   island_shelf_cell_dry_fraction=float(f["f_dry"][c]), marine_cells=int(wet.sum()),
                   ns_cell_m=dy_m, maximum_ew_cell_m=float(dx_max))


def main():
    parser = argparse.ArgumentParser()
    for key in ("root", "work", "out"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    src = Path(__file__).parent / "fixture_r1/out"
    results, cases = {}, {}
    for rec in json.loads((src / "TILES.json").read_text()):
        fields, row = inspect_tile(src / rec["file"], rec)
        results[rec["tile_id"]], cases[rec["tile_id"]] = row, fields
    for n in (120, 240):
        opened, closed = cases[f"{n}_open"], cases[f"{n}_closed"]
        for key in ("f_dry", "f_ocean", "f_lake", "shelf_bed_m", "basin_bed_m"):
            assert opened[key].tobytes() == closed[key].tobytes(), key
        assert not np.array_equal(opened["native_class"], closed["native_class"])
    args.out.mkdir(exist_ok=True, parents=True)
    (args.out / "VERIFY.json").write_text(json.dumps(dict(verified=True, cases=results,
        coarse_fields_identical_for_opposite_connectivity=True, native_topology_discriminates=True),
        indent=2) + "\n")


if __name__ == "__main__":
    main()
