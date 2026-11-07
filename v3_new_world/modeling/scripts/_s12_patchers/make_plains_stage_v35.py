"""Prepare complete-domain Earth feature assignments in the existing F line.
REUSE CHECK: F v25 complete source transport, F v34 area sampling, source-support
v19 labels and existing seeds. The former six anchors were inspection supports,
not terrain coverage. This adds a parameterized manifest builder, not a runner.
"""
import ast,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v34.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='e1169b2564becc6b015f017d41f6bd3d6e47811ac9d868af877e48bea1f1d70d'
addition=r'''


def plan_earth_seed_placement(allowed,banks,east_step_m,north_step_m,feature_key,*,core_cells=40):
    """Explicit data-driven donor neighbourhoods, no heights or terrain admission.

    ALL terrain subclasses need 6-12 qualified varied fine GIS/image examples,
    actual seed consumption and final comparisons. A manifest is NOT a qualified
    bank, preserved target topology, naturalness or recognizable-repetition proof.
    Input source feature bounds come from complete upstream/cut inventories.
    A different donor supplies the interior junction target; four corner controls
    keep the physical scale. Geometry validity still requires the existing map
    verifier and complete-feature transport before any placement is consumed.
    """
    free=np.asarray(allowed);dx=np.asarray(east_step_m,dtype=float)
    if free.ndim!=2 or free.dtype.kind!='b' or not free.any():raise ValueError('Placement requires nonempty Boolean ownership')
    h,w=free.shape
    if dx.shape!=(h,) or not np.isfinite(dx).all() or np.any(dx<=0) or not np.isfinite(north_step_m) or north_step_m<=0:
        raise ValueError('Placement physical metric')
    if type(core_cells) is not int or core_cells<4 or core_cells%2 or not isinstance(feature_key,str) or not feature_key:
        raise ValueError('Even assembly core and immutable feature key required')
    if not 6<=len(banks)<=12 or len({b['id'] for b in banks})!=len(banks):raise ValueError('Distinct 6-12 source bank required')
    half=(core_cells+1)*max(float(dx.max()),float(north_step_m))*.5
    pools=[];templates=[]
    for bi,bank in enumerate(banks):
        labels=np.asarray(bank['labels']);recv=np.asarray(bank['receivers']).ravel();mask=np.asarray(bank['eligible'])
        step=float(bank['step_m'])
        if labels.ndim!=2 or labels.dtype.kind not in 'iu' or mask.shape!=labels.shape or mask.dtype.kind!='b' or recv.size!=labels.size:
            raise ValueError('Source feature geometry registration')
        if not np.isfinite(step) or step<=0 or np.any((recv<-1)|(recv>=labels.size)):
            raise ValueError('Source feature metric/receiver')
        degree=np.bincount(recv[recv>=0],minlength=labels.size).reshape(labels.shape)
        pool=[]
        for feature in bank['features']:
            label=int(feature['label']);ys,xs=np.nonzero(labels==label)
            if len(ys)!=feature['cells'] or not mask[ys,xs].all():raise ValueError('Incomplete source feature inventory')
            cy=(int(ys.min())+int(ys.max()))*.5;cx=(int(xs.min())+int(xs.max()))*.5
            centre=np.array([cx*step,-cy*step])
            # Entire interpolation support of the axis-aligned window, with
            # an extra source-cell collar. Actual warped support is checked later.
            margin=int(np.ceil(half/step))+1
            ya=int(np.floor(cy))-margin;yb=int(np.ceil(cy))+margin+1
            xa=int(np.floor(cx))-margin;xb=int(np.ceil(cx))+margin+1
            if ya<0 or xa<0 or yb>labels.shape[0] or xb>labels.shape[1] or not mask[ya:yb,xa:xb].all():continue
            ry,rx=map(int,feature['receiver_yx']);all_y=np.append(ys,ry);all_x=np.append(xs,rx)
            if max(float(np.max(abs(all_y-cy))),float(np.max(abs(all_x-cx))))*step+step/np.sqrt(2.)>=half:continue
            branch=(degree[ys,xs]>=2);jy=ys[branch];jx=xs[branch]
            if not len(jy):continue
            pick=int(np.argmin((jy-cy)**2+(jx-cx)**2))
            junction=np.array([jx[pick]*step,-jy[pick]*step])
            index=len(templates);pool.append(index)
            templates.append(dict(bank_index=bi,reference_id=bank['id'],source_feature_label=label,
                source_centre_m=centre.tolist(),source_junction_m=junction.tolist(),
                source_bbox_yxyx=feature['bbox_yxyx'],source_cells=int(feature['cells']),
                source_area_km2=float(feature['area_km2']),source_relief_m=float(feature['relief_above_outlet_m'])))
        if not pool:raise ValueError('No complete feature neighbourhood fits source '+bank['id'])
        pools.append(pool)
    boxes=[]
    yy,xx=np.nonzero(free)
    for y in range((int(yy.min())//core_cells)*core_cells,int(yy.max())+1,core_cells):
        for x in range((int(xx.min())//core_cells)*core_cells,int(xx.max())+1,core_cells):
            y1=min(y+core_cells,h);x1=min(x+core_cells,w)
            if not free[y:y1,x:x1].any():continue
            if y<1 or x<1 or y1>=h or x1>=w or y1-y!=core_cells or x1-x!=core_cells:
                raise ValueError('Complete assembly block/collar exceeds retained target context')
            boxes.append((y,y1,x,x1))
    rng=SS.rng(SEED,'earth-feature-placement',feature_key)
    choices=np.arange(len(boxes))%len(banks);rng.shuffle(choices)
    for pool in pools:rng.shuffle(pool)
    uses=np.zeros(len(banks),int);ownership=np.zeros(free.shape,np.int32);placements=[];pairs=set()
    for index,((y,y1,x,x1),bi) in enumerate(zip(boxes,choices),1):
        bi=int(bi);pool=pools[bi];primary=pool[int(uses[bi])%len(pool)];uses[bi]+=1
        p=templates[primary];centre=np.asarray(p['source_centre_m']);junction=np.asarray(p['source_junction_m'])
        alternatives=[(j,q) for bj,pool2 in enumerate(pools) if bj!=bi for j in pool2 for q in range(4)]
        rng.shuffle(alternatives);selected=None
        for j,q in alternatives:
            s=templates[j];offset=np.asarray(s['source_junction_m'])-np.asarray(s['source_centre_m'])
            theta=q*np.pi/2;r=np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]])
            pair=(primary,q,float(offset[0]),float(offset[1]))
            if pair not in pairs and not np.allclose(offset,(junction-centre)@r,rtol=0,atol=1e-10):
                selected=(j,q,pair);break
        if selected is None:raise ValueError('Distinct nonaffine source controls exhausted')
        secondary,quarter,pair=selected;angle=quarter*np.pi/2
        rotation=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
        s=templates[secondary]
        rowsteps=dx[y-1:y1+1];rows=np.arange(core_cells+2)-(core_cells+1)*.5
        ty,tx=np.meshgrid(-rows*north_step_m,rows,indexing='ij')
        target=np.stack((tx*rowsteps[:,None],ty),axis=-1)
        corners=target[[0,0,-1,-1],[0,-1,-1,0]]
        other_offset=np.asarray(s['source_junction_m'])-np.asarray(s['source_centre_m'])
        sc=np.vstack((corners@rotation.T+centre,junction))
        tc=np.vstack((corners,other_offset))
        # Repeated control tuples are refused rather than relabelled as variety.
        pairs.add(pair)
        inside=free[y:y1,x:x1];ownership[y:y1,x:x1][inside]=index
        placements.append(dict(placement_id=index,bbox_yxyx=[y,y1,x,x1],primary_template=primary,
            secondary_template=secondary,quarter_turn=quarter,reference_id=p['reference_id'],
            source_controls_m=sc.tolist(),target_controls_m=tc.tolist(),owned_cells=int(inside.sum()),
            full_owned_block=bool(inside.all())))
    if np.any(free&(ownership==0)) or np.any(~free&(ownership!=0)):
        raise ValueError('Incomplete or excessive placement ownership')
    return ownership,dict(status='PLACEMENT_MANIFEST_NOT_HEIGHTS_OR_ADMISSION',core_cells=core_cells,
        feature_key=feature_key,seed=int(SS.feature_seed(SEED,'earth-feature-placement',feature_key)),seed_schema=SS.SEED_SCHEMA,
        allowed_cells=int(free.sum()),placements=placements,templates=templates,
        source_template_counts={b['id']:len(pool) for b,pool in zip(banks,pools)},
        primary_use_counts={b['id']:int(n) for b,n in zip(banks,uses)},distinct_control_combinations=len(pairs),
        repeated_control_combinations=len(placements)-len(pairs),
        limitations=['Numerical work blocks are not natural catchment boundaries.',
                    'Primary features must pass complete-map transport before use.',
                    'Cross-donor junction control is not by itself a no-copy proof.',
                    'Boundary blocks include immutable target context; no whole-feature claim there.',
                    'Actual maps, heights, seams, drainage and source comparisons remain required.'])
'''
body=raw.decode()+addition
old={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
new={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)};assert all(new[k]==v for k,v in old.items())
data=('# REUSE CHECK v35: complete-domain data-driven placement manifest; see patcher.\n'+body).encode()
p=here/'l3_plains_stage_v35.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
