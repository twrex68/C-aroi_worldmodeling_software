"""Install the canonical dry F4 crossover and fit exposed raster steps within the author's signed grade interval."""
import argparse
from collections import defaultdict,Counter
import heapq
import os
from pathlib import Path
import traceback
import numpy as np
from world_model.lp_fjord_terrain import Segments,project,inverse
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from inlet import HERE,E,atlas,SOURCE,save,NativeTransform
from heads import sampled,encode,CODE
from higher import bodies,local_water,protected_dry,buffers,path_graph,analyze_residuals,TILE as PREV
from crosswalk import INDEX as AUTH
CORRECTION='drainage/fjords/s13/f4-f5-canonical-profiles-v1.npz'
TILE='terrain/fjords/s13/exposed-thalwegs-50m-v4.npz'
INDEX='restart/fjords/s13/exposed-thalwegs-v4.json'
RANGE=(5/15,5/8)

def canonical(store,tf):
    with np.load(store/SOURCE) as z:
        p={k:z[k] for k in ('feature_id','root_index','parent_index','feature_offsets','native_yx','width_m','chainage_m','floor_m','stage_m','wet_role','wet_length_m','source_role','plate','order','status','grade_m_per_km')}
    authority=load_json(store/AUTH);receipt=load_json(store/'releases/lp-fjord-f4-f5-canonical-profiles-v1.json')
    assert file_identity(store/CORRECTION)==receipt['files'][CORRECTION]
    with np.load(store/CORRECTION) as z:replace={k:z[k] for k in z.files}
    ids=replace['feature_index'];fo=replace['feature_offsets'];prev=p['feature_offsets']
    sizes=np.diff(prev);sizes[ids]=np.diff(fo);off=np.r_[0,np.cumsum(sizes)].astype(int)
    for k in ('native_yx','width_m','chainage_m','floor_m'):
        orig=p[k];out=np.empty((off[-1],*orig.shape[1:]),dtype=orig.dtype);start=0;j0=0
        for j,i in enumerate(ids):
            out[off[start]:off[i]]=orig[prev[start]:prev[i]]
            out[off[i]:off[i+1]]=replace[k][fo[j]:fo[j+1]];start=i+1
        out[off[start]:]=orig[prev[start]:];p[k]=out
    p['feature_offsets']=off
    for k in ('root_index','parent_index','stage_m','grade_m_per_km','wet_length_m'):p[k][ids]=replace[k]
    assert np.all(p['root_index'][ids]==authority['physical_group_root'])
    length=p['chainage_m'][off[ids+1]-1];wf=p['wet_length_m'][ids]
    p['wet_role'][ids]=np.where(wf>=length-1.e-5,1,np.where(wf<=1.e-7,3,2))
    p['status'][authority['omit_slots']]=9;p['status'][p['root_index']==np.flatnonzero(p['feature_id']=='LP_trunk_795').item()]=9
    return p,Segments(p,tf),authority

def fit(eligible,owner,original,station,grid,neighbors,root,p,tf,pred,term):
    # Traverse only unbuilt dry floor. Installed submerged reaches and all previously established
    # dry controls remain exact anchors. No calculated height can escape the source reach's allowed
    # propagated band from its signed mouth.
    loose=eligible&(pred==-2);lowest=np.full(len(grid),np.inf);height=original.copy();cost=np.full(len(grid),np.inf)
    if not loose.any():return height,np.full(len(grid),np.nan,np.float32)
    changed=np.zeros(len(grid),bool);proposed_height=np.zeros(len(grid));proposed_parent=np.full(len(grid),-1,np.int32)
    lat,lon=inverse(grid[:,0]+.5,grid[:,1]+.5);scale=project(lat,lon)[2]
    base=p['floor_m'][p['feature_offsets'][:-1]];stages=p['stage_m']
    q=[]
    def inspect(a,b,upcost):
        if not loose[b] or root[owner[a]]!=root[owner[b]]:return
        dist=np.hypot(*(grid[b]-grid[a]))*50/(.5*(scale[a]+scale[b]))*.001
        lo=float(height[a])+RANGE[0]*dist;hi=float(height[a])+RANGE[1]*dist
        f=owner[b];arc=station[b]*.001
        lo=max(lo,float(base[f])+RANGE[0]*arc,float(stages[f])+1e-6);hi=min(hi,float(base[f])+RANGE[1]*arc)
        if lo>hi:return
        z=np.float32(np.clip(original[b],lo,hi))
        if z<lo:z=np.nextafter(z,np.float32(np.inf))
        if z>hi:z=np.nextafter(z,np.float32(-np.inf))
        if z<lo or z>hi:return
        score=max(upcost,abs(float(z)-float(original[b])))
        if score>=cost[b]:return
        cost[b]=score;proposed_height[b]=z;proposed_parent[b]=a
        heapq.heappush(q,(score,b))
    for b in np.flatnonzero(loose):
        near=neighbors[b];near=near[near>=0]
        for a in near[pred[near]>=-1]:inspect(a,b,0.)
    while q:
        score,b=heapq.heappop(q)
        if score!=cost[b] or not loose[b]:continue
        a=proposed_parent[b];pred[b]=a;term[b]=term[a];height[b]=proposed_height[b];changed[b]=True;loose[b]=False
        for c in neighbors[b]:
            if c>=0 and loose[c]:inspect(b,c,score)
    grade=np.full(len(grid),np.nan,np.float32);j=np.flatnonzero(changed);a=pred[j]
    step=np.linalg.norm(grid[j]-grid[a],axis=1)*50/(.5*(scale[j]+scale[a]))*.001
    grade[j]=(height[j].astype(float)-height[a].astype(float))/step
    assert np.all((grade[j]>=RANGE[0]-1e-5)&(grade[j]<=RANGE[1]+1e-5))
    return height,grade

