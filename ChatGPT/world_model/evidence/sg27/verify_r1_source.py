"""Recompute full-window Earth scalars without the district descriptor implementation."""
import argparse
import json
import os
import traceback
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from measure import frame, sha, KEYS, BARE, MASKS, SCREEN, SPECS


def independently_measure(z, mask):
    interior = sliding_window_view(mask, (3,3)).all(axis=(-1,-2))
    gx = (z[1:-1,2:] - z[1:-1,:-2])/100
    gy = (z[2:,1:-1] - z[:-2,1:-1])/100
    s50, s90 = np.percentile(np.degrees(np.arctan(np.hypot(gx[interior],gy[interior]))),[50,90])
    stencils = sliding_window_view(mask,(21,21))[::5,::5].all(axis=(-1,-2))
    windows = sliding_window_view(z,(21,21))[::5,::5][stencils]
    relief = float(np.median(np.ptp(windows,axis=(-1,-2))))
    y,x = np.nonzero(mask)
    coords = np.column_stack((y-y.mean(), x-x.mean()))
    coef = np.linalg.solve(coords.T@coords, coords.T@(z[mask]-z[mask].mean()))
    rms = []
    lags = [100,200,400,800,1600]
    for lag in lags:
        steps = lag//50
        diffs = []
        for axis in (0,1):
            good = sliding_window_view(mask,steps+1,axis=axis).all(axis=-1)
            vals = (z[steps:]-z[:-steps]) if axis==0 else (z[:,steps:]-z[:,:-steps])
            diffs.append(vals[good]-steps*coef[axis])
        rms.append(np.sqrt(np.mean(np.concatenate(diffs)**2)))
    lx, ly = np.log(lags), np.log(rms)
    hurst = np.dot(lx-lx.mean(),ly-ly.mean())/np.dot(lx-lx.mean(),lx-lx.mean())
    return dict(zip(KEYS,map(float,[s50,s90,relief,hurst])))


def run(args):
    folder = Path(__file__).resolve().parent
    ev = folder.parent
    real = Path(os.environ['CEAROI_ROOT'])
    numbers = folder/'measure_r2/out/SCALARS.json'
    report = json.loads(numbers.read_bytes())
    def archived(path):
        return json.loads((ev/path).read_bytes().decode('utf-8-sig'))
    bare = archived(BARE)['examples']
    registered = report['registered']
    means = {key:[bare[s]['conditioning_ranges'][key]['parts']['full'] for s in bare] for key in KEYS}
    checks = []
    for site, observation in report['sites'].items():
        screen, spec = archived(SCREEN)['windows'][site], archived(SPECS)['targets'][site]
        mask_doc = archived(MASKS)['windows'][site]
        dem_file = real / screen['grid']
        cover_file = real / 'ChatGPT/world_model/evidence/lq18/fetch_r1/out' / site / 'LC.npy'
        assert sha(dem_file)==mask_doc['dem_sha256'] and sha(cover_file)==mask_doc['lc_sha256']
        z, base, treeless, transform = frame(np.load(dem_file,allow_pickle=False),np.load(cover_file,allow_pickle=False),
                json.loads(dem_file.with_name('GRID.json').read_bytes().decode('utf-8-sig')),spec['bbox'])
        assert list(z.shape)==observation['shape'] and transform==observation['metric_transform']
        for name, mask in [('screened',base),('treeless',treeless)]:
            independent = independently_measure(z,mask)
            for key, num in independent.items():
                props=observation[name][key]
                np.testing.assert_allclose(num,props['parts']['full'],rtol=2e-9,atol=1e-10)
                assert props['complete_split_support'] and not props['missing_parts']
                np.testing.assert_array_equal(props['observed_range'],[min(props['parts'].values()),max(props['parts'].values())])
            np.testing.assert_allclose(observation[name]['eligible_area_km2'],mask.sum()/400.)
            checks.append(dict(site=site, mask=name,area_km2=float(mask.sum()/400.),full_frame=independent))
    seven_area=sum(e['area_km2'] for e in bare.values())+sum(e['treeless']['eligible_area_km2'] for e in report['sites'].values())
    assert seven_area >= 10000
    for e in report['sites'].values():
        assert 1000 <= e['treeless']['eligible_area_km2'] <= 5000
    sensitivity={}
    for key in KEYS:
        surface=[e['treeless'][key]['parts']['full'] for e in report['sites'].values()]
        parts=list(registered[key])
        for e in report['sites'].values():
            parts.extend(e['treeless'][key]['parts'].values())
        np.testing.assert_array_equal([min(parts),max(parts)],report['seven_site_observed_ranges'][key])
        sensitivity[key]={str(w):float(np.average(means[key]+surface,weights=[1.]*len(bare)+[w]*len(surface))) for w in (0.,.25,.5,1.)}
    (args.out/'CHECK.json').write_text(json.dumps(dict(status='PASS', source_sha256=sha(numbers), areas_sum_km2=seven_area,
        independent_full_frames=checks, typical_values_by_relative_DSM_weight=sensitivity,
        proposed_DTM_weight=1.,proposed_DSM_weight=.5, weight_kind='Source-type influence for typical values; no calibrated error variance.',
        proposed_ranges=report['seven_site_observed_ranges']), indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    for k in ('root','out','work'):
        parser.add_argument('--'+k,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
