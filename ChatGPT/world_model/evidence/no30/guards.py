"""Protect the full footprints of all earlier 50 m fjord, upper-valley and inland-water terrain."""
import os
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import Window
from scipy.ndimage import maximum_filter
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from common import HERE,EV,AREA,ALONG,ACROSS,cli,save,inputs,module,yx

def run(work,out):
    declared.require_inside('lp',AREA,root=Path(os.environ['CEAROI_ROOT']))
    data,store,tf,d,s,bed,opt,flanks=inputs()
    proj=module('n_guards_p',EV/'sj30/guards.py')
    a,c=np.meshgrid(ALONG,ACROSS)
    yy,xx=proj.coords(yx(d,a,c),tf)
    err=0.
    for n in (-125,125):
        for m in (-125,125):
            y,x=proj.coords(yx(d,a+n,c+m),tf)
            err=max(err,float(np.max(abs(y-yy))),float(np.max(abs(x-xx))))
    pad=int(np.ceil(err))+1
    top,left=int(np.floor(yy.min()))-pad-2,int(np.floor(xx.min()))-pad-2
    bottom,right=int(np.ceil(yy.max()))+pad+2,int(np.ceil(xx.max()))+pad+2
    occupied=np.zeros((bottom-top,right-left),bool)
    source=load_json(EV/'nc29/present_r5/out/GIS.json')
    baseline=source['corrected_wet_mosaic'];index=load_json(store/source['corrected_wet_index'])
    assert file_identity(store/baseline)==index['canonical_vrt_identity']
    manifest=load_json(store/source['release']);sources=[]
    for f in [baseline]+[v['file'] for v in source['sources'] if '/R13-1-' not in v['file']]:
        with rasterio.open(store/f) as t:
            r0=int(round(-t.transform.f/50));c0=int(round(t.transform.c/50))
            ya,xa=max(top,r0),max(left,c0);yb,xb=min(bottom,r0+t.height),min(right,c0+t.width)
            if ya>=yb or xa>=xb:continue
            if f!=baseline:assert file_identity(store/f)==manifest['files'][f]
            view=t.read(1,window=Window(xa-c0,ya-r0,xb-xa,yb-ya))
            mask=np.isfinite(view) if np.isnan(t.nodata) else view!=t.nodata
            occupied[ya-top:yb-top,xa-left:xb-left]|=mask
            sources.append(dict(product=f,overlapping_finite=int(mask.sum())))
    masked=maximum_filter(occupied,size=2*pad+1,mode='constant',cval=True)
    free=~masked[np.floor(yy).astype(int)-top,np.floor(xx).astype(int)-left]
    np.savez_compressed(out/'GUARD.npz',free=free,along=ALONG,across=ACROSS)
    save(out/'GUARD.json',dict(status='PASS',sources=sources,registry=declared.record()['registry_sha256'],projected_corner_padding_50m=pad,
        charged_other_50m_cells=int(occupied.sum()),protected_250m_cells=int((~free).sum()),index_hash=file_identity(store/source['corrected_wet_index']),
        guard=file_identity(out/'GUARD.npz')))
if __name__=='__main__':cli(run)
