"""Construct the immediate positive sidewall relief within the present dry 795 valley envelope."""
import argparse
from collections import Counter
import heapq
import os
from pathlib import Path
import sys
import traceback
import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_fjord_terrain import inverse,project
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json
from world_model.obligations import declared

HERE=Path(__file__).resolve().parent
E=HERE.parent
sys.path.insert(0,str(E/'fd29'))
import inlet
from heads import encode,external_waters
SOURCE=inlet.SOURCE
V1=inlet.TERRAIN
V2='terrain/fjords/s13/exposed-thalwegs-50m-v2.npz'
TILE='terrain/fjords/s13/revised-795-dry-flanks-50m.npz'
INDEX='restart/fjords/s13/revised-795-dry-flanks-v1.json'
RELEASE='lp-fjord-revised-795-dry-flanks-v1'
FRAME=inlet.atlas.FRAME
N8=[(dy,dx) for dy in (-1,0,1) for dx in (-1,0,1) if (dy,dx)!=(0,0)]

def taper_field(views,lo,shape):
    """The flat floor begins 100 m inward. Use the deepest locally applicable cut at a fork."""
    fill=np.full(shape,-np.inf,np.float32)
    for vertices in views.values():
        for a,b in zip(vertices[:-1],vertices[1:]):
            radius=max(a[2]*a[3],b[2]*b[3])/100
            gy,gx=np.maximum(lo,np.floor(np.minimum(a[:2],b[:2])-radius).astype(int))
            ty,tx=np.minimum(lo+shape,np.ceil(np.maximum(a[:2],b[:2])+radius).astype(int)+1)
            yy,xx=np.ogrid[gy:ty,gx:tx];v=b[:2]-a[:2]
            t=np.clip(((yy+.5-a[0])*v[0]+(xx+.5-a[1])*v[1])/max(float(v@v),1.e-15),0.,1.)
            dist=np.hypot(yy+.5-a[0]-t*v[0],xx+.5-a[1]-t*v[1])*50/(a[2]+t*(b[2]-a[2]))
            inner=(a[3]+t*(b[3]-a[3]))*.5-dist
            sub=fill[gy-lo[0]:ty-lo[0],gx-lo[1]:tx-lo[1]]
            np.maximum(sub,inner,out=sub)
    return fill

def read_field(store,pub,rel):
    meta=load_json(store/'releases'/(pub+'.json'))['files'][rel]
    assert meta==file_identity(store/rel)
    with np.load(store/rel,allow_pickle=False) as z:return {k:z[k] for k in z.files}

