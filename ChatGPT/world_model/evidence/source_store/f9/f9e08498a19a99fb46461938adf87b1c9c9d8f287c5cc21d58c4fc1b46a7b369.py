"""Measured long-clock driver growth on the fresh registered source core."""
import sys
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from verify_saral_driver_controls_v1 import driver,job,execute
import saral_driver_controls_v1 as SARAL
PROFILE=PKG/'profiles/saral_driver_growth_v1.json'
def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    pilot=read(p['inputs']['measured_pilot']);assert pilot['passed'] and pilot['accounting']['active_processes']==0
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_erosion_v7 as E5
    import cearoi_s12_sheet_geom_v2 as SGEO
    d=driver(ROOT/p['inputs']['candidate_driver']['path'],E5);ctl=read(p['inputs']['source']);a=arrays(ctl['payload']);c=SARAL.from_fields(a,np.s_[:,:]);b=ctl['native_bbox']
    j=job(a,SGEO.sheet_geom('lp',7572,8192),b,report.parent/'growth',c,600);j['no_stop']=False;j['sig']='bounded-saral-production-clock-v1'
    z,m=execute(d,j);own=SARAL.prepare_job(j)['own'];fixed=c['fixed'];fl=a['carrand_minimum_land_height_m'];finite=np.isfinite(fl)&~c['wet'];viol=finite&(z.astype(float)<fl-.0002)
    changed=z.astype(float)-j['zs'];grade=a['saral_valley_active']&own
    checks=dict(actual_driver_finished=0<m['steps']<=600,registered_origin=m['bbox']==b,all_fixed_exact=np.array_equal(z[fixed],c['target'][fixed]),finite_result=np.isfinite(z).all(),no_floor_violations=not viol.any())
    target=report.parent/'SARAL_DRIVER_GROWTH_CORE_v1.npz'
    with target.open('xb') as f:np.savez_compressed(f,z_raw=z,native_bbox=np.array(b),own=own,fixed=fixed,wet=c['wet'])
    rec=dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},metadata=m,payload=dict(path=target.relative_to(ROOT).as_posix(),**file_identity(target)),measurements=dict(movable_cells=int(own.sum()),fixed_cells=int(fixed.sum()),floor_violations=int(viol.sum()),growth_p0_p50_p99_max_m=np.percentile(changed[own],[0,50,99,100]).tolist(),graded_movable_cells=int(grade.sum()),grade_source_change_p0_p50_p99_max_m=np.percentile(changed[grade],[0,50,99,100]).tolist()),scope='Actual source and actual D45 tile growth with the inherited up-to-600-step clock and convergence rule. Guarded core boundary is held. Raw erosion precedes full-component range/margin fitting, later stages and accepted-design carry; no terrain adoption or hydrology claim.')
    write_new_json(report.parent/'SARAL_DRIVER_GROWTH_v1.json',rec);write_new_json(report,rec)
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=(Path(__file__).with_name('verify_saral_driver_controls_v1.py'),Path(__file__).with_name('saral_driver_controls_v1.py'))))
