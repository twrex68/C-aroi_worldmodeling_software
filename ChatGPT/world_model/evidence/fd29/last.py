"""Fit the remaining individual drawn/generated dry arms and consolidate the current terrain in one file."""
import argparse
from collections import Counter,defaultdict
import os
from pathlib import Path
import traceback
import numpy as np
from numba import njit
from scipy import sparse
from scipy.sparse.csgraph import dijkstra
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.lp_fjord_terrain import inverse,project
from world_model.safe_io import file_identity,load_json
from inlet import HERE,atlas,save,NativeTransform,mask_atlas
from heads import encode,CODE
from finish import canonical,protected_dry,RANGE,TILE as V4,INDEX as V4_INDEX
from gaps import field as station_field,TILE as ADD

TILE='terrain/fjords/s13/exposed-thalwegs-50m-v5.npz'
INDEX='restart/fjords/s13/exposed-thalwegs-v5.json'

@njit(cache=True)
def legal(order,prev,focus,xy,scale,fixed,physical,low,high):
    # The whole range of attainable heights is maintained at each step; greedy selection of
    # one interim grade can incorrectly declare a surveyed route impossible.
    n=len(low);lower=np.full(n,np.inf);upper=np.full(n,-np.inf)
    lower[focus]=low[focus];upper[focus]=high[focus];endpoint=-1;gap=np.inf;visible=0
    for q in order:
        if q==focus:continue
        p=prev[q]
        if p<0 or fixed[p] or lower[p]>upper[p]:continue
        step=np.hypot(xy[p,0]-xy[q,0],xy[p,1]-xy[q,1])*.05/(.5*(scale[p]+scale[q]))
        a=lower[p]-.6242*step;b=upper[p]-.3342*step
        if fixed[q]:
            visible+=1
            residual=max(physical[q]-b,a-physical[q],0.)
            gap=min(gap,residual)
            if a<=physical[q]<=b:endpoint=q;break
        else:
            lower[q]=max(low[q],a);upper[q]=min(high[q],b)
    return endpoint,lower,upper,gap,visible

def graph(loc,allowed,metric,width,ac):
    keys=encode(loc);st=np.argsort(keys);sk=keys[st];s=[];d=[];w=[]
    for dy,dx in ((1,0),(0,1),(1,1),(1,-1)):
        k=keys+dy*CODE+dx;j=st[np.searchsorted(sk,k).clip(max=len(keys)-1)]
        ok=allowed&allowed[j]&(k==keys[j]);a=np.flatnonzero(ok);b=j[a]
        if dy and dx:
            g1=keys[a]+dy*CODE;p1=st[np.searchsorted(sk,g1).clip(max=len(keys)-1)]
            g2=keys[a]+dx;p2=st[np.searchsorted(sk,g2).clip(max=len(keys)-1)]
            ok=(allowed[p1]&(keys[p1]==g1))|(allowed[p2]&(keys[p2]==g2));a,b=a[ok],b[ok]
        length=np.hypot(dy,dx)*50/(.5*(ac[a]+ac[b]))
        cross=(metric[a]+metric[b])/np.maximum(width[a]+width[b],1.)
        s.append(a);d.append(b);w.append(length*(1+2*cross**2))
    s,d,w=map(np.concatenate,(s,d,w))
    return sparse.coo_matrix((np.r_[w,w],(np.r_[s,d],np.r_[d,s])),shape=(len(keys),len(keys))).tocsr()

