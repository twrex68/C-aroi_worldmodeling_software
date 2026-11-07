"""Optional continuous landmark motion in the same feature mapper.
REUSE CHECK: v38 landmarks and v20 TPS interpolation; v21 mesh proof and v34
footprint sampler remain unchanged. Direct TPS remains the exact default.
"""
import ast,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v38.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='8a7053aecf2aa9134682f65715db870114b3e867f83c14b10ebb55164eee1be9'
body=raw.decode()
old="target_controls_m, target_xy_m, target_base_m, *, source_reference_yx=None, verify_mesh=False):"
assert body.count(old)==1;body=body.replace(old,old[:-2]+", mapping_method='tps'):")
old="""    warp=RBFInterpolator(tc,sc,kernel='thin_plate_spline',degree=1,smoothing=0.)
    mapped=warp(xy.reshape(-1,2)).reshape(xy.shape)
    control_error=float(np.max(abs(warp(tc)-sc)))"""
new="""    flow_report=None
    if mapping_method=='tps':
        warp=RBFInterpolator(tc,sc,kernel='thin_plate_spline',degree=1,smoothing=0.)
        mapped=warp(xy.reshape(-1,2)).reshape(xy.shape)
        control_error=float(np.max(abs(warp(tc)-sc)))
    elif mapping_method=='landmark_flow':
        mapped,control_error,flow_report=_feature_control_flow_map(sc,tc,xy,tol)
    else:raise ValueError('Unknown feature map method')"""
