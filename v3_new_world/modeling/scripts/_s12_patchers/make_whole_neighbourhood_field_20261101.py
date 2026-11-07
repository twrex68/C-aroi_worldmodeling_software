"""REUSE CHECK: F69 prepare_earth_branch_field / join_earth_gradients (1 Nov).
Repair the ownership object, preserving whole source neighbourhood cores rather
than tiny maximal trees. Reuse the same oriented-gradient join and fitting line.
F69's rejected deformation is not used. New opt-in; all inherited ASTs exact.
Geometry/placement enter as data, not a new world builder or source selector.
"""
import ast,hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1];parent=p/'l3_plains_stage_v69.py'
assert hashlib.sha256(parent.read_bytes()).hexdigest()=='842ecd2863705b5c3ffe0452f504cf9ce4c06a5aa70e3b800af2833d187fa4e1'
s=parent.read_text(encoding='utf-8')
addition='''
def prepare_earth_neighbourhood_field(banks, placements, shape):
    """Assign complete connected core landscapes before their overlap collars.

    ALL terrain families start/finish with 6-12 varied qualified fine GIS/image
    references. This source method preserves valleys AND intervening ridges and
    interfluves. It is not target, drainage, no-copy or fidelity admission.
    Source-edge-censored valleys remain labelled; no cropped watershed is
    promoted to a complete one. Transform is a rigid quarter turn + translation,
    not scaling/warping. Actual target metric registration remains a later gate.
    """
    if not 6<=len(banks)<=12 or len({b['id'] for b in banks})!=len(banks):
        raise ValueError('Distinct 6-12 source examples required')
    if {p['bank_index'] for p in placements}!=set(range(len(banks))):
        raise ValueError('Missing neighbourhood reference')
    if len({float(b['step_m']) for b in banks})!=1:raise ValueError('Unequal source spacing')
    h,w=map(int,shape);yy,xx=np.indices((h,w));target=np.stack((yy,xx),axis=-1)
    owner=np.zeros((h,w),np.int16);core_owner=owner.copy();best=np.full((h,w),np.inf)
    sy_out=np.full((h,w),-1,np.int32);sx_out=sy_out.copy();seed=np.full((h,w),np.nan)
    differences=np.zeros((4,h,w));records=[];mapped=[]
    rotations=[np.array(m,int) for m in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
    # Reserve every protected context before assigning ANY overlapping source.
    for uid,p in enumerate(placements,1):
        b=banks[p['bank_index']];z=np.asarray(b['height_m'],float);core=np.asarray(b['core'])
        if z.ndim!=2 or core.shape!=z.shape or core.dtype.kind!='b' or not np.isfinite(z).all():
            raise ValueError('Neighbourhood source registration')
        if ndimage.label(core)[1]!=1 or core[[0,-1],:].any() or core[:,[0,-1]].any():
            raise ValueError('Core must be connected with acquired derivative support')
        r=rotations[p['quarter_turn']];shift=np.asarray(p['shift_yx'],int)
        coords=np.column_stack(np.nonzero(core))@r.T+shift
        if np.any(coords<0) or np.any(coords>=np.array([h,w])):raise ValueError('Truncated protected landscape')
        if np.any(core_owner[coords[:,0],coords[:,1]]):raise ValueError('Overlapping protected landscapes')
        core_owner[coords[:,0],coords[:,1]]=uid
        local=(target-shift)@r;sy,sx=local[...,0],local[...,1]
        support=(sy>=1)&(sx>=1)&(sy<z.shape[0]-1)&(sx<z.shape[1]-1)
        footprint=np.zeros((h,w),bool);footprint[coords[:,0],coords[:,1]]=True
        mapped.append((uid,p,z,r,sy,sx,support,footprint))
    for uid,p,z,r,sy,sx,support,footprint in mapped:
        distance=ndimage.distance_transform_edt(~footprint)
        take=support&((core_owner==uid)|((core_owner==0)&(distance<best)))
        owner[take]=uid;best[take]=distance[take];sy_out[take]=sy[take];sx_out[take]=sx[take]
        seed[take]=z[sy[take],sx[take]]-float(z.mean())+100.
        for axis,delta in enumerate(((0,1),(0,-1),(1,0),(-1,0))):
            dy,dx=np.asarray(delta)@r
            values=z[sy[take]+dy,sx[take]+dx]-z[sy[take],sx[take]]
            differences[axis][take]=values if axis in (0,2) else -values
        records.append(dict(unit_id=uid,reference_id=banks[p['bank_index']]['id'],**p,
            core_cells=int(footprint.sum()),source_shape=list(z.shape),
            map_singular_values=[1.,1.],source_footprint_axis_m=float(banks[p['bank_index']]['step_m'])))
    if not np.array_equal(owner[core_owner>0],core_owner[core_owner>0]):raise ValueError('Core ownership lost')
    valid=owner>0
    if ndimage.label(valid)[1]!=1:raise ValueError('Disconnected neighbourhood composition')
    gx=.5*(differences[0,:,:-1]+differences[1,:,1:]);gy=.5*(differences[2,:-1]+differences[3,1:])
    return dict(seed=seed,valid=valid,owner=owner,core_owner=core_owner,source_y=sy_out,source_x=sx_out,
        east_difference_m=gx,south_difference_m=gy),dict(
        status='WHOLE_NEIGHBOURHOOD_INPUT_NOT_TERRAIN',units=records,
        source_core_cells=int((core_owner>0).sum()),valid_cells=int(valid.sum()),
        spacing_m=float(banks[0]['step_m']),ownership='All connected cores protected; nearest core only in unreserved acquired collars',
        limitations=['Rigid GIS constituents are seeds, not no-copy-qualified final terrain.',
        'Source crops have censored boundary valleys, not claimed complete catchments.',
        'Actual target placement, constrained drainage and source-comparison gates remain required.'])

'''
at=s.index('def prepare_earth_branch_field(');new=s[:at]+addition+s[at:]
funcs=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
before,after=funcs(s),funcs(new);assert all(after[k]==v for k,v in before.items())
(p/'l3_plains_stage_v70.py').write_text(new,encoding='utf-8',newline='\n')
print('F70 installed: all inherited functions unchanged')
