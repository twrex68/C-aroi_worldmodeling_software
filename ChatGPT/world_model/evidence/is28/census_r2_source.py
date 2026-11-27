"""Find complete marine catchments on the current regional surface, with D-115 land throughout."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from scipy import ndimage
from cearoi_metric_v1 import gc_km
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_district_window import INPUTS
from world_model.lp_level_plain_bindings import AcceptedPlains,MASKS
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
MODEL=EV.parent
ROOT=MODEL.parents[1]
sys.path.insert(0,str(EV/'bd27'))
from block_sources import islands,Sources
REG='6d433b9ce234a54bfda286a73527f136216d8907acffec1287b02d7b0af505cd'


def routing(z,dry,ocean,tr,origin):
    ny,nx=z.shape
    iy,ix=np.indices(z.shape)
    lat,lon=tr.latlon(iy+origin[0],ix+origin[1])
    base=np.where(ocean,0.,z).astype(float)
    padded=np.pad(base,1,constant_values=np.nan)
    dest=(iy*nx+ix).astype(np.int32)
    maxgrade=np.zeros(dry.shape)
    for dy,dx in ((-1,0),(0,-1),(0,1),(1,0),(-1,-1),(-1,1),(1,-1),(1,1)):
        neighbour=padded[1+dy:1+dy+ny,1+dx:1+dx+nx]
        dist=gc_km(lat,lon,*tr.latlon(iy+origin[0]+dy,ix+origin[1]+dx))
        grade=(base-neighbour)/dist
        take=dry&(grade>maxgrade)
        dest[take]=(iy[take]+dy)*nx+ix[take]+dx
        maxgrade[take]=grade[take]
    end=dest.ravel()
    for _ in range(end.size.bit_length()):
        end=end[end]
    return dest,end.reshape(z.shape)


def run(out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    checked_sha(data/INPUTS['partition'][0],INPUTS['partition'][1])
    tr=NativeTransform.from_json(data/TRANSFORM)
    checked_sha(data/TRANSFORM,TRANSFORM_SHA)
    with np.load(data/INPUTS['partition'][0]) as f:
        cls=f['cls']
        lid=f['lake_id']
    all_dry=(cls>=4)&(lid==0)
    mapped,inv=islands(Sources(ROOT,data),all_dry)
    pla=AcceptedPlains()
    overlaps=Counter()
    for row in pla.blocks.values():
        a,b,c,d=row['bbox_yx']
        if np.any(mapped[a:c,b:d]):
            eligible=pla.window([a,b,c,d])[0]['accepted_level_plain']
            ids=mapped[a:c,b:d][eligible]
            overlaps.update(dict(zip(*np.unique(ids[ids>0],return_counts=True))))
    island_count=len(inv)
    source=EV/'ro28/region_r1/out/REGIONAL_BASE.npz'
    checked_sha(source,REG)
    with np.load(source) as f:
        a,b,c,d=map(int,f['native_bbox_yx'])
        z=f['regional_ground_m']
    spec=[a,b,c,d]
    crop=np.s_[a:c,b:d]
    dry=all_dry[crop]
    ocean=(cls[crop]==0)&(lid[crop]==0)
    open_water=np.zeros_like(ocean)
    open_water[2336-a,7136-b]=True
    open_water=ndimage.binary_propagation(open_water,mask=ocean)
    allowed=pla.window(spec)[0]['accepted_level_plain']
    assert not np.any(allowed&(mapped[crop]>0))
    assert np.array_equal(np.isfinite(z),dry)
    # An independent native eight-connected land component must be mainland-sized. D-115
    # island exclusion and this separate coastal-body test also protect unnamed islets.
    land_id,n=ndimage.label(all_dry,structure=np.ones((3,3),bool))
    sizes=np.bincount(land_id.ravel())
    regional_body=land_id[crop].copy()
    del land_id,mapped,all_dry
    dest,end=routing(z,dry,open_water,tr,(a,b))
    interior=np.ones(z.shape,bool)
    interior[:2]=interior[-2:]=False
    interior[:,:2]=interior[:,-2:]=False
    reg_water=(cls[crop]==2)|(cls[crop]==3)|(lid[crop]!=0)
    water_touch=ndimage.binary_dilation(reg_water,structure=np.ones((3,3),bool))
    occupied=np.zeros(z.shape,bool)
    plan=load_json(EV/'co28/plan_r1/out/TILES.json')
    boxes=[r['box'] for r in plan['existing']]+[r['native_bbox'] for r in plan['tiles']]
    # Exclude the 24/74 bank and local marine-correction neighbourhood individually.
    boxes.extend([[2328,7100,2340,7110],[2348,7123,2358,7132]])
    for t,l,v,w in boxes:
        if t<c and l<d and v>a and w>b:
            occupied[max(0,t-a):min(c-a,v-a),max(0,l-b):min(d-b,w-b)]=True
    valid=dry&open_water.ravel()[end]
    k=end[valid]
    unique,inv_ids=np.unique(k,return_inverse=True)
    groups=np.argsort(inv_ids)
    ii=np.flatnonzero(valid)
    splits=np.split(ii[groups],np.cumsum(np.bincount(inv_ids))[:-1])
    counts=Counter()
    candidates=[]
    for sink,nodes in zip(unique,splits):
        counts['regional_marine_catchments']+=1
        ii0,jj0=np.unravel_index(nodes,z.shape)
        active=(ii0,jj0)
        if not interior[active].all(): continue
        counts['closed_in_regional_context']+=1
        if not allowed[active].all():continue
        counts['D115_throughout']+=1
        if not np.all(sizes[regional_body[active]]>1_000_000): continue
        counts['mainland']+=1
        if water_touch[active].any() or occupied[active].any(): continue
        counts['no_freshwater_or_existing_tile_overlap']+=1
        if not 4<=len(nodes)<=100:continue
        h,w=int(ii0.max()-ii0.min()+1),int(jj0.max()-jj0.min()+1)
        compact=len(nodes)/(h*w)
        # Include the entire native basin and a fine-grid collar within the bounded constructor budget.
        lat=float(tr.latlon(np.mean(ii0)+a,np.mean(jj0)+b)[0])
        sy,sx=tr.step_km(lat)
        estimated=(h*sy/.05+12)*(w*sx/.05+12)
        if estimated>230000 or min(h*sy,w*sx)<3:continue
        body=np.zeros((h+2,w+2),bool)
        body[ii0-ii0.min()+1,jj0-jj0.min()+1]=True
        ins=ndimage.distance_transform_edt(body,sampling=(sy,sx))
        if ins.max()<1.8:continue
        sr,sc=np.unravel_index(sink,z.shape)
        sources=nodes[dest.ravel()[nodes]==sink]
        faces=np.stack(np.unravel_index(sources,z.shape),axis=1)
        touches=(abs(faces-[sr,sc]).sum(axis=1)==1).any()
        if not touches:continue
        # Favour compact physically wide geometry and a moderate sampling cost.
        score=compact*float(ins.max())/max(1.,abs(len(nodes)-38)/50)
        candidates.append((float(score),int(sink),nodes))
    candidates.sort(key=lambda e:(-e[0],e[1]))
    result=dict(status='PASS',inventoried_LP_islands=island_count,
        island_D115_eligible_cells=int(sum(overlaps.values())),signed_island_full_level_plain_bodies=int(len(overlaps)),
        islands_by_class=dict(Counter(r['terrain_size'] for r in inv.values())),
        native_regional_source_sha256=REG,search_native_bbox=spec,counts=dict(counts),complete_bounded_candidates=len(candidates))
    rows=[]
    for score,sink,nodes in candidates:
        nr,nc=np.unravel_index(nodes,z.shape)
        upstream=np.stack((nr+a,nc+b),axis=1).astype(np.int32)
        rr,cc=np.unravel_index(dest.ravel()[nodes],z.shape)
        sy,sx=np.unravel_index(sink,z.shape)
        record=dict(outlet_yx=[int(sy+a),int(sx+b)],native_cells=len(nodes),area_km2=float(np.sum(tr.cell_area_km2(tr.latlon(*upstream.T)[0]))),
            native_bbox=[int(nr.min()+a),int(nc.min()+b),int(nr.max()+a+1),int(nc.max()+b+1)],
            block_ids=sorted({f'{r//96}/{c//96}' for r,c in upstream}),rank_score=score)
        name=f'basin_{sy+a}_{sx+b}.npz'
        np.savez_compressed(out/name,native_yx=upstream,native_receiver_yx=np.stack((rr+a,cc+b),axis=1).astype(np.int32),
            native_ocean_yx=np.array(record['outlet_yx']),area_km2=tr.cell_area_km2(tr.latlon(*upstream.T)[0]),regional_datum_m=z[nr,nc])
        rows.append(dict(**record,packet=name,identity=file_identity(out/name)))
    result['candidates']=rows
    if candidates:
        score,sink,nodes=candidates[0]
        nrows,ncols=np.unravel_index(nodes,z.shape)
        basin=np.stack((nrows+a,ncols+b),axis=1)
        rs,cs=np.unravel_index(sink,z.shape)
        amount=tr.cell_area_km2(tr.latlon(*basin.T)[0])
        route=dest.ravel()[nodes]
        yy,xx=np.unravel_index(route,z.shape)
        byx=[rs+a,cs+b]
        box=list(map(int,[basin[:,0].min(),basin[:,1].min(),basin[:,0].max()+1,basin[:,1].max()+1]))
        reg=Registry(str(data),str(MODEL/'obligations/REGISTRY.json'))
        obligations=reg.check({'bbox':box})
        lookup=sorted(r['obligation_id'] for r in obligations['hits'])
        result['selection']=dict(ocean_native_yx=list(map(int,byx)),basin_native_bbox=box,
            upstream_dry_cells=len(nodes),area_km2=float(amount.sum()),compactness_rank_score=score,
            geographical_obligations=lookup,blocks=sorted({f'{r//96}/{c//96}' for r,c in basin}))
        np.savez_compressed(out/'BASIN.npz',native_yx=basin.astype(np.int32),
            native_receiver_yx=np.stack((yy+a,xx+b),axis=1).astype(np.int32),native_ocean_yx=np.array(byx),
            area_km2=amount,regional_datum_m=z[nrows,ncols])
        result['basin_packet']=file_identity(out/'BASIN.npz')
    (out/'CENSUS.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ('root','work','out'):p.add_argument('--'+arg,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:run(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
