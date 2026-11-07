"""Assemble checked donor differences for the existing global gradient fit.
REUSE CHECK: v22 source-atlas seam convention; v33 global fit; v35 placement
ownership; v36 saved sampled neighbourhoods. No new solver or terrain runner.
"""
import ast,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v36.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='e915ffa68c23bc23ce347a7c3c7dbbd5ac3b6132110034ddaed7a1fea58bb0d6'
addition=r'''


def assemble_earth_seed_differences(base_m,allowed,placements,sampled_neighbourhoods):
    """Exact sampled edge differences, with the approved two-sided seam rule.

    ALL families require 6-12 fine GIS/image references before and after shaping.
    These inputs consume actual sampled source heights. They do not constitute
    a fitted target surface, hydrology pass or naturalness/novelty acceptance.
    """
    base=np.asarray(base_m);free=np.asarray(allowed)
    patches=np.asarray(sampled_neighbourhoods)
    if base.ndim!=2 or free.shape!=base.shape or free.dtype.kind!='b' or not np.isfinite(base[free]).all():
        raise ValueError('Invalid seed assembly base/ownership')
    if len(placements)!=len(patches) or patches.ndim!=3 or not np.isfinite(patches).all():
        raise ValueError('Incomplete sampled source consumption')
    right=np.zeros(base.shape);left=np.zeros(base.shape);down=np.zeros(base.shape);up=np.zeros(base.shape)
    count=np.zeros(base.shape,np.uint8)
    for p,z in zip(placements,patches):
        y0,y1,x0,x1=map(int,p['bbox_yxyx']);sl=np.s_[y0:y1,x0:x1]
        if z.shape!=(y1-y0,x1-x0) or min(z.shape)<2:raise ValueError('Source/target block registration')
        if np.any(count[sl]):raise ValueError('Overlapping numerical source blocks')
        count[sl]=1;gx=np.diff(z,axis=1);gy=np.diff(z,axis=0)
        right[sl]=np.concatenate((gx,gx[:,-1:]),axis=1)
        left[sl]=np.concatenate((gx[:,:1],gx),axis=1)
        down[sl]=np.concatenate((gy,gy[-1:]),axis=0)
        up[sl]=np.concatenate((gy[:1],gy),axis=0)
    if np.any(free&(count!=1)):raise ValueError('Unseeded allowed target cells')
    east=np.diff(base.astype(float),axis=1);south=np.diff(base.astype(float),axis=0)
    ex=free[:,:-1]&free[:,1:];sy=free[:-1]&free[1:]
    east[ex]+=(.5*(right[:,:-1]+left[:,1:]))[ex]
    south[sy]+=(.5*(down[:-1]+up[1:]))[sy]
    return east,south,dict(status='PREPARED_EARTH_DIFFERENCES_NOT_TARGET_TERRAIN',
        placements_consumed=len(placements),owned_cells=int(free.sum()),
        source_affected_east_edges=int(ex.sum()),source_affected_south_edges=int(sy.sum()),
        held_crossing_edges='baseline difference retained exactly',
        seam_rule='mean of adjacent one-sided source differences; exact interior difference',
        source_amplitude_scale=1.,source_tilt_removed=False,
        limitations=['Global fitting can alter source detail and drainage; inspect actual saved outputs.',
                    'Numerical block boundaries need independent seam/artifact review.',
                    'Unique controls do not prove absence of recognizable source repetition.'])
'''
body=raw.decode()+addition
old={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
new={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)};assert all(new[k]==v for k,v in old.items())
data=('# REUSE CHECK v37: exact source-difference assembly; see patcher.\n'+body).encode()
p=here/'l3_plains_stage_v37.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
