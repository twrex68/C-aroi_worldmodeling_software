"""Preserve one immutable half of the actual D47 pre-growth native arrays."""
import hashlib
import io
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v3 import bound
from carrand_native_preparation_v4 import prepare


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    env,src,core,meta,code=prepare(cfg)
    # Compare this independent process's primary arrays with the preserved v3
    # output. v3 failed only an incorrect pre-fit ceiling gate; no values fixed.
    prior=load_json(bound(cfg['inputs']['primary_attempt']))
    with np.load(bound(prior['payload']),allow_pickle=False) as p:
        for k in ('zs','u','km','dmf','accf','ceil'):
            meta['checks']['primary_replay_exact_'+k]=np.array_equal(p[k],env[k][core])
    part=cfg['part'];assert part==2
    keys=('zs','u','km','dmf','accf','ceil') if part==1 else ('zs_fit','upl_tr','phc_hills','phc_bgp','hh_excl','rk_aff','lab_l0')
    out={k:np.ascontiguousarray(env[k][core]) for k in keys if env[k] is not None}
    if part==2:
        out.update(driver_outlets=src['driver_outlets'][core],driver_protect=(src['driver_protect']|src['fixed'])[core],owned=src['saved_own'][core])
    out={k:np.ascontiguousarray(v) for k,v in out.items()}
    hashes={k:dict(shape=list(v.shape),dtype=v.dtype.str,sha256=hashlib.sha256(memoryview(v).cast('B')).hexdigest()) for k,v in out.items()}
    out['native_bbox']=np.array([104,1730,64,4828])
    b=io.BytesIO();np.savez_compressed(b,**out);size=b.tell()
    meta['checks']['output_below_ceiling']=size<124*1048576
    path=report.parent/f'CARRAND_NATIVE_PREPARATION_PART_{part}_v1.npz'
    if meta['checks']['output_below_ceiling']:
        with path.open('xb') as f:f.write(b.getbuffer())
        payload=dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))
    else:payload=None
    codepath=report.parent/'D47_NATIVE_PREPARATION_ADAPTED_v1.py';codepath.write_text(code,encoding='utf-8')
    dest=report.parent/'CARRAND_NATIVE_PREPARATION_v1.json'
    write_new_json(dest,dict(passed=all(meta['checks'].values()),part=part,inputs=cfg['inputs'],noises=cfg['noises'],parts=cfg['parts'],
        **meta,fields=hashes,payload=payload,compressed_bytes=size,adapted_source=dict(path=codepath.relative_to(ROOT).as_posix(),**file_identity(codepath)),
        full_driver_prepared=False,terrain_grown=False,whole_fits_complete=False,
        scope='Original D47 transient pre-raise, plateau stamp clocks/bases, family relief and hill headroom executed on certified dependency support; exact actual-tile native fields saved. Current physical water/island precedence corrects legacy outlet/class flags. Needs independent validation and the other saved half before preparation acceptance; no resampling or erosion.'))
    write_new_json(report,dict(passed=all(meta['checks'].values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
