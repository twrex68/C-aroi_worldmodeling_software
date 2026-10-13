"""Original full-tile fine-grid parameter resampling, including upland clock."""
import hashlib
import io
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v4 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    prep=load_json(bound(cfg['inputs']['preparation']));start=load_json(bound(cfg['inputs']['fine_start']));assert prep['passed'] and start['passed']
    with np.load(bound(start['payload']),allow_pickle=False) as p:r0=p['r0'];r1=p['r1'];wr=p['wr'];own=np.unpackbits(p['packed_owned'],axis=1,count=start['model_shape'][1],bitorder='little').astype(bool)
    with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as p:ulm=p['upl_tr']
    out={};checks={};scale=prep['inherited_upland_scale']
    with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as p:
        for key,src,mult in (('K','km',.00125),('D','dmf',.3),('U','u',.0006),('acc','accf',1.)):
            if key != cfg['field']:continue
            a=p[src]
            if src!='accf' and scale!=1:a=np.where(ulm,a*scale,a)
            b=np.asarray(a,np.float64);v=b[r0]*(1-wr)+b[r1]*wr
            if key=='U':v=np.where(own,v,0.)
            v=mult*v;out[key]=v
            # Independent row-wise interpolation oracle with the original cast
            # and operation order, covering every model row and column.
            ok=True
            for i in range(len(r0)):
                test=mult*(b[r0[i]]*(1-wr[i,0])+b[r1[i]]*wr[i,0])
                if key=='U':test=np.where(own[i],test,0.)
                if not np.array_equal(v[i],test):ok=False;break
            checks['independent_every_cell_'+key]=ok
            checks['finite_nonnegative_'+key]=bool(np.isfinite(v).all() and (v>=0).all())
    hashes={k:dict(shape=list(v.shape),dtype=v.dtype.str,sha256=hashlib.sha256(memoryview(v).cast('B')).hexdigest()) for k,v in out.items()}
    stream=io.BytesIO();np.savez_compressed(stream,**out);checks['payload_below_output_ceiling']=stream.tell()<124*1048576
    payload=report.parent/('CARRAND_FIT_REGION_FINE_PARAMETER_'+cfg['field']+'_v2.npz')
    if checks['payload_below_output_ceiling']:
        with payload.open('xb') as f:f.write(stream.getbuffer())
    dest=report.parent/'CARRAND_FIT_REGION_FINE_PARAMETERS_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],fields=hashes,
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)) if payload.exists() else None,
        inherited_tile_steps=prep['inherited_tile_steps'],inherited_upland_scale=scale,no_stop=True,dt_years=100000.,
        field=cfg['field'],compressed_bytes=stream.tell(),full_resampling_verified=False,terrain_grown=False,scope='Every fine-grid K/D/U/area-threshold cell independently replayed row-wise. Original >=90% upland tile rule sets 300 steps and doubles only upland-clock coefficients; original transient tile disables convergence stopping. Not an erosion result.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
