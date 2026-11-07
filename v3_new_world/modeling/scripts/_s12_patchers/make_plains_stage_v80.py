"""Whole-landscape seed entry in the existing Stage-F producer.
REUSE CHECK: F79 whole-source sampler/gradient join, S23 fine geometry, scipy
FFT already installed. Opt-in rectangular direct solution of the SAME normal
equations avoids iterative whole-frame integration; legacy defaults unchanged.
Carving remains the installed E7 engine, not a new process implementation.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1]
s=(p/'l3_plains_stage_v79.py').read_text(encoding='utf-8');t=s
old='constraint_checkpoint=None, constraint_all_rows=False):'
new='constraint_checkpoint=None, constraint_all_rows=False, rectangular_direct=False):'
assert t.count(old)==1;t=t.replace(old,new)
anchor='    if skip_screen:\n        correction=np.zeros(m);info=0'
# Keep validation and assembled equations, changing only their opt-in solver.
anchor='    if skip_screen:\n        # The unconstrained optimum selects omitted rows only.'
replacement='''    if rectangular_direct:
        # ALL terrain classes require 6-12 qualified GIS/image references and
        # actual morphology comparisons. This solves gradients, not hydrology.
        if type(rectangular_direct) is not bool or drainage_edges is not None or not v.all():
            raise ValueError('Rectangular direct path is unconstrained/all-valid only')
        ys,xs=np.nonzero(free);y0,y1=int(ys.min()),int(ys.max()+1);x0,x1=int(xs.min()),int(xs.max()+1)
        if y0<1 or x0<1 or y1>=h or x1>=w or not free[y0:y1,x0:x1].all() or m!=(y1-y0)*(x1-x0):
            raise ValueError('Rectangular direct path requires one interior rectangle')
        if not np.all(c==1.) or not np.all(diagonal==4.):
            raise ValueError('Rectangular direct path requires unit conductance')
        from scipy.fft import dstn,idstn
        rh,rw=y1-y0,x1-x0
        eigen=(2.-2.*np.cos(np.pi*np.arange(1,rh+1)/(rh+1)))[:,None]+(2.-2.*np.cos(np.pi*np.arange(1,rw+1)/(rw+1)))[None,:]
        correction=idstn(dstn(rhs.reshape(rh,rw),type=1,norm='ortho',workers=1)/eigen,type=1,norm='ortho',workers=1).ravel()
        info=0;iteration[0]=1
    elif skip_screen:
        # The unconstrained optimum selects omitted rows only.'''
assert t.count(anchor)==1;t=t.replace(anchor,replacement)
t+='''

def prepare_holistic_earth_seed(base_m, valid, analysis_mask, banks, east_step_m,
                               north_step_m, feature_key, *, context_observer=None):
    """One connected initial landscape; authored constraints supplied upstream.

    ALL terrain types/families/subclasses start and finish against 6-12 varied
    qualified high-fidelity GIS and scientific images. This seed is inspiration
    for the existing process engine, not a copied/final terrain acceptance.
    Generated demonstration cores are comparison windows, never fixed terrain.
    The two-sample outer ring is numerical boundary data only; the caller must
    prove upstream/process context and receiving obligations before evolution.
    """
    base=np.asarray(base_m);valid=np.asarray(valid);analysis=np.asarray(analysis_mask)
    if not valid.all() or analysis.shape!=base.shape or analysis.dtype.kind!='b':
        raise ValueError('Complete registered analysis/context required')
    h,w=base.shape;free=np.ones(base.shape,bool);free[:2]=False;free[-2:]=False;free[:,:2]=False;free[:,-2:]=False
    if np.any(analysis&~free):raise ValueError('Analysis touches numerical boundary')
    dx=np.asarray(east_step_m,float);dy=float(north_step_m)
    half_y=int(np.ceil(1800/dy))+1;half_x=int(np.ceil(1800/float(dx.min())))+1
    available=analysis.copy();centres=[]
    # Reuse complete-core geometry from whole_target_capacity; never shrink a
    # landform merely to fit a thin finger or lock its pixels in later carving.
    for index in range(len(banks)):
        fits=ndimage.minimum_filter(available.astype(np.uint8),size=(2*half_y+1,2*half_x+1),mode='constant')>0
        if not fits.any():raise ValueError('Analysis cannot represent all six complete reference windows')
        distance=ndimage.distance_transform_edt(available,sampling=(dy,float(dx.min())));distance[~fits]=-1
        cy,cx=np.unravel_index(np.argmax(distance),base.shape)
        available[cy-half_y:cy+half_y+1,cx-half_x:cx+half_x+1]=False
        centres.append([int(cy),int(cx)])
    arrays,context=prepare_distinct_earth_target_neighbourhoods(base,free,banks,dx,dy,centres,feature_key)
    if context_observer is not None:context_observer(arrays,context,free)
    scalar,fit=join_earth_gradients(base.astype(float),valid,~free,arrays['east_difference_m'],arrays['south_difference_m'],
        np.ones((h,w-1)),np.ones((h-1,w)),rectangular_direct=True)
    if not np.array_equal(scalar[~free],base[~free]):raise ValueError('Numerical boundary changed')
    arrays.update(seed_m=scalar,mutable=free,analysis=analysis)
    return arrays,dict(status='HOLISTIC_SEED_PENDING_CONTEXT_FIDELITY_AND_VISUAL_REVIEW',context=context,fit=fit,
        boundary_role='Two samples held only as numerical outer data; not authored features or approved final seam',
        generated_core_pixels_fixed=False,terrain_attempts=0,
        limitations=['No carving yet; first process step is counted as the candidate.',
        'Source reuse, raw/conditioned flow and boundary influence require independent checks.',
        'Context and initial-field review required before process evolution.'])
'''
funcs=lambda code:{n.name:ast.dump(n) for n in ast.parse(code).body if isinstance(n,ast.FunctionDef)}
before,after=funcs(s),funcs(t)
assert all(after[k]==v for k,v in before.items() if k!='join_earth_gradients')
ast.parse(t)
(p/'l3_plains_stage_v80.py').write_text(t,encoding='utf-8',newline='\n')
print('F80 installed: existing default functions retained; opt-in rectangular integration and holistic seed')
