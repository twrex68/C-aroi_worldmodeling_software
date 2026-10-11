"""Replay accepted map heights through the integrated reader and native pack."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import carrand_saral_terrain_reader_v11 as reader
import build_saral_valley_context_v1 as geom
import build_saral_native_bank_source_v1 as deps
import saral_valley_grade_reader_v1 as grade
from adopt_saral_feature_cuts_v2 import read,arrays
PROFILE=PKG/'profiles/saral_grade_integration_verify_v1.json'

def worker(report):
    p=load_json(PROFILE);docs={k:read(r) for k,r in p['inputs'].items()};t=reader.SaralSystemTerrain(ROOT/p['inputs']['terrain']['path'])
    study=arrays(docs['study']['payload']);checks={};maximum=0.;count=0
    for row in docs['study']['patches']:
        ident=row['id'];c=t.saral.xyz(*row['native_centre_yx']);lon=np.arctan2(c[1],c[0]);e=np.array([-np.sin(lon),np.cos(lon),0]);n=np.cross(c,e)
        axis=study[ident+'_axis_km'];xx,yy=np.meshgrid(axis,axis);pts=geom.inverse(np.c_[xx.ravel(),yy.ravel()],c,e,n,t.saral.radius)
        wanted=study[ident+'_graded_m'].ravel();active=study[ident+'_additional_lowering_m'].ravel()>1e-8
        pred=np.empty(len(pts));delta=np.empty(len(pts));wetgood=True;fixedgood=True
        for st in range(0,len(pts),1024):
            pp=pts[st:st+1024];y,x=t.saral.native(pp);z=t.sample_native(y,x);base=t.mapped_relief.cut_xyz(pp);use=z['valley_grade_applied']
            pred[st:st+len(pp)]=np.where(use,z['valley_grade_target_m'],base['cut_m']);delta[st:st+len(pp)]=z['valley_grade_lowering_m']
            fixed=base['wet']|base['bank_core'];fixedgood &= not bool(use[fixed].any());wet=base['wet'];wetgood &= bool(np.all(z['kind'][wet]==1) and np.allclose(z['solid_m'][wet],base['solid_m'][wet],atol=1e-8,rtol=0))
        err=float(np.max(np.abs(pred-wanted)));maximum=max(maximum,err);count+=len(pts)
        checks[ident+'_accepted_map_replay']=err<=1e-8
        checks[ident+'_fixed_water_and_inner_banks']=fixedgood and wetgood
        checks[ident+'_lowering_replayed']=bool(np.allclose(delta,study[ident+'_additional_lowering_m'].ravel(),atol=1e-8,rtol=0))
    native=arrays(docs['native_grade']['payload']);old=arrays(docs['old_bank']['payload']);new=arrays(docs['new_bank']['payload'])
    checks['native_bank_registration_exact']=np.array_equal(old['native_yx'],new['native_yx'])
    changed=new['valley_grade_applied'];checks['native_bank_additional_lowering_exact']=np.array_equal(new['bank_target_m'],old['bank_target_m']-new['valley_grade_lowering_m'])
    for k in ['bank_source_protected','bank_mean_held','bank_core']:
        checks[k+'_unaltered']=bool(np.array_equal(old[k],new[k]) and not np.any(changed&new[k]))
    y,x=native['native_yx'].T;good=True
    for st in range(0,len(y),1024):
        z=t.sample_native(y[st:st+1024],x[st:st+1024]);good &= bool(np.array_equal(z['valley_grade_target_m'],native['target_m'][st:st+1024]) and z['valley_grade_applied'].all())
    checks['all_native_valley_targets_exact']=good
    # Measure the rejected run's false native feature traces explicitly.
    failed=arrays(docs['failed_native']['payload']);b=t.bank_source_bbox;fy,fx=failed['native_yx'].T;kind=t.bank_source_code[fy-b[0],fx-b[2]]&7;spurious=kind!=2
    checks['removed_traces_below_map_tolerance']=bool(np.max(failed['additional_lowering_m'][spurious],initial=0)<1e-8)
    # Old native bank means must remain fixed under this source integration.
    checks['mean_controls_exact']=bool(np.array_equal(new['bank_target_m'][new['bank_mean_held']],old['bank_target_m'][old['bank_mean_held']]))
    checks={k:bool(v) for k,v in checks.items()}
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,measurements=dict(map_queries=count,maximum_map_replay_error_m=maximum,native_valley_controls=len(y),native_bank_controls_graded=int(changed.sum()),removed_nonfeature_traces=int(spurious.sum()),maximum_removed_trace_m=float(np.max(failed['additional_lowering_m'][spurious],initial=0))),scope='Accepted maps and native source controls only. Fine routing, complete production stages and hydrology remain unproven.'))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [reader,geom,deps,grade,*deps.MODULES]]))
