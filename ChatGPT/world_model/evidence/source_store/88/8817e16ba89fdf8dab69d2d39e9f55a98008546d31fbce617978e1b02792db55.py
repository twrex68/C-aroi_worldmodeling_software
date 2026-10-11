"""Check accepted wet fidelity and exercise actual open-bank preview points."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
import saral_bank_preview_v1 as preview
import saral_continuous_terrain_v2 as old
import inventory_carrand_v4 as inv

PROFILE=PKG/'profiles/saral_bank_variation_verify_v2.json'


def worker(report):
    cfg=load_json(PROFILE);row=cfg['control'];assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    t=preview.SaralBankPreview(ROOT/row['path']);base=old.SaralMainTerrain(ROOT/t.bank_record['inputs']['main_approval']['path'])
    c=t.bank_record;b=t.banks;s=t.data['chainage_km'];checks={};n=len(s)
    for key in ['native_yx','chainage_km','water_m','bed_m','depth_m','width_km']:
        checks[key+'_exact']=bool(np.array_equal(b[key],base.data[key]))
    for side in ['left','right']:
        x=b[side+'_distance_from_shore_km'];z=b[side+'_height_above_water_m'];w=b[side+'_open_weight'];core=w>=1-1e-12
        checks[side+'_finite_positive_runs']=bool(np.isfinite(x).all() and np.all(np.diff(x,axis=1)>0))
        checks[side+'_dry_above_water']=bool(np.isfinite(z).all() and np.all(z>=0) and np.all(z[:,1:]>0))
        inner_grade=(z[:,2]-z[:,1])/(x[:,2]-x[:,1]);outer_grade=1.5*abs(z[:,3]-z[:,2])/(x[:,3]-x[:,2])
        checks[side+'_open_inner_grade_at_most_3']=bool(np.all(inner_grade[core]<=3.))
        checks[side+'_open_outer_grade_at_most_8']=bool(np.all(outer_grade[core]<=8.000001))
        checks[side+'_open_bank_below_33m_at_inner_plain']=bool(np.all(z[core,2]<=33))
    # Exact consumer comparison at every original station and three wet offsets.
    ids=np.arange(n);wet_errors=[]
    for frac in [-.85,0,.85]:
        pts=t.offset_points(ids,frac*t.data['width_km']/2);a=base.sample_xyz(pts);r=t.sample_xyz(pts);wet=a['kind']==1
        checks['wet_fidelity_'+str(frac)]=bool(np.array_equal(r['kind'][wet],a['kind'][wet]) and all(np.array_equal(r[key][wet],a[key][wet]) for key in ['water_m','bed_m','centre_water_m','centre_depth_m','width_km']))
    measurements=[]
    for opening in c['openings']:
        lo,hi=opening['core_km'];side=opening['side'];sign=1 if side=='left' else -1
        ids=np.array([np.argmin(abs(s-v)) for v in np.linspace(lo+2,hi-2,13)])
        off=sign*(t.data['width_km'][ids,None]/2+np.array([.1,.5,2,5,8,12]))
        qids=np.broadcast_to(ids[:,None],off.shape)
        r=t.sample_xyz(t.offset_points(qids.ravel(),off.ravel()));dry=r['kind']==2;wet=r['kind']==1
        height=r['minimum_land_m']-r['centre_water_m'];bad=(~wet)&((~dry)|(height>40))
        checks[opening['id']+'_actual_core_has_no_sampled_enclosing_wall']=bool(not bad.any())
        measurements.append(dict(id=opening['id'],side=side,core_km=opening['core_km'],sample_count=len(height),dry_points=int(dry.sum()),water_points=int(wet.sum()),unsupported_or_high_points=int(bad.sum()),maximum_sampled_bank_height_m=float(np.nanmax(height)),maximum_along_course_displacement_km=float(np.max(abs((s[r['segment']]*(1-r['fraction'])+s[r['segment']+1]*r['fraction'])-s[qids.ravel()])))))
    # Core intervals must be disjoint and broadly distributed, not four labels
    # applied to one opening. Count route length, not the fraction of vertices.
    intervals=[q['core_km'] for q in c['openings']]
    checks['four_distinct_widely_spaced_openings']=bool(len(intervals)==4 and all(b[0]-a[1]>200 for a,b in zip(intervals,intervals[1:])))
    checks['more_than_half_route_outside_openings_and_tapers']=bool(c['two_sided_canyon_length_share']>.5)
    checks['two_shallow_and_two_steep_reaches']=bool(len(c['shallow_reaches_core_km'])==2 and len(c['steep_reaches_core_km'])==2)
    approval=load_json(ROOT/c['inputs']['tributary_approval']['path'])
    checks['accepted_tributary_payload_unchanged']=bool(approval['approved'] and file_identity(ROOT/approval['payload']['path'])['sha256']==approval['payload']['sha256'])
    checks['proposal_not_adopted']=c['approved'] is False and c['terrain_adopted'] is False
    previous=cfg['previous'];assert file_identity(ROOT/previous['path'])['sha256']==previous['sha256']
    pc=load_json(ROOT/previous['path']);pr=pc['payload'];assert file_identity(ROOT/pr['path'])['sha256']==pr['sha256']
    with np.load(ROOT/pr['path'],allow_pickle=False) as f:before={k:f[k] for k in f.files}
    checks['four_openings_exactly_preserved']=c['openings']==pc['openings']
    checks['shallow_and_downstream_steep_intervals_unchanged']=c['shallow_reaches_core_km']==pc['shallow_reaches_core_km'] and c['steep_reaches_core_km'][1:]==pc['steep_reaches_core_km'][1:]
    outside=(s<=755)|(s>=950)
    checks['all_arrays_exact_outside_amended_reach']=bool(all(np.array_equal(b[k][outside],before[k][outside]) for k in b))
    checks['opening_and_shallow_weights_exact']=bool(all(np.array_equal(b[k],before[k]) for k in ['left_open_weight','right_open_weight','shallow_weight']))
    core=(s>=785)&(s<=920)
    checks['central_135km_core_fully_steep']=bool(c['steep_reaches_core_km'][0]==[785,920] and np.all(b['steep_weight'][core]==1))
    support=(s>=755)&(s<=950)
    checks['amended_reach_clear_of_opening_tapers']=bool(np.all(b['left_open_weight'][support]==0) and np.all(b['right_open_weight'][support]==0))
    metrics={}
    for side in ['left','right']:
        x=b[side+'_distance_from_shore_km'];z=b[side+'_height_above_water_m']
        angle=np.degrees(np.arctan2(z[core,2]-z[core,1],1000*(x[core,2]-x[core,1])))
        checks[side+'_extended_core_wall_47_to_63_degrees']=bool(np.all((angle>=47-1e-9)&(angle<=63+1e-9)))
        checks[side+'_extended_core_rise_160_to_220m']=bool(np.all((z[core,2]>=160)&(z[core,2]<=220)))
        metrics[side]=dict(wall_angle_min_max_deg=[float(angle.min()),float(angle.max())],rim_height_min_max_m=[float(z[core,2].min()),float(z[core,2].max())])
    delta=np.zeros(n,bool)
    for key in b:
        diff=b[key]!=before[key];delta|=np.any(diff,axis=1) if diff.ndim==2 else diff
    amendment=dict(previous_core_km=[785,850],new_core_km=[785,920],length_added_km=70,changed_station_count=int(delta.sum()),changed_station_chainage_min_max_km=[float(s[delta].min()),float(s[delta].max())],both_banks=metrics)
    write_new_json(report,dict(amendment=amendment,passed=bool(all(checks.values())),checks=checks,check_count=len(checks),actual_opening_samples=measurements,scope='Accepted wet-field fidelity, monotone bank knot distances, physical profile grades, actual sampled continuous opening banks and source-control identity. Samples do not certify every protected cell, nonlocal bank overlap, full source terrain/plain means or hydraulics.'))


if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [preview,old,inv]]))
