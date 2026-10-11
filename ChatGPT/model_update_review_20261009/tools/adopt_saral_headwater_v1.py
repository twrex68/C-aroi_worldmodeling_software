"""Apply the explicitly selected headwater arrays with refreshed source metadata."""
import copy
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
PROFILE=PKG/'profiles/saral_headwater_adoption_v1.json'

def read(r):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    return load_json(ROOT/r['path'])

def arrays(r):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:return {k:f[k] for k in f.files}

def worker(report):
    p=load_json(PROFILE);ap=read(p['inputs']['approval']);assert ap['approved'] and ap['selected_option']=='B'
    old=read(p['inputs']['tributaries']);rec=copy.deepcopy(old);before=arrays(old['payload']);data={k:v.copy() for k,v in before.items()}
    opt=read(ap['options']);oa=arrays(opt['payload']);sup=read(ap['support']);sa=arrays(sup['payload'])
    row=next(r for r in rec['branches'] if r['id']==ap['branch']);prefix=row['payload_prefix']+'_'
    for k,v in oa.items():
        if k.startswith('B_'):data[prefix+k[2:]]=v.copy()
    data[prefix+'regional_support_m']=sa['B_regional_support_m'].copy()
    a={k[len(prefix):]:v for k,v in data.items() if k.startswith(prefix)};s=a['chainage_km'];u=s/s[-1];support_gap=a['water_m']-a['regional_support_m']
    row.update(vertices=len(s),length_km=float(s[-1]),head_water_m=float(a['water_m'][0]),reference_water_rise_m=float(a['water_m'][0]-a['water_m'][-1]),mean_reference_grade_m_per_km=float((a['water_m'][0]-a['water_m'][-1])/s[-1]),width_min_max_m=[float(a['width_km'].min()*1000),float(a['width_km'].max()*1000)],interior_depth_min_max_m=[float(a['depth_m'][u<.86].min()),float(a['depth_m'][u<.86].max())],maximum_water_above_coarse_support_m=float(max(0,support_gap.max())),samples_water_above_coarse_support=int((support_gap>0).sum()),headwater_selection='B')
    main=arrays(read(p['inputs']['main'])['payload']);known={'saral.main':main};checks={}
    for r in rec['branches']:
        pre=r['payload_prefix']+'_';b={k[len(pre):]:v for k,v in data.items() if k.startswith(pre)};parent=known[r['parent']];j=r['parent_vertex']
        checks[r['id']+'_parent_mouth_exact']=bool(all(np.array_equal(b[k][-1],parent[k][j]) for k in ['native_yx','water_m','bed_m']))
        checks[r['id']+'_valid_profile']=bool(np.all(np.diff(b['chainage_km'])>0) and np.all(np.diff(b['water_m'])<0) and np.all(b['depth_m']>0) and all(np.isfinite(v).all() for v in b.values()))
        if r['id']!=ap['branch']:checks[r['id']+'_unchanged']=all(np.array_equal(v,before[pre+k]) for k,v in b.items())
        known[r['id']]=b
    checks['selected_geometry_exact']=np.array_equal(a['native_yx'],oa['B_native_yx'])
    checks['selected_support_exact']=np.array_equal(a['regional_support_m'],sa['B_regional_support_m'])
    checks['selected_mouth_all_fields_exact']=all(np.array_equal(v[-1],before[prefix+k][-1]) for k,v in a.items() if k!='chainage_km')
    keep=before[prefix+'chainage_km']>=ap['taper_length_original_km']
    checks['course_after_taper_exact']=np.array_equal(a['native_yx'][keep],before[prefix+'native_yx'][keep])
    rec.update(schema='saral-tributary-headwater-adoption-v1',inputs=p['inputs'],previous_control=p['inputs']['tributaries'],headwater_approval=p['inputs']['approval'],branch_total_length_km=sum(r['length_km'] for r in rec['branches']),checks=checks,approved=True,terrain_adopted=False,scope='Selected B head relocation only, using exact reviewed arrays and refreshed regional_support_m. All other branches and mouth controls are exact. Geometry is approved; completed terrain and hydraulics are not asserted.')
    dest=report.parent/'SARAL_TRIBUTARIES_v2.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**data)
    rec['payload']=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest));out=report.parent/'SARAL_TRIBUTARIES_v2.json';write_new_json(out,rec)
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,check_count=len(checks),branch=row,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker))
