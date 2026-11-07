"""Qualify connected GIS neighbourhood controls in the existing F68 line.
REUSE CHECK: searched planner/assembly, source-support v19, old v35--v39
neighbourhood/landmark failures and earth_feature_adaptation_v1. Maximal D8
trees omit edge-connected valley context; v39 retained context but overwarped.
Extend the existing TPS map, exact cell sampler and complete-feature transport;
do not introduce another interpolator, pipeline, seed bank or physical model.
The new opt-in preserves boundary samples and admits actual donor landmark
correspondences only after footprint, embedding and retained-resolution proof.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1]
s=(p/'l3_plains_stage_v68.py').read_text(encoding='utf-8')
addition='''
def earth_map_resolution(target_xy_m,mapped_source_xy_m,source_step_m,retained_step_m):
    """Exact affine Jacobians of BOTH stored triangles per retained map cell.

    This guards representation spacing, not naturalness, novelty or fidelity.
    All terrain subclasses still require 6--12 varied fine GIS/image examples.
    """
    target=np.asarray(target_xy_m,float);mapped=np.asarray(mapped_source_xy_m,float)
    if target.shape!=mapped.shape or target.ndim!=3 or target.shape[-1]!=2:raise ValueError('Resolution map registration')
    if not 0<source_step_m<=retained_step_m:raise ValueError('Native/retained resolution contract')
    values=[]
    for indexes in ((0,1,2),(0,2,3)):
        def triangles(a):
            corners=(a[:-1,:-1],a[:-1,1:],a[1:,1:],a[1:,:-1])
            origin=corners[indexes[0]]
            return np.stack((corners[indexes[1]]-origin,corners[indexes[2]]-origin),axis=-1)
        jac=triangles(mapped)@np.linalg.inv(triangles(target))
        if np.any(np.linalg.det(jac)<=0):raise ValueError('Resolution guard: folded map')
        values.append(np.linalg.svd(jac,compute_uv=False))
    low=min(float(v.min()) for v in values);high=max(float(v.max()) for v in values)
    maximum=source_step_m/low
    if maximum>retained_step_m:raise ValueError('Source representation stretched beyond retained resolution')
    return dict(triangle_singular_values_min_max=[low,high],effective_source_spacing_m_min_max=[source_step_m/high,maximum],retained_step_m=retained_step_m,all_stored_triangles_checked=True)


def qualify_earth_neighbourhood_controls(bank,placement,east_step_m,north_step_m,retained_step_m):
    """Keep a whole neighbourhood; select geometrically compatible landmarks.

    Secondary donor landmarks guide adaptation; they are not authored Cëaroi
    river controls. No landmark displacement is scaled to pass a visual score.
    Existing boundary correspondence is fixed at every stored perimeter sample.
    Accept correspondence candidates by source branch importance, with actual
    map/support/resolution checks, before inspecting any resulting height field.
    A sampled map is not a geological, hydrological or no-copy certificate.
    """
    y0,y1,x0,x1=placement['bbox_yxyx'];h=y1-y0;w=x1-x0
    rowsteps=np.asarray(east_step_m)[y0-1:y1+1]
    tx=np.arange(w+2)-(w+1)*.5;ty=-((np.arange(h+2)-(h+1)*.5)*north_step_m)
    xy=np.stack((np.broadcast_to(tx,(h+2,w+2))*rowsteps[:,None],np.broadcast_to(ty[:,None],(h+2,w+2))),axis=-1)
    sc=np.asarray(placement['source_controls_m']);tc=np.asarray(placement['target_controls_m'])
    affine=np.linalg.lstsq(np.column_stack((tc[:4],np.ones(4))),sc[:4],rcond=None)[0]
    if np.linalg.det(affine[:2])<=0:raise ValueError('Neighbourhood corner orientation')
    boundary=np.zeros(xy.shape[:2],bool);boundary[[0,-1],:]=True;boundary[:,[0,-1]]=True
    corners=np.zeros_like(boundary);corners[[0,0,-1,-1],[0,-1,-1,0]]=True
    edge=xy[boundary&~corners]
    chosen_tc=np.vstack((tc[:4],edge));chosen_sc=np.vstack((sc[:4],np.column_stack((edge,np.ones(len(edge))))@affine))
    correspondences=placement['branch_correspondences']
    order=sorted(range(len(correspondences)),key=lambda i:(-min(correspondences[i]['primary_second_arm_cells'],correspondences[i]['secondary_second_arm_cells']),i))
    accepted=[];rejected=[];base=np.zeros(xy.shape[:2])
    for index in order:
        proposed_tc=np.vstack((chosen_tc,tc[index+4]));proposed_sc=np.vstack((chosen_sc,sc[index+4]))
        try:
            _,mapped,report=adapt_earth_feature(bank['height_m'],bank['step_m'],bank['eligible'],proposed_sc,proposed_tc,xy,base,verify_mesh=True)
            spacing=earth_map_resolution(xy,mapped,bank['step_m'],retained_step_m)
        except ValueError as error:
            rejected.append(dict(index=index,reason=str(error)));continue
        chosen_tc=proposed_tc;chosen_sc=proposed_sc;accepted.append(index)
    if len(accepted)<3:raise ValueError('Fewer than three qualified neighbourhood correspondences: '+str((len(accepted),rejected)))
    result=dict(placement);result.update(source_controls_m=chosen_sc.tolist(),target_controls_m=chosen_tc.tolist(),mapping_method='tps',retained_source_resolution_m=float(retained_step_m),placement_method='boundary_fixed_resolution_qualified_neighbourhood')
    result['qualified_correspondences']=dict(accepted_indices=accepted,rejected=rejected,perimeter_samples=int(boundary.sum()),candidate_count=len(order),spacing=spacing,selection='Descending smaller-arm area; actual map support/embedding/resolution, no output-height or correlation selection.')
    return result


'''
s=s.replace('def compose_earth_branch_units(',addition+'def compose_earth_branch_units(',1)
needle="    means,sampling=sample_earth_cell_means(height,bank['step_m'],mask,target,mapped)"
assert s.count(needle)==1
s=s.replace(needle,"    if 'retained_source_resolution_m' in placement:\n        adaptation['retained_resolution_guard']=earth_map_resolution(target,mapped,bank['step_m'],placement['retained_source_resolution_m'])\n"+needle)
ast.parse(s);dest=p/'l3_plains_stage_v69.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==s
else:dest.write_text(s,encoding='utf-8')
t=(p/'_scratch/earth_branch_correspondence_check_20261101_v2.py').read_text(encoding='utf-8').replace('l3_plains_stage_v39','l3_plains_stage_v69').replace('l3_plains_stage_v38','l3_plains_stage_v68').replace('branch_correspondence_flow_20261101','neighbourhood_control_check_20261101')
t=t.replace("updated['mapping_method']='landmark_flow';record['placement']=updated", "updated=F.qualify_earth_neighbourhood_controls(bank,updated,dx,dy,75.);record['placement']=updated")
t=t.replace("# Analytic affine fixture, moving interior landmark, exact old default.","# Existing map fixtures and exact old default; new resolution guard checked below.")
t=t.replace("F.verify_sampled_feature_map(xy,mapped)","F.verify_sampled_feature_map(xy,mapped)\nassert F.earth_map_resolution(xy,xy,31.25,75.)['effective_source_spacing_m_min_max']==[31.25,31.25]\ntry:F.earth_map_resolution(xy,xy*.2,31.25,75.)\nexcept ValueError:pass\nelse:raise AssertionError('Lost-resolution fixture admitted')",1)
ast.parse(t);dest=p/'_scratch/earth_branch_correspondence_check_20261101_v3.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==t
else:dest.write_text(t,encoding='utf-8')
