"""Observation-aware continuation of the existing neighbourhood placement line.
REUSE CHECK: F109 exact observed sampler, F103 exposure accounting, F108
whole-context gradients and source branch inventories. No new terrain solver,
router, Earth reconstruction or replacement execution framework.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v109.py').read_text(encoding='utf-8')
helper='''
def _prepare_observed_earth_neighbourhoods(base_m, allowed, banks, east_step_m,
        north_step_m, primary_centres_yx, feature_key, placement_observer=None):
    """Place connected observed source cores and overlapping measured context.

    ALL terrain subclasses start/finish against6-12 qualified GIS/imagery
    examples; no exact copies. Native source observations are never filled.
    Every selected contributing core stays complete in initial ownership;
    these are source-retention constraints, not immutable Cëaroi geography.
    Unknown context is supplied by other observed landform placements. Actual
    integrated joins, drainage, detail and geographic repetition remain gates.
    """
    base=np.asarray(base_m);free=np.asarray(allowed);dx=np.asarray(east_step_m,float);dy=float(north_step_m)
    if base.ndim!=2 or free.shape!=base.shape or free.dtype.kind!='b' or not free.any() or not np.isfinite(base).all():raise ValueError('Target field/support')
    h,w=base.shape
    if dx.shape!=(h,) or np.any(dx<=0) or not np.isfinite(dx).all() or dy<=0:raise ValueError('Physical target spacing')
    if free[:2].any() or free[-2:].any() or free[:,:2].any() or free[:,-2:].any():raise ValueError('Sampling read stencil missing')
    if not 6<=len(banks)<=12 or len({b['id'] for b in banks})!=len(banks):raise ValueError('Per-subclass varied bank missing')
    centres=np.asarray(primary_centres_yx,int)
    if centres.shape!=(len(banks),2):raise ValueError('One primary comparison placement per reference required')
    owner=np.zeros(base.shape,np.int32);core_owner=np.zeros(base.shape,np.int32);strength=np.full(base.shape,-1.,np.float32)
    texture=np.zeros(base.shape,float);differences=np.zeros((4,h,w),float);spatial=[];pool=[];uses=np.zeros(len(banks),np.int64);source_data=[]
    rng=SS.rng(SEED,'earth-observed-connected-placement',feature_key)
    rotations=[np.array(v,int) for v in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
    for bi,bank in enumerate(banks):
        z=np.asarray(bank['height_m']);e=np.asarray(bank['eligible']);o=np.asarray(bank['observed']);labels=np.asarray(bank['labels'])
        if z.ndim!=2 or e.shape!=z.shape or o.shape!=z.shape or labels.shape!=z.shape or e.dtype.kind!='b' or o.dtype.kind!='b' or np.any(o&~e) or not np.isfinite(z).all() or bank['step_m']!=25.:raise ValueError('Registered observed source bank')
        safe=ndimage.binary_erosion(o,np.ones((5,5),bool));distance=ndimage.distance_transform_edt(o).astype(np.float32)*25.
        source_data.append((z,e,o,labels,safe,distance));spatial.append(np.zeros(z.shape,np.uint32))
        seen=set()
        for context in bank['contexts']:
            label=int(context['label']);a,b,c,d=map(int,context['bbox_yxyx']);key=(label,a,b,c,d)
            if key in seen:continue
            seen.add(key)
            if min(a,c)<0 or b>z.shape[0] or d>z.shape[1] or not e[a:b,c:d].all():raise ValueError('Context outside author footprint')
            core=labels[a:b,c:d]==label
            if not core.any() or not safe[a:b,c:d][core].all():raise ValueError('Connected core observation support incomplete')
            if np.count_nonzero(labels==label)!=int(core.sum()):raise ValueError('Truncated source core')
            if ndimage.label(core,np.ones((3,3),bool))[1]!=1:raise ValueError('Source core disconnected')
            obs=o[a:b,c:d];zz=z[a:b,c:d];ex=obs[:,:-1]&obs[:,1:];ey=obs[:-1]&obs[1:]
            slope=np.array([float(np.diff(zz.astype(float),axis=1)[ex].mean())/25.,-float(np.diff(zz.astype(float),axis=0)[ey].mean())/25.])
            pool.append(dict(bank_index=bi,label=label,bbox=[a,b,c,d],core_cells=int(core.sum()),mean=float(zz[obs].mean()),slope=slope,core_area_km2=float(context['branch_area_km2']),uses=0))
    if not pool:raise ValueError('No complete observed source contexts')
    capacities=[int(b['observed'].sum()) for b in banks]
    records=[]
    def geometry(unit,quarter,point,shift):
        a,b,c,d=unit['bbox'];sh,sw=b-a,d-c;r=rotations[quarter]
        th,tw=(sh,sw) if quarter%2==0 else (sw,sh)
        ry=int(np.floor((th-5)*25.*.5/dy));rx=int(np.floor((tw-5)*25.*.5/float(dx.max())))
        if min(ry,rx)<2 or 2*ry+5>h or 2*rx+5>w:return None
        cy=int(np.clip(point[0]+shift[0]*ry,ry+2,h-ry-3));cx=int(np.clip(point[1]+shift[1]*rx,rx+2,w-rx-3))
        y0,y1,x0,x1=cy-ry,cy+ry+1,cx-rx,cx+rx+1;sl=np.s_[y0:y1,x0:x1]
        yy=np.arange(y0,y1)[:,None];xx=np.arange(x0,x1)[None,:]
        xy=np.stack((np.broadcast_to(xx-cx,(y1-y0,x1-x0))*dx[y0:y1,None],np.broadcast_to(-(yy-cy)*dy,(y1-y0,x1-x0))),-1)
        mapped=xy@r.T+np.array([(sw-1)*12.5,-(sh-1)*12.5]);sy=np.rint(-mapped[:,:,1]/25.).astype(int);sx=np.rint(mapped[:,:,0]/25.).astype(int)
        if min(sy.min(),sx.min())<0 or sy.max()>=sh or sx.max()>=sw:return None
        z,e,o,labels,safe,distance=source_data[unit['bank_index']];known=safe[a:b,c:d][sy,sx]&free[sl];core=(labels[a:b,c:d][sy,sx]==unit['label'])
        if not core.any() or not free[sl][core].all() or not known[core].all() or np.any(core_owner[sl][core]):return None
        if ndimage.label(core,np.ones((3,3),bool))[1]!=1:return None
        quality=np.minimum(distance[a:b,c:d][sy,sx],np.minimum.reduce([np.broadcast_to((yy-y0+1)*dy,known.shape),np.broadcast_to((y1-yy)*dy,known.shape),np.broadcast_to((xx-x0+1)*dx[y0:y1,None],known.shape),np.broadcast_to((x1-xx)*dx[y0:y1,None],known.shape)]))
        take=known&(core|(core_owner[sl]==0)&(quality>strength[sl]))
        return cy,cx,sl,known,core,quality,take,sy,sx
    while True:
        primary=len(records)<len(banks)
        if primary:
            bi=len(records);candidates=[u for u in pool if u['bank_index']==bi and u['label']==int(banks[bi]['primary_label'])];point=centres[bi]
        else:
            missing=free&(owner==0)
            if not missing.any():break
            point=np.array(divmod(int(missing.argmax()),w));candidates=pool
            del missing
        # Scores include real repeated exposure across overlapping source units.
        integrals=[np.pad(v.astype(np.uint64),((1,0),(1,0))).cumsum(0).cumsum(1) for v in spatial]
        def rank(u):
            a,b,c,d=u['bbox'];ii=integrals[u['bank_index']];exposure=(int(ii[b,d])-int(ii[a,d])-int(ii[b,c])+int(ii[a,c]))/((b-a)*(d-c))
            return exposure,u['uses'],uses[u['bank_index']]/max(1,capacities[u['bank_index']]),-u['core_cells']
        candidates=sorted(candidates,key=rank);chosen=None
        shifts=((0,0),) if primary else ((1,1),(1,-1),(-1,1),(-1,-1),(0,0))
        for unit in candidates:
            # Coarse regional slope is a preference, never a fixed receiver path.
            py,px=np.clip(point,[1,1],[h-2,w-2]);target_slope=np.array([(base[py,px+1]-base[py,px-1])/(2*dx[py]),-(base[py+1,px]-base[py-1,px])/(2*dy)])
            order=sorted(range(4),key=lambda q:(float(np.sum((rotations[q].T@unit['slope']-target_slope)**2)),float(rng.random())))
            for quarter in order:
                for shift in shifts:
                    geom=geometry(unit,quarter,point,shift)
                    if geom is None:continue
                    cy,cx,sl,known,core,quality,take,sy,sx=geom
                    if not primary:
                        iy,ix=point-[sl[0].start,sl[1].start]
                        if not(0<=iy<known.shape[0] and 0<=ix<known.shape[1] and take[iy,ix]):continue
                    chosen=(unit,quarter,geom);break
                if chosen is not None:break
            if chosen is not None:break
        if chosen is None:raise ValueError('No complete observed landform covers actual target point '+str(point.tolist())+' without clipping an existing core')
        unit,quarter,geom=chosen;cy,cx,sl,known,core,quality,take,sy,sx=geom;bi=unit['bank_index'];a,b,c,d=unit['bbox'];z,e,o,labels,safe,distance=source_data[bi]
        y0,y1=sl[0].start,sl[0].stop;x0,x1=sl[1].start,sl[1].stop;yy=np.arange(y0-2,y1+2)[:,None];xx=np.arange(x0-2,x1+2)[None,:]
        xy=np.stack((np.broadcast_to(xx-cx,(len(yy),xx.shape[1]))*dx[y0-2:y1+2,None],np.broadcast_to(-(yy-cy)*dy,(len(yy),xx.shape[1]))),-1)
        mapped=xy@rotations[quarter].T+np.array([(d-c-1)*12.5,-(b-a-1)*12.5])
        sampled,sampling=sample_earth_cell_means(z[a:b,c:d],25.,o[a:b,c:d],xy,mapped,allow_unobserved=True)
        good=np.isfinite(sampled);complete=good[1:-1,1:-1]&good[:-2,1:-1]&good[2:,1:-1]&good[1:-1,:-2]&good[1:-1,2:]
        if not complete[take].all():raise ValueError('Conservative placement footprint failed exact sampler support')
        uid=len(records)+1;owner[sl][take]=uid;strength[sl][take]=quality[take];core_owner[sl][core]=uid
        texture[sl][take]=(sampled[1:-1,1:-1]-unit['mean'])[take]
        grad=(sampled[1:-1,2:]-sampled[1:-1,1:-1],sampled[1:-1,1:-1]-sampled[1:-1,:-2],sampled[2:,1:-1]-sampled[1:-1,1:-1],sampled[1:-1,1:-1]-sampled[:-2,1:-1])
        for k,value in enumerate(grad):differences[k][sl][take]=value[take]
        np.add.at(spatial[bi],(sy[take]+a,sx[take]+c),1);uses[bi]+=int(take.sum());unit['uses']+=1
        record=dict(unit_id=uid,reference_id=banks[bi]['id'],bank_index=bi,source_label=unit['label'],source_window_yxyx=unit['bbox'],source_window_yx=[a,c],centre_yx=[cy,cx],bbox_yxyx=[y0,y1,x0,x1],quarter_turn=quarter,complete_core=True,primary_comparison=primary,core_cells=int(core.sum()),core_area_km2=unit['core_area_km2'],new_or_replaced_guidance_cells=int(take.sum()),sampling=sampling,source_mean_m=unit['mean'])
        records.append(record)
        if placement_observer is not None:
            import copy
            observed=copy.deepcopy(record);observed['rng_state_after_selection']=copy.deepcopy(rng.bit_generator.state);placement_observer(observed,sampled.copy())
        if len(records)>=np.iinfo(owner.dtype).max:raise ValueError('Placement identity capacity')
    if np.any(free&(owner==0)) or np.any(owner[~free]) or not np.array_equal(owner[core_owner>0],core_owner[core_owner>0]):raise ValueError('Source coverage/core preservation failure')
    gx=np.diff(base.astype(float),axis=1);gy=np.diff(base.astype(float),axis=0);ex=free[:,:-1]&free[:,1:];ey=free[:-1]&free[1:]
    gx[ex]+=(.5*(differences[0,:,:-1]+differences[1,:,1:]))[ex];gy[ey]+=(.5*(differences[2,:-1]+differences[3,1:]))[ey]
    if not np.isfinite(gx).all() or not np.isfinite(gy).all():raise ValueError('Unobserved guidance reached target gradients')
    return dict(context_owner=owner,core_owner=core_owner,source_texture_m=texture,east_difference_m=gx,south_difference_m=gy),dict(status='OBSERVED_CONNECTED_TARGET_GUIDANCE_NOT_TERRAIN',placements=records,allowed_cells=int(free.sum()),unsupported_cells=0,core_cells=int((core_owner>0).sum()),primary_cores=len(banks),source_spatial_uses=[dict(reference_id=banks[i]['id'],used_support_cells=int((v>0).sum()),reused_support_cells=int((v>1).sum()),maximum_use=int(v.max())) for i,v in enumerate(spatial)],per_reference_placements={b['id']:sum(p['bank_index']==i for p in records) for i,b in enumerate(banks)},limitations=['Connected input cores are not fixed terrain in the Cëaroi fit.','Exact source observation coverage is not a natural-join, drainage or novelty certificate.','Raw mixed-source height offsets must not be treated as a bed; integrate qualified gradients through the existing solver.','Final source-copy/repetition and district-level detail comparisons remain required.'])

'''
start=old.index('def prepare_distinct_earth_target_neighbourhoods(')
text=old[:start]+helper+old[start:]
signature="placement_observer=None, source_reuse_policy='binary'):"
assert text.count(signature)==2
text=text.replace(signature,"placement_observer=None, source_reuse_policy='binary', observed_contexts=False):")
needle='    banks=_earth_terrain_source_banks(banks)\n    base=np.asarray(base_m);free=np.asarray(allowed);dx=np.asarray(east_step_m,float)'
assert text.count(needle)==1
text=text.replace(needle,"""    if type(observed_contexts) is not bool:raise ValueError('Explicit observation placement policy')
    if observed_contexts:
        if retained is not None or refresh_mutable_source_gradients:raise ValueError('Observation placement requires a fresh approved target support')
        return _prepare_observed_earth_neighbourhoods(base_m,allowed,banks,east_step_m,north_step_m,primary_centres_yx,feature_key,placement_observer)
    banks=_earth_terrain_source_banks(banks)
    base=np.asarray(base_m);free=np.asarray(allowed);dx=np.asarray(east_step_m,float)""")
needle='placement_observer=placement_observer,source_reuse_policy=source_reuse_policy)'
assert text.count(needle)==1
text=text.replace(needle,'placement_observer=placement_observer,source_reuse_policy=source_reuse_policy,observed_contexts=observed_contexts)')
ast.parse(text);dest=p/'l3_plains_stage_v110.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
