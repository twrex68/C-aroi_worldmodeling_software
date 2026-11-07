"""REUSE CHECK: F70 core-first neighbourhood ownership; F35 exact physical
cell means; existing target placement/gradient assembly. Extend the same line
to irregular target masks. No new sampler, solver, source bank or runner.
Six full context cores are reserved before secondary boundary coverage. Raw
seed reuse is disclosed; this preparation cannot certify final no-copy fidelity.
"""
import ast,hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1];parent=p/'l3_plains_stage_v70.py'
assert hashlib.sha256(parent.read_bytes()).hexdigest()=='67cbbad7ffbc460bd3ab9a465b456563761d7e5baf03e1d52b4412814da9e832'
s=parent.read_text(encoding='utf-8')
addition='''
def prepare_earth_target_neighbourhoods(base_m, allowed, banks, east_step_m,
                                      north_step_m, primary_centres_yx, feature_key):
    """Physical whole-neighbourhood gradients on actual target ownership.

    ALL terrain families need 6-12 qualified varied GIS/image examples before
    and after shaping. Whole landscape cores outrank overlap context. Narrow
    boundary contexts are explicitly censored, never called complete landforms.
    Repeated donor use remains disclosed input evidence; scalar fitting and
    actual no-copy/repetition/fidelity review must precede terrain admission.
    """
    base=np.asarray(base_m);free=np.asarray(allowed);dx=np.asarray(east_step_m,float)
    if base.shape!=free.shape or free.dtype.kind!='b' or not free.any():raise ValueError('Target ownership')
    h,w=base.shape;dy=float(north_step_m)
    if dx.shape!=(h,) or not np.isfinite(dx).all() or np.any(dx<=0) or dy<=0:raise ValueError('Physical target spacing')
    if not 6<=len(banks)<=12 or len({b['id'] for b in banks})!=len(banks):raise ValueError('6-12 source bank required')
    centres=np.asarray(primary_centres_yx,int)
    if centres.shape!=(len(banks),2):raise ValueError('One complete landscape core per reference required')
    if any(b['height_m'].shape!=banks[0]['height_m'].shape or b['step_m']!=banks[0]['step_m'] for b in banks):raise ValueError('Common sampled bank support required')
    sh,sw=banks[0]['height_m'].shape;step=float(banks[0]['step_m'])
    core_m=1800. # Previously qualified 3.6-km whole-context core; no new tuning.
    support_m=(min(sh,sw)-5)*step*.5
    ry=int(np.floor(support_m/dy));rx=int(np.floor(support_m/dx.max()))
    if min(ry,rx)<2:raise ValueError('Insufficient source derivative support')
    core_owner=np.zeros(base.shape,np.int16);coverage=np.zeros(base.shape,bool);records=[]
    def add(cy,cx,primary):
        cy,cx=int(cy),int(cx);uid=len(records)+1;y0,y1=cy-ry,cy+ry+1;x0,x1=cx-rx,cx+rx+1
        if y0<2 or x0<2 or y1>h-2 or x1>w-2:raise ValueError('Source/context support leaves acquired target')
        if primary:
            ys=np.arange(y0,y1)[:,None];xs=np.arange(x0,x1)[None,:]
            core=(abs((ys-cy)*dy)<=core_m)&(abs((xs-cx)*dx[y0:y1,None])<=core_m)
            if not free[y0:y1,x0:x1][core].all() or np.any(core_owner[y0:y1,x0:x1][core]):raise ValueError('Truncated or overlapping primary core')
            core_owner[y0:y1,x0:x1][core]=uid
        coverage[y0:y1,x0:x1]|=free[y0:y1,x0:x1]
        records.append(dict(unit_id=uid,centre_yx=[cy,cx],bbox_yxyx=[y0,y1,x0,x1],complete_core=bool(primary)))
    for cy,cx in centres:add(cy,cx,True)
    while np.any(free&~coverage):
        if len(records)>=4*len(banks):raise ValueError('Distinct rigid donor orientations exhausted; no repeated stamp admitted')
        distance=ndimage.distance_transform_edt(free&~coverage,sampling=(dy,float(dx.min())))
        cy,cx=np.unravel_index(np.argmax(distance),base.shape);add(cy,cx,False)
    owner=np.zeros(base.shape,np.int16);best=np.full(base.shape,np.inf);texture=np.zeros(base.shape)
    differences=np.zeros((4,h,w));uses=np.zeros(len(banks),int);used=set()
    turns=[np.array(m,int) for m in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
    rng=SS.rng(SEED,'earth-whole-target-placement',feature_key)
    for i,record in enumerate(records):
        y0,y1,x0,x1=record['bbox_yxyx'];cy,cx=record['centre_yx'];uid=i+1
        # Primary banks each occur once; remaining contexts balance source use.
        choices=[i] if record['complete_core'] else sorted(range(len(banks)),key=lambda j:(uses[j],j))
        candidates=[]
        for bi in choices:
            z=np.asarray(banks[bi]['height_m'],float);sg=np.array([np.mean(np.diff(z,axis=1))/step,-np.mean(np.diff(z,axis=0))/step])
            local=base[y0:y1,x0:x1].astype(float);tg=np.array([np.mean(np.diff(local,axis=1)/dx[y0:y1,None]),-np.mean(np.diff(local,axis=0))/dy])
            for quarter,r in enumerate(turns):
                if (bi,quarter) not in used:candidates.append((uses[bi],float(np.sum((r.T@sg-tg)**2)),float(rng.random()),bi,quarter))
        if not candidates:raise ValueError('No distinct donor orientation remains')
        _,cost,_,bi,quarter=min(candidates);used.add((bi,quarter));bank=banks[bi];z=np.asarray(bank['height_m'],float);r=turns[quarter]
        rows=np.arange(y0-2,y1+2);cols=np.arange(x0-2,x1+2)
        xy=np.stack((np.broadcast_to(cols-cx,(len(rows),len(cols)))*dx[rows,None],np.broadcast_to(-(rows-cy)[:,None]*dy,(len(rows),len(cols)))),axis=-1)
        mapped=xy@r.T+np.array([(sw-1)*step*.5,-(sh-1)*step*.5])
        sampled,sampling=sample_earth_cell_means(z,step,np.ones(z.shape,bool),xy,mapped)
        if sampled.shape!=(y1-y0+2,x1-x0+2):raise ValueError('Sampling/collar registration')
        sl=np.s_[y0:y1,x0:x1];ys=np.arange(y0,y1)[:,None];xs=np.arange(x0,x1)[None,:]
        distance=((ys-cy)*dy)**2+((xs-cx)*dx[y0:y1,None])**2
        take=free[sl]&((core_owner[sl]==uid)|((core_owner[sl]==0)&(distance<best[sl])))
        owner[sl][take]=uid;best[sl][take]=distance[take];texture[sl][take]=(sampled[1:-1,1:-1]-np.mean(z))[take]
        grad=(sampled[1:-1,2:]-sampled[1:-1,1:-1],sampled[1:-1,1:-1]-sampled[1:-1,:-2],sampled[2:,1:-1]-sampled[1:-1,1:-1],sampled[1:-1,1:-1]-sampled[:-2,1:-1])
        for k,values in enumerate(grad):differences[k][sl][take]=values[take]
        uses[bi]+=int(take.sum());record.update(bank_index=bi,reference_id=bank['id'],quarter_turn=quarter,sampling=sampling,physical_slope_mismatch=cost)
    if np.any(free&(owner==0)) or np.any(owner[~free]):raise ValueError('Missing or excessive source ownership')
    if not np.array_equal(owner[core_owner>0],core_owner[core_owner>0]):raise ValueError('Primary core stolen')
    gx=np.diff(base.astype(float),axis=1);gy=np.diff(base.astype(float),axis=0)
    ex=free[:,:-1]&free[:,1:];ey=free[:-1]&free[1:]
    gx[ex]+=(.5*(differences[0,:,:-1]+differences[1,:,1:]))[ex]
    gy[ey]+=(.5*(differences[2,:-1]+differences[3,1:]))[ey]
    return dict(context_owner=owner,core_owner=core_owner,source_texture_m=texture,east_difference_m=gx,south_difference_m=gy),dict(
        status='ACTUAL_TARGET_SOURCE_CONTEXT_NOT_TERRAIN',placements=records,allowed_cells=int(free.sum()),
        core_cells=int((core_owner>0).sum()),primary_cores=len(banks),unsupported_cells=0,
        per_reference_placements={b['id']:sum(p['bank_index']==i for p in records) for i,b in enumerate(banks)},
        limitations=['Secondary narrow/boundary contexts are not complete core landscapes.',
        'Distinct rotations do not establish absence of recognizable repetitions.',
        'Raw per-donor texture has datum jumps: use the integrated scalar, never this texture, to derive drainage.',
        'Actual fitted fidelity, fixed ports, seams and no-copy gates remain mandatory.'])

'''
at=s.index('def prepare_earth_neighbourhood_field(');new=s[:at]+addition+s[at:]
functions=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
before,after=functions(s),functions(new);assert all(after[k]==v for k,v in before.items())
(p/'l3_plains_stage_v71.py').write_text(new,encoding='utf-8',newline='\n')