def geometry(store,tf,seg,water,base,final):
    ice_src=load_json(store/'restart/fjords/s13/carve-profiles-v1.json')['identity']
    assert file_identity(store/SOURCE)==ice_src
    with np.load(store/SOURCE) as z:
        p={k:z[k] for k in ('root_index','feature_id','feature_offsets','native_yx','width_m','floor_m','chainage_m','grade_m_per_km')}
    i=np.flatnonzero(p['feature_id']=='LP_trunk_795').item()
    family=np.flatnonzero(p['root_index']==i)
    lo,owner,ice,station,_,floor,views=inlet.field(family,tf,p,i)
    inside=taper_field(views,lo,owner.shape)
    assert np.array_equal(floor,inside>=100) and len(family)==76
    rr,cc=np.where(owner>=0);grid=np.column_stack((rr,cc))+lo
    lat,lon=inverse(grid[:,0]+.5,grid[:,1]+.5);native=np.column_stack(((lat-water.y0)/water.dy,(lon-water.x0)/water.dx))
    with np.load(base/inlet.shore.NATIVE) as z:original=z['cls']
    wet,fresh,r13,_,_=inlet.coast(*native.T,base,store,water,original,rr,cc)
    roles,other=inlet.mask_atlas(seg,water,grid)
    water_mask=wet|fresh|r13|np.isin(roles,[1,2,4,5,6])
    candidate=np.zeros(owner.shape,bool);candidate[rr,cc]=~floor[rr,cc]&~water_mask
    assert candidate.sum()==8808
    previous=read_field(store,'lp-fjord-revised-795-dry-valley-v1',V1)
    certified=np.full(owner.shape,np.nan,np.float32)
    dry=previous['dry_grid_rc'];wet1=previous['inlet_grid_rc']
    certified[tuple((dry-lo).T)]=previous['dry_height_m']
    existing_count=int((candidate&np.isfinite(certified)).sum())
    candidate&=~np.isfinite(certified)
    fresh_inland,waterproof=external_waters(store,base,tf,grid,native)
    water_hit=int(candidate[rr,cc][fresh_inland].sum())
    candidate[rr[fresh_inland],cc[fresh_inland]]=False
    head_hits=0;head_neighbors=0;heads=None
    if final or (store/V2).exists():
        heads=read_field(store,'lp-fjord-exposed-thalwegs-v2',V2)
        points=heads['grid_rc']-lo
        keep=np.all((points>=0)&(points<owner.shape),axis=1)
        points=points[keep]
        head_hits=int(np.count_nonzero(candidate[tuple(points.T)]))
        neighborhood=ndimage.binary_dilation(candidate,np.ones((3,3),bool))
        head_neighbors=int(np.count_nonzero(neighborhood[tuple(points.T)]))
        candidate[tuple(points.T)]=False
    summary=dict(original_bank_candidates=8808,already_certified_at_inlet=existing_count,foreign_inland_or_river=water_hit,
        registered_upper_head_cell_hits=head_hits,registered_upper_head_neighbor_hits=head_neighbors,eligible=int(candidate.sum()),
        offshore_or_registered_wet_excluded=int(water_mask.sum()),hold_fine_inland_caps=waterproof,
        dry_floor_cells=len(dry),inlet_cells=len(wet1))
    return lo,owner,ice,inside,candidate,certified,previous,summary

def parse():
    a=argparse.ArgumentParser()
    for n in ('out','work','root'):a.add_argument('--'+n,type=Path,required=True)
    v=a.parse_args();v.out.mkdir(parents=True,exist_ok=True);v.work.mkdir(parents=True,exist_ok=True);return v

def terrain_receivers(height,scale):
    """The steepest raw descending eight-neighbour route on the physical ground grid."""
    hm=np.isfinite(height);rr,cc=np.where(hm);weights=np.zeros(len(rr));receiver=np.full((len(rr),2),-1,np.int32)
    for dy,dx in N8:
        nr=rr+dy;nc=cc+dx
        bounded=(nr>=0)&(nc>=0)&(nr<height.shape[0])&(nc<height.shape[1]);k=np.flatnonzero(bounded)
        nr,nc=nr[k],nc[k];ok=hm[nr,nc]
        if dy and dx:ok&=hm[rr[k]+dy,cc[k]]|hm[rr[k],cc[k]+dx]
        k=k[ok];nr,nc=nr[ok],nc[ok]
        grade=(height[rr[k],cc[k]]-height[nr,nc])/(50*np.hypot(dy,dx)/(.5*(scale[rr[k],cc[k]]+scale[nr,nc])))
        take=grade>weights[k];q=k[take];weights[q]=grade[take];receiver[q]=np.column_stack((nr[take],nc[take]))
    return (rr,cc),receiver

