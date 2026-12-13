"""Independently follow the assembled terrain down to classified sea and remeasure relief."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path

import numpy as np
import cearoi_metric_v1 as planet
from world_model.obligations import declared
from world_model.safe_io import load_json, file_identity
from world_model.district_descriptors_v5 import generated_metric_summary

HERE=Path(__file__).resolve().parent


def read(name):
    journal=HERE/name/'out/terrain/journal'
    doc=load_json(journal/'commit-000001.json')
    blob=journal/doc['blob']['path']
    assert file_identity(blob)['sha256']==doc['blob']['sha256']
    state=doc['state']
    declared.require_inside('lp',state['native_bbox'],root=Path(os.environ['CEAROI_ROOT']))
    with np.load(blob,allow_pickle=False) as saved:
        arr=dict(saved)
    return state,arr,doc['blob']['sha256']


def summary():
    src=[read('north_r1'),read('south_r1')]
    ranges=load_json(HERE.parents[1]/'profiles/level_plain_registered_ranges_v2.json')['referee_ranges']
    detail={}
    for state,f,digest in src:
        dry=np.isfinite(f['land_height_m'])
        wet=np.isfinite(f['water_surface_m'])
        z=np.where(dry,f['land_height_m'],f['water_surface_m'])
        shape=z.shape
        assert (dry^wet).all() and wet[:,-1].all() and (z[wet]==0).all() and (z[dry]>0).all()
        recv=f['receiver'].ravel().copy()
        n=z.size
        root=np.flatnonzero(wet.ravel())
        assert (recv[root]<0).all()
        recv[root]=root
        dd=np.flatnonzero(dry.ravel())
        assert (recv[dd]>=0).all() and (z.ravel()[recv[dd]]<z.ravel()[dd]).all()
        for _ in range(n.bit_length()):
            recv=recv[recv]
        assert wet.ravel()[recv].all()
        frame=state['frame']
        np.testing.assert_allclose(abs(np.diff(f['latitude']))*1000*planet.KM_PER_DEG,50.,atol=1e-7)
        horizontal=np.diff(f['longitude'])[None,:]*np.cos(np.deg2rad(f['latitude']))[:,None]*1000*planet.KM_PER_DEG
        assert np.all((horizontal>49.9)&(horizontal<=50.000001))
        m=dry.copy()
        m[:21]=False;m[-21:]=False;m[:,:21]=False;m[:,-21:]=False
        measurements=generated_metric_summary(z,m,frame)['metrics']
        metrics={k:measurements[k] for k in ranges}
        detail[str(frame['H'])+'x'+str(frame['W'])]=dict(dry=int(dry.sum()),sea=int(wet.sum()),all_descend=True,
                   pitch_y_m=50.,pitch_x_m=[float(horizontal.min()),float(horizontal.max())],
                   height_range_m=[float(z[dry].min()),float(z.max())],measured_interior_cells=int(m.sum()),
                   measures=metrics,in_range={k:bool(v is not None and ranges[k][0]<=v<=ranges[k][1]) for k,v in metrics.items()},
                   terrain_blob_sha256=digest)
    a,b=src[0][1],src[1][1]
    width=b['land_height_m'].shape[1]
    for key in ('land_height_m','water_surface_m','native_y','native_x'):
        assert np.array_equal(a[key][-1,-width:],b[key][0],equal_nan=True),key
    np.testing.assert_allclose(a['longitude'][-width:],b['longitude'],rtol=0,atol=2e-13)
    assert abs(a['latitude'][-1]-b['latitude'][0])<2e-13
    za=np.where(np.isfinite(a['land_height_m']),a['land_height_m'],a['water_surface_m'])
    zb=np.where(np.isfinite(b['land_height_m']),b['land_height_m'],b['water_surface_m'])
    h,w=za.shape
    full=np.full((h+zb.shape[0]-1,w),np.nan)
    full[:h]=za
    full[h-1:,-width:]=zb
    ocean=np.zeros(full.shape,bool);ocean[:,-1]=True
    yy,xx=np.indices(full.shape)
    # Rebuild the D8 receiver from assembled raw heights and local physical distances.
    pad=np.pad(full,1,constant_values=np.nan)
    length_y=50.
    lat=np.r_[a['latitude'],b['latitude'][1:]]
    length_x=planet.KM_PER_DEG*1000.*src[0][0]['frame']['dlon_deg']*np.cos(np.radians(lat))
    receiver=np.arange(full.size).reshape(full.shape)
    best=np.zeros_like(full)
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if not (dy or dx):continue
            neighbour=pad[1+dy:1+dy+full.shape[0],1+dx:1+dx+w]
            slope=(full-neighbour)/np.hypot(dy*length_y,dx*length_x[:,None])
            use=(slope>best)&~ocean
            receiver[use]=(yy[use]+dy)*w+xx[use]+dx
            best[use]=slope[use]
    dry=np.isfinite(full)&~ocean
    assert np.all(best[dry]>0)
    parents=receiver.ravel().copy()
    for _ in range(full.size.bit_length()): parents=parents[parents]
    assert ocean.ravel()[parents[dry.ravel()]].all()
    _,exits=np.unique(parents[dry.ravel()],return_counts=True)
    return dict(status='PASS',tiles=detail,shared_row_cells=width,shared_values_exact=True,
                unique_dry_cells=int(dry.sum()),marine_stage_cells=int(ocean.sum()),all_reach_sea=True,
                unintended_raw_sinks=0,used_sea_receivers=len(exits),maximum_catchment_cells=int(exits.max()),
                unique_land_area_km2=float(np.sum(dry*length_x[:,None])*length_y/1e6),
                pending=['final subnative coast','marine bed','regional join and visual shape acceptance'])


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:
        result=summary()
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
    (a.out/'CHECK.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