def run(args):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store,policy,oldseg,water,_,ident,key=atlas.get_inputs();del oldseg;tf=NativeTransform.from_json(base/atlas.FRAME)
    p,seg,auth=canonical(store,tf);rt=p['root_index'];offset=p['feature_offsets']
    with np.load(store/V4) as old:v={k:old[k] for k in old.files}
    with np.load(store/ADD) as extra:u={k:extra[k] for k in extra.files}
    egrid=np.vstack((v['grid_rc'],u['grid_rc']));heights=np.r_[v['height_m'],u['height_m']];root=np.r_[v['source_root'],u['source_root']]
    registered={int(key):(float(h),int(r)) for key,h,r in zip(encode(egrid),heights,root)}
    targets=v['unconnected_grid_rc'];targetids=v['unconnected_source_feature'];available=np.array([int(k) not in registered for k in encode(targets)])
    extra_records={};diag=[]
    for feature in sorted(set(targetids[available]),key=lambda k:(p['source_role'][k],int(k))):
        aims=targets[(targetids==feature)&available];fk=int(feature);r=rt[feature];family_anchor=egrid[root==r]
        fitted=p.copy();fitted['status']=np.full_like(p['status'],9);fitted['status'][feature]=0
        loc,owner,z,sta,deviation,shape,lo=station_field(fitted,tf,r,{fk},aims,family_anchor)
        keys=encode(loc);ordered=np.argsort(keys);sk=keys[ordered];coord={int(q):j for j,q in enumerate(keys)}
        active=np.ones(len(loc),bool)
        roles,_=mask_atlas(seg,water,loc);active&=(roles==0)&~protected_dry(store,base,tf,water,loc)
        fixed=np.zeros(len(keys),bool);physical=np.full(len(keys),np.nan)
        for j,k in enumerate(keys):
            rec=registered.get(int(k))
            if rec:
                if rec[1]==r:fixed[j]=True;physical[j]=rec[0]
                else:active[j]=False
        aa,bb=offset[feature:feature+2];s=p['chainage_m'][aa:bb];width=np.interp(sta,s,p['width_m'][aa:bb])*.5-100
        lower=np.maximum(p['stage_m'][feature]+1e-6,p['floor_m'][aa]+sta*RANGE[0]*.001)
        upper=p['floor_m'][aa]+sta*RANGE[1]*.001
        la,ln=inverse(loc[:,0]+.5,loc[:,1]+.5);scale=project(la,ln)[2]
        graph1=graph(loc,active,deviation,width,scale);graph2=None
        qids=sorted((coord[int(k)] for k in encode(aims) if int(k) in coord),key=lambda j:-sta[j])
        missing=[];attempt_count=successful=0;closest=[];seen_total=0
        for q in qids:
            if fixed[q] or not active[q]:continue
            end=-1
            for passno in (0,1):
                if passno==1 and graph2 is None:graph2=graph(loc,active,np.zeros_like(deviation),width,scale)
                weights,prev=dijkstra(graph1 if passno==0 else graph2,indices=q,return_predecessors=True,directed=True)
                order=np.argsort(weights)
                tested=order[np.isfinite(weights[order])]
                end,lw,up,gap,seen=legal(tested,prev,q,loc,scale,fixed,physical,lower,upper)
                attempt_count+=1;seen_total+=seen
                if np.isfinite(gap):closest.append(float(gap))
                if end>=0:break
            if end<0:missing.append(int(q));continue
            successful+=1;j=end
            while j!=q:
                k=prev[j];assert k>=0 and not fixed[k]
                step=np.linalg.norm(loc[k]-loc[j])*.05/(.5*(scale[k]+scale[j]))
                a=max(lw[k],physical[j]+.3342*step);b=min(up[k],physical[j]+.6242*step)
                if a>b+1.e-9:raise ValueError('Interval backtrack mismatch')
                val=np.float32(np.clip(z[k],a,b));g=(float(val)-physical[j])/step
                assert RANGE[0]-1e-5<=g<=RANGE[1]+1e-5 and val>p['stage_m'][feature]
                fixed[k]=True;physical[k]=val;registered[int(keys[k])]=(float(val),int(r))
                extra_records[int(keys[k])]=(loc[k],val,z[k],sta[k],feature,r,p['source_role'][feature],p['plate'][feature],loc[j],g,deviation[k])
                j=k
        diag.append(dict(id=str(p['feature_id'][feature]),feature_index=fk,candidate_width_area_cells=len(loc),requested_centers=len(aims),
            supported_targets=sum(int(k) in registered for k in encode(aims)),natural_path_trees_tested=attempt_count,accepted_full_interval_paths=successful,
            tested_reachable_anchor_states=seen_total,minimum_failed_or_accepted_datum_m=min(closest) if closest else None))
    # Cumulative product, resolving every edge against the actual terrain cell that owns its donor.
    vv={};new=list(extra_records.values());N=len(v['grid_rc']);N1=len(u['grid_rc'])
    newg=np.array([q[0] for q in new],np.int32).reshape(-1,2);newrc=np.array([q[8] for q in new],np.int32).reshape(-1,2)
    vv['grid_rc']=np.vstack((v['grid_rc'],u['grid_rc'],newg)).astype(np.int32)
    key=encode(vv['grid_rc']);order=np.argsort(key);assert len(np.unique(key))==len(key)
    for field,col in [('height_m',1),('source_reference_floor_m',2),('physical_source_station_m',3),('feature',4),('source_root',5),('source_role',6),('plate',7),('regraded_downstream_step_m_per_km',9),('lateral_distance_from_center_m',10)]:
        vv[field]=np.r_[v[field],u[field],np.asarray([q[col] for q in new],dtype=v[field].dtype)].astype(v[field].dtype)
    unkeys=encode(targets);vv['is_original_center_sample']=np.r_[v['is_original_center_sample'],np.isin(encode(u['grid_rc']),unkeys),np.isin(encode(newg),unkeys)]
    downstream=np.vstack((u['dry_receiver_grid_rc'],newrc))
    location=order[np.searchsorted(key[order],encode(downstream))];assert np.array_equal(vv['grid_rc'][location],downstream)
    vv['dry_receiver_index']=np.r_[v['dry_receiver_index'],location.astype(np.int32)]
    for field in ('terminal_water_grid_rc','terminal_water_owner','terminal_water_stage_m','terminal_water_source_code','terminal_source_root','terminal_connected_witness_grid_rc','terminal_connected_witness_owner','measured_wet_blocks'):vv[field]=v[field]
    term=np.full(len(key),-1,np.int32);term[:N]=v['terminal_index']
    height=vv['height_m'];dd=vv['dry_receiver_index'];added=np.arange(N,len(key))
    assert np.all(height[added]>height[dd[added]])
    for j in added[np.argsort(height[added])]:term[j]=term[dd[j]];assert term[j]>=0
    vv['terminal_index']=term
    remain=~np.isin(unkeys,key);vv['unconnected_grid_rc']=targets[remain];vv['unconnected_source_feature']=targetids[remain]
    # Report physical length of still unqualified intervals along each original source guide.
    intervals=[]
    for f in np.unique(targetids[remain]):
        body=vv['unconnected_grid_rc'][vv['unconnected_source_feature']==f];bk=encode(body)
        a,b=offset[f:f+2];arc=p['chainage_m'][a:b];native=p['native_yx'][a:b];line=np.unique(np.r_[arc,np.arange(0,arc[-1],10.),arc[-1]])
        mid=.5*(line[:-1]+line[1:]);pts=np.array([np.interp(mid,arc,native[:,i]) for i in (0,1)])
        yy,xx,_=project(*tf.latlon(*pts));cells=np.floor(np.column_stack((yy,xx))).astype(int);inside=np.isin(encode(cells),bk)
        intervals.append(dict(primary=str(p['feature_id'][rt[f]]),feature=str(p['feature_id'][f]),role=int(p['source_role'][f]),cells=len(body),length_km=float(np.diff(line)[inside].sum()/1000)))
    meta=load_json(store/V4_INDEX);fn=args.work/'cumulative.npz';np.savez_compressed(fn,**vv)
    summary=dict(schema='lp-fjord-exposed-thalwegs-v5',terrain=TILE,supersedes=V4,already_includes=[V4,ADD],base_identity=file_identity(store/V4),
        additional_core_identity=file_identity(store/ADD),source=meta['source'],source_identity=ident,atlas_key=meta['atlas_key'],corrected_wet_index=meta['corrected_wet_index'],
        absolute_sea_and_lake_controls_untouched=True,corrected_profile=meta['corrected_profile'],corrected_profile_sha256=meta['corrected_profile_sha256'],
        total_admitted=len(key),ordinary_centers=int(vv['is_original_center_sample'].sum()),lateral_floor_step_cells=int((~vv['is_original_center_sample']).sum()),
        v4_cells_unchanged=N,first_addition=N1,additional_individual_fit_cells=len(newg),individually_recovered_centers=int(np.isin(unkeys,encode(newg)).sum()),
        unconnected_centers_remaining=int(remain.sum()),vanished_cross_family_collisions=meta['different_root_dry_collision_centers']==0,
        unconnected_source_intervals=intervals,interval_trials=diag,registered_wet_terminals=len(vv['terminal_water_grid_rc']),
        measured_grade_bounds_m_per_km=list(RANGE),source_features_with_certified_terrain=len(np.unique(vv['feature'])),
        source_roles=dict(Counter(map(int,vv['source_role']))),plates=dict(Counter(map(int,vv['plate']))),
        method='Full-width samples are limited to the source flat floor at least 100 m from its sidewall. Legal intervals are propagated along individual natural routes. Every admitted edge descends into previously verified terrain and shares its outlet.',
        prior_width_search=meta['maximum_lateral_displacement_m'],maximum_lateral_distance_m=float(np.max(vv['lateral_distance_from_center_m'])))
    save(args.out/'CUMULATIVE.json',summary)
    receipt=publish(store,'lp-fjord-exposed-thalwegs-v5',{TILE:(fn,file_identity(fn)),INDEX:(args.out/'CUMULATIVE.json',file_identity(args.out/'CUMULATIVE.json'))},dict(cells=len(key),remaining=int(remain.sum())),policy,args.work)
    save(args.out/'BUILD.json',dict(manifest=receipt['manifest'],sha256=receipt['sha256'],terrain=TILE,index=INDEX))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ('out','work','root'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True);a.work.mkdir(exist_ok=True,parents=True)
    try:run(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
