"""Route the southeastern trough through the corrected saltwater geography into broad offshore water."""
import argparse
import json
import os
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

from world_model.obligations import declared
from world_model.safe_io import load_json
from survey import HERE, EV, frame, wet_at, TRANSFORM
from cearoi_native_geom_v1 import NativeTransform


def run(out):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0, 0, 7572, 8192], root=data)
    store = Path(load_json(EV/'rg28/EXTERNAL_RETENTION.json')['destination'])
    with np.load(HERE/'region_r2/out/REGION.npz') as f:
        s,c,wet,clear = [f[k] for k in ('along','across','ocean','clearance')]
    step = s[1]-s[0]
    rows,cols = wet.shape
    # Find a route from the established seaward tangent. All four sides of a
    # diagonal must be wet. Penalize narrow passages according to marine clearance.
    y0,x0 = int(np.argmin(abs(c))),int(np.argmin(abs(s-16000)))
    start = y0*cols+x0
    opts = []
    for clearance in (6000, 4000, 2000, 0):
        sea = wet & (clear >= clearance)
        if not sea[y0,x0]:
            continue
        links, ends, weights = [], [], []
        for dy,dx in [(0,1),(1,0),(1,1),(1,-1)]:
            yy,xx = np.where(sea)
            ny,nx = yy+dy,xx+dx
            ok = (ny>=0)&(ny<rows)&(nx>=0)&(nx<cols)
            yy,xx,ny,nx = yy[ok],xx[ok],ny[ok],nx[ok]
            keep = sea[ny,nx]&sea[ny,xx]&sea[yy,nx]
            yy,xx,ny,nx = yy[keep],xx[keep],ny[keep],nx[keep]
            margin = np.minimum(clear[ny,nx],clear[yy,xx])
            links.append(yy*cols+xx);ends.append(ny*cols+nx)
            weights.append(step*np.hypot(dx,dy)*(1.+(8000/np.maximum(1000,margin))**2))
        graph = coo_matrix((np.concatenate(weights),(np.concatenate(links),np.concatenate(ends))),
                           shape=(rows*cols,rows*cols)).tocsr()
        cost,prev = dijkstra(graph, directed=False, indices=start, return_predecessors=True)
        # Regional search target is broad uninterrupted water, not a depth contour.
        eligible = np.flatnonzero((clear.ravel()>=120000)&np.isfinite(cost))
        if not len(eligible):
            opts.append(dict(clearance_m=clearance, connected=False))
            continue
        target = int(eligible[np.argmin(cost[eligible])])
        route=[target]
        while route[-1]!=start:
            route.append(int(prev[route[-1]]))
        iy,ix=np.unravel_index(np.array(route[::-1]),wet.shape)
        ss,cc = s[ix],c[iy]
        ss=np.r_[np.arange(0,16000,2000),ss];cc=np.r_[np.zeros(8),cc]
        arc=np.r_[0,np.cumsum(np.hypot(np.diff(ss),np.diff(cc)))]
        h=np.arange(0,arc[-1],250.)
        sp=np.interp(h,arc,ss);cp=np.interp(h,arc,cc)
        ww,nn=wet_at(data,store,sp[None,:],cp[None,:])
        route_file=out/'OCEAN_ROUTE.npz'
        np.savez_compressed(route_file,along=ss,across=cc,arc_m=arc)
        geom=NativeTransform.from_json(data/TRANSFORM)
        lat,lon=geom.latlon(nn[0,:,0],nn[0,:,1])
        opts.append(dict(clearance_m=clearance, connected=True, route_distance_km=arc[-1]/1000,
                         wet_fraction_native=float(ww.mean()), fine_dry=int((~ww).sum()),
                         route_marks=[dict(km=round(h[k]/1000),ahead_km=round(sp[k]/1000),
                                         cross_km=round(cp[k]/1000),lat=round(float(lat[k]),4),lon=round(float(lon[k]),4))
                                      for k in [*range(0,len(h),400),len(h)-1]]))
        break
    (out/'ROUTE.json').write_text(json.dumps(opts,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    args,_=p.parse_known_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args.out)
    except Exception:
        import traceback
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