def run(args):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store,policy,origseg,water,_,ident,atlas_key=atlas.get_inputs();del origseg
    tf=NativeTransform.from_json(base/atlas.FRAME);p,seg,auth=canonical(store,tf);rt=p['root_index']
    slots=np.flatnonzero((p['wet_role']>1)&(p['status']==0))
    with np.load(store/PREV) as earlier:
        oldcells=earlier['grid_rc'];oldh=earlier['height_m'];oldowners=earlier['feature']
    v2='terrain/fjords/s13/exposed-thalwegs-50m-v2.npz'
    with np.load(store/v2) as z:held=z['unconnected_grid_rc'];ids=z['unconnected_source_feature']
    group=defaultdict(set)
    for n,f in enumerate(ids):group[int(f)].add(n)
    f,rc,z,arc=sampled(p,tf,slots);orig=encode(rc);dry=z>p['stage_m'][f]
    side,sidef,sidearc,sidez,dist=buffers(p,tf,slots,held,group)
    keep=~np.isin(side,np.unique(orig[dry]));side,sidef,sidearc,sidez,dist=side[keep],sidef[keep],sidearc[keep],sidez[keep],dist[keep]
    opt=np.r_[orig[dry],side];features=np.r_[f[dry],sidef];stations=np.r_[arc[dry],sidearc];levels=np.r_[z[dry],sidez];deviations=np.r_[np.zeros(dry.sum()),dist]
    allcent=np.unique(np.r_[orig,side]);codes=np.unique(np.concatenate([allcent+a*CODE+b for a in (-1,0,1) for b in (-1,0,1)]))
    rr=(codes+CODE//2)//CODE;grid=np.column_stack((rr,codes-rr*CODE)).astype(np.int32)
    native,datt=bodies(base,water);role,win,occ,cc,lake,comp,links,w,st=local_water(grid,seg,water,p,native,datt)
    platform=np.searchsorted(codes,np.unique(opt));protected=np.zeros(len(grid),bool);protected[platform]=protected_dry(store,base,tf,water,grid[platform])
    ix=np.searchsorted(codes,opt);order=np.lexsort((features,levels,ix));best=order[np.r_[True,np.diff(ix[order])!=0]];indices=ix[best]
    own=np.full(len(grid),-1,np.int32);original=np.full(len(grid),np.inf,np.float32);station=np.full(len(grid),np.nan);deviation=np.zeros(len(grid),np.float32)
    own[indices]=features[best];original[indices]=levels[best];station[indices]=stations[best];deviation[indices]=deviations[best]
    mixed=np.zeros(len(grid),bool);mixed[ix[rt[features]!=rt[own[ix]]]]=True
    eligible=(own>=0)&~protected&~mixed&(role==0)&(occ<0)
    pred,term,neighbors=path_graph(codes,grid,own,original,eligible,rt,st,comp,links)
    centers=np.unique(np.searchsorted(codes,orig[dry]));raw_accept=int(np.sum(pred[centers]>=-1))
    height,grade=fit(eligible,own,original,station,grid,neighbors,rt,p,tf,pred,term)
    origmask=np.zeros(len(grid),bool);origmask[centers]=True
    marked=origmask&(pred>=-1)
    # Preserve all earlier local support pixels wherever the repaired physical forest still qualifies them.
    previous_code=encode(oldcells);oldidx=np.searchsorted(codes,previous_code).clip(max=len(grid)-1);exists=codes[oldidx]==previous_code
    unaffected=(~np.isin(oldowners,auth['omit_slots']+auth['retained_family_slots']))&exists&(pred[oldidx]>=-1)&(height[oldidx]==oldh)
    marked[oldidx[unaffected]]=True
    for j in np.flatnonzero(marked):
        while pred[j]>=0 and not marked[pred[j]]:j=pred[j];marked[j]=True
    ok=np.flatnonzero(marked);lookup=np.full(len(grid),-1,np.int32);lookup[ok]=np.arange(len(ok));down=pred[ok].copy();linked=down>=0;down[linked]=lookup[down[linked]]
    assert np.all(down[linked]>=0) and np.all(height[ok[linked]]>height[ok[down[linked]]])
    matched,ti=np.unique(np.column_stack((term[ok],rt[own[ok]])),axis=0,return_inverse=True);target,required=matched.T;witness=np.array([links[comp[g]][int(r)] for g,r in matched])
    assert np.array_equal(rt[witness[:,2]],required) and np.array_equal(st[occ[target]],st[witness[:,2]])
    missing=centers[eligible[centers]&(pred[centers]==-2)]
    lat,lon=inverse(grid[:,0]+.5,grid[:,1]+.5);native_xy=np.column_stack(((lat-water.y0)/water.dy,(lon-water.x0)/water.dx))
    reason,details=analyze_residuals(missing,eligible,neighbors,grid,own,height,rt,st,role,occ,cc,lake,comp,links,pred,native_xy,mixed,protected)
    found=exists&marked[oldidx];diff=found&(oldh!=height[oldidx]);true_grade=grade[ok];adjust=np.isfinite(true_grade)
    fields=dict(grid_rc=grid[ok],height_m=height[ok],source_reference_floor_m=original[ok],regraded_downstream_step_m_per_km=true_grade,feature=own[ok],physical_source_station_m=station[ok],
             lateral_distance_from_center_m=deviation[ok],is_original_center_sample=origmask[ok],dry_receiver_index=down,terminal_index=ti.astype(np.int32),
             terminal_water_grid_rc=grid[target],terminal_water_owner=win[target],terminal_water_stage_m=st[occ[target]],terminal_water_source_code=occ[target],
             terminal_source_root=required,terminal_connected_witness_grid_rc=witness[:,:2].astype(np.int32),terminal_connected_witness_owner=witness[:,2].astype(np.int32),
             source_root=rt[own[ok]],source_role=p['source_role'][own[ok]],plate=p['plate'][own[ok]],measured_wet_blocks=np.array(w.block_records,np.int32),
             unconnected_grid_rc=grid[missing],unconnected_source_feature=own[missing])
    fn=args.work/'final.npz';np.savez_compressed(fn,**fields)
    summary=dict(schema='lp-fjord-exposed-thalwegs-v4',supersedes=PREV,terrain=TILE,source=SOURCE,source_identity=ident,
        crossover_authority=AUTH,crossover_sha256=file_identity(store/AUTH)['sha256'],corrected_profile=CORRECTION,corrected_profile_sha256=file_identity(store/CORRECTION)['sha256'],
        atlas_key=atlas_key,corrected_wet_index='restart/fjords/s13/f4-f5-canonical-wet-v1.json',ordinary_centers=int(origmask[ok].sum()),lateral_floor_step_cells=int((~origmask[ok]).sum()),
        total_admitted=len(ok),pre_grade_fit_centers=raw_accept,grade_fit_cells=int(adjust.sum()),grade_fit_max_absolute_adjustment_m=float(np.max(np.abs(original[ok]-height[ok]))),
        realized_regraded_edges_m_per_km=[float(np.min(true_grade[adjust])),float(np.max(true_grade[adjust]))] if adjust.any() else [],
        grade_fit_authority='Dry-only R136 interval of 5 m per 8–15 km. Existing certified downstream heights stay exact. Each adjusted edge and every changed sample remain inside the gradient interval from the signed receiving-mouth control.',
        prior_cells=len(oldcells),prior_cells_at_same_height=int((found&~diff).sum()),prior_removed_cells=int((~found).sum()),prior_regraded_or_canonically_reowned_elevations=int(diff.sum()),
        unresolved_original_centers=len(missing),physical_reasons=reason,groups=details,source_features_with_certified_terrain=len(set(own[ok])),exposed_features=len(slots),
        original_dry_candidates=len(centers),protected_or_currently_submerged_original_centers=int(np.sum(origmask&(protected|(role!=0)|(occ>=0)))),
        different_root_dry_collision_centers=int(np.sum(origmask&mixed)),wet_pairs=len(matched),native_only_water_pairs=int(np.sum(win[target]<0)),source_roles=dict(Counter(map(int,fields['source_role']))),
        plates=dict(Counter(map(int,fields['plate']))),maximum_lateral_displacement_m=float(deviation[ok].max()))
    save(args.out/'FINAL.json',summary)
    receipt=publish(store,'lp-fjord-exposed-thalwegs-v4',{TILE:(fn,file_identity(fn)),INDEX:(args.out/'FINAL.json',file_identity(args.out/'FINAL.json'))},dict(cells=len(ok),remaining=len(missing),corrected_source=CORRECTION),policy,args.work)
    save(args.out/'BUILD.json',dict(status='PASS',manifest=receipt['manifest'],sha256=receipt['sha256'],terrain=TILE,index=INDEX))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ('out','work','root'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True);a.work.mkdir(exist_ok=True,parents=True)
    try:run(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
