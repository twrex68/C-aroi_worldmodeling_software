"""Extend the existing Stage F pre-relief with explicit Earth-derived geometry.

REUSE CHECK: Stage F v17.prerelief uses noise at 120/60/30/15/7.5 km lattice
spacing; cearoi_noise_v1 has no terrain-conditioned geometry. Source-support v18
provides the separate discrete transfer check. No existing TPS terrain adapter
was found in scripts/code_inventory. Extend this producer, not a new pipeline.
The direct production launch remains held until the complete qualified bank,
feature placement, joins, physical support and lifecycle are demonstrated.
Derivation: modeling/derivations/earth_feature_adaptation_v1.md.
"""
from pathlib import Path
import ast,hashlib
here=Path(__file__).resolve().parents[1]
raw=(here/'l3_plains_stage_v17.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='e87c7826ade246570e86cb856086d66f793b9530566a994246868fc980bb83a4'
parent=raw.decode('utf-8')
addition=r'''
def adapt_earth_feature(source_m, source_step_m, eligible, source_controls_m,
                        target_controls_m, target_xy_m, target_base_m):
    """Adapt one actual GIS feature to explicit local physical coordinates.

    ALL terrain types/families require 6-12 qualified varied high-fidelity Earth
    examples per subclass before shaping AND saved-output fidelity comparison.
    This numerical kernel supplies neither bank admission nor final acceptance.
    It consumes source heights, never unrelated noise. Coordinates are east/north
    metres relative to the source raster's upper-left SAMPLE; source row increases
    south. Both control sets describe corresponding geomorphic feature points.
    """
    from scipy.interpolate import RBFInterpolator
    z=np.asarray(source_m,dtype=np.float64);mask=np.asarray(eligible)
    sc=np.asarray(source_controls_m,dtype=np.float64)
    tc=np.asarray(target_controls_m,dtype=np.float64)
    xy=np.asarray(target_xy_m,dtype=np.float64);base=np.asarray(target_base_m)
    if z.ndim!=2 or mask.shape!=z.shape or mask.dtype.kind!='b' or not mask.any():
        raise ValueError('Earth source registration/eligibility')
    if not np.isfinite(z).all() or not np.isfinite(source_step_m) or source_step_m<=0:
        raise ValueError('Earth source units/finite heights')
    if sc.ndim!=2 or sc.shape[1]!=2 or sc.shape!=tc.shape or len(sc)<4:
        raise ValueError('At least four paired feature controls required')
    if xy.ndim!=3 or xy.shape[2]!=2 or base.shape!=xy.shape[:2] or min(base.shape)<3:
        raise ValueError('Target physical coordinates/base registration')
    if not all(np.isfinite(a).all() for a in (sc,tc,xy,base)):
        raise ValueError('Nonfinite feature adaptation inputs')
    if len(np.unique(sc,axis=0))!=len(sc) or len(np.unique(tc,axis=0))!=len(tc):
        raise ValueError('Duplicate feature control')
    # Reject collinearity explicitly rather than relying on a solver warning.
    for controls in (sc,tc):
        if np.linalg.matrix_rank(np.column_stack((controls,np.ones(len(controls)))))!=3:
            raise ValueError('Collinear feature controls')
    # An affine relocation alone would preserve the entire donor geometry. The
    # author's no-copy rule requires actual structural adaptation, not rotation
    # plus an assertion that exact_copy is false. This check is only a necessary
    # condition; recognizable/repeated structures still need measured review.
    affine=np.column_stack((tc,np.ones(len(tc))))
    fit=np.linalg.lstsq(affine,sc,rcond=None)[0]
    residual=sc-affine@fit
    tol=256*np.finfo(float).eps*max(1.,float(np.max(abs(sc))),float(np.max(abs(tc))))
    if float(np.max(abs(residual)))<=tol:
        raise ValueError('Affine-only relocation is not structural adaptation')
    warp=RBFInterpolator(tc,sc,kernel='thin_plate_spline',degree=1,smoothing=0.)
    mapped=warp(xy.reshape(-1,2)).reshape(xy.shape)
    control_error=float(np.max(abs(warp(tc)-sc)))
    if control_error>tol*32:
        raise ValueError('Feature control interpolation did not converge')
    # Check each mapped quadrilateral by its two triangles. A global TPS has no
    # automatic injectivity guarantee; reject folded sampled cells and report
    # actual singular values. Subcell fold/overlap checks remain an admission gate.
    cross=lambda a,b:a[...,0]*b[...,1]-a[...,1]*b[...,0]
    for coords,name in ((xy,'target'),(mapped,'mapped')):
        a=coords[:-1,:-1];b=coords[:-1,1:];c=coords[1:,1:];d=coords[1:,:-1]
        t1=cross(b-a,c-a);t2=cross(c-a,d-a)
        orientation=np.sign(np.median(t1))
        if orientation==0 or np.any(t1*orientation<=0) or np.any(t2*orientation<=0):
            raise ValueError('Folded or degenerate '+name+' feature cells')
        if name=='target':target_orientation=orientation
        elif orientation!=target_orientation:raise ValueError('Reflected feature mapping')
    sx=mapped[...,0]/source_step_m;sy=-mapped[...,1]/source_step_m
    # Every bilinear footprint must lie inside the approved spatial selection.
    ix=np.floor(sx).astype(np.int64);iy=np.floor(sy).astype(np.int64)
    if np.any((iy<0)|(ix<0)|(iy+1>=z.shape[0])|(ix+1>=z.shape[1])):
        raise ValueError('Feature transform exceeds acquired source support')
    if not (mask[iy,ix]&mask[iy+1,ix]&mask[iy,ix+1]&mask[iy+1,ix+1]).all():
        raise ValueError('Feature transform touches an unapproved source sample')
    # Remove only the eligible donor's fitted affine datum/tilt. Absolute Earth
    # heights and vertical datums are not transplanted to the fantasy planet.
    yy,xx=np.nonzero(mask);design=np.column_stack((xx*source_step_m,-yy*source_step_m,np.ones(len(yy))))
    plane=np.linalg.lstsq(design,z[mask],rcond=None)[0]
    sampled=ndimage.map_coordinates(z,[sy,sx],order=1,mode='constant',cval=np.nan,prefilter=False)
    relative=sampled-(mapped[...,0]*plane[0]+mapped[...,1]*plane[1]+plane[2])
    result=base.astype(np.float64)+relative
    # Quantify effective source spacing under the local map. Values are evidence,
    # not a claim that upsampling gains detail or that deformation is acceptable.
    tx_y,tx_x=np.gradient(xy[...,0]);ty_y,ty_x=np.gradient(xy[...,1])
    sx_y,sx_x=np.gradient(mapped[...,0]);sy_y,sy_x=np.gradient(mapped[...,1])
    target_j=np.stack((tx_x,tx_y,ty_x,ty_y),axis=-1).reshape(*base.shape,2,2)
    source_j=np.stack((sx_x,sx_y,sy_x,sy_y),axis=-1).reshape(*base.shape,2,2)
    jac=source_j@np.linalg.inv(target_j);singular=np.linalg.svd(jac,compute_uv=False)
    if not np.isfinite(result).all():raise ValueError('Nonfinite adapted relief')
    report=dict(status='ADAPTED_FEATURE_NOT_TERRAIN_ADMISSION',source_step_m=float(source_step_m),
                source_plane_coefficients=plane.tolist(),control_error_m=control_error,
                nonaffine_control_residual_m=float(np.max(abs(residual))),
                local_mapping_singular_values_min_max=[float(singular.min()),float(singular.max())],
                effective_source_spacing_m_min_max=[float(source_step_m/singular.max()),float(source_step_m/singular.min())],
                relative_height_m_min_max=[float(relative.min()),float(relative.max())],
                exact_copy_test='affine-only transforms refused; recognizable-copy and repetition checks still required',
                limitations=['Sampled positive cells do not prove global/subcell TPS injectivity.',
                             'No natural-origin certification of every source pixel.',
                             'No joins, erosion, hydrological conditioning or external support claimed.',
                             'No empirical amplitude renormalization or artificial roughness added.'])
    return result,mapped,report


'''
needle='def prerelief(z, amp_field, protect, water, step, *keys):\n'
assert parent.count(needle)==1
body=parent.replace(needle,addition+needle)
before={n.name:ast.dump(n) for n in ast.parse(parent).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items()),'All parent methods, including launch HOLD, must remain unchanged'
p=here/'l3_plains_stage_v18.py';data=body.encode('utf-8')
if p.exists():assert p.read_bytes()==data,'Preserve existing producer generation'
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
