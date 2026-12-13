"""Exact raster overlap at cargo and hydraulic cells whose source water extends past the partition."""
from collections import Counter
from pathlib import Path
import argparse
import json
import os
import sys
import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_fjord_terrain import project,inverse,BLOCK
from world_model.lp_north_waterway import load_north
from world_model.safe_io import load_json
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent/'nc29'))
from build import get_inputs,FRAME
def main(out):
    store,policy,seg,water,p,ident,key=get_inputs()
    data=Path(os.environ['CEAROI_ROOT']);tf=NativeTransform.from_json(data/FRAME)
    with np.load(HERE/'cargo_r1/out/cells.npz') as z:cells=z['checked_native_yx']
    visit=set()
    for ys in (-.5,.5):
        for xs in (-.5,.5):
            lat,lon=tf.latlon(cells[:,0]+ys,cells[:,1]+xs)
            y,x,_=project(lat,lon)
            visit.update(zip(np.floor(y/BLOCK).astype(int),np.floor(x/BLOCK).astype(int)))
    native=set(map(tuple,cells));index=set(map(int,cells[:,0]*8192+cells[:,1]))
    intersections=Counter();fairs=Counter()
    fixed={}
    # Distinct, retained cargo stations can occupy only part of an exceptional native cell.
    inland=load_json(store/'restart/inland/index.json')
    for name,r in inland['reaches'].items():
        for part in r['chunks']:
            with np.load(store/part['file']) as z:
                yy=z['native_y'];xx=z['native_x'];ny=np.floor(yy+.5).astype(int);nx=np.floor(xx+.5).astype(int)
                take=z['wet']&np.isin(ny*8192+nx,list(index))
                if not take.any():continue
                lat,lon=tf.latlon(yy[take],xx[take]);rr,cc,_=project(lat,lon);gy=np.floor(rr).astype(int);gx=np.floor(cc).astype(int)
                groups=np.unique(np.column_stack((gy//BLOCK,gx//BLOCK)),axis=0)
                for by,bx in groups:
                    if not len(seg.members(by,bx)):continue
                    ids=(gy//BLOCK==by)&(gx//BLOCK==bx)
                    fixed.setdefault((by,bx),[]).append((gy[ids]%BLOCK,gx[ids]%BLOCK))
    found=[];native_ids=np.array(sorted(index));ncells=np.array(cells)
    for by,bx in sorted(visit):
        if not len(seg.members(by,bx)):continue
        bed,w,other,alt,_=seg.render(by,bx)
        if not np.any(w>=0):continue
        role,_,_,_=water.roles(by,bx,bed,w,other,alt,seg.stage)
        for ry,rx in fixed.get((by,bx),[]):fairs.update(map(int,role[ry,rx]))
        y,x=np.where(role==1)
        lat,lon=inverse(by*BLOCK+y+.5,bx*BLOCK+x+.5)
        ny=np.floor((lat-water.y0)/water.dy+.5).astype(int);nx=np.floor((lon-water.x0)/water.dx+.5).astype(int)
        k=ny*8192+nx;take=np.isin(k,native_ids)
        if take.any():
            ids,cnt=np.unique(k[take],return_counts=True);intersections.update(dict(zip(map(int,ids),map(int,cnt))))
    out.mkdir(exist_ok=True,parents=True)
    info=dict(atlas=key,eligible_native_cells=len(cells),intersections=[dict(yx=list(divmod(i,8192)),pixels=n) for i,n in sorted(intersections.items())],retained_cargo_station_roles={str(i):n for i,n in fairs.items()})
    (out/'CHECK.json').write_text(json.dumps(info,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args();main(a.out)
