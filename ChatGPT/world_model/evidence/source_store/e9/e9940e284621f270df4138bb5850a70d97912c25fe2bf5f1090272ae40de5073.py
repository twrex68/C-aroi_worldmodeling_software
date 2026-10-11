"""Construct a drainage-connected surrounding-land grading candidate."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import saral_valley_grade_limiter_v2 as grading
import saral_valley_grading_v1 as initial
PROFILE=PKG/'profiles/saral_valley_grade_v3.json'
def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    ap=load_json(ROOT/p['inputs']['direction']['path']);assert ap['approved'];c=load_json(ROOT/p['inputs']['context']['path']);assert c['passed'];r=c['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:a={k:f[k] for k in f.files}
    assert p['parameters']['step_km']==c['grid']['step_km']
    z,checks,stats=grading.grade(a,p['parameters']);checks['nonempty_surrounding_grade']=stats['graded_points']>0
    dest=report.parent/'SARAL_VALLEY_GRADE_v3.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**z)
    out=report.parent/'SARAL_VALLEY_GRADE_v3.json';rec=dict(inputs=p['inputs'],parameters=p['parameters'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),checks=checks,passed=all(checks.values()),measurements=stats,approved=False,terrain_adopted=False,hydrology_computed=False,method='One common low-spill routing forest rooted in fixed river/inner-bank cells and context edges. Dry contributing plan area varies the additional lowering into ravines and shoulders. Grading fades over a maximum 20 km path; watershed/context/protected boundaries taper to zero. Every graded cell is limited to a strictly downhill parent chain ending on fixed banks. The accepted plain-bank reference floor caps the extra lowering; an additional-field difference-grade limiter prevents sharp joins at stopped grading. Accepted inner banks and water are exact.',scope='Broader mountain/hill source-shape candidate requested after cut approval. Inherited reference relief on a 500 m regional lattice; analytic wet/inner-bank geometry remains separate. Plan area and routing paths are terrain-shape controls, not discharge or proven whole-system catchments. Fresh full terrain generation, fine continuity and hydrology remain pending.')
    write_new_json(out,rec);write_new_json(report,dict(passed=rec['passed'],checks=checks,measurements=stats,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(grading.__file__),Path(initial.__file__)]))