assert body.count(old)==1;body=body.replace(old,new)
old="    if source_reference_yx is not None:\n        report['datum_mode']"
assert body.count(old)==1;body=body.replace(old,"    if flow_report is not None:report['landmark_flow']=flow_report\n"+old)
old="np.asarray(placement['source_controls_m']),np.asarray(placement['target_controls_m']),target,base,verify_mesh=True)"
assert body.count(old)==1;body=body.replace(old,old[:-1]+",mapping_method=placement.get('mapping_method','tps'))")
addition=r'''


def _feature_control_flow_map(sc,tc,xy,tol):
    """Numerical coordinate transport; not physical erosion or a mesh proof.

    Factor the corner affine transform. In the aligned frame each landmark
    follows p(t)=p(0)+t*(p(1)-p(0)). Interpolate those prescribed velocities at
    their current positions, then integrate every query point through that
    time-dependent field. A finite sampled result still MUST pass the existing
    orientation/boundary/footprint tests; an ODE status is not admission.
    ALL terrain classes retain the 6-12 fine-GIS/source/final comparison rule.
    """
    from scipy.interpolate import RBFInterpolator
    from scipy.integrate import solve_ivp
    sc=np.asarray(sc,float);tc=np.asarray(tc,float);xy=np.asarray(xy,float)
    corner=np.column_stack((tc[:4],np.ones(4)))
    affine=np.linalg.lstsq(corner,sc[:4],rcond=None)[0];linear=affine[:2];offset=affine[2]
    if np.linalg.det(linear)<=0 or np.max(abs(corner@affine-sc[:4]))>32*tol:
        raise ValueError('Flow map requires exact orientation-preserving corner affine map')
    destination=(sc-offset)@np.linalg.inv(linear)
    origin=tc.mean(axis=0);scale=float(np.max(np.ptp(tc,axis=0)))
    first=(tc-origin)/scale;last=(destination-origin)/scale;velocity=last-first
    queries=np.vstack((xy.reshape(-1,2),tc));initial=(queries-origin)/scale
    relative_tol=128*np.finfo(float).eps;absolute_tol=max(16*np.finfo(float).eps,tol/(32*scale))
    def rhs(t,flat):
        centres=first+t*velocity
        if len(np.unique(centres,axis=0))!=len(centres):raise ValueError('Colliding landmark trajectories')
        field=RBFInterpolator(centres,velocity,kernel='thin_plate_spline',degree=1,smoothing=0.)
        return field(flat.reshape(-1,2)).ravel()
    result=solve_ivp(rhs,(0.,1.),initial.ravel(),method='DOP853',rtol=relative_tol,atol=absolute_tol,t_eval=[1.])
    if not result.success or result.t[-1]!=1.:raise ValueError('Landmark flow integration failed')
    final=result.y[:,-1].reshape(-1,2);mapped=(final*scale+origin)@linear+offset
    control_error=float(np.max(abs(mapped[-len(tc):]-sc)))
    if control_error>32*tol:raise ValueError('Landmark flow control error')
    reverse=solve_ivp(rhs,(1.,0.),final.ravel(),method='DOP853',rtol=relative_tol,atol=absolute_tol,t_eval=[0.])
    if not reverse.success:raise ValueError('Landmark reverse integration failed')
    reverse_error=float(np.max(abs(reverse.y[:,-1]-initial.ravel()))*scale)
    if reverse_error>32*tol:raise ValueError('Landmark flow reverse error')
    return mapped[:-len(tc)].reshape(xy.shape),control_error,dict(method='TPS_velocity_DOP853',
        forward_evaluations=result.nfev,reverse_evaluations=reverse.nfev,
        reverse_error_m=reverse_error,control_error_m=control_error,
        numerical_limit_m=32*tol,geological_time=False,stored_mesh_proof_required=True)
'''
body+=addition
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items() if k not in ('adapt_earth_feature','sample_earth_placement'))
data=('# REUSE CHECK v39: optional continuous landmark transport; see patcher.\n'+body).encode();p=here/'l3_plains_stage_v39.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
check=(here/'_scratch/earth_branch_correspondence_check_20261101.py').read_text()
check=check.replace('import l3_plains_stage_v38 as F','import l3_plains_stage_v39 as F\nimport l3_plains_stage_v38 as OLD')
check=check.replace("out=ev/'branch_correspondence_20261101'","out=ev/'branch_correspondence_flow_20261101'")
check=check.replace("updated=F.match_earth_branch_controls(primary,secondary,p,bank['landmarks'],other['landmarks']);record['placement']=updated", "updated=F.match_earth_branch_controls(primary,secondary,p,bank['landmarks'],other['landmarks']);updated['mapping_method']='landmark_flow';record['placement']=updated")
anchor="h=plan['frame']['H'];geometry="
tests="""# Analytic affine fixture, moving interior landmark, exact old default.
tc=np.array([[0.,0.],[1000.,0.],[1000.,1000.],[0.,1000.],[400.,500.]])
yy,xx=np.mgrid[0:1000:20j,0:1000:20j];xy=np.stack((xx,yy),axis=-1)
mapped,error,proof=F._feature_control_flow_map(tc+[200.,300.],tc,xy,1e-9)
assert np.allclose(mapped,xy+[200.,300.],rtol=0,atol=1e-8)
sc=tc.copy();sc[-1]+=[30.,20.]
mapped,error,proof=F._feature_control_flow_map(sc,tc,xy,1e-9)
assert error<32e-9 and proof['reverse_error_m']<32e-9
F.verify_sampled_feature_map(xy,mapped)
"""
assert check.count(anchor)==1;check=check.replace(anchor,tests+anchor)
anchor="for selected in audit['selected']:"
tests="""p=plan['placements'][435];primary=plan['templates'][p['primary_template']];bank=banks[primary['bank_index']]
old=OLD.sample_earth_placement(bank,primary,p,dx,dy);new=F.sample_earth_placement(bank,primary,p,dx,dy)
assert np.array_equal(old[0],new[0]) and np.array_equal(old[1],new[1]) and old[3]==new[3]
"""
check=check.replace(anchor,tests+anchor)
cp=here/'_scratch/earth_branch_correspondence_check_20261101_v2.py'
if cp.exists():assert cp.read_text()==check
else:cp.write_text(check,encoding='utf-8')
print(p.name,hashlib.sha256(data).hexdigest())
