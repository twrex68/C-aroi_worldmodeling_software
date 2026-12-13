"""Test the source-resolution envelope of every yellow LP river against the retained northern cuts."""
from collections import Counter
from pathlib import Path
import os
from zipfile import ZipFile
import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_fjord_terrain import BLOCK,GROUP,inverse,project
from world_model.lp_fjord_atlas import read_array
from world_model.safe_io import load_json,file_identity
from index import FRAME
from build import region_name

def inspect(store,key,seg,water,model):
    tf=NativeTransform.from_json(Path(os.environ['CEAROI_ROOT'])/FRAME)
    sheet=model/'evidence/ms27/network_r2/out/MEGA_RIVERS.json';reg=load_json(sheet)
    native=[]
    for edge in reg['edges']:
        line=np.asarray(edge['native_yx'])
        for a,b in zip(line,line[1:]):
            native.append(np.floor(np.linspace(a,b,num=max(2,int(max(abs(b-a))*4)+2))+.5).astype(np.int32))
    raw=np.unique(np.vstack(native),axis=0)
    band=np.unique(np.vstack([raw+[a,b] for a in (-1,0,1) for b in (-1,0,1)]),axis=0)
    eligible=set(map(int,band[:,0]*8192+band[:,1]));blocks=set()
    # Every cell is smaller than a raster block; include all blocks touched at its four corners.
    for y in (-.5,.5):
        for x in (-.5,.5):
            yy,xx,_=project(*tf.latlon(band[:,0]+y,band[:,1]+x))
            blocks.update(zip(np.floor(yy/BLOCK).astype(int),np.floor(xx/BLOCK).astype(int)))
    active={v for v in blocks if len(seg.members(*v))};observed=Counter()
    for by,bx in active:
        ry,rx=by//GROUP,bx//GROUP;name=region_name(ry,rx)
        arc=load_json(store/f'releases/fjord-atlas-{key}-{name}.json')['summary']['tile']
        with ZipFile(store/arc) as z:
            tag=f'{by%GROUP}_{bx%GROUP}/role'
            if tag+'.npy' not in z.namelist():continue
            roles=read_array(z,tag)
        gy,gx=np.where(roles>0);lat,lon=inverse(by*BLOCK+gy+.5,bx*BLOCK+gx+.5)
        y=np.floor((lat-water.y0)/water.dy+.5).astype(int);x=np.floor((lon-water.x0)/water.dx+.5).astype(int)
        take=np.isin(y*8192+x,list(eligible));observed.update(map(int,roles[gy[take],gx[take]]))
    return dict(source=file_identity(sheet),authored_edges=len(reg['edges']),native_cells_in_screen=len(band),shared_spatial_blocks=len(active),overlapping_fjord_pixels_by_role=dict(observed))
