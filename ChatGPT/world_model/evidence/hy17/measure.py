"""Authorized retained-data hypsometry check; no construction or image output.

Reuse sm17 identities, qualified read_frame/_comparison_support, district
descriptor measurement, ri16 saved journal and v141 registered geometry.
Primary scale 1 km; fixed sensitivity scales .5/2 km, origins 0/500 m,
1 km centre stride. No selected best scale, new thresholds or fitted form.
"""
import argparse
import hashlib
import json
from pathlib import Path
import time
import traceback

import numpy as np
from world_model import district_descriptors as dd, reference_use
from world_model.tools.qualify_reference_use import read_frame


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def independent_window_check(z, mask, spacing):
    """Direct scalar bilinear oracle, no producer integral image or helper.

    A single-centre call compares with explicit enumeration of every native
    contributor and arithmetic mean/range of all 441 reconstructed samples.
    """
    dy, dx = spacing if not np.isscalar(spacing) else (spacing, np.full(z.shape[0], spacing))
    dx = np.broadcast_to(dx, (z.shape[0],))
    checked = accepted = 0
    max_error = 0.
    # Deterministic positions, including holes. No search for good-looking terrain.
    for f in (.2, .4, .6, .8):
        row = int((z.shape[0]-1)*f)
        col = int((z.shape[1]-1)*f)
        yp = row+np.arange(-500., 501., 50.)/dy
        xp = col+np.arange(-500., 501., 50.)/dx[row]
        yp = np.where(np.abs(yp-np.rint(yp)) < 1e-10, np.rint(yp), yp)
        xp = np.where(np.abs(xp-np.rint(xp)) < 1e-10, np.rint(xp), xp)
        ylo, yhi = int(np.floor(yp[0])), int(np.ceil(yp[-1]))
        xlo, xhi = int(np.floor(xp[0])), int(np.ceil(xp[-1]))
        valid = ylo >= 0 and xlo >= 0 and yhi < z.shape[0] and xhi < z.shape[1]
        valid = valid and all(bool(mask[i, j]) for i in range(ylo, yhi+1) for j in range(xlo, xhi+1))
        # Restrict the caller's centre grid to this one centre, but retain context.
        stride = float(max(z.shape[0]*dy, z.shape[1]*dx.max())+1000.)
        measured = dd.hypsometric_comparison(z, mask, spacing, stride_m=stride,
                                             origin_m=(row*dy, col*dx[row]))
        assert measured['complete_windows'] == int(valid)
        checked += 1
        if not valid:
            continue
        values = []
        for yy in yp:
            for xx in xp:
                iy, jy, ix, jx = int(np.floor(yy)), int(np.ceil(yy)), int(np.floor(xx)), int(np.ceil(xx))
                fy, fx = yy-iy, xx-ix
                values.append((1-fy)*((1-fx)*float(z[iy, ix])+fx*float(z[iy, jx]))
                              +fy*((1-fx)*float(z[jy, ix])+fx*float(z[jy, jx])))
        low, high = min(values), max(values)
        actual = measured['summaries']['raw']['all']
        assert abs(actual['relief_p10_p50_p90_m'][1]-(high-low)) < 1e-9
        if high-low > 1e-9:
            hi = (sum(values)/len(values)-low)/(high-low)
            error = abs(actual['hi_p10_p50_p90'][1]-hi)
            max_error = max(max_error, error)
            assert error < 1e-10
        accepted += 1
    return dict(positions=checked, complete=accepted, max_hi_error=max_error)


