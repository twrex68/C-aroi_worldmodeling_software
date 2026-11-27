"""Find owned, genuinely marine east-facing terrain strips in the accepted LP plain footprints."""
import argparse
from collections import Counter,defaultdict
import json
import math
import os
from pathlib import Path

import numpy as np
from scipy import ndimage
import cearoi_metric_v1 as planet
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_district_window import INPUTS
from world_model.lp_level_plain_bindings import AcceptedPlains, MASKS
from world_model.lp_terrain_bindings import checked_sha
from world_model.lp_river_meanders import TRANSFORM, TRANSFORM_SHA
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent
MOUTH=(2336,7136)
WHOLE=[0,0,7572,8192]
SHAPES=((121,181),(121,121),(101,101),(101,81))

def intersects(a,b):
    return a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]

def prior_units():
    existing=[]
    for name in ['north_r1','south_r1']:
        source=HERE.parent/'fh27'/name/'out/terrain/journal/commit-000001.json'
        c=load_json(source)
        existing.append(dict(box=c['state']['native_bbox'],journal=source.relative_to(HERE.parents[1]).as_posix(),
                             commit_sha256=file_identity(source)['sha256']))
    return existing

def plan(out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',WHOLE,root=root)
    part=root/INPUTS['partition'][0];checked_sha(part,INPUTS['partition'][1])
    trans=root/TRANSFORM;checked_sha(trans,TRANSFORM_SHA)
    tf=NativeTransform.from_json(trans)
    with np.load(part,allow_pickle=False) as f: classes=f['cls']
    ocean,ncomponents=ndimage.label(classes==0)
    ocean_id=int(ocean[MOUTH]);assert ocean_id>0
    fields=AcceptedPlains()
    maskpath=HERE.parents[1]/MASKS[0]
    checked_sha(maskpath,MASKS[1])
    with np.load(maskpath,allow_pickle=False) as f:
        masks=dict(zip(map(tuple,f['block_yx']),f['cells'],strict=True))
    orig=np.array(tf.latlon(0,0))
    matrix=np.column_stack([np.array(tf.latlon(1,0))-orig,np.array(tf.latlon(0,1))-orig])
    inv=np.linalg.inv(matrix)
    count=Counter();details={};areas=[];faces=[]
    former=prior_units()
    protected=[r['box'] for r in former]
    # Coarse custody is conservative: no two constructed units may own cells in the same
    # native bounding rectangles, even when the actual 50 m footprints would be separate.
    def candidate(row,x,by,bx,eligible,faceset):
        if any(b[0]<=row<b[2] and b[1]<=x<b[3] for b in protected):return None
        for h,w in SHAPES:
            stop=(h-1)//2
            lat0,lon0=map(float,tf.latlon(row,x+.5))
            dlat=.05/planet.KM_PER_DEG
            lat=lat0-np.arange(-stop,stop+1)*dlat
            dlon=dlat/math.cos(math.radians(lat[-1]))
            lon=lon0+(np.arange(1-w,1)+.5)*dlon
            a0,b0=tf.latlon(row,x)
            yy,xx=np.broadcast_arrays(lat[:,None]-a0,lon[None,:]-b0)
            delta=inv@np.stack([yy.ravel(),xx.ravel()])
            iy,ix=np.floor(delta+np.array([row,x])[:,None]+.5).astype(int).reshape(2,h,w)
            box=[int(iy.min()),int(ix.min()),int(iy.max()+1),int(ix.max()+1)]
            if not (by<=box[0] and bx<=box[1] and box[2]<=by+96 and box[3]<=bx+96):continue
            if any(intersects(box,b) for b in protected):continue
            if not eligible[iy[:,:-1]-by,ix[:,:-1]-bx].all():continue
            if (ocean[iy[:,-1],ix[:,-1]]!=ocean_id).any():continue
            strip={(int(y),int(z),int(v),int(q)) for y,z,v,q in zip(iy[:,-2],ix[:,-2],iy[:,-1],ix[:,-1])}
            if not strip<=faceset:continue
            return dict(native_bbox=box,shape=[h,w],frontage_yx=[row,x],rows=[-stop,stop],grid_south_row=stop,width_cells=w,
                        shore_faces=len(strip),dry_cells=h*(w-1))
        return None
    blocks=sorted(fields.blocks.items(),key=lambda item:(item[0]!=(24,74),item[0]))
    for (block_y,block_x),record in blocks:
        id=record['id'];by,bx=block_y*96,block_x*96
        eligible=masks[block_y,block_x]==1
        if not eligible.any():continue
        sea_on_east=ocean[by:by+96,bx+1:bx+97]==ocean_id
        if sea_on_east.shape!=eligible.shape:
            sea_on_east=np.pad(sea_on_east,((0,96-sea_on_east.shape[0]),(0,96-sea_on_east.shape[1])))
        inside=np.argwhere(eligible & sea_on_east)
        if not len(inside):continue
        faceset={(int(y+by),int(x+bx),int(y+by),int(x+bx+1)) for y,x in inside}
        faces.extend(sorted(faceset))
        cols=defaultdict(list)
        for y,x,_,_ in sorted(faceset):cols[x].append(y)
        runs=[]
        for x,rows in cols.items():
            for group in np.split(np.array(rows),np.flatnonzero(np.diff(rows)!=1)+1):
                if len(group):
                    runs.append((x,int(group[0]),int(group[-1])))
        added=0;starts=0
        for x,lo,hi in sorted(runs,key=lambda e:(e[1],e[0])):
            for r in range(lo,hi+1):
                starts+=1
                loc=candidate(r,x,by,bx,eligible,faceset)
                if loc is None:continue
                loc.update(block=id,district=record['district'],id=f'b{block_y:02d}_{block_x:02d}_{added:02d}')
                protected.append(loc['native_bbox']);areas.append(loc);added+=1
        details[id]=dict(east_marine_faces=len(faceset),straight_runs=len(runs),eligible_placements=added)
        count.update(blocks_with_east_marine_faces=1,east_marine_faces=len(faceset),tested_native_anchor_rows=starts,eligible_placements=added)
    out.mkdir(parents=True,exist_ok=True)
    geography=dict(schema='lp-reviewed-east-marine-faces-v1',marine_anchor=list(MOUTH),partition_sha256=INPUTS['partition'][1],
                   accepted_mask_sha256=MASKS[1],connectivity='native four-face marine water',marine_component_cells=int((ocean==ocean_id).sum()),
                   faces=faces)
    (out/'COAST.json').write_text(json.dumps(geography,separators=(',',':'))+'\n',encoding='utf-8')
    # Interleave districts so each bounded batch can cover geographically different locations.
    groups=defaultdict(list)
    for row in areas:groups[row['block']].append(row)
    order=[v[i] for i in range(max(map(len,groups.values()),default=0)) for v in groups.values() if i<len(v)]
    report=dict(counts=dict(count),tested_review_blocks=len(fields.blocks),per_block=details,existing=former,
                bounds_policy='Disjoint native rectangles, including the previous two 24/74 panels.',
                controls_sha256=file_identity(out/'COAST.json')['sha256'],tiles=order)
    (out/'TILES.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    plan(a.out)
