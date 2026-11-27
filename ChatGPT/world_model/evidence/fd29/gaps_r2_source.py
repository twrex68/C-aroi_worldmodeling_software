"""Search the entire ruled flat trough floor around the three remaining dry headwater groups."""
import argparse
from collections import Counter
import os
from pathlib import Path
import traceback
import numpy as np
from scipy.spatial import cKDTree
from world_model.lp_fjord_terrain import inverse,project
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json
from inlet import HERE,atlas,save,NativeTransform,mask_atlas
from heads import encode,CODE,sampled
from finish import canonical,fit,protected_dry,INDEX as BASE_INDEX,TILE as BASE_TILE
TILE='terrain/fjords/s13/exposed-head-final-gaps-50m-v1.npz'
INDEX='restart/fjords/s13/exposed-head-final-gaps-v1.json'

def field(p,tf,rt,subset,target,anchors):
    root=p['root_index'];off=p['feature_offsets'];seeds=np.array([i for i in subset],int)
    radius=max(np.max(p['width_m'][off[i]:off[i+1]])*.5 for i in seeds)
    y,x=target.T;lat,lon=inverse(y+.5,x+.5);zoom=float(project(lat,lon)[2].max())
    near=cKDTree(anchors).query(target)[1];positions=np.vstack((target,anchors[near]))
    pad=int(np.ceil(radius*zoom/50))+6;lo=positions.min(axis=0)-pad;hi=positions.max(axis=0)+pad+1
    d=hi-lo;assert np.prod(d)<=14000000,(rt,d)
    owner=np.full(d,-1,np.int32);metric=np.full(d,np.inf,np.float32);z=np.full(d,np.nan,np.float32);chain=np.zeros(d,float)
    for f in np.flatnonzero((root==rt)&(p['status']==0)&(p['wet_role']>1)):
        a,b=off[f:f+2];xy=p['native_yx'][a:b];ys,xs,sc=project(*tf.latlon(*xy.T));path=np.column_stack((ys,xs))
        widths=p['width_m'][a:b];floors=p['floor_m'][a:b];arc=p['chainage_m'][a:b];buf=np.max(sc*widths/100)
        if np.any(path.min(axis=0)-buf>hi) or np.any(path.max(axis=0)+buf<lo):continue
        for j,(u,v) in enumerate(zip(path,path[1:])):
            if max(floors[j:j+2])<=p['stage_m'][f]:continue
            r=max((widths[j]*.5-100)*sc[j],(widths[j+1]*.5-100)*sc[j+1])/50.
            begin=np.maximum(lo,np.floor(np.minimum(u,v)-r-1).astype(int));end=np.minimum(hi,np.ceil(np.maximum(u,v)+r+1).astype(int))
            if (end<=begin).any():continue
            dy,dx=v-u;den=dx*dx+dy*dy
            if den<1.e-14:continue
            yy,xx=np.ogrid[begin[0]:end[0],begin[1]:end[1]]
            t=np.clip(((yy+.5-u[0])*dy+(xx+.5-u[1])*dx)/den,0.,1.)
            dist=np.hypot(yy+.5-u[0]-t*dy,xx+.5-u[1]-t*dx)*50/(sc[j]+t*(sc[j+1]-sc[j]))
            half=.5*(widths[j]+t*(widths[j+1]-widths[j]))-100
            ref=floors[j]+t*(floors[j+1]-floors[j]);s=np.s_[begin[0]-lo[0]:end[0]-lo[0],begin[1]-lo[1]:end[1]-lo[1]]
            update=(dist<metric[s])&(dist<=half)&(ref>p['stage_m'][f])
            metric[s][update]=dist[update];owner[s][update]=f;z[s][update]=ref[update]
            chain[s][update]=arc[j]+t[update]*(arc[j+1]-arc[j])
    ly,lx=np.where(owner>=0);grid=np.column_stack((ly,lx))+lo
    return grid,owner[ly,lx],z[ly,lx],chain[ly,lx],metric[ly,lx],d,lo

