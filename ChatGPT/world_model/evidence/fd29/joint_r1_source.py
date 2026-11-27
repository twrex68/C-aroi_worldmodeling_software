"""Reconstruct the ten affected arms jointly with their upstream dry forest, bounded by signed geometry and fixed waters."""
import argparse
from collections import Counter
import os
from pathlib import Path
import traceback
import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import dijkstra
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.lp_fjord_terrain import inverse,project
from world_model.safe_io import file_identity,load_json
from inlet import atlas,save,NativeTransform,mask_atlas
from heads import encode,CODE,sampled
from finish import canonical,protected_dry,RANGE
from gaps import field as station_field
from last import TILE as OLD,INDEX as OLD_INDEX
TILE='terrain/fjords/s13/exposed-thalwegs-50m-v6.npz'
INDEX='restart/fjords/s13/exposed-thalwegs-v6.json'
def run(args):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store,policy,oldseg,water,_,ident,key=atlas.get_inputs();del oldseg
    tf=NativeTransform.from_json(base/atlas.FRAME);p,seg,authority=canonical(store,tf)
    prior=load_json(store/OLD_INDEX)
    with np.load(store/OLD) as q:v={k:q[k] for k in q.files}
    target=v['unconnected_grid_rc'];which=v['unconnected_source_feature'];root=p['root_index'];off=p['feature_offsets'];parents=p['parent_index']
    g=v['grid_rc'];oldkeys=encode(g);oldown=v['feature'];d=v['dry_receiver_index'];oldh=v['height_m']
    # Propagate exposure to every upstream dependent of an editable old cell so the transition out of the edit stays downhill.
    movable=np.isin(oldown,np.unique(which))&(d>=0)
    for i in np.argsort(oldh):
        if d[i]>=0 and movable[d[i]]:movable[i]=True
    edits={};stats=[];missing=[]
    lineage={}
    def ancestors(f):
        if f not in lineage:
            path=[];a=parents[f]
            while a>=0 and a not in path:path.append(int(a));a=parents[a]
            lineage[f]=path
        return lineage[f]
    for rt in np.unique(root[which]):
        ids=np.flatnonzero(root[oldown]==rt);sub=which[root[which]==rt];goal=target[root[which]==rt];active_features=set(sub)
        # Full source trough width for every held source location; keep true geometries and feature ownership at original samples.
        raw=[]
        for f in np.unique(sub):
            fitted=p.copy();fitted['status']=np.full_like(p['status'],9);fitted['status'][f]=0
            xy,ow,zz,ss,dev,_,_=station_field(fitted,tf,rt,{f},goal[sub==f],g[ids])
            if not len(xy):continue
            raw.append((xy,ow,zz,ss,dev))
        ge,ow,ref,station,dist=[np.concatenate(x) for x in zip(*raw)]
        gc=encode(ge);order=np.lexsort((ow,dist,gc));sel=order[np.r_[True,np.diff(gc[order])!=0]]
        ge,ow,ref,station,dist=[x[sel] for x in (ge,ow,ref,station,dist)]
        ro,_=mask_atlas(seg,water,ge);keep=(ro==0)&~protected_dry(store,base,tf,water,ge)&~np.isin(encode(ge),oldkeys)
        ge,ow,ref,station,dist=[x[keep] for x in (ge,ow,ref,station,dist)]
        xy=np.vstack((g[ids],ge));f=np.r_[oldown[ids],ow];ref=np.r_[v['source_reference_floor_m'][ids],ref];sta=np.r_[v['physical_source_station_m'][ids],station];dev=np.r_[v['lateral_distance_from_center_m'][ids],dist]
        keys=encode(xy);sort=np.argsort(keys);sk=keys[sort];assert len(np.unique(keys))==len(keys)
        def locate(k):
            j=sort[np.searchsorted(sk,k).clip(max=len(sk)-1)];return j,keys[j]==k
        goals,match=locate(encode(goal));assert match.all()
        sf,sxy,sz,sa=sampled(p,tf,np.unique(sub));ref_by_node={(int(a),int(b)):(h,s) for a,b,h,s in zip(encode(sxy),sf,sz,sa)}
        for ix,t in zip(goals,sub):
            assert ix>=len(ids);f[ix]=t;ref[ix],sta[ix]=ref_by_node[(int(keys[ix]),int(t))];dev[ix]=0.
        fixed=np.r_[~movable[ids],np.zeros(len(ge),bool)];heights=np.r_[oldh[ids],np.full(len(ge),np.nan)].astype(np.float32)
        take=np.r_[np.ones(len(ids),bool),np.zeros(len(ge),bool)]
        donor,recv,price=[],[],[];n=len(keys);si, sj=np.indices((1,1))
        lat,lon=inverse(xy[:,0]+.5,xy[:,1]+.5);scale=project(lat,lon)[2]
        # Determine the physical original fork at each child's station zero. Foreign valleys touching farther up a guide are not new mouths.
        width=np.zeros(n);gy=np.zeros(n);gx=np.zeros(n);starts={}
        first=p['floor_m'][off[:-1]]
        for row in np.unique(f):
            ix=f==row;a,b=off[row:row+2];width[ix]=np.interp(sta[ix],p['chainage_m'][a:b],p['width_m'][a:b])
            ys,xs,_=project(*tf.latlon(*p['native_yx'][a]));gy[ix]=ys;gx[ix]=xs;starts[row]=(ys,xs)
        def addedge(a,b,oldedge=False):
            if len(a)==0:return
            # a drains into b. Graph search runs backward from fixed downstream anchors.
            ok=~fixed[a]
            if not oldedge:
                ok&=(f[a]==f[b])|np.fromiter((fb in ancestors(fa) for fa,fb in zip(f[a],f[b])),bool,len(a))&(np.hypot(xy[a,0]+.5-gy[a],xy[a,1]+.5-gx[a])*50/scale[a]<=width[a]*.65+100.)
            a,b=a[ok],b[ok]
            if len(a)==0:return
            ln=np.linalg.norm(xy[a]-xy[b],axis=1)*50/(.5*(scale[a]+scale[b]))
            cross=(dev[a]+dev[b])/np.maximum(.5*(width[a]+width[b]),1.)
            reverse=np.where(f[a]==f[b],np.maximum(0.,sta[b]-sta[a])/ln,0.)
            val=ln*(1+4*cross**2+.5*reverse)
            donor.extend(a);recv.extend(b);price.extend(val)
        for dy,dx in ((1,0),(0,1),(1,1),(1,-1)):
            j,ok=locate(keys+dy*CODE+dx);a=np.flatnonzero(ok);b=j[ok]
            if dx and dy:
                _,s1=locate(keys[a]+dy*CODE);_,s2=locate(keys[a]+dx);k=s1|s2;a,b=a[k],b[k]
            addedge(a,b);addedge(b,a)
        oldsel=np.flatnonzero(movable[ids]);j,ok=locate(oldkeys[d[ids[oldsel]]]);assert ok.all();addedge(oldsel,j,True)
        # Canonicalize duplicate edges using their least construction cost.
        de=np.asarray(donor,np.int32);re=np.asarray(recv,np.int32);weights=np.asarray(price,float)
        cl=re.astype('int64')*n+de;ii=np.lexsort((weights,cl));ii=ii[np.r_[True,np.diff(cl[ii])!=0]]
        graph=sparse.coo_matrix((weights[ii],(re[ii],de[ii])),shape=(n,n)).tocsr()
        fixedids=np.flatnonzero(fixed);ds,prev,source=dijkstra(graph,indices=fixedids,return_predecessors=True,min_only=True,directed=True)
        assert np.isfinite(ds[oldsel]).all()
        target_ok=np.isfinite(ds[goals])
        missed=[(int(row),yx.tolist()) for row,yx in zip(sub[~target_ok],goal[~target_ok])];missing+=missed
        requested=np.r_[oldsel,goals[target_ok]];take[requested]=True
        for j in requested:
            while not fixed[j] and not take[prev[j]]:j=prev[j];take[j]=True
        # Rebuild the complete upstream forest to its actual fixed dry receiver or coastal/lake water seed.
        delta=np.full(n,np.nan,np.float32);base_floor=float(first[rt]);rate=float(p['grade_m_per_km'][rt]);assert rate>0
        for j in np.argsort(ds):
            if not take[j] or fixed[j]:continue
            a=prev[j];assert a>=0 and take[a]
            step=np.linalg.norm(xy[j]-xy[a])*.05/(.5*(scale[j]+scale[a]))
            lo=float(heights[a])+.3342*step;hi=float(heights[a])+.6242*step
            # Total travel from the signed receiving mouth allows all permitted grades on every inherited dry fork.
            distance=(float(ref[j])-base_floor)/rate
            lo=max(lo,base_floor+distance*RANGE[0],float(p['stage_m'][f[j]])+1.e-6);hi=min(hi,base_floor+distance*RANGE[1])
            if hi<lo:raise ValueError(('incompatible absolute mouth',int(f[j]),int(j),lo,hi))
            heights[j]=np.float32(np.clip(ref[j],lo,hi));delta[j]=(float(heights[j])-float(heights[a]))/step
            assert RANGE[0]-1e-5<=delta[j]<=RANGE[1]+1e-5
            edits[int(keys[j])]=(xy[j],heights[j],ref[j],sta[j],f[j],rt,p['source_role'][f[j]],p['plate'][f[j]],xy[a],delta[j],dev[j])
        stats.append(dict(primary=str(p['feature_id'][rt]),held_before=len(sub),source_centers_in_forest=int(target_ok.sum()),prior_adjustable=len(oldsel),physical_anchors=len(fixedids),
            reconstructed_floor_cells=int((take&~fixed).sum()),source_ids=[str(p['feature_id'][i]) for i in np.unique(sub)],unreachable=missed))
    # All indices are remapped to the actual old global positions plus newly included source or support cells.
    prevlookup={int(k):i for i,k in enumerate(oldkeys)};changed=[k for k in edits if k in prevlookup];extra=[k for k in edits if k not in prevlookup]
    original_ids=np.asarray([prevlookup[k] for k in changed],int);new=[edits[k] for k in extra];rebuilt=[edits[k] for k in changed+extra];n=len(g)
    vv={k:value.copy() for k,value in v.items()};newg=np.asarray([rec[0] for rec in new],np.int32).reshape(-1,2);vv['grid_rc']=np.vstack((g,newg))
    edit_ids=np.r_[original_ids,np.arange(n,n+len(new))];allkeys=encode(vv['grid_rc']);order=np.argsort(allkeys)
    for k,col in [('height_m',1),('source_reference_floor_m',2),('physical_source_station_m',3),('feature',4),('source_root',5),('source_role',6),('plate',7),('regraded_downstream_step_m_per_km',9),('lateral_distance_from_center_m',10)]:
        vec=np.r_[v[k],np.zeros(len(new),v[k].dtype)];vec[edit_ids]=np.array([q[col] for q in rebuilt],vec.dtype);vv[k]=vec
    vv['is_original_center_sample']=np.r_[v['is_original_center_sample'],np.isin(encode(newg),encode(target))]
    vv['dry_receiver_index']=np.r_[d,np.zeros(len(new),np.int32)]
    rkeys=encode(np.asarray([q[8] for q in rebuilt]));receivers=order[np.searchsorted(allkeys[order],rkeys)]
    assert np.array_equal(rkeys,allkeys[receivers]);vv['dry_receiver_index'][edit_ids]=receivers
    dd=vv['dry_receiver_index'];h=vv['height_m'];term=np.r_[v['terminal_index'],np.full(len(new),-1,np.int32)]
    for j in np.argsort(h):
        a=dd[j]
        if a>=0:assert h[a]<h[j] and term[a]>=0;term[j]=term[a]
    assert (term>=0).all();vv['terminal_index']=term;assert np.array_equal(vv['terminal_source_root'][term],vv['source_root'])
    missing_mask=~np.isin(encode(target),allkeys);vv['unconnected_grid_rc']=target[missing_mask];vv['unconnected_source_feature']=which[missing_mask]
    fn=args.work/'joint.npz';np.savez_compressed(fn,**vv)
    info=dict(schema='lp-fjord-exposed-thalwegs-v6',terrain=TILE,supersedes=OLD,source=prior['source'],source_identity=ident,atlas_key=key,corrected_wet_index=prior['corrected_wet_index'],
        corrected_profile=prior['corrected_profile'],corrected_profile_sha256=prior['corrected_profile_sha256'],regions=stats,
        previous_v5_identity=file_identity(store/OLD),total_admitted=len(h),ordinary_centers=int(vv['is_original_center_sample'].sum()),lateral_floor_step_cells=int((~vv['is_original_center_sample']).sum()),
        source_features_with_certified_terrain=len(np.unique(vv['feature'])),unconnected_centers_remaining=int(missing_mask.sum()),signed_centers_recovered=int((~missing_mask).sum()),
        prior_retained=n,prior_centers_at_same_height=int(np.sum(h[:n]==oldh)),prior_changed_receiver_count=int(np.sum(dd[:n]!=d)),
        previous_maximum_height_adjustment_m=float(np.max(abs(h[:n]-oldh))),registered_wet_terminals=len(vv['terminal_water_grid_rc']),
        maximum_lateral_distance_m=float(np.max(vv['lateral_distance_from_center_m'])),measured_grade_bounds_m_per_km=list(RANGE),
        method='Independently graded actual connected dry floors into fixed water or neighboring dry receivers. The original painted paths and physical width are preserved; generated fork heights and their entire upstream dependencies are regraded jointly.')
    save(args.out/'JOINT.json',info)
    receipt=publish(store,'lp-fjord-exposed-thalwegs-v6',{TILE:(fn,file_identity(fn)),INDEX:(args.out/'JOINT.json',file_identity(args.out/'JOINT.json'))},dict(cells=len(h),remaining=int(missing_mask.sum())),policy,args.work)
    save(args.out/'BUILD.json',dict(manifest=receipt['manifest'],sha256=receipt['sha256'],terrain=TILE,index=INDEX))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ('out','work','root'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True);a.work.mkdir(exist_ok=True,parents=True)
    try:run(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
