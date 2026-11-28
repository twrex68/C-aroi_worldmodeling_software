"""Reopen the fitted courses, check signed ground and confluences, and install verified controls."""
import argparse
import json
import os
import traceback
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from cearoi_metric_v1 import gc_km
from cearoi_native_geom_v1 import NativeTransform
from world_model import lp_river_meanders as rivers
from world_model.lp_district_window import INPUTS, grid_window, rift_window
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
EV = HERE.parent


def check(work, out):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0,0,7572,8192], root=data)
    directory = HERE/'courses_r2/out'
    doc = load_json(directory/'COURSES.json')
    path = directory/'plain-river-courses-50m.npz'
    assert file_identity(path) == doc['file'] and doc['registry'] == declared.record()['registry_sha256']
    tr = NativeTransform.from_json(data/rivers.TRANSFORM)
    segments = []
    controls = []
    baseline_compared = False
    totals = {}
    with np.load(path, allow_pickle=False) as payload:
        line = payload['native_yx']
        distances = payload['chainage_m']
        offsets = payload['offsets']
        assert offsets[0]==0 and offsets[-1]==len(line)==len(distances) and np.all(np.diff(offsets)>1)
        for row in doc['edges']:
            total = totals.setdefault(row['system'], dict(fitted_m=0., guide_fitted_m=0., guide_total_m=0., parts=0, edges=0))
            total['guide_total_m'] += row['source_length_m']
            total['edges'] += 1
            if not row['intervals']:
                continue
            box = row['box']
            cls = grid_window(data/INPUTS['partition'][0], 'cls', box)
            lakes = grid_window(data/INPUTS['partition'][0], 'lake_id', box)
            fjord = grid_window(data/INPUTS['fjord_district'][0], 'lp', box)
            floor = rift_window(data/INPUTS['rift_floor'][0], box)
            last_end = -1.
            for item in row['intervals']:
                k = item['part']
                assert k == len(segments) and item['guide_start_m'] > last_end
                last_end = item['guide_end_m']
                x = line[offsets[k]:offsets[k+1]]
                s = distances[offsets[k]:offsets[k+1]]
                np.testing.assert_array_equal(x[[0,-1]], [item['first'],item['last']])
                np.testing.assert_allclose(np.diff(s)[:-1], 50., rtol=0, atol=1e-8)
                lat, lon = tr.latlon(*x.T)
                length = 1000.*gc_km(lat[:-1],lon[:-1],lat[1:],lon[1:])
                assert len(x)==item['stations'] and np.all(length>0) and length.max() < 50.1
                # Independently sample between stations at 12.5 m or closer.
                samples = np.vstack([x[-1:], *(x[:-1]+p*np.diff(x,axis=0) for p in [0,.25,.5,.75])])
                iy, ix = (np.floor(samples+.5).astype(int)-box[:2]).T
                assert np.isin(cls[iy,ix], [8,12]).all()
                assert not (lakes[iy,ix].any() or fjord[iy,ix].any() or floor[iy,ix].any())
                assert not rivers.self_crosses(x)
                segments.append(x)
                controls.append((row['edge'], k))
                total['parts'] += 1
                total['fitted_m'] += float(length.sum())
                total['guide_fitted_m'] += item['guide_end_m']-item['guide_start_m']
                if row['edge'] == 'ink-05-e04':
                    baseline = next((EV/'mr27/meanders_r2/out/a/journal/blobs').glob('*.bin'))
                    assert file_identity(baseline)['sha256'] == baseline.stem
                    with np.load(baseline, allow_pickle=False) as old:
                        np.testing.assert_array_equal(old['native_yx'],x)
                        np.testing.assert_array_equal(old['chainage_m'],s)
                    baseline_compared = True
        stations = len(line)
    assert len(segments) == len(offsets)-1 and baseline_compared
    joins = []
    for i, x in enumerate(segments):
        for j, y in enumerate(segments[:i]):
            if (x.min(axis=0)>y.max(axis=0)).any() or (y.min(axis=0)>x.max(axis=0)).any():
                continue
            mids_x, mids_y = (x[1:]+x[:-1])/2, (y[1:]+y[:-1])/2
            radius = .5*(np.linalg.norm(np.diff(x,axis=0),axis=1).max()+np.linalg.norm(np.diff(y,axis=0),axis=1).max())+1e-12
            pairs = cKDTree(mids_x).sparse_distance_matrix(cKDTree(mids_y), radius, output_type='coo_matrix')
            ai, bi = pairs.row, pairs.col
            real = rivers.crosses(x[ai],x[ai+1],y[bi],y[bi+1])
            for a,b in zip(ai[real],bi[real],strict=True):
                assert a in (0,len(x)-2) and b in (0,len(y)-2),(controls[i],controls[j],a,b)
                p, q = x[0 if a==0 else -1], y[0 if b==0 else -1]
                assert np.array_equal(p,q)
                u = x[1 if a==0 else -2]-p
                v = y[1 if b==0 else -2]-q
                assert abs(u[0]*v[1]-u[1]*v[0])>1e-15 or np.dot(u,v)<0
                joins.append([controls[i],controls[j],p.tolist()])
    summary = dict(status='PASS',registry=doc['registry'], systems=totals, stations=stations,
                   separately_graded_divergent_outlets=sum('signed_outlet_controls' in r for r in doc['edges']),
                   original_branch_reproduced=baseline_compared, fitted_intervals=len(segments), exact_intersections=joins,
                   scope='Horizontal fine river course controls. Water stages, beds and banks have separate physical coverage.')
    prefix = 'drainage/drawn-rivers/'+doc['file']['sha256'][:12]+'/'
    policy=load_json(EV/'rg28/EXTERNAL_RETENTION.json')
    store=Path(policy['destination'])
    files={prefix+p.name:(p,file_identity(p)) for p in [path,directory/'COURSES.json']}
    receipt=publish(store,'lp-drawn-plain-river-courses-'+doc['file']['sha256'][:12],files,summary,policy,work)
    assert all(file_identity(store/key)==data[1] for key,data in files.items())
    (out/'VERIFIED.json').write_text(json.dumps(dict(summary,release=receipt),indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    for key in ('work','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    args,_=parser.parse_known_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        check(args.work,args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
