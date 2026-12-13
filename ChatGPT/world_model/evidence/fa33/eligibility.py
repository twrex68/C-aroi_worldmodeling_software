"""Screen every remaining signed marine fork square for native, stage and prior terrain conflicts."""
import time
import os
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.windows import from_bounds
from sites import dispatch,save,load_json,HERE,STORE,MASTER,FRAME,signed_profiles,SIZE
from build import Geography,HALO,NO,PITCH
from chart import inverse
from world_model.obligations import declared

def occupied_native(geo,by,bx):
    """Check the small native source rectangle first. Resolve ambiguous edges on the true 50 m sample grid."""
    first=np.array([by,bx])*SIZE-HALO
    span=SIZE+2*HALO
    dy,dx=np.meshgrid(np.linspace(.5,span-.5,5),np.linspace(.5,span-.5,5),indexing='ij')
    lat,lon=inverse(first[0]+dy,first[1]+dx)
    y=(lat-geo.origin[0])/geo.step[0];x=(lon-geo.origin[1])/geo.step[1]
    y0=max(0,int(np.floor(y.min()))-3);y1=min(geo.cls.shape[0],int(np.ceil(y.max()))+4)
    x0=max(0,int(np.floor(x.min()))-3);x1=min(geo.cls.shape[1],int(np.ceil(x.max()))+4)
    region=np.s_[y0:y1,x0:x1]
    check=np.isin(geo.cls[region],[2,3])|(geo.lake[region]>0)
    cargo_y=geo.cargo//8192;cargo_x=geo.cargo%8192
    cargo=(cargo_y>=y0)&(cargo_y<y1)&(cargo_x>=x0)&(cargo_x<x1)
    check[cargo_y[cargo]-y0,cargo_x[cargo]-x0]=True
    boxes=[v for v in geo.special if y1>=v[0] and y0<=v[2] and x1>=v[1] and x0<=v[3]]
    if not boxes and not check.any():return False
    for start in range(0,span,64):
        sy,sx=np.mgrid[start:min(span,start+64),:span]
        lat,lon=inverse(first[0]+sy+.5,first[1]+sx+.5)
        y=(lat-geo.origin[0])/geo.step[0];x=(lon-geo.origin[1])/geo.step[1]
        iy=np.floor(y+.5).astype(int)-y0;ix=np.floor(x+.5).astype(int)-x0
        assert iy.min()>=0 and ix.min()>=0 and iy.max()<check.shape[0] and ix.max()<check.shape[1]
        if np.any(check[iy,ix]):return True
        for a,b,c,d in boxes:
            if np.any((y>=a)&(x>=b)&(y<=c)&(x<=d)):return True
    return False

def run(a):
    started=time.monotonic()
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    reg=declared.record()['registry_sha256'];p=signed_profiles();geo=Geography(base,p)
    plan=load_json(HERE/'sites_r2/out/SITES.json')
    held=np.isin(np.arange(len(p['stage_m'])),list(geo.denied)) | (p['feature_id'][p['root_index']]=='LP_trunk_795') | (p['stage_m']!=0) | (p['status']!=0)
    xa,ya,xb,yb=geo.bounds[held].T;radius=geo.width[held]*.75+1900.
    completed=set()
    for dir_ in ('build_r','join_r','regional_r'):
        for f in HERE.glob(dir_+'*/out/BUILT.json'):
            for rec in load_json(f)['products']:
                if rec.get('version',0)>=3:completed.add(tuple(rec['tile']))
    counts={};locations=[]
    with rasterio.Env(GDAL_CACHEMAX=96*1024*1024,GDAL_MAX_DATASET_POOL_SIZE='18'), rasterio.open(STORE/MASTER) as ds:
        for q in sorted(plan['queue'],key=lambda v:v['tile']):
            by,bx=q['tile'];key=(by,bx);west=(bx*SIZE-HALO)*PITCH;north=-(by*SIZE-HALO)*PITCH
            edge=(SIZE+2*HALO)*PITCH
            x0=west+25.;x1=west+edge-25.;y0=north-edge+25.;y1=north-25.
            excluded=(xb+radius>=x0)&(yb+radius>=y0)&(xa-radius<=x1)&(ya-radius<=y1)
            if key in completed:reason='Built'
            elif np.any(excluded):reason='Shared inland-stage, revised-valley or canonical-profile halo'
            elif occupied_native(geo,by,bx):reason='Shared protected native freshwater, cargo or revised-mouth halo'
            else:
                window=from_bounds(west,north-edge,west+edge,north,ds.transform).round_offsets().round_lengths()
                inside=window.row_off>=0 and window.col_off>=0 and window.row_off+window.height<=ds.height and window.col_off+window.width<=ds.width
                z=ds.read(window=window,boundless=not inside,fill_value=NO)
                if np.any((z[1]!=NO)&(z[1]!=0.)):reason='Shared resolved inland stage'
                elif np.any((z[1]==NO)&(z[0]!=NO)):reason='Shared existing dry floor or bank'
                else:reason='Passes ordinary marine construction screen'
            counts[reason]=counts.get(reason,0)+1
            locations.append(dict(tile=[by,bx],plate=q['plate'],status=reason))
    save(a.out/'ELIGIBILITY.json',dict(status='PASS',source_forks=plan['eligible_forks'],
        unique_fork_tiles=plan['distinct_tiles'],nonqueue_adjoining=len(completed)-counts.get('Built',0),
        by_status=counts,registry=reg,seconds=time.monotonic()-started,sites=locations,
        limitation='The geometry screen precedes carving. Exposed area and downstream continuity still require numerical construction.'))
if __name__=='__main__':
    dispatch(run)
