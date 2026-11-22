"""Test an external MLLW to NAVD88 conversion against independent survey pairs."""
import json
from pathlib import Path
import sys
from urllib.parse import urlencode

import numpy as np
from pyproj import Transformer

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'bh21'))
from acquire import fetch, outdir, save


def stats(x):
    return dict(n=len(x),median=float(np.median(x)),p05_p95=np.percentile(x,[5,95]).tolist(),
                mean=float(np.mean(x)),rmse=float(np.sqrt(np.mean(x*x))),median_abs=float(np.median(np.abs(x))))


def main(out):
    with np.load(D/'gaps_r1/out/pairs.npz') as f:
        xy=f['sonar_xy']
        s,b=f['sonar_heights'].T
        sr,r=f['riegl_heights'].T
    d=s-b
    result=dict(shoals_minus_riegl_navd88_m=stats(sr-r),shoals_minus_sonar_before_conversion_m=stats(d),
                method='One pair per full 2 m SHOALS DEM footprint. Other survey height is the mean of four supported 1 m bins.',
                controls=[],official_tie_checked=False)
    save(out/'TIE.json',result)
    # Fixed geometric selection, independent of heights. Check actual measured pairs at the extremes and center.
    pxy=xy-xy.mean(axis=0)
    ids=list(dict.fromkeys([int(np.argmin((pxy**2).sum(axis=1)))]+[
        int(np.argmax(pxy@v)) for v in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)]]))
    to_geo=Transformer.from_crs(6348,6318,always_xy=True)
    receipts=[]
    for k in ids:
        lon,lat=to_geo.transform(*xy[k])
        params=dict(region='contiguous',s_h_frame='NAD83_2011',t_h_frame='NAD83_2011',s_coor='geo',t_coor='geo',
                    s_x=f'{lon:.10f}',s_y=f'{lat:.10f}',s_z=f'{b[k]:.8f}',s_v_frame='MLLW',t_v_frame='NAVD88',
                    s_v_unit='m',t_v_unit='m',s_v_elevation='height',t_v_elevation='height',
                    s_v_geoid='geoid12b',t_v_geoid='geoid12b')
        url='https://vdatum.noaa.gov/vdatumweb/api/convert?'+urlencode(params)
        path=out/f'vdatum_{k}.json'
        receipt=fetch(url,path,16000)
        receipts.append(receipt)
        save(out/'RECEIPTS.json',receipts)
        reply=json.loads(path.read_text())
        if 't_z' not in reply:
            result['conversion_error']=reply
            save(out/'TIE.json',result)
            return
        assert reply['s_v_frame']=='MLLW' and reply['t_v_frame']=='NAVD88' and reply['t_v_geoid'].lower()=='geoid12b'
        assert abs(float(reply['s_z'])-b[k])<.001 and abs(float(reply['t_x'])-lon)<.000002 and abs(float(reply['t_y'])-lat)<.000002
        converted=float(reply['t_z'])
        assert abs(converted-b[k])<10 and float(reply['uncertainty'])>=0
        result['controls'].append(dict(index=k,xy=xy[k].tolist(),sonar_mllw=float(b[k]),shoals_navd88=float(s[k]),
            sonar_navd88=converted,offset_m=converted-float(b[k]),residual_m=float(s[k])-converted,
            uncertainty_m=float(reply['uncertainty'])))
        save(out/'TIE.json',result)
    cs=result['controls']
    shifts=np.array([v['offset_m'] for v in cs])
    result.update(official_tie_checked=True,exact_control_residual_m=stats(np.array([v['residual_m'] for v in cs])),
                  offset_range_m=[float(shifts.min()),float(shifts.max())])
    # Summarize the whole overlap using the observed control offset range, without fitting a bias.
    result['estimated_full_overlap_residual_m']=stats(d-np.median(shifts))
    result['offset_used_for_whole_overlap_m']=float(np.median(shifts))
    save(out/'TIE.json',result)


if __name__=='__main__':
    main(outdir())
