"""Independent readback of the 50 m fork and the short, parallel cuts on its dry walls."""
import argparse
import json
import os
from pathlib import Path
import traceback

import numpy as np
import rasterio
from scipy import ndimage

from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'fv31'
PITCH = 50.
# Pixel windows on the delivered v4 plate, north up. They are fixed before reading v5.
WINDOWS = {
    'southwest wall': (278, 434, 7, 214),
    'north-central wall': (5, 106, 260, 382),
    'west wall': (100, 270, 5, 99),
}


def latest_build():
    receipts = HERE.glob('build_r*/out/BUILD.json')
    return max(receipts, key=lambda p: int(p.parents[1].name.rsplit('_r', 1)[1]))


def read_raster(path):
    with rasterio.open(path) as ds:
        assert ds.shape == (440, 520) and ds.count == 2 and ds.res == (PITCH, PITCH)
        assert ds.dtypes == ('float32', 'float32') and ds.nodata == -9999.
        assert ds.transform.e == -PITCH and ds.transform.b == ds.transform.d == 0.
        assert ds.crs and ds.descriptions == ('Terrain or bed elevation (m)', 'Water surface (m)')
        assert ds.units == ('m', 'm')
        bands = ds.read()
        assert np.isfinite(bands).all() and np.all(bands[0] != ds.nodata)
        return bands, ds.transform, ds.crs


def cells(xy, transform, shape):
    rows, cols = rasterio.transform.rowcol(transform, xy[:, 0], xy[:, 1])
    rows, cols = np.asarray(rows), np.asarray(cols)
    inner = (rows >= 0) & (rows < shape[0]) & (cols >= 0) & (cols < shape[1])
    return rows[inner], cols[inner]


def directional_texture(z):
    """Steerable local structure tensor for narrow, directionally persistent relief.

    Two Gaussian bands isolate short relief before differentiating. Tensor averaging
    covers a 200 m radius (one standard deviation). The eightfold harmonic gives
    equal weight to the grid's N/S, E/W and diagonal directions. Features halfway
    between them get zero grid weight. Strength retains units of metres per 50 m.
    """
    responses = {}
    for label, small, large in [('fine', .75, 2.4), ('medium', 1.6, 4.8)]:
        band = ndimage.gaussian_filter(z, small) - ndimage.gaussian_filter(z, large)
        dy, dx = np.gradient(band)
        xx = ndimage.gaussian_filter(dx*dx, 4.)
        yy = ndimage.gaussian_filter(dy*dy, 4.)
        xy = ndimage.gaussian_filter(-dx*dy, 4.)  # row axis points south
        total = xx+yy
        coherence = np.hypot(xx-yy, 2.*xy)/np.maximum(total, 1.e-12)
        angle = .5*np.arctan2(2.*xy, xx-yy)
        grid = .5*(1.+np.cos(8.*angle))
        aligned = np.sqrt(total)*coherence
        responses[label] = (aligned*grid, aligned*(1.-grid), band)
    return responses


def terrain_metrics(old, new, dry):
    # Keep ocean values and the artificial crop edges out of all rake stencils.
    interior = ndimage.distance_transform_edt(np.pad(dry, 1))[1:-1, 1:-1] > 22.
    masks = {'all interior dry ground': interior}
    for name, (r0, r1, c0, c1) in WINDOWS.items():
        mask = np.zeros_like(dry)
        mask[r0:r1, c0:c1] = interior[r0:r1, c0:c1]
        assert mask.sum() >= 30, name
        masks[name] = mask
    before, after = directional_texture(old), directional_texture(new)
    reports = {}
    for name, mask in masks.items():
        metrics = {}
        for scale in before:
            old_grid = before[scale][0][mask]
            # Preselect strong v4 sites once. Also measure the whole window in both
            # versions so moving the artificial grooves elsewhere remains visible.
            reference = old_grid >= np.percentile(old_grid, 90.)
            pair = []
            for fields in (before[scale], after[scale]):
                grid, oblique, band = (v[mask] for v in fields)
                pair.append(dict(grid_strength_p90=float(np.percentile(grid, 90.)),
                                 grid_strength_at_v4_strong_sites_mean=float(grid[reference].mean()),
                                 oblique_strength_p90=float(np.percentile(oblique, 90.)),
                                 bandpass_rms_m=float(np.sqrt(np.mean(band**2)))))
            metrics[scale] = dict(v4=pair[0], v5=pair[1])
        reports[name] = dict(samples=int(mask.sum()), bands=metrics)
    base = reports['southwest wall']['bands']['fine']['v4']
    trial = reports['southwest wall']['bands']['fine']['v5']
    improved = trial['grid_strength_at_v4_strong_sites_mean'] < base['grid_strength_at_v4_strong_sites_mean']
    # Broad topographic comparison uses independently filtered relief with the
    # identical shoreline on both panels. Heights from the sea are excluded.
    broad = {}
    for span in (500., 1000., 2000.):
        sigma = span/PITCH
        support = ndimage.gaussian_filter(dry.astype(float), sigma)
        surfaces = [ndimage.gaussian_filter(np.where(dry, z, 0.), sigma) / np.maximum(support, 1.e-12)
                    for z in (old, new)]
        a, b = (z[interior] for z in surfaces)
        broad[str(int(span))] = dict(correlation=float(np.corrcoef(a, b)[0, 1]),
            rms_change_m=float(np.sqrt(np.mean((b-a)**2))), v4_relief_sd_m=float(np.std(a)),
            v5_relief_sd_m=float(np.std(b)))
    return reports, broad, improved


