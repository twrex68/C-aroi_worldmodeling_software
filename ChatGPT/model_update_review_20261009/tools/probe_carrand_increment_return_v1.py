"""Unadmitted increment-transfer experiment; preserve native zero-step identity."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed

def prepare():
    from carrand_durable_metadata_v1 import save
    from carrand_controller_identity_v2 import held
    from launch_carrand_scoped_worker_v5 import validate_policy
    held('growth_working_v1');cfg=read(P+'carrand_growth_return_diagnostic_v2.json')
    r,rr=passed('carrand_growth_return_diagnostic_v2')
    cfg['inputs']['diagnostic']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='failure_diagnosed',receipt=rr,control=r['result']['control']))
    module='probe_carrand_increment_return_v1';stem='carrand_increment_return_probe_v1'
    deps=read(cfg['inputs']['provenance_dependencies']['path']);deps['sources'].append(ref(T+module+'.py'))
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    cfg.update(worker_module=module,worker_source=ref(T+module+'.py'));validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')

def worker(report,profile):
    import numpy as np
    from scipy.ndimage import gaussian_filter1d
    from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
    from launch_carrand_scoped_worker_v5 import bound
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    diagnostic=load_json(bound(cfg['inputs']['diagnostic']));assert diagnostic['passed']
    failed=load_json(bound(cfg['inputs']['failed_start']));prep=load_json(bound(cfg['inputs']['preparation']))
    with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as f:native=f['zs']
    with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:nown=f['owned']
    with np.load(bound(failed['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
    z=a['z_start'];own=np.unpackbits(a['packed_owned'],axis=1,count=z.shape[1],bitorder='little').astype(bool)
    ys=a['native_floor_y'];xs=a['native_floor_x'];targets=a['native_floor_m'];q0=a['q0'];q1=a['q1'];vq=a['vq']
    def transfer(delta):
        sm=gaussian_filter1d(delta,.5*failed['fy'],axis=0,mode='nearest')
        back=sm[q0]*(1-vq[:,None])+sm[q1]*vq[:,None]
        return np.where(nown,native.astype(np.float64)+back,native).astype(np.float32)
    floor=np.full(z.shape,-np.inf,np.float64)
    for row,y,x,target in zip(diagnostic['constraints'],ys,xs,targets):
        mr=np.asarray(row['model_rows']);w=np.asarray(row['return_weights']);movable=own[mr,x];mass=w[movable].sum()
        slack=float(native[y,x])-float(target);assert slack>=0
        # Reserve at most the actual positive slack: an exactly-on-floor source
        # requires zero removal, not an artificial 1cm height increase.
        allowance=max(0.,slack-.01)/mass
        floor[mr[movable],x]=np.maximum(floor[mr[movable],x],z[mr[movable],x].astype(np.float64)-allowance)
    fi=np.isfinite(floor)
    # Round each bound upward to a representable engine float32 value. The
    # start itself is representable and admissible, including zero slack.
    f32=floor[fi].astype(np.float32);below=f32.astype(np.float64)<floor[fi]
    f32[below]=np.nextafter(f32[below],np.float32(np.inf));floor[fi]=f32.astype(np.float64)
    checks=dict(zero_step_bit_exact=np.array_equal(transfer(np.zeros(z.shape,np.float64)),native),bounds_admit_unchanged_start=bool((floor<=z).all()),bounds_only_owned=not bool((fi&~own).any()))
    cases=[];rng=np.random.default_rng(165)
    for kind in ('all_at_bounds','mixed_change','uplift_only'):
        end=z.astype(np.float64)
        if kind=='all_at_bounds':end[own]-=10;end[fi]=floor[fi]
        elif kind=='mixed_change':end[own]+=rng.uniform(-10,10,int(own.sum()));end[fi]=np.maximum(end[fi],floor[fi])
        else:end[own]+=rng.uniform(0,10,int(own.sum()))
        end=end.astype(np.float32);delta=end.astype(np.float64)-z.astype(np.float64)
        result=transfer(delta);margin=result[ys,xs].astype(np.float64)-targets
        checks[kind+'_floors']=bool((margin>=0).all());checks[kind+'_fixed_exact']=np.array_equal(result[~nown],native[~nown])
        # Independent sparse positive-weight oracle for every shore constraint.
        errors=[]
        for row,y,x in zip(diagnostic['constraints'],ys,xs):
            mr=np.asarray(row['model_rows']);w=np.asarray(row['return_weights'])
            oracle=np.float32(float(native[y,x])+float(w@delta[mr,x]))
            errors.append(abs(float(oracle)-float(result[y,x])))
        checks[kind+'_oracle_exact']=max(errors)==0
        cases.append(dict(name=kind,minimum_native_margin_m=float(margin.min()),maximum_oracle_error_m=max(errors)))
    payload=report.parent/'CARRAND_INCREMENT_RETURN_PROBE_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,floor_index=np.flatnonzero(fi),floor_m=floor[fi],native_floor_y=ys,native_floor_x=xs,native_floor_m=targets)
    checks={k:bool(v) for k,v in checks.items()};dest=report.parent/'CARRAND_INCREMENT_RETURN_PROBE_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],cases=cases,model_floor_cells=int(fi.sum()),payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),production_admitted=False,scope='Candidate mathematical transfer only: native_start + R(model_final - model_start), on owned native cells. Exact zero-step identity; nonnegative return weights and pre-erosion bounds preserve floors. This changes the original absolute-height return operator. No production worker, checkpoint, source, water mask or approved terrain was modified. Needs broader comparison, independent implementation, serialization and engine/return integration before adoption. No claim of volume conservation or completed erosion.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))

if __name__=='__main__':prepare()
