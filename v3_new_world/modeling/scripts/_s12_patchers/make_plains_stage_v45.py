"""Bind complete Earth branch units to real target receiving cuts.
REUSE CHECK: F44 complete source trees/contact profiles; F35's rejected regular
block ownership is not reused. S19 owns target masks and terminal identities.
Extend the installed F producer; no height solve, new runner or terrain release.
"""
import ast,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v44.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='12d16a65fc5a55cf7e516aaad0ee714d983bba06e228cd9410e3c772bcf8b8e7'
addition=r'''

def _earth_target_branch_batch(anchors,base,free,receivers,owner,reserved,point_at,texture,w,h,
                               offsets,values,gradients,starts,counts,cuts,banks,features,
                               bank_use,feature_use,chosen,placements,unit_count):
    # Pure numerical kernel: no terrain or class acceptance is inferred here.
    directions=((-1,0),(0,-1),(0,1),(1,0));opposite=(3,2,1,0)
    for anchor in anchors:
        if owner[anchor]>0 or reserved[anchor]:continue
        q=receivers[anchor]
        if q<0 or not free[q]:continue
        ay=anchor//w;ax=anchor%w;dy=q//w-ay;dx=q%w-ax
        best=-1;best_bank=1<<60;best_use=1<<60;best_size=-1;best_cost=np.inf
        offset=texture[q] if owner[q]>0 else 0.
        for t in range(len(starts)):
            b=banks[t];f=features[t];size=counts[t]
            if cuts[t,0]!=dy or cuts[t,1]!=dx:continue
            bu=bank_use[b];fu=feature_use[f]
            if bu>best_bank or (bu==best_bank and fu>best_use) or (bu==best_bank and fu==best_use and size<best_size):continue
            start=starts[t];ok=True
            for j in range(start,start+size):
                y=ay+offsets[j,0];x=ax+offsets[j,1]
                if y<1 or x<1 or y>=h-1 or x>=w-1:ok=False;break
                p=y*w+x
                # The target's existing receiving path cannot return to a
                # unit whose EVERY cell is above this receiving baseline.
                if not free[p] or owner[p]>0 or reserved[p] or base[p]<=base[q]:ok=False;break
            if not ok:continue
            energy=0.;contacts=0
            for j in range(start,start+size):
                y=ay+offsets[j,0];x=ax+offsets[j,1];p=y*w+x
                for k in range(4):
                    sy,sx=directions[k];other=p+sy*w+sx
                    if owner[other]>0:
                        parent_point=point_at[other]
                        desired=.5*(gradients[j,k]-gradients[parent_point,opposite[k]])
                        residual=texture[other]-(values[j]+offset)-desired
                        energy+=residual*residual;contacts+=1
            cost=energy/contacts if contacts else 0.
            if bu<best_bank or fu<best_use or size>best_size or cost<best_cost:
                best=t;best_bank=bu;best_use=fu;best_size=size;best_cost=cost
        if best<0:continue
        uid=unit_count+1;start=starts[best];size=counts[best]
        for j in range(start,start+size):
            p=(ay+offsets[j,0])*w+ax+offsets[j,1]
            owner[p]=uid;point_at[p]=j;texture[p]=values[j]+offset
        chosen[unit_count]=best;placements[unit_count,0]=anchor;placements[unit_count,1]=q
        placements[unit_count,2]=offset;placements[unit_count,3]=best_cost
        if owner[q]==0:reserved[q]=True
        bank_use[banks[best]]+=size;feature_use[features[best]]+=1;unit_count+=1
    return unit_count


def plan_earth_target_branches(base_m,allowed,baseline_receivers,banks,feature_key,*,seconds_limit=90.,observer=None):
    """Complete branch seeds at actual target cuts; no field or pilot admission.

    ALL terrain subclasses require 6-12 varied fine GIS/scientific imagery
    examples before/after, no exact copies and actual retained fine data. This
    planner never treats coarse D8 junctions as surveyed/prescribed rivers.
    Their cut direction and the immutable target domain bind correspondence;
    source branches and every source read stencil remain complete.
    """
    import time
    from numba import njit
    base=np.asarray(base_m);free=np.asarray(allowed);recv=np.asarray(baseline_receivers)
    if base.ndim!=2 or free.shape!=base.shape or recv.shape!=base.shape or free.dtype.kind!='b':raise ValueError('Target branch registration')
    if not np.isfinite(base[free]).all() or not 6<=len(banks)<=12 or len({b['id'] for b in banks})!=len(banks):raise ValueError('Target branch/source contract')
    if not np.isfinite(seconds_limit) or seconds_limit<=0:raise ValueError('Finite placement deadline required')
    h,w=base.shape;directions=np.array([[-1,0],[0,-1],[0,1],[1,0]])
    rotations=[np.array(m,int) for m in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
    rng=SS.rng(SEED,'earth-target-branches',feature_key);templates=[];offsets=[];values=[];gradients=[];starts=[];counts=[];cuts=[];bi_list=[];fi_list=[];total=0;fi=0
    for bi in rng.permutation(len(banks)):
        bi=int(bi);b=banks[bi];z=b['height_m'];labels=b['labels'];r=b['receivers']
        if float(b['step_m'])!=75.:raise ValueError('Target proof uses accepted 75-m source samples')
        for f in sorted(b['features'],key=lambda a:(-a['cells'],a['label'])):
            yy,xx=np.nonzero(labels==f['label']);points=np.column_stack((yy,xx));outlet=np.array(f['outlet_yx']);receiving=np.array(f['receiver_yx'])
            if len(points)!=f['cells'] or np.any(points<1) or np.any(points>=np.array(z.shape)-1):raise ValueError('Incomplete source derivative support')
            external=labels.ravel()[r[yy,xx]]!=f['label']
            if external.sum()!=1 or not np.array_equal(points[external][0],outlet):raise ValueError('Source tree cut mismatch')
            for quarter,rot in enumerate(rotations):
                delta=(points-outlet)@rot.T;g=[]
                for d in directions:
                    sy,sx=d@rot;g.append(z[yy+sy,xx+sx]-z[yy,xx])
                templates.append(dict(bank_index=bi,reference_id=b['id'],source_label=int(f['label']),feature_index=fi,quarter_turn=quarter,source_outlet_yx=outlet.tolist(),source_receiving_yx=receiving.tolist(),source_cells=len(points)))
                offsets.append(delta);values.append(z[yy,xx]-z[tuple(receiving)]);gradients.append(np.array(g).T);starts.append(total);counts.append(len(points));cuts.append((receiving-outlet)@rot.T);bi_list.append(bi);fi_list.append(fi);total+=len(points)
            fi+=1
    offsets=np.concatenate(offsets).astype(np.int32);values=np.concatenate(values).astype(float);gradients=np.concatenate(gradients).astype(float)
    starts=np.array(starts,np.int64);counts=np.array(counts,np.int32);cuts=np.array(cuts,np.int32);bi_list=np.array(bi_list,np.int32);fi_list=np.array(fi_list,np.int32)
    ids=np.flatnonzero(free);linked=recv.ravel()[recv.ravel()>=0];degree=np.bincount(linked,minlength=base.size)
    distance=ndimage.distance_transform_edt(free).ravel();order=np.lexsort((ids,-distance[ids],-(degree[ids]>=2).astype(int)));anchors=ids[order]
    owner=np.zeros(base.size,np.int32);reserved=np.zeros(base.size,np.bool_);point_at=np.full(base.size,-1,np.int32);texture=np.zeros(base.size,float)
    cap=len(ids)//int(counts.min())+1;chosen=np.full(cap,-1,np.int32);placements=np.zeros((cap,4),float);bank_use=np.zeros(len(banks),np.int64);feature_use=np.zeros(fi,np.int64)
    kernel=njit(cache=False)(_earth_target_branch_batch);started=time.perf_counter();count=0;cursor=0
    while cursor<len(anchors):
        stop=min(cursor+8192,len(anchors));count=kernel(anchors[cursor:stop],base.ravel(),free.ravel(),recv.ravel(),owner,reserved,point_at,texture,w,h,offsets,values,gradients,starts,counts,cuts,bi_list,fi_list,bank_use,feature_use,chosen,placements,count);cursor=stop
        if observer:observer(dict(anchors_examined=cursor,anchors_total=len(anchors),units=count,source_nodes=int(bank_use.sum()),seconds=time.perf_counter()-started))
        if time.perf_counter()-started>=seconds_limit:break
    result=dict(node_owner=owner.reshape(base.shape),receiving_reserved=reserved.reshape(base.shape),chosen_templates=chosen[:count],placements=placements[:count])
    report=dict(status='TARGET_BRANCH_PLACEMENT_INPUT_NOT_ADMISSION',complete_anchor_scan=cursor==len(anchors),anchors_examined=cursor,anchors_total=len(anchors),units=count,source_nodes=int(bank_use.sum()),per_reference_cells={b['id']:int(bank_use[i]) for i,b in enumerate(banks)},feature_reuse_counts=feature_use.tolist(),templates=templates,feature_key=feature_key,seconds=time.perf_counter()-started,
        source_pitch_m=75.,selection='Actual baseline receiving direction; entire unit above receiving baseline, complete free nonoverlap; least-used reference cells and feature uses, largest compatible feature, full shared-contact gradient residual, stable seed ties.',
        limitations=['No actual height fit, source-context coverage, physical-boundary proof or fidelity admission.','Target D8 leads are not surveyed channels.','Repeated source pieces require actual output morphology/novelty checks.','Target physical spacing and source-footprint scale must be checked before use.'])
    return result,report
'''
body=raw.decode()+addition;ast.parse(body);p=here/'l3_plains_stage_v45.py';data=body.encode()
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