def main():
    p = argparse.ArgumentParser()
    for key in ('root', 'work', 'out'):
        p.add_argument('--'+key, type=Path, required=True)
    a = p.parse_args(); a.work.mkdir(); a.out.mkdir()
    root = a.root.resolve(); here = Path(__file__).resolve().parent
    read = lambda path: json.loads(path.read_text(encoding='utf-8-sig'))
    inputs = {}
    def bind(path, expected=None):
        path = (root/path).resolve(); key = path.relative_to(root).as_posix()
        if key not in inputs:
            inputs[key] = dict(sha256=digest(path), bytes=path.stat().st_size)
        assert expected is None or inputs[key]['sha256'] == expected, key
        return path
    def bound(item):
        return bind(item['path'], item['sha256'])
    def save(name, value):
        with (a.out/name).open('x', encoding='utf-8') as f:
            json.dump(value, f, indent=2, allow_nan=False); f.write('\n')
    start = time.perf_counter()
    try:
        bind(Path(__file__)); bind(Path(dd.__file__)); bind(Path(reference_use.__file__))
        bind('ChatGPT/world_model/tools/qualify_reference_use.py')
        config = read(bind(here/'CONFIG.json'))
        assert config['constructor_calls_authorized'] == 0
        analytical = {}
        for scale in config['scales_m']:
            axis = np.arange(-scale/2., scale/2.+1., 50.)
            y, x = np.meshgrid(axis, axis, indexing='ij')
            z = 30.*(1.-np.exp(-(x/110.)**2))
            normal = dd._hypsometric_values(z.reshape(1, -1), axis)
            inverted = dd._hypsometric_values((-z).reshape(1, -1), axis)
            assert abs(normal['raw'][1][0]+inverted['raw'][1][0]-1.) < 1e-12
            assert normal['raw'][1][0] > inverted['raw'][1][0]
            tilted = []
            for gradient in (0., .9, 4.6, 12.):
                v = dd._hypsometric_values((z+gradient*x/1000.+300.).reshape(1, -1), axis)
                delta = float(abs(normal['plane_removed'][1][0]-v['plane_removed'][1][0]))
                assert delta < 1e-12
                tilted.append(dict(added_tilt_m_per_km=gradient, raw_hi=float(v['raw'][1][0]),
                    detrended_hi=float(v['plane_removed'][1][0]), detrended_hi_delta=delta))
            shuffled = np.random.default_rng(17).permutation(z.ravel())
            sh = dd._hypsometric_values(shuffled[None], axis)
            assert abs(normal['raw'][1][0]-sh['raw'][1][0]) < 1e-12
            analytical[str(scale)] = dict(upland_hi=float(normal['raw'][1][0]),
                inverted_ridge_hi=float(inverted['raw'][1][0]), tilted=tilted,
                raw_shuffle_blindness_confirmed=True)
        save('ANALYTICAL.json', analytical)
        pins = read(bind(here/'PINS.json'))
        for item in pins:
            bound(item)
        bank = read(bind(config['bank']))
        profile = read(bound(bank['profile']))
        reports = {}
        def measure(name, z, mask, spacing, metadata):
            series = {}
            for scale in config['scales_m']:
                for origin in config['origins_m']:
                    key = str(scale)+'_'+str(origin)
                    series[key] = dd.hypsometric_comparison(z, mask, spacing,
                        window_m=float(scale), stride_m=1000., origin_m=(float(origin), float(origin)),
                        role=metadata['role'])
                    print(json.dumps(dict(dataset=name, case=key,
                        complete=series[key]['complete_windows'],
                        raw=series[key]['summaries']['raw']['all']['hi_p10_p50_p90'],
                        detrended=series[key]['summaries']['plane_removed']['all']['hi_p10_p50_p90'])), flush=True)
            # Whole eligible grid retained, not filled or cropped to improve support.
            poisoned = z.copy(); poisoned[~mask] = np.nan
            repeat = dd.hypsometric_comparison(poisoned, mask, spacing, role=metadata['role'])
            assert repeat == series['1000_0']
            oracle = independent_window_check(z, mask, spacing)
            result = dict(metadata=metadata, series=series, excluded_poison_invariant=True, oracle=oracle)
            save(name+'.json', result); reports[name] = result
        for name in config['sources']:
            source = bank['sources'][name]; frame = source['frames'][0]['frame']
            z, eligible, roles, uncertain, interpretation = read_frame(frame, profile['sources'][name], bound)
            for item in source['consumer_contract']['source_evidence']+source['consumer_contract']['acceptance_evidence']:
                bound(item)
            h, masks, support = reference_use._comparison_support(z, eligible, float(frame['transform'][0]),
                source['consumer_contract'], roles=roles, role_boundary_uncertain=uncertain)
            role = 'role_'+str(frame['core_role']) if roles is not None else 'landscape_context'
            assert roles is not None or profile['sources'][name]['unpartitioned_role'] == 'reviewed_district_core'
            measure(name, h, masks[role], 50., dict(role=role, role_interpretation=interpretation,
                frame=frame, source_index=0, selection='First retained frame, same five source identities as sm17; complete reviewed core only',
                support=support, projection='Retained metric grid; no new source accuracy claim'))
            del z, eligible, roles, uncertain, h, masks
        candidate = Path(config['candidate'])
        state = read(bind(candidate/'REPORT.json'))
        commit = read(bind(candidate/'journal/commit-000001.json'))
        blob = bind(candidate/'journal'/commit['blob']['path'], commit['blob']['sha256'])
        with np.load(blob, allow_pickle=False) as data:
            height, base, mask = data['height_m'], data['baseline_m'], data['measurement_mask']
        mask &= base < 340.  # Existing ri16 plain/high-block diagnostic boundary.
        del base
        import l3_plains_stage_v141 as plains
        import cearoi_s12_sheet_geom_v3 as geometry
        import cearoi_metric_v1 as metric_module
        for module in (plains, geometry, metric_module):
            bind(Path(module.__file__))
        frame = state['profile']['metric_frame']
        _, metric = plains.district_latlon_geometry(frame, height.shape)
        dy = float(np.hypot(metric['gyy'][0, 0], metric['gxy'][0, 0]))*1000.
        dx = np.hypot(metric['gyx'][:, 0], metric['gxx'][:, 0])*1000.
        del metric
        measure('attempt22_plain', height, mask, (dy, dx), dict(role='existing_measurement_mask_and_baseline_below_340m',
            metric_frame=frame, candidate_sha256=commit['blob']['sha256'],
            form='plains_feathered_graded_follow_v1', latest_level_form_measured=False,
            window_definition='1000 m meridian by centre-parallel box sampled at 50 m; same definition at sensitivity scales'))
        # A compact, threshold-free distance between mean curves, separately per source.
        distances = {}
        for name in config['sources']:
            distances[name] = {}
            for case, generated in reports['attempt22_plain']['series'].items():
                distances[name][case] = {}
                for mode in ('raw', 'plane_removed'):
                    a1 = reports[name]['series'][case]['summaries'][mode]['all']['mean_fraction_at_or_above']
                    b1 = generated['summaries'][mode]['all']['mean_fraction_at_or_above']
                    distances[name][case][mode] = float(np.mean(np.abs(np.array(a1)-b1))) if a1 is not None and b1 is not None else None
        unchanged = all(digest(root/key) == value['sha256'] for key, value in inputs.items())
        assert unchanged
        save('INPUTS.json', dict(files=inputs, unchanged_after=unchanged))
        save('REPORT.json', dict(passed=True, seconds=time.perf_counter()-start,
            datasets=list(reports), all_poison_checks_passed=True, inputs_unchanged=True,
            independent_oracles={k: v['oracle'] for k, v in reports.items()},
            mean_curve_absolute_distances=distances, distance_has_acceptance_threshold=False,
            terrain_constructor_called=False, source_arrays_written=False, terrain_arrays_written=False,
            terrain_form_changed=False, registered_ranges_changed=False, scientific_acceptance=False,
            limits=['No valley-spacing or connectivity claim', 'No process-age or erosion-rate inference',
                'No confidence intervals from overlapping windows', 'Only retained attempt22, not unretained level-channel form',
                '21 fixed curve levels; equal lattice-sample weights, not exact continuous area integration',
                'Source grid samples and interpolated generated samples have differing native phase']))
    except BaseException:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8'); raise


if __name__ == '__main__':
    main()
