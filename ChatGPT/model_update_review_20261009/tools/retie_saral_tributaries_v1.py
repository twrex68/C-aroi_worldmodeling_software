"""Re-tie only accepted tributary mouth depths to the amended parent beds."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
PROFILE=PKG/'profiles/saral_tributary_reties_v1.json'


def worker(report):
    p=load_json(PROFILE)
    for row in p['inputs'].values():assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    ap=load_json(ROOT/p['inputs']['tributary_approval']['path']);assert ap['approved']
    rec=load_json(ROOT/ap['control']['path']);assert file_identity(ROOT/rec['payload']['path'])['sha256']==rec['payload']['sha256']
    with np.load(ROOT/rec['payload']['path'],allow_pickle=False) as f:old={k:f[k] for k in f.files}
    data={k:v.copy() for k,v in old.items()};main=load_json(ROOT/p['inputs']['main_revision']['path']);r=main['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:known={'saral.main':{k:f[k] for k in f.files}}
    rows=[];checks={};changes=[];threshold=p['mouth_taper_start_fraction']
    for row in rec['branches']:
        row=dict(row);prefix=row['payload_prefix']+'_';a={k[len(prefix):]:v for k,v in data.items() if k.startswith(prefix)}
        parent=known[row['parent']];j=row['parent_vertex'];s=a['chainage_km'];u=s/s[-1];w=np.clip((u-threshold)/(1-threshold),0,1);w=w*w*(3-2*w)
        target=float(parent['depth_m'][j]);delta=target-float(a['depth_m'][-1]);before=a['depth_m'].copy()
        if delta!=0:
            a['depth_m']=a['depth_m']+delta*w;a['depth_m'][-1]=target;a['bed_m']=a['water_m']-a['depth_m']
            data[prefix+'depth_m']=a['depth_m'];data[prefix+'bed_m']=a['bed_m']
            changes.append(dict(id=row['id'],parent=row['parent'],parent_chainage_km=float(parent['chainage_km'][j]),mouth_depth_before_m=float(before[-1]),mouth_depth_after_m=target,mouth_bed_change_m=-delta,taper_start_km=float(threshold*s[-1]),taper_length_km=float((1-threshold)*s[-1]),changed_vertices=int(np.count_nonzero(a['depth_m']!=before)),maximum_depth_change_m=float(np.max(abs(a['depth_m']-before)))))
        row['mouth_depth_m']=target;row['mouth_water_m']=float(a['water_m'][-1]);row['retie_depth_change_m']=delta
        row['bed_rising_segment_count']=int(np.count_nonzero(np.diff(a['bed_m'])>0));known[row['id']]=a;rows.append(row)
        ident=row['id'];checks[ident+'_centre_water_and_bed_tie']=bool(a['water_m'][-1]==parent['water_m'][j] and a['bed_m'][-1]==parent['bed_m'][j])
        checks[ident+'_upstream_and_width_course_exact']=bool(all(np.array_equal(a[k],old[prefix+k]) for k in a if k not in ['depth_m','bed_m']) and np.array_equal(a['depth_m'][u<=threshold],old[prefix+'depth_m'][u<=threshold]) and np.array_equal(a['bed_m'][u<=threshold],old[prefix+'bed_m'][u<=threshold]))
        checks[ident+'_positive_depth_and_descending_water']=bool(np.all(a['depth_m']>0) and np.isfinite(a['bed_m']).all() and np.all(np.diff(a['water_m'])<0))
    checks['only_eleven_primary_mouths_changed']=len(changes)==11 and all(q['parent']=='saral.main' for q in changes)
    dest=report.parent/'SARAL_TRIBUTARY_RETIES_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**data)
    rec.update(schema='saral-tributary-reties-v1',inputs=p['inputs'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),branches=rows,changes=changes,checks=checks,question=None,scope='Only the existing terminal 14% depth tapers on eleven primary tributaries are retied to the revised main centre bed. All courses, widths, water surfaces, bank controls and upstream sections remain exact; 66 lower-order branches are bit-exact. Two-dimensional swept confluence geometry, banks and hydrology remain unproven.')
    out=report.parent/'SARAL_TRIBUTARY_RETIES_v1.json';write_new_json(out,rec);write_new_json(report,dict(passed=all(checks.values()),check_count=len(checks),checks=checks,changes=changes,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker))
