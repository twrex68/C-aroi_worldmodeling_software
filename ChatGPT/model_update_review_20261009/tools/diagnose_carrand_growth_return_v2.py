"""Read-only diagnosis of the retained Region165 zero-step return failure."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref

def prepare():
    from carrand_durable_metadata_v1 import save
    from carrand_controller_identity_v2 import held
    from launch_carrand_scoped_worker_v5 import validate_policy
    held('growth_working_v1')
    cfg=read(E+'carrand_growth_rows_fine_start_v1.work/region_165/profile.json')
    module='diagnose_carrand_growth_return_v2';stem='carrand_growth_return_diagnostic_v2'
    cfg['inputs']['failed_start']=ref(E+'carrand_growth_rows_fine_start_v1.work/region_165/CARRAND_FIT_REGION_FINE_START_v4.json')
    cfg['inputs']['failed_receipt']=ref(E+'carrand_growth_rows_fine_start_v1.json')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);deps['sources'].append(ref(T+module+'.py'))
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    cfg.update(worker_module=module,worker_source=ref(T+module+'.py'))
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')

def worker(report,profile):
    import numpy as np
    from scipy.ndimage import gaussian_filter1d
    from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
    from launch_carrand_scoped_worker_v5 import bound
    from carrand_fit_region_native_source_v2 import source_fields
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    failed=load_json(bound(cfg['inputs']['failed_start']));assert not failed['passed']
    prep=load_json(bound(cfg['inputs']['preparation']))
    with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as f:native=f['zs']
    with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:own=f['owned']
    with np.load(bound(failed['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
    src=source_fields(cfg,prep,('cls','wet','island','saral_native_inner_bank','carrand_minimum_land_height_m'))
    z=a['z_start'];fy=failed['fy'];q0=a['q0'];q1=a['q1'];vq=a['vq'];ys=a['native_floor_y'];xs=a['native_floor_x'];target=a['native_floor_m']
    filtered=gaussian_filter1d(z.astype(np.float64),.5*fy,axis=0,mode='nearest')
    back=filtered[q0]*(1-vq[:,None])+filtered[q1]*vq[:,None]
    before=native[ys,xs].astype(np.float64)-target;after=back[ys,xs]-target
    sigma=.5*fy;radius=int(4*sigma+.5);off=np.arange(-radius,radius+1);kernel=np.exp(-.5*(off/sigma)**2);kernel/=kernel.sum()
    rows=[];errors=[]
    for i,(y,x) in enumerate(zip(ys,xs)):
        ids=np.concatenate((np.clip(q0[y]+off,0,z.shape[0]-1),np.clip(q1[y]+off,0,z.shape[0]-1)))
        weights=np.concatenate((kernel*(1-vq[y]),kernel*vq[y]));mr,inv=np.unique(ids,return_inverse=True);w=np.zeros(len(mr));np.add.at(w,inv,weights)
        value=float(w@z[mr,x]);errors.append(abs(value-back[y,x]))
        nr=np.unique(np.concatenate((a['r0'][mr],a['r1'][mr],a['rnn'][mr])))
        rows.append(dict(native_y=int(y+prep['native_bbox'][0]),native_x=int(x+prep['native_bbox'][2]),target_m=float(target[i]),native_start_m=float(native[y,x]),native_margin_m=float(before[i]),returned_m=float(back[y,x]),return_margin_m=float(after[i]),model_rows=mr.tolist(),return_weights=w.tolist(),model_heights_m=z[mr,x].tolist(),model_owned=own[a['rnn'][mr],x].tolist(),source_neighbors=[dict(y=int(r+prep['native_bbox'][0]),height_m=float(native[r,x]),owned=bool(own[r,x]),cls=int(src['cls'][r,x]),wet=bool(src['wet'][r,x]),island=bool(src['island'][r,x]),inner_bank=bool(src['saral_native_inner_bank'][r,x])) for r in nr]))
    checks=dict(failure_reproduced=abs(float(after.min())-failed['initial_native_floor_margin_min_m'])<1e-10,native_start_satisfies_floors=bool((before>=0).all()),weights_reproduce_scipy=max(errors)<1e-8,all_constraints_accounted=len(rows)==failed['native_floor_cells'],source_ownership_consistent=bool(own[ys,xs].all()))
    checks={k:bool(v) for k,v in checks.items()}
    errors=[float(v) for v in errors]
    dest=report.parent/'CARRAND_GROWTH_RETURN_DIAGNOSTIC_v2.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],constraints=rows,native_margin_min_m=float(before.min()),return_margin_min_m=float(after.min()),violations=int((after<0).sum()),reserve_failures=int((after<.01).sum()),maximum_operator_error_m=max(errors),terrain_admitted=False,scope='Read-only zero-step interpolation/return diagnosis. Passing diagnosis does not admit the failed start or change any source height, mask, floor or return operator.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))

if __name__=='__main__':prepare()

