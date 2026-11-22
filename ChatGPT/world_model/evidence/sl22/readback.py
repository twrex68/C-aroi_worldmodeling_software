"""Reopen saved evidence and check each end of the proposed survey handoff."""
import hashlib
import json
from pathlib import Path
import sys
from urllib.parse import urlencode

import numpy as np
from pyproj import Transformer

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'bh21'))
from acquire import fetch, outdir, save


def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def main(out):
    prior=read(D.parent/'hs22/verify_r2/out/READBACK.json')
    seed=read(D.parent/'bh21/measure_r2/out/SUMMARY.json')
    g=read(D/'gaps_r1/out/GAPS.json')
    st=read(D/'stations_r2/out/STATIONS.json')['stations']
    t=D/'verify_r1/out'
    tie=read(t/'TIE.json')
    assert tie['official_tie_checked']
    for folder in [t,D/'stations_r1/out']:
        for v in read(folder/'RECEIPTS.json'):
            assert hashlib.sha256((folder/v['name']).read_bytes()).hexdigest()==v['sha256']
    with np.load(D/'gaps_r1/out/shoals_native.npz') as f:
        z=f['z']
        tr=f['transform']
        for i,v in enumerate(st):
            x,y=v['xy']
            r=int(np.floor((y-tr[5])/tr[4]))
            c=int(np.floor((x-tr[2])/tr[0]))
            assert v['station_m']==117+i and g['stations'][i+1]['shoals_z']==float(z[r,c])
            assert np.linalg.norm(np.array([x,y])-v['nearest_return_xyz'][:2])<=2
    assert all(v['shoals'] or v['riegl'] or v['sonar'] for v in g['stations'])
    assert sum(v['neither'] for v in prior['wet'])==sum(v['previous_gaps'] for v in g['cells'])
    missing=sum(v['remaining'] for v in g['cells'])
    for v,old in zip(g['cells'],prior['wet']):
        assert v['rc']==old['rc'] and old['neither']==v['remaining']+v['filled']
    with np.load(D/'gaps_r1/out/pairs.npz') as f:
        for site in tie['controls']:
            i=site['index']
            v=read(t/f'vdatum_{i}.json')
            s,b=f['sonar_heights'][i]
            assert abs(float(v['s_z'])-b)<1e-6 and abs(site['residual_m']-(s-float(v['t_z'])))<1e-6
        riegl_pairs=f['riegl_heights']
        assert np.isclose(np.median(riegl_pairs[:,0]-riegl_pairs[:,1]),tie['shoals_minus_riegl_navd88_m']['median'])
    dy,dx=seed['axis_rc_per_m']
    x,y=seed['transition']['xy']
    lon,lat=Transformer.from_crs(6348,6318,always_xy=True).transform(x+137*dx,y-137*dy)
    base=dict(region='contiguous',s_h_frame='NAD83_2011',t_h_frame='NAD83_2011',
        s_x=f'{lon:.10f}',s_y=f'{lat:.10f}',s_v_geoid='geoid12b',t_v_geoid='geoid12b',
        s_v_elevation='height',t_v_elevation='height',s_v_unit='m',t_v_unit='m')
    original=prior['line'][137]['bag_value']
    height=original
    receipts=[]
    for source,target in [('MLLW','NAVD88'),('NAVD88','MLLW')]:
        params=dict(base,s_z=f'{height:.8f}',s_v_frame=source,t_v_frame=target)
        path=out/f'{source}_to_{target}.json'
        receipts.append(fetch('https://vdatum.noaa.gov/vdatumweb/api/convert?'+urlencode(params),path,16000))
        save(out/'RECEIPTS.json',receipts)
        res=read(path)
        assert res['s_v_frame']==source and res['t_v_frame']==target
        height=float(res['t_z'])
        if target=='NAVD88':
            datum_z=height
    assert abs(height-original)<.002
    save(out/'CHECK.json',dict(station_count=len(st),raw_worst_m=max(v['nearest_raw_m'] for v in st),
        wet_total=g['wet_bins'],gap_bins_left=missing,face_missing=[v for v in g['face'] if not any(v[k] for k in ('riegl','sonar','shoals'))],
        at_116=dict(shoals_navd88=g['stations'][0]['shoals_z'],riegl_navd88=seed['end']['z_m']),
        at_137=dict(shoals_navd88=g['stations'][21]['shoals_z'],sonar_mllw=original,converted_sonar_navd88=datum_z,
                    reverse_error_m=height-original), joined_terrain=False))


if __name__=='__main__':
    main(outdir())