def run(args):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store,policy,original_seg,water,_,ident,key=atlas.get_inputs();del original_seg
    tf=NativeTransform.from_json(base/atlas.FRAME);p,seg,auth=canonical(store,tf)
    with np.load(store/BASE_TILE) as z:
        wanted=z['unconnected_grid_rc'];which=z['unconnected_source_feature'];existing=z['grid_rc'];owners=z['feature'];ez=z['height_m'];earc=z['physical_source_station_m']
    ekeys=encode(existing);eorder=np.argsort(ekeys);root=p['root_index'];acts=[];details=[]
    req=load_json(store/BASE_INDEX);all_exposed=np.unique(which)
    of,oc,oz,orig_arc=sampled(p,tf,all_exposed);okeys=encode(oc)
    for rt in sorted(set(root[which])):
        flag=root[which]==rt;goals=wanted[flag];features=which[flag];gkey=encode(goals)
        same=root[owners]==rt;loc,owner,reference,station,lateral,dim,lo=field(p,tf,rt,set(features),goals,existing[same]);lk=encode(loc)
        order=np.argsort(lk);codes=lk[order];loc,owner,reference,station,lateral=[a[order] for a in (loc,owner,reference,station,lateral)]
        ix=np.searchsorted(codes,gkey).clip(max=len(codes)-1);assert np.array_equal(codes[ix],gkey)
        target=np.zeros(len(loc),bool);target[ix]=True;source_by_key={(k,f):(zz,a) for k,f,zz,a in zip(okeys,of,oz,orig_arc)}
        for j,f,k in zip(ix,features,gkey):
            old,arc=source_by_key[(k,f)];owner[j]=f;reference[j]=old;station[j]=arc
        ex=eorder[np.searchsorted(ekeys[eorder],codes).clip(max=len(ekeys)-1)];occupied=ekeys[ex]==codes
        seed=occupied&(root[owners[ex]]==rt)
        owner[seed]=owners[ex[seed]];reference[seed]=ez[ex[seed]];station[seed]=earc[ex[seed]]
        roles,_=mask_atlas(seg,water,loc);protected=protected_dry(store,base,tf,water,loc)
        eligible=(~occupied|seed)&(roles==0)&~protected
        # A sharply deflected but admissible path can emerge from either side of the actual flat valley floor.
        nbs=[]
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if dy or dx:
                    lookup=codes+dy*CODE+dx;i=np.searchsorted(codes,lookup).clip(max=len(codes)-1)
                    nbs.append(np.where(codes[i]==lookup,i,-1).astype(np.int32))
        nbs=np.column_stack(nbs);pred=np.full(len(loc),-2,np.int32);term=np.full(len(loc),-1,np.int32)
        pred[seed&eligible]=-1;term[seed&eligible]=np.flatnonzero(seed&eligible)
        heights,grade=fit(eligible,owner,reference,station,loc,nbs,root,p,tf,pred,term)
        finish=target&(pred>=0);used=finish.copy()
        for j in np.flatnonzero(used):
            while pred[j]>=0 and not seed[pred[j]] and not used[pred[j]]:
                j=pred[j];used[j]=True
        keep=np.flatnonzero(used);df=pred[keep];assert (df>=0).all()
        downstream=loc[df];assert (heights[keep]>heights[df]).all()
        assert not (protected[keep]|(roles[keep]!=0)|occupied[keep]).any()
        # Measure chainage represented by the still held centre cells to ten-metre precision.
        mismatch=goals[pred[ix]<0];remain=set(encode(mismatch));length_m=0.;part_lengths={}
        for f in set(features):
            a,b=p['feature_offsets'][f:f+2];pts=p['native_yx'][a:b];s=p['chainage_m'][a:b];line=np.unique(np.r_[s,np.arange(0,s[-1],10),s[-1]])
            m=.5*(line[:-1]+line[1:]);coord=np.array([np.interp(m,s,pts[:,j]) for j in (0,1)])
            y,x,_=project(*tf.latlon(*coord));r=np.floor(np.column_stack((y,x))).astype(int);match=np.isin(encode(r),list(remain))
            value=float(np.diff(line)[match].sum());length_m+=value;part_lengths[str(p['feature_id'][f])]=value
        acts.append(dict(grid_rc=loc[keep],height_m=heights[keep],source_reference_floor_m=reference[keep],physical_source_station_m=station[keep],
            feature=owner[keep],source_root=root[owner[keep]],source_role=p['source_role'][owner[keep]],plate=p['plate'][owner[keep]],
            dry_receiver_grid_rc=downstream,downstream_is_existing_v4=seed[df],v4_terminal_grid_rc=loc[term[keep]],
            regraded_downstream_step_m_per_km=grade[keep],is_recovered_center=target[keep],lateral_distance_from_center_m=lateral[keep]))
        details.append(dict(primary=str(p['feature_id'][rt]),root=int(rt),source_feature_ids=[str(p['feature_id'][i]) for i in sorted(set(features))],
            requested_centers=len(goals),qualified_center_cells=int(finish.sum()),additional_support_cells=len(keep)-int(finish.sum()),
            field_cells=len(loc),affected_full_grid=dim.tolist(),canonical_v4_anchors=int((seed&eligible).sum()),remaining_centers=len(mismatch),
            signed_chainage_m_remaining=length_m,remaining_chainage_m_per_feature=part_lengths,
            largest_lateral_distance_m=float(lateral[keep].max()) if len(keep) else 0,
            maximum_grade_adjustment_m=float(np.max(np.abs(heights[keep]-reference[keep]))) if len(keep) else 0,
            grade_range=[float(grade[keep].min()),float(grade[keep].max())] if len(keep) else []))
    allfields={k:np.concatenate([g[k] for g in acts]) for k in acts[0]}
    assert len(np.unique(encode(allfields['grid_rc'])))==len(allfields['height_m'])
    fn=args.work/'reach.npz';np.savez_compressed(fn,**allfields)
    out=dict(schema='lp-fjord-full-width-dry-head-gaps-v1',terrain=TILE,base=BASE_TILE,base_identity=file_identity(store/BASE_TILE),
       atlas_correction=req['corrected_wet_index'],scope='Add only the newly certified dry samples. Saved downstream global coordinates lead without an uphill step to the existing v4 terrain and its proved water terminal.',
       regions=details,prior_held=len(wanted),new_cells=len(allfields['height_m']),newly_supported_centers=int(allfields['is_recovered_center'].sum()),
       remaining_centers=sum(r['remaining_centers'] for r in details),full_width_rule='Actual interpolated signed waterline half-width less the ruled 100 m bank on each side, preserving other waters and established terrain.',
       source_mouth_band='Every generated dry step remains in the authored 5 m per 8–15 km interval; its level also lies within this interval accumulated from its own source receiving-floor control.')
    save(args.out/'GAPS.json',out)
    receipt=publish(store,'lp-fjord-exposed-head-final-gaps-v1',{TILE:(fn,file_identity(fn)),INDEX:(args.out/'GAPS.json',file_identity(args.out/'GAPS.json'))},dict(extra=out['new_cells'],centers=out['newly_supported_centers'],remaining=out['remaining_centers']),policy,args.work)
    save(args.out/'BUILD.json',dict(terrain=TILE,index=INDEX,manifest=receipt['manifest'],sha256=receipt['sha256']))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ('out','work','root'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True);a.work.mkdir(exist_ok=True,parents=True)
    try:run(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
