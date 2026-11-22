"""Read both saved tiles and evaluate them against native controls and retained sonar."""
import numpy as np
import cearoi_world_stitch_lib_v1 as tiles

from diagnose import D, E, inventoried, output, read, save, sources, stats
from verify import route_controls, check_section


def same(a, b):
    return a.shape == b.shape and a.dtype == b.dtype and a.tobytes() == b.tobytes()


def errors(delta):
    return dict(n=len(delta), rmse_m=float(np.sqrt(np.mean(delta**2))),
                max_abs_m=float(np.max(abs(delta))))


def run(out):
    old_records, chart, sonar, _, rc = sources()
    build = read(D/'build_r1/out/JOINS.json')
    assert build['null_fields_byte_exact']
    old_proof = inventoried(E/'cj22', 'check_r3/out/VERIFY.json')
    _, classes, lakes, terrain, path, _, route = route_controls()
    targets = {v['m']:v['z_m'] for v in inventoried(E/'bh21','measure_r2/out/PROFILE.json')}
    holes = {tuple(v['xy_center']) for v in inventoried(E/'sl22','missing_r2/out/MISSING.json')['bins']}
    changed = {'shelf_bed_m','shelf_native_bed_m','shelf_supported_mean_m','shelf_face_bed_m'}
    records = build['records']
    assert len(records) == len(old_records) == 2
    results = {}
    shared = None
    for rec, base in zip(records, old_records):
        assert rec['tile_id'] == base['tile_id']
        f, m = tiles.read_tile(D/'build_r1/out'/rec['file'])
        old, om = tiles.read_tile(E/'cj22/build_r1/out'/base['file'])
        assert tiles.verify_committed(D/'build_r1/out', rec, sorted(f)) == (True, 'ok')
        assert tiles.verify_committed(E/'cj22/build_r1/out', base, sorted(old)) == (True, 'ok')
        controls = m['far_face_edge_controls']
        assert controls['input_tile_sha256'] == base['file_sha256']
        assert set(f) == set(old) and all(same(f[k], old[k]) for k in set(old)-changed)
        assert m['stage_m'] == 0 and np.array_equal(f['route_yx'], path)
        assert np.array_equal(f['route_height_m'], terrain[tuple(path.T)]) and len(path)-1 == 6
        for key, src in [('native_class',classes),('lake_id',lakes),('parent_height_m',terrain)]:
            np.testing.assert_array_equal(f[key], src[f['source_y'],f['source_x']])
        section = check_section(f, m, targets)
        pitch = m['pitch_m']
        end = 5*pitch
        t = f['shelf_face_across_m']
        wet = f['shelf_face_valid']
        row, col = rc(end, t)
        survey = sonar[row,col]
        assert np.array_equal(np.isfinite(survey), wet)
        face = f['shelf_face_bed_m']
        before = old['shelf_face_bed_m']
        assert np.array_equal(np.isfinite(face), wet) and wet.sum() == 249
        centers = np.arange(5)*pitch
        fit_t = np.r_[t[0],centers,t[-1]]
        fit_rc = rc(end, fit_t)
        fit_z = sonar[fit_rc]
        np.testing.assert_allclose(face[wet], np.interp(t[wet],fit_t,fit_z),rtol=0,atol=1e-12)
        fit_pixels = set(zip(*fit_rc))
        independent = wet & np.array([(y,x) not in fit_pixels for y,x in zip(row,col)])
        n = str(f['native_class'].shape[0])
        previous = old_proof['fixtures'][n]
        def compare(take):
            return {label:stats(t[take],a[take]-survey[take]) for label,a in [('before',before),('after',face)]}
        scores = dict(all=compare(wet), withheld=compare(independent),
                      left=compare(wet & (t<0)), right=compare(wet & (t>centers[-1])))
        np.testing.assert_allclose(scores['all']['before']['rmse_m'],
                                   previous['face_model_minus_sonar']['rmse_m'],rtol=0,atol=1e-12)
        for group in ('all','withheld'):
            assert all(scores[group]['after'][k] < scores[group]['before'][k] for k in ('rmse_m','max_abs_m'))
        # Check the absolute locations of all missing bins and the entire modified area.
        rr, cc = np.indices(sonar.shape)
        west, north = om['shelf_join']['bin_west_north']
        x, y = west+cc+0.5, north-rr-0.5
        dx0, dy0 = x-chart['survey_origin_xy'][0], y-chart['survey_origin_xy'][1]
        dy, dx = chart['axis_rc_per_m']
        s, cr = dx*dx0-dy*dy0, dy*dx0+dx*dy0
        labels, good, image = f['shelf_native_index'], f['shelf_bed_valid'], f['shelf_bed_m']
        masked = (labels>=0) & ~good
        assert set(zip(x[masked],y[masked])) == holes and int(masked.sum()) == 199
        assert good.sum() == 37300 and np.isnan(image[~good]).all() and (image[good]<=0).all()
        area = good & (s > centers[-1]) & ((cr<0)|(cr>centers[-1]))
        assert same(image[~area], old['shelf_bed_m'][~area])
        expected = old['shelf_bed_m'][area] + np.interp(s[area], [centers[-1],end], [0,1])*(
            np.interp(cr[area],fit_t,fit_z)-np.interp(cr[area],centers,fit_z[1:-1]))
        np.testing.assert_allclose(image[area], expected,rtol=0,atol=1e-12)
        for i,j in np.ndindex(5,5):
            a = good & (labels==5*i+j)
            assert a.sum() == f['shelf_native_count'][i,j]
            if a.any():
                np.testing.assert_allclose(image[a].mean(),f['shelf_native_bed_m'][i,j],rtol=0,atol=1e-10)
            else:
                assert np.isnan(f['shelf_native_bed_m'][i,j])
        np.testing.assert_allclose(image[good].mean(), f['shelf_supported_mean_m'][0],rtol=0,atol=1e-12)
        interior = area & np.isfinite(sonar)
        for r,c in fit_pixels:
            interior[r,c] = False
        strip_scores = {label:errors(a[interior]-sonar[interior]) for label,a in
                       [('before',old['shelf_bed_m']),('after',image)]}
        shelf = {k:a for k,a in f.items() if k.startswith('shelf_')}
        if shared is not None:
            assert all(same(a,shared[k]) for k,a in shelf.items())
        shared = shelf
        results[n] = dict(face=scores, taper_area_sonar=strip_scores, supported=int(good.sum()),
                          masked=int(masked.sum()), stage_cells=section['wet_stage_cells'],
                          interface_residuals=previous['interface_residuals'], edited_bins=int(area.sum()),
                          missing_face_offsets_m=t[~wet].tolist(), fit_positions_m=fit_t.tolist(),
                          fit_heights_m=fit_z.tolist())
    assert set(results)=={'120','240'}
    save(out/'VERIFY.json',dict(verified=True, shelf_fields_identical=True, route=route,fixtures=results))


if __name__ == '__main__':
    run(output())
