"""Independent identity, boundary, topology and elevation-budget checks."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_falls_bed_review_v1.json'

def readpack(j,keys=None):
    p=ROOT/j['payload']['path']
    if file_identity(p)['sha256']!=j['payload']['sha256']:raise ValueError('Changed payload')
    with np.load(p,allow_pickle=False) as a:return {k:a[k] for k in (keys or a.files)}

def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()};checks={}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    design=load_json(paths['design']);a=readpack(design);front=load_json(paths['fronts']);original=readpack(front);sensitivity=load_json(paths['sensitivity']);s=readpack(sensitivity)
    approval=load_json(paths['approval']);selection=load_json(paths['bed_selection']);wet=a['wet'];known=a['known_northern_overlap'];u=a['potential'];w=a['water_surface_m'];d=a['depth_m'];z=a['bed_elevation_m']
    checks['exact_approved_front_control']=approval['front_control']==cfg['inputs']['fronts'] and approval['physical_width_approved'] and approval['curved_front_geometry_approved']
    checks['every_layout_array_bit_exact']=all(np.array_equal(a[k],original[k],equal_nan=True) for k in original)
    checks['middle_northern_selection_retained']=selection['selected_family']=='middle'
    origin=a['fine_origin_native_yx'];step=a['fine_step_native_yx'];ny=np.floor(origin[0]+np.arange(wet.shape[0])*step[0]+.5).astype(int);nx=np.floor(origin[1]+np.arange(wet.shape[1])*step[1]+.5).astype(int)
    levels=readpack(load_json(paths['levels']),['water_surface_m','native_origin_yx']);oy,ox=levels['native_origin_yx'];oldw=levels['water_surface_m'][ny[:,None]-oy,nx[None,:]-ox];del levels
    depths=readpack(load_json(paths['beds']),['middle_depth_m']);oldd=depths['middle_depth_m'][ny[:,None]-oy,nx[None,:]-ox];del depths
    checks['overlap_reconstructed_independently']=np.array_equal(known,wet&np.isfinite(oldw))
    checks['northern_water_all_overlap_exact']=np.array_equal(w[known],oldw[known])
    checks['northern_depth_all_overlap_exact']=np.array_equal(d[known],oldd[known])
    checks['northern_bed_all_overlap_exact']=np.array_equal(z[known],oldw[known]-oldd[known])
    checks['all_wet_have_positive_depth']=np.isfinite(d[wet]).all() and np.all(d[wet]>=2-1e-8)
    checks['bed_and_water_are_separate']=np.array_equal(z[wet],w[wet]-d[wet]) and np.all(z[wet]<w[wet])
    checks['no_dry_cell_assigned_a_bed']=np.isnan(z[~wet]).all() and np.isnan(w[~wet]).all()
    checks['no_water_bank_floor']=np.all(np.isneginf(a['dry_bank_minimum_m'][wet]))
    expected=ndi.maximum_filter(np.where(wet,w,-np.inf),size=3,mode='constant',cval=-np.inf)+2
    shore=~wet&ndi.binary_dilation(wet,np.ones((3,3),bool))
    checks['dry_shore_floor_uses_adjacent_local_water']=np.array_equal(a['dry_bank_minimum_m'][shore],expected[shore])
    checks['mean_sea_open_boundary']=np.max(abs(w[a['outgoing_port']]))<1e-10
    checks['no_water_above_selected_upstream']=w[wet].max()<=oldw[known].max()+1e-8 and w[wet].min()>=-1e-8
    labels,n=ndi.label(wet,np.ones((3,3),bool));checks['all_inlet_and_outlet_cells_connected']=n==1 and np.all(labels[a['incoming_port']]>0) and np.all(labels[a['outgoing_port']]>0)
    q=a['profile_scalar'];pw=a['profile_water_surface_m'];pd=a['profile_axis_depth_m'];drops=[]
    for row in design['fronts']:
        i=int(np.searchsorted(q,row['layout_scalar']));jump=float(pw[i-1]-pw[i]);drops.append(jump)
        checks[row['id']+'_vertical_drop_budget']=abs(jump-row['fall_drop_m'])<1e-8 and abs(pw[i-1]-row['crest_water_m'])<1e-8
        checks[row['id']+'_positive_lip_and_landing_depth']=pd[i-1]>0 and pd[i]>0
        low=wet&(u<row['layout_scalar']);lab,_=ndi.label(low,np.ones((3,3),bool));ids=set(lab[a['incoming_port']]);ids.discard(0)
        checks[row['id']+'_no_low_water_bypass']=not any(v in ids for v in lab[a['outgoing_port']])
    checks['400m_total_budget']=abs(sum(drops)+design['flowing_reaches_descent_m']-400)<1e-8
    checks['five_strictly_descending_major_drops']=len(drops)==5 and np.all(np.diff(drops)<0)
    checks['analytic_water_profile_descends']=np.max(np.diff(pw))<=1e-8
    checks['actual_guide_section_descends']=np.max(np.diff(s['section_water_surface_m']))<=1e-6
    for family in ['shallower','middle','deeper']:
        v=s[family+'_depth_m'];checks[family+'_positive_and_open']=np.isfinite(v[wet]).all() and np.all(v[wet]>0)
        checks[family+'_old_northern_beds_bit_exact']=np.array_equal(v[known],oldd[known])
        checks[family+'_section_submerged']=np.all(s['section_'+family+'_bed_m']<s['section_water_surface_m'])
    checks['middle_payload_equals_design']=np.array_equal(s['middle_depth_m'][wet],d[wet])
    checks['depth_families_ordered']=np.all(s['shallower_depth_m'][wet]<=d[wet]) and np.all(d[wet]<=s['deeper_depth_m'][wet])
    checks['no_false_terrain_adoption']=not design['terrain_adopted'] and not design['hydraulics_solved'] and not design['physical_bed_design_approved'] and sensitivity['selected_family'] is None
    write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},independent_check_count=len(checks),known_overlap_cells=int(known.sum()),scope='Independent geometry/data/vertical-budget and connected-water checks. Not a discharge or tidal solution, finished surrounding land or production terrain adoption.'))

if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker))
