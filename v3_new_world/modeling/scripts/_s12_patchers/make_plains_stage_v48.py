"""Assemble known source gradients around complete actual target branches.
REUSE CHECK: F44 nearest complete-footprint ownership and source differences;
F37 regional-bed addition/held crossings; F47 actual target/source identities.
No new raster sampling, terrain height fit, source bank or acceptance gate.
"""
import ast,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v47.py').read_bytes()
addition=r'''

def assemble_earth_target_branches(base_m,allowed,banks,placement,plan):
    """Known gradients on the actual retained grid; not a terrain generation.

    ALL terrain families need 6-12 fine GIS/imagery examples and final matched
    morphology/novelty checks. Source stencils remain inside accepted footprints.
    Integer sample correspondence retains cell means; no texture/noise gain.
    """
    base=np.asarray(base_m);free=np.asarray(allowed);h,w=base.shape
    if free.shape!=base.shape or free.dtype.kind!='b':raise ValueError('Target assembly registration')
    owner=np.zeros(base.shape,np.int32);best=np.full(base.shape,np.inf);sy_out=np.full(base.shape,-1,np.int16);sx_out=sy_out.copy()
    texture=np.zeros(base.shape);diffs=np.zeros((4,h,w));cache={};distances={}
    rotations=[np.array(m,int) for m in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
    for uid,(tid,row) in enumerate(zip(placement['chosen_templates'],placement['placements']),1):
        tid=int(tid);t=plan['templates'][tid];b=banks[t['bank_index']];z=b['height_m'];rot=rotations[t['quarter_turn']];outlet=np.array(t['source_outlet_yx']);receiving=np.array(t['source_receiving_yx'])
        if tid not in cache:
            corners=(np.array([[1,1],[1,z.shape[1]-2],[z.shape[0]-2,1],[z.shape[0]-2,z.shape[1]-2]])-outlet)@rot.T
            lo=corners.min(axis=0);hi=corners.max(axis=0);yy,xx=np.indices(tuple(hi-lo+1));local=np.stack((yy+lo[0],xx+lo[1]),axis=-1)@rot+outlet;sy,sx=local[...,0],local[...,1]
            key=(t['bank_index'],t['source_label'])
            if key not in distances:distances[key]=ndimage.distance_transform_edt(b['labels']!=t['source_label'])
            distance=distances[key][sy,sx];values=z[sy,sx]-z[tuple(receiving)];grad=[]
            for d in ((0,1),(0,-1),(1,0),(-1,0)):
                dy,dx=np.array(d)@rot;grad.append(z[sy+dy,sx+dx]-z[sy,sx])
            cache[tid]=(lo,hi,sy,sx,distance,values,np.array(grad))
        lo,hi,sy,sx,distance,values,grad=cache[tid];ay,ax=divmod(int(row[0]),w)
        y0=max(0,ay+int(lo[0]));y1=min(h,ay+int(hi[0])+1);x0=max(0,ax+int(lo[1]));x1=min(w,ax+int(hi[1])+1)
        sl=np.s_[y0:y1,x0:x1];ls=np.s_[y0-ay-lo[0]:y1-ay-lo[0],x0-ax-lo[1]:x1-ax-lo[1]]
        take=free[sl]&(distance[ls]<best[sl]);owner[sl][take]=uid;best[sl][take]=distance[ls][take]
        sy_out[sl][take]=sy[ls][take];sx_out[sl][take]=sx[ls][take];texture[sl][take]=values[ls][take]+row[2]
        for k in range(4):diffs[k][sl][take]=grad[k][ls][take]
    selected=placement['node_owner']>0
    if not np.array_equal(owner[selected],placement['node_owner'][selected]):raise ValueError('Context stole a complete source-unit cell')
    gx=np.diff(base,axis=1);gy=np.diff(base,axis=0);ex=free[:,:-1]&free[:,1:];ey=free[:-1]&free[1:]
    sx=.5*(diffs[0,:,:-1]-diffs[1,:,1:]);sy=.5*(diffs[2,:-1]-diffs[3,1:])
    gx[ex]+=sx[ex];gy[ey]+=sy[ey]
    result=dict(context_owner=owner,source_y=sy_out,source_x=sx_out,source_texture_m=texture,east_difference_m=gx,south_difference_m=gy)
    report=dict(status='TARGET_SOURCE_GRADIENT_INPUT_NOT_TERRAIN',free_cells=int(free.sum()),source_unit_cells=int(selected.sum()),supported_cells=int(np.sum(free&(owner>0))),unsupported_cells=int(np.sum(free&(owner==0))),maximum_context_distance_cells=float(best[free&(owner>0)].max()),held_crossings_unchanged=True,
        alignment='Source cell means retained under index-aligned quarter rotations/translations; target metric checked independently.',
        limitations=['Regionally varying context ownership is a numerical gradient join, not geology.','Source texture datum offsets are not adopted terrain heights.','Full fitted drainage, class morphology and source/placement novelty remain gates.'])
    return result,report
'''
body=raw.decode()+addition;ast.parse(body);p=here/'l3_plains_stage_v48.py';data=body.encode()
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
