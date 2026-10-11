"""Check the real spherical consumer against independent dense arc sampling."""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from saral_continuous_terrain_v2 import SaralMainTerrain
import saral_continuous_terrain_v2 as consumer
import inventory_carrand_v4 as inv

PROFILE=PKG/'profiles/saral_continuous_verify_v2.json'

def worker(report):
    p=load_json(PROFILE);a=p['approval'];assert file_identity(ROOT/a['path'])['sha256']==a['sha256']
    t=SaralMainTerrain(ROOT/a['path']);line=t.data['native_yx'];checks={};r=t.sample_native(*line.T)
    checks['all_centreline_wet']=bool(np.all(r['kind']==1))
    errors={key:float(np.max(np.abs(r[out]-t.data[key]))) for out,key in [('centre_water_m','water_m'),('centre_depth_m','depth_m'),('centre_bed_m','bed_m'),('width_km','width_km')]}
    checks['accepted_centre_controls_preserved']=max(errors.values())<1e-7
    checks['centre_distance_zero']=bool(r['distance_km'].max()<1e-7)
    # Sample real bank interiors and neighbouring exterior, along every fifth station.
    indices=np.arange(0,len(line)-1,5);all_kind=[];bank_min=np.inf;wet_positive=True;max_candidates=0
    for frac in [-1.5,-1.,-.8,-.3,0,.3,.8,1.,1.5]:
        off=t.data['width_km'][indices]*.5*frac;points=t.offset_points(indices,off);rr=t.sample_xyz(points)
        all_kind.append(rr['kind']);max_candidates=max(max_candidates,int(rr['candidates'].max()))
        wet=rr['kind']==1;wet_positive &= bool(np.all(rr['water_m'][wet]>rr['bed_m'][wet]))
        dry=rr['kind']==2
        if np.any(dry):bank_min=min(bank_min,float(np.min(rr['minimum_land_m'][dry]-rr['centre_water_m'][dry])))
    checks['positive_wet_depth_except_exact_bank']=wet_positive
    checks['dry_bank_not_below_water']=bank_min>=-1e-8
    # Independent reference: 33 points per original arc, all arcs included. Its
    # nearest-node distance bounds true nearest distance within half sample step.
    frac=np.linspace(0,1,33);theta=t.theta[:,None]*frac
    refs=(np.cos(theta)[...,None]*t.a[:,None,:]+np.sin(theta)[...,None]*t.tangent[:,None,:]).reshape(-1,3)
    tree=cKDTree(refs);query_indices=np.linspace(0,len(line)-2,173).astype(int)
    query=t.offset_points(query_indices,7*np.sin(query_indices*.37));got=t.sample_xyz(query)
    chord,_=tree.query(query,workers=1);ref_distance=2*t.radius*np.arcsin(np.clip(chord/2,0,1))
    bound=float(t.theta.max()*t.radius/64)+1e-8
    checks['continuous_distance_below_dense_reference']=bool(np.all(got['distance_km']<=ref_distance+1e-7))
    checks['continuous_distance_within_reference_bound']=bool(np.max(ref_distance-got['distance_km'])<=bound)
    checks['all_queries_certified']=bool(np.all(got['candidates']>=8))
    # No binary footprint is claimed: this evaluates the same continuous function
    # used by future native/subgrid consumers and records the precision bound.
    checks['approved_inputs_unchanged']=all(file_identity(ROOT/t.approval[k]['path'])['sha256']==t.approval[k]['sha256'] for k in ['control','payload'])
    result=dict(passed=all(checks.values()),checks=checks,check_count=len(checks),centre_control_max_errors=errors,dense_reference_max_excess_km=float(np.max(ref_distance-got['distance_km'])),dense_reference_bound_km=bound,
        minimum_bank_above_local_water_m=bank_min,maximum_candidate_count=max(max_candidates,int(got['candidates'].max())),sample_counts={'centre':len(line),'bank_and_water':len(indices)*9,'independent_reference_queries':len(query)},
        scope='Continuous spherical main-canyon consumer and accepted centre controls. Full lake-mouth composition, protected land, regional source fit and hydrology remain separate.')
    write_new_json(report,result)

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(consumer.__file__),Path(inv.__file__)]))