def finish(args,store,policy,lo,owner,candidate,fixed,prior,rr,cc,target,rise,summary):
    heights=fixed.copy();wet=prior['inlet_grid_rc']-lo
    heights[tuple(wet.T)]=0.;water=np.zeros_like(candidate);water[tuple(wet.T)]=True
    complete=candidate|np.isfinite(heights)
    scale=np.ones(fixed.shape,np.float64)
    r,c=np.where(complete);scale[r,c]=project(*inverse(r+lo[0]+.5,c+lo[1]+.5))[2]
    before_coords,before_receiver=terrain_receivers(heights,scale)
    # Guard both floor and inlet cells. Bank elevations exceed every adjacent certified floor,
    # which preserves every existing raw floor receiver even at the terrestrial inlet approach.
    local_max=ndimage.maximum_filter(np.where(np.isfinite(heights),heights,-np.inf),size=3)
    choice=np.maximum(target,local_max[rr,cc]+.001).astype(np.float32)
    floor_join_raise=choice-target
    xref=np.full(heights.shape,-1,np.int32);xref[rr,cc]=np.arange(len(rr))
    network=[[] for _ in rr];seeds=np.zeros(len(rr),bool)
    for dy,dx in N8:
        nr=rr+dy;nc=cc+dx
        ok=complete[nr,nc]
        if dy and dx:ok&=complete[rr+dy,cc]|complete[rr,cc+dx]
        seeds|=ok&np.isfinite(heights[nr,nc])
        ids=np.flatnonzero(ok&candidate[nr,nc])
        step=50*np.hypot(dy,dx)/(.5*(scale[rr[ids],cc[ids]]+scale[nr[ids],nc[ids]]))
        for a,b,d in zip(ids,xref[nr[ids],nc[ids]],step):network[a].append((b,d))
    final=np.full(len(rr),np.inf);done=np.zeros(len(rr),bool)
    todo=[]
    for q in np.flatnonzero(seeds):
        final[q]=choice[q];heapq.heappush(todo,(final[q],q))
    while todo:
        level,i=heapq.heappop(todo)
        if done[i]:continue
        done[i]=True
        for j,d in network[i]:
            if done[j]:continue
            cand=max(choice[j],level+d*.4348/1000.)
            if cand<final[j]:final[j]=cand;heapq.heappush(todo,(cand,j))
    assert done.all(),('isolated flank',int((~done).sum()))
    final=final.astype(np.float32);heights[rr,cc]=final
    (r,c),down=terrain_receivers(heights,scale)
    receiver=np.full((*heights.shape,2),-1,np.int32);receiver[r,c]=down
    before_fixed=np.isfinite(fixed[before_coords]);old_pos=(before_coords[0][before_fixed],before_coords[1][before_fixed])
    assert np.array_equal(receiver[old_pos],before_receiver[before_fixed]),'Previously certified floor raw route changed'
    assert np.array_equal(heights[old_pos],fixed[old_pos])
    assert np.all((down[:,0]<0)==water[r,c])
    traversals=np.full(heights.shape,-1,np.int32);traversals[water]=0
    for k in np.argsort(heights[r,c],kind='stable'):
        if water[r[k],c[k]]:continue
        y,x=down[k]
        assert traversals[y,x]>=0
        traversals[r[k],c[k]]=traversals[y,x]+1
    down=receiver[rr,cc]
    first=np.full(heights.shape,-1,np.int32)
    floor_grid=prior['dry_grid_rc']-lo
    first[tuple(floor_grid.T)]=np.arange(len(floor_grid))
    first[tuple(wet.T)]=-2-np.arange(len(wet))
    for q in np.argsort(final,kind='stable'):
        y,x=down[q];first[rr[q],cc[q]]=first[y,x];assert first[rr[q],cc[q]]!=-1
    ext=np.zeros(len(rr),bool)
    for dy,dx in N8:ext|=~complete[rr+dy,cc+dx]
    data=dict(grid_rc=np.column_stack((rr,cc)).astype(np.int32)+lo.astype(np.int32),height_m=final,
        feature=owner[rr,cc],raw_receiver_grid_rc=down+lo.astype(np.int32),first_fixed_index=first[rr,cc],
        dry_floor_to_bank_relief_m=rise.astype(np.float32),target_height_m=target.astype(np.float32),outer_join=ext)
    tile=args.work/'flanks.npz';np.savez_compressed(tile,**data)
    r13=np.array_equal(heights[tuple(wet.T)],prior['inlet_stage_m'])
    assert r13 and (final>0).all()
    record=dict(schema='lp-f4-795-present-dry-flanks-v1',decision='D-121',area='LP-F4 revised bank and LP_trunk_795 dry tributary family',
        terrain=TILE,crs=inlet.CRS,pitch_m=50,grid_bbox=[int(grid) for grid in [*data['grid_rc'].min(axis=0),*(data['grid_rc'].max(axis=0)+1)]],
        fields='grid_rc and raw_receiver_grid_rc are global atlas row/column. height_m is present-day terrain in metres above the fixed marine datum. first_fixed_index >=0 indexes the certified dry floor; values <=-2 select the inlet array at -2-index. outer_join flags a cell adjoining unbuilt or separately controlled terrain.',
        local_cross_section='Preserve the valley floor. Move outward from its 100 m setback to the old full-width edge using the inherited local ice-trough relief as wall height. The dry bed supplies the vertical datum. At abutting strokes the deepest inboard cross section supplies the setback. Apply the smallest outward elevation adjustments that keep the existing floor and tidal raw descent exact.',
        outer_upland='The immediate 100 m sidewall belt provides fixed inner margins for the later R94 regional Scandinavian upland. Upland mean and peak targets apply at regional spans. No final outside-upland surface is certified by this release.',
        source_profiles=file_identity(store/SOURCE),fixed_floor=file_identity(store/V1),protected_heads=file_identity(store/V2),
        cells=len(rr),height_m_range=[float(final.min()),float(final.max())],
        target_residual_m={'median':float(np.median(final-target)),'p99':float(np.percentile(final-target,99)),'max':float((final-target).max()),
            'previous_floor_continuity_raises':int(np.count_nonzero(floor_join_raise>1.e-5)),
            'least_grade_raises':int(np.count_nonzero(final-choice>1.e-5))},
        raw_drainage=dict(all_dry_to_inlet=int(np.count_nonzero(traversals>0)),maximum_raw_steps=int(traversals.max()),
            upper_flank_raw_sinks=0,old_floor_heights_and_raw_receivers_unchanged=len(old_pos[0]),wet_stage_unchanged=len(wet),
            direct_to_certified_dry=int(np.sum(np.isfinite(fixed[tuple(down.T)]))),
            direct_to_inlet=int(np.sum(water[tuple(down.T)])),outer_join_cells=int(ext.sum())),
        **summary)
    inlet.save(args.out/'FLANKS.json',record)
    manifest=publish(store,RELEASE,{TILE:(tile,file_identity(tile)),INDEX:(args.out/'FLANKS.json',file_identity(args.out/'FLANKS.json'))},
        dict(cells=len(rr),dry=True,existing_fixed_floor=len(old_pos[0]),terminal_water_cells=len(wet)),policy,args.work)
    inlet.save(args.out/'BUILD.json',dict(status='PASS',terrain=TILE,index=INDEX,manifest=manifest['manifest'],sha256=manifest['sha256']))

