"""Verify saved localized bounds and actual return implementation on all51 grids."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
def prepare():
    from carrand_durable_metadata_v1 import save
    from carrand_controller_identity_v2 import held
    from launch_carrand_scoped_worker_v5 import validate_policy
    held('growth_return_comparison_v1');cfg=read(P+'carrand_growth_rows_local_start_v1.json')
    r,rr=passed('carrand_growth_rows_local_start_v1');cfg['inputs']['candidate_starts']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='candidate_local_starts',receipt=rr,control=r['result']['control']))
    module='verify_carrand_local_return_v1';stem='carrand_local_return_verified_v1'
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for n in (module,'carrand_local_native_return_v1','carrand_native_return_v1'):sources[T+n+'.py']=ref(T+n+'.py')
    deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    cfg.update(worker_module=module,worker_source=ref(T+module+'.py'));validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')

def worker(report,profile):
    import numpy as np
    from scipy.ndimage import gaussian_filter1d
    from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
    from launch_carrand_scoped_worker_v5 import bound
    from carrand_local_native_return_v1 import local_return
    from carrand_native_return_v1 import original_return
    from carrand_fit_region_native_source_v2 import source_fields
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    starts=load_json(bound(cfg['inputs']['candidate_starts']));assert starts['passed'] and len(starts['regions'])==51
    records=[]
    for row in starts['regions']:
        child=load_json(bound(row['profile']));fine=load_json(bound(row['control']));prep=load_json(bound(row['preparation']))
        with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as f:native=f['zs']
        with np.load(bound(fine['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
        z=a['z_start'];h,w=native.shape;hc=z.shape[0];fy=hc/h
        yy=a['native_floor_y'];xx=a['native_floor_x'];target=a['native_floor_m'];ry=a['repair_native_y'];rx=a['repair_native_x'];rstart=a['repair_native_start_m']
        own=np.unpackbits(a['packed_owned'],axis=1,count=w,bitorder='little').astype(bool);floor=np.full(z.shape,-np.inf);floor.ravel()[a['floor_index']]=a['floor_m'];finite=np.isfinite(floor)
        y=(np.arange(h)+.5)*fy-.5;q0=np.clip(np.floor(y).astype(int),0,hc-1);q1=np.clip(q0+1,0,hc-1);v=np.clip(y-q0,0,1)
        smooth=gaussian_filter1d(z.astype(np.float64),.5*fy,axis=0,mode='nearest');back=smooth[q0]*(1-v[:,None])+smooth[q1]*v[:,None]
        mask=back[yy,xx]<target
        native_floor=source_fields(child,prep,('carrand_minimum_land_height_m',))['carrand_minimum_land_height_m']
        checks=dict(repair_mask_derived_exact=np.array_equal(ry,yy[mask]) and np.array_equal(rx,xx[mask]),native_repair_starts_exact=np.array_equal(rstart,native[ry,rx]),floor_targets_unchanged=np.array_equal(target,native_floor[yy,xx]),bounds_not_above_start=bool((floor<=z).all()),bounds_only_owned=not bool((finite&~own).any()),native_constraint_count_exact=len(target)==prep['movable_floor_cells'])
        radius=int(2*fy+.5);off=np.arange(-radius,radius+1);kernel=np.exp(-.5*(off/(.5*fy))**2);kernel/=kernel.sum();constraints=[]
        for n,(y,x) in enumerate(zip(yy,xx)):
            rows=np.concatenate((np.clip(q0[y]+off,0,hc-1),np.clip(q1[y]+off,0,hc-1)));weights=np.concatenate((kernel*(1-v[y]),kernel*v[y]))
            checks['all_contributors_bounded_%d'%n]=bool((~own[rows,x]|finite[rows,x]).all());constraints.append((y,x,rows,weights,bool(mask[n])))
        tests=[];rng=np.random.default_rng(1000+row['initial_region']);saved={}
        for case in ('zero','limiting','mixed'):
            state=z.astype(np.float64)
            if case!='zero':
                state[own]+=rng.uniform(-10,10,int(own.sum()));state[finite]=floor[finite] if case=='limiting' else np.maximum(state[finite],floor[finite])
            result,operator=local_return(state,z,cfg['inputs']['driver'],(h,w),ry,rx,rstart)
            original,_=original_return(state,cfg['inputs']['driver'],(h,w));outside=np.ones((h,w),bool);outside[ry,rx]=False
            checks[case+'_original_elsewhere']=np.array_equal(result[outside],original[outside])
            delivered=state.astype(np.float32).astype(np.float64);delta=delivered-z.astype(np.float64);oracle=[]
            for y,x,rows,weights,repair in constraints:
                oracle.append(np.float32(float(native[y,x])+float(weights@delta[rows,x]) if repair else float(weights@delivered[rows,x])))
            checks[case+'_independent_oracle']=np.array_equal(result[yy,xx],np.asarray(oracle,dtype=np.float32));margin=result[yy,xx].astype(np.float64)-target
            checks[case+'_all_native_floors']=bool((margin>=0).all())
            if case=='zero':checks['zero_repair_starts_exact']=np.array_equal(result[ry,rx],rstart)
            saved[case+'_returned_m']=result[yy,xx];tests.append(dict(case=case,minimum_margin_m=float(margin.min()) if len(margin) else None))
        destdir=report.parent/('region_%03d'%row['initial_region']);destdir.mkdir();payload=destdir/'LOCAL_RETURN_PROOF_v1.npz'
        with payload.open('xb') as f:np.savez_compressed(f,native_y=yy,native_x=xx,target_m=target,**saved)
        checks={k:bool(v) for k,v in checks.items()};records.append(dict(initial_region=row['initial_region'],passed=all(checks.values()),checks=checks,tests=tests,start=row['control'],repair_cells=len(ry),native_floor_cells=len(target),payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload))))
        print('Local return %d passed=%s'%(row['initial_region'],records[-1]['passed']),flush=True)
    checks=dict(all51_verified=len(records)==51 and all(r['passed'] for r in records),exactly7_repairs=sum(r['repair_cells'] for r in records)==7,all326_constraints=sum(r['native_floor_cells'] for r in records)==326)
    dest=report.parent/'CARRAND_LOCAL_RETURN_VERIFIED_v1.json';write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=records,regional_checks=sum(len(r['checks']) for r in records),localized_dtype_return_verified=all(checks.values()),production_admitted=False,scope='Actual localized return function checked against original driver AST output everywhere outside7 fixed repair sites, sparse independent Gaussian/linear oracle at every native floor, and source constraints. All51 saved working starts and326 floors checked at zero, simultaneous limiting state and mixed changes. Original input/parameter AST replay, actual erosion and full downstream fitting remain required.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))

if __name__=='__main__':prepare()
