"""Diagnose saved preparation ceiling conflicts without changing any terrain."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v3 import bound
from inspect_carrand_driver_preparation_v3 import assemble


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    src=assemble(load_json(bound(cfg['inputs']['source'])))
    prev=load_json(bound(cfg['inputs']['preparation']))
    with np.load(bound(prev['payload']),allow_pickle=False) as p:z=p['zs'];ceil=p['ceil']
    dom=~(src['protect']|src['fixed']|src['wet']|src['island'])&(src['u_shape']>0)&(np.isin(src['cls'],(4,5,6,11))|src['lem_extra'])
    bad=dom&(z>ceil);delta=z-ceil
    records=[]
    for cls,upl,fam in np.unique(np.stack((src['cls'][bad],src['upl_type'][bad],src['family'][bad]),axis=1),axis=0):
        m=bad&(src['cls']==cls)&(src['upl_type']==upl)&(src['family']==fam)
        records.append(dict(cls=int(cls),upl=int(upl),family=int(fam),cells=int(m.sum()),owned=int((m&src['saved_own']).sum()),
            excess_p50_max_m=[float(np.median(delta[m])),float(delta[m].max())],source_excess_max_m=float(np.max(src['z_start'][m]-src['ceiling'][m])),source_lone_target_max_m=float(np.max(src['lone_target'][m]))))
    p=report.parent/'CARRAND_PREPARATION_CEILING_CONFLICTS_v1.npz';idx=np.flatnonzero(bad)
    with p.open('xb') as f:np.savez_compressed(f,native_index=(idx//4764+104)*8192+idx%4764+64,z=z.ravel()[idx],ceiling=ceil.ravel()[idx],source_z=src['z_start'].ravel()[idx],source_ceiling=src['ceiling'].ravel()[idx],reference=src['carrand_reference_m'].ravel()[idx],lone_target=src['lone_target'].ravel()[idx])
    doc=report.parent/'CARRAND_PREPARATION_CEILING_CONFLICTS_v1.json'
    write_new_json(doc,dict(passed=True,inputs=cfg['inputs'],conflicts=int(bad.sum()),owned_conflicts=int((bad&src['saved_own']).sum()),nan_ceilings=int((dom&np.isnan(ceil)).sum()),rows=records,payload=dict(path=p.relative_to(ROOT).as_posix(),**file_identity(p)),scope='Read-only diagnostic, not acceptance or a changed terrain.'))
    write_new_json(report,dict(passed=True,control=dict(path=doc.relative_to(ROOT).as_posix(),**file_identity(doc))))