def run(args,final):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store,policy,seg,water,_,identity,key=inlet.atlas.get_inputs()
    tf=NativeTransform.from_json(base/FRAME)
    lo,owner,ice,inside,candidate,fixed,earlier,summary=geometry(store,tf,seg,water,base,final)
    rr,cc=np.where(candidate)
    distances,nbr=ndimage.distance_transform_edt(~np.isfinite(fixed),return_indices=True)
    floor_z=fixed[nbr[0,rr,cc],nbr[1,rr,cc]]
    rise=np.clip(1-inside[rr,cc]/100,0,1)*(-ice[rr,cc])
    z=floor_z+rise
    summary.update(bank_relief_m=[float(rise.min()),float(np.median(rise)),float(rise.max())],
        target_bank_height_m=[float(z.min()),float(np.median(z)),float(z.max())],nearest_certified_floor_distance_cells_max=float(distances[rr,cc].max()),
        first_source_floor_reference_m=[float(floor_z.min()),float(floor_z.max())],valley_floor_and_flank_owners=int(len(np.unique(owner[rr,cc]))))
    inlet.save(args.out/'SCREEN.json',summary)
    if final:finish(args,store,policy,lo,owner,candidate,fixed,earlier,rr,cc,z,rise,summary)
if __name__=='__main__':
    a=parse()
    try:run(a,True)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
