"""Replace three procedural tertiary courses, using actual parent beds and an organic route through each assigned trough."""
import argparse,traceback,os
from pathlib import Path
import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import dijkstra
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.lp_fjord_terrain import project,inverse
from world_model.safe_io import file_identity,load_json
from inlet import atlas,save,NativeTransform,mask_atlas
from finish import canonical,protected_dry,RANGE
from heads import encode,CODE,sampled
from gaps import field
from joint import TILE as OLD,INDEX as OLD_INDEX
TILE='terrain/fjords/s13/exposed-thalwegs-50m-v8.npz'
INDEX='restart/fjords/s13/exposed-thalwegs-v8.json'
def run(args):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store,policy,oldseg,water,_,ident,key=atlas.get_inputs();del oldseg
    tf=NativeTransform.from_json(base/atlas.FRAME);p,seg,au=canonical(store,tf)
    with np.load(store/OLD) as z:v={k:z[k] for k in z.files}
    norway=base/'v3_new_world/modeling/intermediates/archive_s12_20260925/session_ce718594_20261004_06/builder_RET/code/norway_branching_stats.json'
    empirical=load_json(norway)['tertiary_length_km'];lower=empirical['min']*1000;upper=empirical['max']*1000
    prior=load_json(store/OLD_INDEX);g,oldh,d=v['grid_rc'],v['height_m'],v['dry_receiver_index'];owner=v['feature'];offset=p['feature_offsets']
    features=np.unique(v['unconnected_source_feature']);assert len(features)==3 and (p['source_role'][features]==6).all()
    # Keep every old cell required by an independent valley and its downhill witness, including shared fork samples.
    keep=~np.isin(owner,features);owned=~keep
    for j in np.argsort(-oldh):
        if keep[j] and d[j]>=0:keep[d[j]]=True
    valid=np.flatnonzero(keep);oldkeys=encode(g);fixedkeys=oldkeys[keep];fixed=set(fixedkeys);removed=np.flatnonzero(~keep)
    acts=[];report=[];hold_near=[]
    for source in features:
        root=p['root_index'][source];par=p['parent_index'][source];a,b=offset[source:source+2]
        assert p['wet_role'][source]==3 and np.all(p['floor_m'][a:b]>p['stage_m'][source])
        co=p['native_yx'][a:b];s=p['chainage_m'][a:b];y,x,scale=project(*tf.latlon(*co.T));snap=np.column_stack((y,x))
        candidates=np.flatnonzero(keep&(owner==par));raw_norm=np.linalg.norm(g[candidates]+.5-snap[0],axis=1)*50/scale[0]
        candidates=candidates[np.argsort(raw_norm)];candidates=candidates[np.linalg.norm(g[candidates]+.5-snap[0],axis=1)*50/scale[0]<=p['width_m'][a]/2]
        if not len(candidates):raise ValueError(('No physical fork',source))
        mouth_candidates=set(candidates);inherited={int(j):(int(j),0.) for j in candidates}
        if int(source) in (66818,99129):
            # A previously shaped reach may serve both valleys when its stored receivers physically reach the specified parent fork.
            subset=np.flatnonzero(keep&(v['source_root']==root));gg=g[subset];la,ln=inverse(gg[:,0]+.5,gg[:,1]+.5);scv=project(la,ln)[2]
            scale_by=dict(zip(subset,scv))
            for j in subset[np.argsort(oldh[subset])]:
                q=d[j]
                if j in inherited or q not in inherited:continue
                length=np.linalg.norm(g[j]-g[q])*50/(.5*(scale_by[j]+scale_by[q]))
                grade=(float(oldh[j])-float(oldh[q]))*1000/length
                if grade<RANGE[0]-1.e-5 or grade>RANGE[1]+1.e-5:continue
                anchor0,already=inherited[q]
                if already+length<=s[-1]:inherited[int(j)]=(anchor0,already+length)
            alt=[i for i in inherited if i not in mouth_candidates and inherited[i][1]>=100]
            alt.sort(key=lambda i:np.linalg.norm(g[i]+.5-snap[-1])+.05*inherited[i][1]/50)
            bins=set();novel=[]
            for i in alt:
                box=tuple(g[i]//4)
                if box not in bins:bins.add(box);novel.append(i)
            candidates=np.asarray(list(candidates[:32])+novel[:160]+list(candidates[32:]),int)
        goal=np.floor(snap).astype(np.int32);saved=None;attempts=[]
        for expansion in (1.,1.7,3.,5.,12.):
            fitted=p.copy();fitted['status']=np.full_like(p['status'],9);fitted['status'][source]=0
            wid=p['width_m'].copy();wid[a:b]*=expansion;fitted['width_m']=wid
            loc,ow,rz,st,deviation,_,_=field(fitted,tf,root,{source},goal,np.vstack((goal,g[candidates])))
            codes=encode(loc);order=np.argsort(codes);sk=codes[order]
            def look(k):
                jj=order[np.searchsorted(sk,k).clip(max=len(sk)-1)];return jj,codes[jj]==k
            mo,_=mask_atlas(seg,water,loc);eligible=(mo==0)&~protected_dry(store,base,tf,water,loc)
            eligible&=~np.isin(codes,list(fixed))
            la,ln=inverse(loc[:,0]+.5,loc[:,1]+.5);mult=project(la,ln)[2]
            source_width=np.interp(st,s,p['width_m'][a:b])
            for threshold in ((1.e9,) if expansion>=5 else (220.,650.,1500.)):
                send=[];dest=[];cost=[]
                for dy,dx in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)):
                    j,ok=look(codes+dy*CODE+dx);ok&=eligible[j]&(np.abs(st[j]-st)<=threshold)
                    if dy and dx:
                        b1,o1=look(codes+dy*CODE);b2,o2=look(codes+dx);ok&=(o1&eligible[b1])|(o2&eligible[b2])
                    k=np.flatnonzero(ok);j=j[k]
                    dl=np.hypot(dy,dx)*50/(.5*(mult[k]+mult[j]));rel=(deviation[k]+deviation[j])/np.maximum(.5*(source_width[k]+source_width[j]),1.)
                    weight=dl*(1+55*rel**2+2*np.maximum(0.,st[k]-st[j])/dl)
                    send.append(k);dest.append(j);cost.append(weight)
                graph=sparse.coo_matrix((np.concatenate(cost),(np.concatenate(send),np.concatenate(dest))),shape=(len(loc),len(loc))).tocsr()
                cid,ok=look(oldkeys[candidates]);cid=cid[ok];can=candidates[ok]
                # Real parent cells are entry points only. Search leaves retained neighboring courses intact.
                c=graph[cid];usable=np.diff(c.indptr)>0;cid,can=cid[usable],can[usable]
                if not len(cid):continue
                tipdist=np.linalg.norm(loc+.5-snap[-1],axis=1)*50/scale[-1]
                for seed,anchor in zip(cid[::max(1,len(cid)//64)],can[::max(1,len(can)//64)]):
                    lengths,pred=dijkstra(graph,indices=seed,return_predecessors=True,directed=True)
                    reaches=eligible&np.isfinite(lengths)
                    if not reaches.any():continue
                    max_tip_offset=2.2*s[-1] if expansion>=5 else s[-1] if expansion>=3 else max(530.,min(2700.,.225*s[-1]))
                    ix=np.flatnonzero(reaches&(tipdist<=max_tip_offset))
                    attempts.append((expansion,threshold,int(anchor),int(reaches.sum()),float(tipdist[reaches].min()),float(st[reaches].max()),len(ix)))
                    if not len(ix):continue
                    vals=tipdist[ix]+.06*abs(st[ix]-s[-1]);ordered=ix[np.argsort(vals)]
                    for head in ordered[::max(1,len(ordered)//45)]:
                        route=[int(head)]
                        while route[-1]!=seed:
                            j=pred[route[-1]];assert j>=0;route.append(int(j))
                        route=np.asarray(route[::-1],np.int32);travel=np.r_[0,np.cumsum(np.linalg.norm(np.diff(loc[route],axis=0),axis=1)*50/(.5*(mult[route[1:]]+mult[route[:-1]])))]
                        minlen=.70*s[-1] if expansion<3 else min(.52*s[-1],4800.) if expansion<5 else 2000.
                        if travel[-1]<min(900.,minlen) or travel[-1]+inherited[int(anchor)][1]<max(minlen,lower) or travel[-1]+inherited[int(anchor)][1]>min(upper,1.5*s[-1]) or st[head]<(0. if expansion>=5 else min(.27*s[-1],2750.) if expansion>=3 else .70*s[-1]):continue
                        saved=(anchor,route,travel,loc,rz,st,deviation,source_width,expansion,threshold,tipdist[head]);break
                    if saved:break
                if saved:break
            if saved:break
        if saved is None:
            ranked=sorted(attempts,key=lambda q:q[4]);save(args.out/'REACH.json',dict(feature=int(source),trials=len(attempts),largest=sorted(ranked,key=lambda q:-q[3])[:5],nearest=ranked[:8],farthest=sorted(ranked,key=lambda q:-q[5])[:8]))
            raise ValueError(('No generated course to target landform',int(source),len(candidates)))
        anchor,route,travel,loc,rz,st,deviation,sw,expansion,threshold,tiperror=saved
        q=route[1:];vals=(oldh[anchor]+p['grade_m_per_km'][source]*travel*.001).astype(np.float32);delta=np.diff(vals.astype(float))*1000/np.diff(travel)
        assert (delta>=RANGE[0]).all() and (delta<=RANGE[1]).all()
        for rc in encode(loc[q]):assert rc not in fixed;fixed.add(rc)
        mouth,common=inherited[int(anchor)];back=[int(anchor)]
        while back[-1]!=mouth:
            previous_cell=int(d[back[-1]]);assert previous_cell>=0 and keep[previous_cell];back.append(previous_cell)
        prefix=np.asarray(back[::-1],np.int32)
        acts.append((int(source),int(anchor),prefix,loc[route].astype(np.int32),vals,rz[route],st[route],deviation[route],travel,delta,sw[route]))
        report.append(dict(feature=int(source),source_id=str(p['feature_id'][source]),parent=int(par),parent_id=str(p['feature_id'][par]),parent_fork_grid_rc=g[mouth].tolist(),first_new_bed_receives_at=g[anchor].tolist(),shared_proximal_steps=len(prefix)-1,shared_proximal_length_m=float(common),
          parent_fork_height_m=float(oldh[mouth]),fork_offset_from_original_m=float(np.linalg.norm(g[mouth]+.5-snap[0])*50/scale[0]),
          original_length_km=float(s[-1]/1000),active_length_km=float((travel[-1]+common)/1000),new_length_km=float(travel[-1]/1000),original_tip_offset_m=float(tiperror),active_cells=len(q),
          maximum_original_axis_displacement_m=float(deviation[q].max()),actual_grade_range_m_per_km=[float(delta.min()),float(delta.max())],
          retained_shared_junction_support=int(np.sum(keep&(owner==source))),replaced_v6_dry_samples=int(np.sum((~keep)&(owner==source))),superseded_candidates=int(np.sum(v['unconnected_source_feature']==source)),footprint_search_factor=expansion))
    v7_index='restart/fjords/s13/exposed-thalwegs-v7.json';existing=load_json(store/v7_index)
    improve=all(empirical['min']<=row['active_length_km']<=empirical['max'] for row in report)
    if not improve:
        save(args.out/'NO_GAIN.json',dict(existing=v7_index,measured=report[0],prior=existing['active_generated_arms'][0]));return
    vv={};anc=[]
    for k in ('terminal_water_grid_rc','terminal_water_owner','terminal_water_stage_m','terminal_water_source_code','terminal_source_root','terminal_connected_witness_grid_rc','terminal_connected_witness_owner','measured_wet_blocks'):vv[k]=v[k]
    from collections import defaultdict
    data=defaultdict(list);all_chain=[];all_actual=[];all_wid=[];all_source_dist=[]
    for src,anchor,prefix,path,hh,rz,st,dev,travel,delta,sw in acts:
        m=len(path)-1;sl=slice(1,None);root=p['root_index'][src]
        vals=dict(grid_rc=path[sl],height_m=hh[sl],source_reference_floor_m=rz[sl],physical_source_station_m=st[sl],feature=np.full(m,src),source_root=np.full(m,root),
            source_role=np.full(m,p['source_role'][src]),plate=np.full(m,p['plate'][src]),regraded_downstream_step_m_per_km=delta,lateral_distance_from_center_m=dev[sl],
            is_original_center_sample=np.zeros(m,bool),terminal_index=np.full(m,v['terminal_index'][anchor]))
        for k,value in vals.items():data[k].append(value)
        anc.append(path[:-1]);all_chain.append(travel[sl]);all_actual.append(hh[sl]);all_wid.append(sw[sl]);all_source_dist.append(dev[sl])
    for k,arrays in data.items():vv[k]=np.concatenate([v[k][keep],*arrays]).astype(v[k].dtype)
    k=encode(vv['grid_rc']);order=np.argsort(k);assert len(np.unique(k))==len(k)
    chains=np.vstack(anc);rec=np.r_[oldkeys[d[keep].clip(min=0)],encode(chains)];direct=np.flatnonzero(d[keep]<0)
    rec[direct]=k[direct];di=order[np.searchsorted(k[order],rec)];assert np.array_equal(k[di],rec);di[direct]=-1;vv['dry_receiver_index']=di.astype(np.int32)
    active=np.arange(len(valid),len(k));vv['active_generated_axis_index']=active.astype(np.int32)
    vv['active_generated_axis_chainage_m']=np.concatenate(all_chain);vv['active_generated_axis_width_m']=np.concatenate(all_wid).astype(np.float32)
    fullaxis=[];split=[0]
    for src,anchor,prefix,path,hh,rz,st,dev,travel,delta,sw in acts:
        pp=np.vstack((g[prefix],path[1:]));idx=order[np.searchsorted(k[order],encode(pp))];assert np.array_equal(pp,vv['grid_rc'][idx]);fullaxis.append(idx);split.append(split[-1]+len(idx))
    vv['active_generated_full_index']=np.concatenate(fullaxis).astype(np.int32);vv['active_generated_full_offsets']=np.array(split,np.int32)
    vv['retained_v6_generated_junction_support_index']=np.flatnonzero(np.isin(vv['feature'][:len(valid)],features)).astype(np.int32)
    vv['retired_v6_grid_rc']=g[removed];vv['superseded_procedural_grid_rc']=v['unconnected_grid_rc'];vv['superseded_procedural_source_feature']=v['unconnected_source_feature']
    vv['unconnected_grid_rc']=np.empty((0,2),np.int32);vv['unconnected_source_feature']=np.empty(0,np.int32)
    fn=args.work/'complete.npz';np.savez_compressed(fn,**vv);joined=np.isin(oldkeys,k);identical=np.sum(vv['height_m'][order[np.searchsorted(k[order],oldkeys[joined])]]==oldh[joined])
    info=dict(schema='lp-fjord-exposed-thalwegs-v8',terrain=TILE,supersedes=OLD,source=prior['source'],source_identity=ident,atlas_key=key,corrected_wet_index=prior['corrected_wet_index'],
       corrected_profile=prior['corrected_profile'],corrected_profile_sha256=prior['corrected_profile_sha256'],active_generated_arms=report,norway_source=str(norway.relative_to(base).as_posix()),norway_identity=file_identity(norway),norway_tertiary_length_km=empirical,
       supersedes_active_v7='terrain/fjords/s13/exposed-thalwegs-50m-v7.npz',previous_v6_identity=file_identity(store/OLD),total_admitted=len(k),ordinary_centers=int(vv['is_original_center_sample'].sum()),active_generated_centers=len(active),lateral_floor_step_cells=int((~vv['is_original_center_sample']).sum())-len(active),
       source_features_with_certified_terrain=len(np.unique(vv['feature'])),unconnected_centers_remaining=0,superseded_procedural_centers=len(v['unconnected_grid_rc']),withdrawn_v6_rows=len(removed),
       previous_cells_at_same_locations=int(joined.sum()),previous_cells_at_same_height=int(identical),registered_wet_terminals=len(vv['terminal_water_grid_rc']),
       maximum_lateral_distance_m=float(np.max(vv['lateral_distance_from_center_m'])),measured_grade_bounds_m_per_km=list(RANGE),
       method='Three generated tertiary axes run from their actual retained parent forks to their assigned headwater areas. Array order is downstream to upstream within each active feature. Other courses retain every previously verified dry downpath. Shared junction support is explicitly indexed. The 257 former candidate samples have been superseded by the three active dry courses.')
    save(args.out/'FINAL.json',info)
    release=publish(store,'lp-fjord-exposed-thalwegs-v8',{TILE:(fn,file_identity(fn)),INDEX:(args.out/'FINAL.json',file_identity(args.out/'FINAL.json'))},dict(cells=len(k),held=0,active_procedural_axes=3),policy,args.work)
    save(args.out/'BUILD.json',dict(manifest=release['manifest'],sha256=release['sha256'],terrain=TILE,index=INDEX))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ('out','work','root'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True);a.work.mkdir(exist_ok=True,parents=True)
    try:run(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