def run(out):
    project = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0, 0, 7572, 8192], root=project)
    store = Path(load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')['destination'])
    published = load_json(PREVIOUS/'export_r2/out/PUBLISHED.json')
    manifest_file = store/published['manifest']
    assert file_identity(manifest_file)['sha256'] == published['sha256']
    manifest = load_json(manifest_file)['files']
    previous_file = Path(published['terrain'])
    own_key = previous_file.relative_to(store).as_posix()
    assert file_identity(previous_file) == manifest[own_key]
    previous_restart_key, = [name for name in manifest if name.endswith('/source-and-restart.npz')]
    previous_restart = store/previous_restart_key
    assert file_identity(previous_restart) == manifest[previous_restart_key]
    receipt = latest_build()
    build = load_json(receipt)
    assert Path(build['baseline']).resolve() == previous_file.resolve()
    source, restart = Path(build['candidate']), Path(build['restart'])
    assert file_identity(source) == build['candidate_identity']
    restart_id = file_identity(restart)
    if 'restart_identity' in build:
        assert restart_id == build['restart_identity']
    old, affine, crs = read_raster(previous_file)
    new, other_affine, other_crs = read_raster(source)
    assert affine == other_affine and crs == other_crs
    np.testing.assert_array_equal(old[1], new[1])
    wet = old[1] != -9999.
    np.testing.assert_array_equal(old[0, wet], new[0, wet])
    assert np.all(new[1, wet] == 0.) and np.all(new[0, wet] < 0.) and np.all(new[0, ~wet] > 0.)
    groups, _ = ndimage.label(wet)
    edge = np.unique(np.r_[groups[0], groups[-1], groups[:, 0], groups[:, -1]])
    assert np.isin(groups[wet], edge).all()
    old_check = load_json(PREVIOUS/'check_r7/out/CHECK.json')
    assert old_check['candidate_identity'] == manifest[own_key]
    fr, fc = cells(np.array([old_check['fork_xy']]), affine, wet.shape)
    assert len(fr) == 1 and new[0, fr, fc].item() == old_check['fork_bed_m']
    fork_group = groups[fr, fc].item()
    shape_receipt = load_json(HERE.parent/'fv30/build_r3/out/BUILD.json')
    with np.load(previous_restart) as previous, np.load(restart) as current:
        for key in ('anchor_xy', 'protected', 'candidate_wet'):
            np.testing.assert_array_equal(previous[key], current[key])
        np.testing.assert_array_equal(current['candidate_wet'], wet)
        hard = previous['protected'].astype(bool)
        np.testing.assert_array_equal(old[:, hard], new[:, hard])
        counts = {}
        main_routes = {item['name']:item['connected_fine_stations'] for item in old_check['connected_approaches']}
        with np.load(store/shape_receipt['sources']['profiles']) as controls:
            chainages = controls['chainage_m']
            limits = controls['feature_offsets']
            for feature in shape_receipt['features']:
                if feature['role'] > 4:
                    continue
                number = feature['i']
                path_key = str(number)
                path = previous[path_key]
                if path_key in current:
                    np.testing.assert_array_equal(current[path_key], path)
                lo, hi = limits[number:number+2]
                xy = np.column_stack([np.interp(chainages[lo:hi], path[:, 0], path[:, j]) for j in (1, 2)])
                rows, cols = cells(xy, affine, wet.shape)
                assert np.all(wet[rows, cols]), feature['id']
                rr, cc = cells(path[:, 1:3], affine, wet.shape)
                connected = int((groups[rr, cc] == fork_group).sum())
                if feature['id'] in main_routes:
                    assert connected == len(rr) == main_routes[feature['id']], feature['id']
                counts[feature['id']] = dict(drawn_stations_inside=len(rows), axis_stations_inside=len(rr),
                                              inside_connected_to_fork=connected)
        anchors = len(previous['anchor_xy'])
    dry = ~wet
    delta = new[0, dry].astype(float) - old[0, dry]
    assert np.any(np.abs(delta) > .01), 'No physical dry relief change'
    wall, broad, better = terrain_metrics(old[0].astype(float), new[0].astype(float), dry)
    def dry_depressions(heights):
        neighbours=np.ones((3,3),bool);neighbours[1,1]=False
        edge=ndimage.minimum_filter(heights,footprint=neighbours,mode='nearest')-heights
        return dry & (edge>.05)
    old_pits=dry_depressions(old[0]);new_pits=dry_depressions(new[0])
    result = dict(status='PASS', build_receipt=str(receipt), baseline=str(previous_file),
        dry_depressions_5cm=dict(previous=int(old_pits.sum()),candidate=int(new_pits.sum()),
                                 new_locations=int((new_pits&~old_pits).sum())),
        baseline_identity=manifest[own_key], candidate=str(source), candidate_identity=file_identity(source),
        restart_identity=restart_id, registry=declared.record()['registry_sha256'],
        wet_bed_and_stage_exact=int(wet.sum()), dry=int(dry.sum()), dry_changed_over_cm=int((abs(delta)>.01).sum()),
        dry_delta_p50_p90_p99_max_m=np.percentile(abs(delta), [50, 90, 99, 100]).tolist(),
        protected_exact=int(hard.sum()), stage_m=0., fork_bed_m=float(new[0, fr, fc].item()),
        anchor_count=anchors, six_drawn_features=counts, enclosed_sea_cells=0,
        southwest_fine_grid_response_reduced=better, windows=wall, macrorelief_by_gaussian_sigma_m=broad,
        interpretation='Directional texture is a proxy for carving marks. Natural aligned rock can contribute. '
            'All window masks and v4 strong-site selections are identical between panels.')
    assert len(counts) == 6
    out.mkdir(parents=True, exist_ok=True)
    (out/'CHECK.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', required=True, type=Path)
    args, _ = parser.parse_known_args()
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        run(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
