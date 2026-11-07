"""REUSE CHECK: F119 observed branch ownership; F112/F109 checked exact cell
means; F106 donor-gradient contacts. Register accepted connected arrangements
on the actual target grid without a rival sampler, warp or Earth reconstruction.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v119.py').read_text(encoding='utf-8')
new=r'''
def sample_connected_earth_guidance(banks, composition, source_field, target_xy_m,
                                    compound_yx, *, observer=None):
    """Register accepted source organization through existing exact cell means.

    ALL terrain types/subclasses require6-12 qualified fine GIS/image examples,
    retained valleys/ridges, physical drainage and final recognizable-copy
    comparisons. These means are observations, not a continuous terrain bed.
    No Earth gaps are reconstructed; source contacts are not authored features.
    """
    units=composition['units'];target=np.asarray(target_xy_m,float);local=np.asarray(compound_yx,float)
    if not 6<=len(units)<=12 or len({u['reference_id'] for u in units})!=len(units):raise ValueError('Varied connected bank required')
    if target.shape!=local.shape or target.ndim!=3 or target.shape[2]!=2 or min(target.shape[:2])<5:raise ValueError('Complete target coordinate collar required')
    if not np.isfinite(target).all() or not np.isfinite(local).all():raise ValueError('Nonfinite target map')
    banks={b['id']:b for b in banks};origin=np.asarray(source_field['origin_yx']);oldowner=np.asarray(source_field['owner'])
    index=np.rint(local[1:-1,1:-1]-origin).astype(np.int64);iy,ix=index[...,0],index[...,1];inside=(iy>=0)&(ix>=0)&(iy<oldowner.shape[0])&(ix<oldowner.shape[1])
    preferred=np.zeros(iy.shape,np.int16);preferred[inside]=oldowner[iy[inside],ix[inside]];domain=preferred>0
    h,w=domain.shape;owner=np.zeros((h,w),np.int16);seed=np.full((h,w),np.nan);differences=np.zeros((4,h,w));best=np.full((h,w),np.inf);records=[]
    # Existing accepted ownership is preferred. Only unavailable derivative
    # support may use another already-approved observed donor at that point.
    for u in units:
        b=banks[u['reference_id']];z=np.asarray(b['height_m']);known=np.asarray(b['eligible'])&~np.asarray(b['nonterrain_surface_mask']);step=float(b['step_m'])
        native=(local-np.asarray(u['shift_yx']))@np.asarray(u['rotation']);mapped=native[...,::-1]*np.array([step,-step])
        sampled,report=sample_earth_cell_means(z,step,known,target,mapped,allow_unobserved=True,structured_rows=True)
        # Sampling consumes one collar; derivatives consume the second.
        sy,sx=np.rint(native[2:-2,2:-2]).astype(np.int64).transpose(2,0,1)
        available=np.isfinite(sampled);safe=ndimage.binary_erosion(available,ndimage.generate_binary_structure(2,1))[1:-1,1:-1]
        removed=np.zeros(z.shape,bool)
        for event in composition['branch_replacement_history']:
            if event['parent_unit']==u['unit_id']:removed.ravel()[event['removed_source_indices']]=True
        in_source=(sy>=0)&(sx>=0)&(sy<z.shape[0])&(sx<z.shape[1]);not_removed=np.zeros(sy.shape,bool);not_removed[in_source]=~removed[sy[in_source],sx[in_source]];safe&=not_removed
        pref=preferred[1:-1,1:-1];wanted=domain[1:-1,1:-1]
        # Distance uses the same accepted footprint, never the coarse target
        # receiver graph or a random distortion of the observed landscape.
        distance=ndimage.distance_transform_edt(oldowner!=u['unit_id']);ii,jj=iy[1:-1,1:-1],ix[1:-1,1:-1];score=np.full(pref.shape,np.inf);ok=inside[1:-1,1:-1];score[ok]=distance[ii[ok],jj[ok]];score[pref==u['unit_id']]=-1.
        take=wanted&safe&(score<best[1:-1,1:-1]);own=owner[1:-1,1:-1];own[take]=u['unit_id'];best[1:-1,1:-1][take]=score[take]
        middle=sampled[1:-1,1:-1];seed[1:-1,1:-1][take]=middle[take]+u['datum_shift_m']
        for k,values in enumerate((sampled[1:-1,2:]-middle,middle-sampled[1:-1,:-2],sampled[2:,1:-1]-middle,middle-sampled[:-2,1:-1])):differences[k,1:-1,1:-1][take]=values[take]
        record=dict(unit_id=u['unit_id'],reference_id=u['reference_id'],sampling=report,supported_derivative_cells=int(safe.sum()))
        if observer:observer(record,sampled)
        records.append(record)
    # Return the coordinate interior after both required numerical collars.
    owner=owner[1:-1,1:-1];seed=seed[1:-1,1:-1];valid=owner>0;differences=differences[:,1:-1,1:-1];domain=domain[1:-1,1:-1];preferred=preferred[1:-1,1:-1]
    gx=.5*(differences[0,:,:-1]+differences[1,:,1:]);gy=.5*(differences[2,:-1]+differences[3,1:]);gx[~(valid[:,:-1]&valid[:,1:])]=np.nan;gy[~(valid[:-1]&valid[1:])]=np.nan
    return dict(seed=seed,valid=valid,required=domain,owner=owner,preferred_owner=preferred,east_difference_m=gx,south_difference_m=gy),dict(status='REGISTERED_CONNECTED_GUIDANCE_NOT_TERRAIN',shape=list(valid.shape),known_cells=int(valid.sum()),unsupported_cells=int((domain&~valid).sum()),ownership_adjusted_cells=int((valid&(owner!=preferred)).sum()),references=records,limitations=['Cell means are unfitted source guidance with datum offsets.','Continuous source graph remains geometric evidence, not forced target-cell D8 directions.','Natural contacts, receiving banks, final drainage, source fidelity and recognizable repetition remain checks.'])

'''
anchor='def prepare_earth_branch_field(';assert old.count(anchor)==1
text=old.replace(anchor,new+anchor,1)
a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)};assert all(b[k]==v for k,v in a.items())
dest=p/'l3_plains_stage_v120.py';assert not dest.exists();dest.write_text(text,encoding='utf-8')
