"""Consume the frozen placement controls through existing verified kernels.
REUSE CHECK: v35 manifest; v34 exact footprint sampler; v25 full-cell transport;
v21 stored PL embedding. No new geometry interpolator or terrain runner.
"""
import ast,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v35.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='456f68ac1616574e67a46def4811f19247c1b4d64051881227fd8bf93df6e254'
addition=r'''


def sample_earth_placement(bank,template,placement,east_step_m,north_step_m,*,observer=None):
    """Sample a single frozen source neighbourhood; not Cëaroi terrain.

    ALL families require varied 6-12 source banks and final comparisons.
    Retain exact source labels/cuts and inspect naturalness/repetition separately.
    The source plane is added back before mean subtraction; no tilt is erased.
    """
    y0,y1,x0,x1=placement['bbox_yxyx'];h=y1-y0;w=x1-x0
    rowsteps=np.asarray(east_step_m)[y0-1:y1+1]
    tx=np.arange(w+2)-(w+1)*.5;ty=-((np.arange(h+2)-(h+1)*.5)*north_step_m)
    target=np.stack((np.broadcast_to(tx,(h+2,w+2))*rowsteps[:,None],np.broadcast_to(ty[:,None],(h+2,w+2))),axis=-1)
    height=np.asarray(bank['height_m'],dtype=float);mask=np.asarray(bank['eligible'])
    base=np.zeros((h+2,w+2),float)
    _,mapped,adaptation=adapt_earth_feature(height,bank['step_m'],mask,
        np.asarray(placement['source_controls_m']),np.asarray(placement['target_controls_m']),target,base,verify_mesh=True)
    means,sampling=sample_earth_cell_means(height,bank['step_m'],mask,target,mapped)
    if observer:observer(dict(means=means,mapped=mapped,adaptation=adaptation,sampling=sampling))
    # Exact refinement of the existing UL->LR PL triangles. Its inset boundary
    # is the output pixel-footprint boundary, not the outer sample collar.
    def refine(v):
        q=np.empty((2*v.shape[0]-1,2*v.shape[1]-1,2))
        q[::2,::2]=v;q[::2,1::2]=(v[:,:-1]+v[:,1:])*.5
        q[1::2,::2]=(v[:-1]+v[1:])*.5
        q[1::2,1::2]=(v[:-1,:-1]+v[1:,1:])*.5
        return q[1:-1,1:-1]
    labels=np.where(bank['labels']==template['source_feature_label'],bank['labels'],0)
    transported,report=transport_earth_features(refine(target),refine(mapped),labels,bank['receivers'],bank['step_m'])
    if report['admitted_features']!=1 or report['admitted_source_cells']!=template['source_cells']:
        raise ValueError('Complete primary source feature does not fit actual retained pixel footprints')
    return means,mapped,transported,dict(placement_id=placement['placement_id'],reference_id=placement['reference_id'],
        source_feature_label=template['source_feature_label'],adaptation=adaptation,sampling=sampling,transport=report,
        status='SOURCE_NEIGHBOURHOOD_SAMPLED_NOT_JOINED_TERRAIN')
'''
body=raw.decode()+addition
old={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
new={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)};assert all(new[k]==v for k,v in old.items())
data=('# REUSE CHECK v36: consume frozen controls through existing kernels; see patcher.\n'+body).encode()
p=here/'l3_plains_stage_v36.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
