"""Screen both charts against every other installed, higher-resolution northern terrain layer."""
import argparse
import json
import os
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import Window
from scipy.ndimage import maximum_filter
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json
from cearoi_native_geom_v1 import NativeTransform

HERE=Path(__file__).resolve().parent
FRAME='v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'


def coords(nat,tf):
    lat,lon=tf.latlon(nat[...,0],nat[...,1])
    n=np.sin(np.deg2rad(70.))
    t0=np.tan(np.pi/4+np.deg2rad(70.)/2)
    coef=10512070.*np.cos(np.deg2rad(70.))*t0**n/n
    rho=coef/np.tan(np.pi/4+np.deg2rad(lat)/2)**n
    theta=n*np.deg2rad(lon-68.)
    return (rho*np.cos(theta)-coef/t0**n)/50.,rho*np.sin(theta)/50.


def main(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    root=Path(load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')['destination'])
    source=load_json(HERE.parent/'nc29/present_r5/out/GIS.json')
    manifest=load_json(root/source['release'])
    baseline=source['corrected_wet_mosaic']
    baseid=load_json(root/source['corrected_wet_index'])['canonical_vrt_identity']
    assert file_identity(root/baseline)==baseid
    tf=NativeTransform.from_json(data/FRAME)
    results=[]
    for body in (1,2):
        d=load_json(root/f'restart/fjords/r13-{body}/revised-grid.json')
        with np.load(root/d['products']['shelf']) as z:
            along=np.arange(z['along_m'][0],z['along_m'][-1]+1,50.)
            across=np.arange(z['across_m'][0],z['across_m'][-1]+1,50.)
        ll,aa=np.meshgrid(along,across)
        mat=np.linalg.inv(d['native_to_along_across_m'])
        def chart(dl,da):
            pos=np.stack([ll+dl,aa+da],axis=-1)@mat + np.array(d['face_native_yx'])
            return coords(pos,tf)
        yy,xx=chart(0.,0.)
        err=0.
        for dl in (-125.,125.):
            for da in (-125.,125.):
                y,x=chart(dl,da)
                err=max(err,float(np.max(abs(y-yy))),float(np.max(abs(x-xx))))
        pad=int(np.ceil(err))+1
        top,left=int(np.floor(yy.min()))-pad-2,int(np.floor(xx.min()))-pad-2
        bottom,right=int(np.ceil(yy.max()))+pad+2,int(np.ceil(xx.max()))+pad+2
        occupied=np.zeros((bottom-top,right-left),bool)
        sources=[]
        # Ordinary wet terrain and every non-R13 supplement in the active VRT.
        # R13's two known charts are handled at their original resolution.
        for f in [baseline]+[v['file'] for v in source['sources'] if '/R13-' not in v['file']]:
            with rasterio.open(root/f) as t:
                r0=int(round(-t.transform.f/50))
                c0=int(round(t.transform.c/50))
                ya,xa=max(top,r0),max(left,c0)
                yb,xb=min(bottom,r0+t.height),min(right,c0+t.width)
                if yb<=ya or xb<=xa:
                    continue
                if f!=baseline:
                    assert file_identity(root/f)==manifest['files'][f]
                win=Window(xa-c0,ya-r0,xb-xa,yb-ya)
                occupied[ya-top:yb-top,xa-left:xb-left]|=t.read(1,window=win)!=t.nodata
                sources.append(f)
        guard=maximum_filter(occupied,size=2*pad+1,mode='constant',cval=True)
        iy,ix=np.floor(yy).astype(int)-top,np.floor(xx).astype(int)-left
        free=~guard[iy,ix]
        np.savez_compressed(args.out/f'guard{body}.npz',free=free,along=along,across=across)
        results.append(dict(body=body,maximum_projected_cell_corner_offset=err,safety_padding_50m_cells=pad,
                            checked_other_terrain=sources,free_chart_samples=int(free.sum()),
                            occupied_on_50m_reference=int(occupied.sum())))
    (args.out/'GUARDS.json').write_text(json.dumps(dict(results=results,ordinary_atlas=baseline,ordinary_identity=baseid,
                            composite=source['release'],registry_sha256=declared.record()['registry_sha256']),indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',required=True,type=Path)
    args,_=p.parse_known_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        main(args)
    except Exception:
        import traceback
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
