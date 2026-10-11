"""Replay approved bank surfaces and independently check relief influence."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
import build_saral_native_bank_source_v1 as deps

PROFILE=PKG/'profiles/saral_bank_source_verify_v1.json'

def read(r):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    return load_json(ROOT/r['path'])

def arrays(r):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:return {k:f[k] for k in f.files}

def batch(m,pts):
    parts=[m.sample_xyz(pts[i:i+1024]) for i in range(0,len(pts),1024)]
    return {k:np.concatenate([p[k] for p in parts]) for k in parts[0]}

def worker(report):
    p=load_json(PROFILE);t=deps.reader.SaralSystemTerrain(ROOT/p['inputs']['manifest']['path']);study=read(p['inputs']['accepted_study']);old=arrays(study['payload']);checks={};measurements={};probe=[]
    for row in study['patches']:
        ident=row['id'];centre=t.saral.xyz(*row['native_centre_yx']);lon=np.arctan2(centre[1],centre[0]);east=np.array([-np.sin(lon),np.cos(lon),0]);north=np.cross(centre,east);axis=old[ident+'_axis_km'];xx,yy=np.meshgrid(axis,axis);rho=np.hypot(xx,yy);dire=np.divide(xx[...,None]*east+yy[...,None]*north,rho[...,None],out=np.zeros((*rho.shape,3)),where=rho[...,None]>0);pts=(np.cos(rho/t.saral.radius)[...,None]*centre+np.sin(rho/t.saral.radius)[...,None]*dire).reshape(-1,3);actual=batch(t.bank_join,pts)
        for key in ['solid_m','land_m','regional_m','wet','water_m','depth_m','bank_contributors','wet_count']:
            checks[ident+'_'+key+'_exact']=bool(np.array_equal(actual[key],old[ident+'_'+key].ravel(),equal_nan=True))
        measurements[ident+'_queries']=len(pts);probe.append(pts[::37])
    # Finite perturbation of the independent source datum tests the coefficient,
    # rather than reimplementing its accumulation formula in the verifier.
    pts=np.concatenate(probe);a=batch(t.bank_join,pts)
    shifted=deps.joined.SaralBankJoin(t.network,t.coarse+10,t.origin,t.step,t.bank_join.parameters)
    b=batch(shifted,pts);dry=~a['wet'];error=abs((b['land_m']-a['land_m'])-10*(1-a['bank_influence']))
    checks['independent_source_coefficient']=bool(np.max(error[dry])<1e-9)
    checks['source_influence_bounded']=bool(np.all((a['bank_influence']>=0)&(a['bank_influence']<=1+1e-12)))
    measurements['source_coefficient_maximum_error_m']=float(np.max(error[dry]));measurements['source_coefficient_dry_probes']=int(dry.sum())
    first=read(p['inputs']['feature_study_v1']);second=read(p['inputs']['feature_study_v2']);fa=arrays(first['payload']);sa=arrays(second['payload'])
    checks['feature_study_previous_fields_exact']=all(np.array_equal(v,sa[k],equal_nan=True) for k,v in fa.items())
    checks['feature_study_measurements_exact']=first['patches']==second['patches']
    checks['only_registered_course_overlays_added']=all('_course_' in k for k in sa.keys()-fa.keys())
    measurements['added_registered_course_arrays']=len(sa.keys()-fa.keys())
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,check_count=len(checks),measurements=measurements,inputs=p['inputs'],scope='Exact replay of all three author-approved bank maps; independent finite source-datum perturbation; successor feature-study numerical preservation. Not complete terrain-stage or subcell continuity certification.'))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(deps.__file__),*[Path(m.__file__) for m in deps.MODULES]]))
