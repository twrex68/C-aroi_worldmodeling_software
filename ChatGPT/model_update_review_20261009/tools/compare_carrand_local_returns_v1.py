"""Compare absolute and increment returns over all52 actual growth contexts.

This diagnoses and qualifies a candidate operator; it does not adopt it.
"""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
TAG='growth_return_comparison_v1'

def prepare(mode):
    from carrand_durable_metadata_v1 import save
    from carrand_controller_identity_v2 import current,held,CHAIN
    from launch_carrand_scoped_worker_v5 import validate_policy
    if mode=='hold':
        import datetime
        s=current();save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=s['pid'],creation_filetime=s['creation_filetime'],requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reason='Compare original absolute and candidate increment return over all52 extra computation contexts; finish active erosion before serial numerical work.'));print(s);return
    state=held(TAG);cfg=read(P+'carrand_increment_return_probe_v1.json')
    cfg['inputs']['boundary_hold']=ref(CHAIN+'HOLD_'+TAG+'.json');cfg['inputs']['boundary_ack']=ref(CHAIN+'ACK_'+TAG+'.json')
    r,rr=passed('carrand_growth_working_geometry_v1');cfg['inputs']['whole_geometry']=r['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='all52_geometry',receipt=rr,control=r['result']['control']))
    module='compare_carrand_local_returns_v1';stem='carrand_local_return_comparison_v1'
    deps=read(cfg['inputs']['provenance_dependencies']['path']);deps['sources'].append(ref(T+module+'.py'))
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    cfg.update(worker_module=module,worker_source=ref(T+module+'.py'));validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',boundary=state['next_task']))

def worker(report,profile):
    import numpy as np
    from scipy.ndimage import gaussian_filter1d
    from carrand_bounded_job_v1 import load_json,file_identity,write_new_json
    from launch_carrand_scoped_worker_v5 import bound
    from carrand_fit_region_native_source_v2 import source_fields
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    geometry=load_json(bound(cfg['inputs']['whole_geometry']));assert geometry['passed'] and len(geometry['regions'])==52
    records=[]
    for item in geometry['regions']:
        child=load_json(bound(item['profile']));prep=load_json(bound(item['preparation']));geo=load_json(bound(item['control']))
        with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as f:native=f['zs']
        with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:nown=f['owned']
        floors=source_fields(child,prep,('carrand_minimum_land_height_m',))['carrand_minimum_land_height_m']
        yy,xx=np.where(nown&np.isfinite(floors));target=floors[yy,xx].astype(np.float64)
        ident=item['initial_region'];h,w=native.shape
        checks={'native_floor_count_exact':len(yy)==prep['movable_floor_cells'],'native_floor_feasible':bool((native[yy,xx]>=target).all())}
        if geo['branch']=='native':
            assert ident==195 and not len(yy)
            records.append(dict(initial_region=ident,branch='native',passed=all(checks.values()),checks=checks,native_cells=native.size,owned_cells=int(nown.sum()),native_floor_cells=0,scope='Native branch uses no interpolation or filter; unchanged.'));continue
        assert geo['branch']=='rows_up'
        hc=max(8,int(round(h*geo['fiso'])));fy=hc/h;yc=(np.arange(hc)+.5)/fy-.5
        r0=np.clip(np.floor(yc).astype(int),0,h-1);r1=np.clip(r0+1,0,h-1);wr=np.clip(yc-r0,0,1)[:,None];rn=np.clip(np.rint(yc).astype(int),0,h-1)
        own=nown[rn];base=native.astype(np.float64)
        z=np.where(own,base[r0]*(1-wr)+base[r1]*wr,native[rn]).astype(np.float32)
        yn=(np.arange(h)+.5)*fy-.5;q0=np.clip(np.floor(yn).astype(int),0,hc-1);q1=np.clip(q0+1,0,hc-1);vq=np.clip(yn-q0,0,1)
        def back(v):
            sm=gaussian_filter1d(v,.5*fy,axis=0,mode='nearest')
            return sm[q0]*(1-vq[:,None])+sm[q1]*vq[:,None]
        absolute=back(z.astype(np.float64));bias=absolute-base
        sigma=.5*fy;radius=int(4*sigma+.5);off=np.arange(-radius,radius+1);kernel=np.exp(-.5*(off/sigma)**2);kernel/=kernel.sum()
        floor=np.full(z.shape,-np.inf,np.float64);constraints=[]
        repair=absolute[yy,xx]<target;ry=yy[repair];rx=xx[repair]
        for y,x,t in zip(yy,xx,target):
            rows=np.concatenate((np.clip(q0[y]+off,0,hc-1),np.clip(q1[y]+off,0,hc-1)))
            weights=np.concatenate((kernel*(1-vq[y]),kernel*vq[y]));ids,inv=np.unique(rows,return_inverse=True);ww=np.zeros(len(ids));np.add.at(ww,inv,weights)
            movable=own[ids,x];mass=float(ww[movable].sum());assert mass>0
            is_repair=bool(absolute[y,x]<t)
            slack=float(native[y,x] if is_repair else absolute[y,x])-float(t);allowance=max(0.,slack-.01)/mass
            floor[ids[movable],x]=np.maximum(floor[ids[movable],x],z[ids[movable],x].astype(np.float64)-allowance)
            constraints.append((y,x,ids,ww,is_repair))
        fi=np.isfinite(floor);rounded=floor[fi].astype(np.float32);low=rounded.astype(np.float64)<floor[fi];rounded[low]=np.nextafter(rounded[low],np.float32(np.inf));floor[fi]=rounded
        checks.update(model_shape_exact=list(z.shape)==geo['model_shape'],no_height_raise=bool((floor<=z).all()),bounds_only_owned=not bool((fi&~own).any()),repair_cells_start_exact=np.array_equal((base+back(np.zeros(z.shape,np.float64))).astype(np.float32)[ry,rx],native[ry,rx]),repair_only_failed_floor_controls=bool((absolute[ry,rx]<floors[ry,rx]).all()))
        tests=[];rng=np.random.default_rng(ident)
        for case in ('limiting','mixed'):
            end=z.astype(np.float64);end[own]+=rng.uniform(-20,20,int(own.sum()))
            end[fi]=floor[fi] if case=='limiting' else np.maximum(end[fi],floor[fi])
            end=end.astype(np.float32);delta=end.astype(np.float64)-z.astype(np.float64)
            original=back(end.astype(np.float64)).astype(np.float32)
            result=np.where(nown,original,native)
            repaired=(base+back(delta)).astype(np.float32)
            result[ry,rx]=repaired[ry,rx]
            outside=nown.copy();outside[ry,rx]=False
            checks[case+'_original_return_elsewhere']=np.array_equal(result[outside],original[outside])
            errors=[abs(float(np.float32(float(native[y,x])+float(ww@delta[ids,x]) if repaired else float(ww@end[ids,x])))-float(result[y,x])) for y,x,ids,ww,repaired in constraints]
            margins=result[yy,xx].astype(np.float64)-target
            checks[case+'_native_floors']=bool((margins>=0).all());checks[case+'_held_exact']=np.array_equal(result[~nown],native[~nown]);checks[case+'_independent_oracle_exact']=not errors or max(errors)==0
            tests.append(dict(case=case,minimum_margin_m=float(margins.min()) if len(margins) else None,maximum_oracle_error_m=max(errors) if errors else None))
        directory=report.parent/('region_%03d'%ident);directory.mkdir();payload=directory/'RETURN_COMPARISON_v1.npz'
        with payload.open('xb') as f:np.savez_compressed(f,native_bbox=np.asarray(prep['native_bbox']),owned_index=np.flatnonzero(nown),absolute_zero_step_bias_m=bias[nown],native_floor_y=yy,native_floor_x=xx,native_floor_m=target,absolute_floor_margin_m=absolute[yy,xx]-target,model_floor_index=np.flatnonzero(fi),model_floor_m=floor[fi],repair_native_y=ry,repair_native_x=rx,repair_native_start_m=native[ry,rx],repair_absolute_zero_step_m=absolute[ry,rx])
        values=np.abs(bias[nown]);margin=absolute[yy,xx]-target
        checks={k:bool(v) for k,v in checks.items()}
        records.append(dict(initial_region=ident,branch='rows_up',passed=all(checks.values()),checks=checks,native_cells=native.size,owned_cells=int(nown.sum()),native_floor_cells=len(yy),model_floor_cells=int(fi.sum()),repaired_native_cells=len(ry),maximum_repair_zero_step_delta_m=float((native[ry,rx]-absolute[ry,rx]).max()) if len(ry) else 0.,absolute_return_floor_violations=int((margin<0).sum()),absolute_return_reserve_failures=int((margin<.01).sum()),absolute_zero_step_bias_abs_max_m=float(values.max()),absolute_zero_step_bias_abs_mean_m=float(values.mean()),absolute_zero_step_bias_abs_p95_m=float(np.quantile(values,.95)),tests=tests,payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload))))
        print('Compared region %d passed=%s'%(ident,records[-1]['passed']),flush=True)
    checks=dict(all52_accounted=len(records)==52,all_candidate_checks_pass=all(r['passed'] for r in records),native_branch_retained=sum(r['branch']=='native' for r in records)==1,all326_native_constraints=sum(r['native_floor_cells'] for r in records)==326)
    dest=report.parent/'CARRAND_LOCAL_RETURN_COMPARISON_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=records,total_candidate_checks=sum(len(r['checks']) for r in records),total_absolute_floor_violations=sum(r.get('absolute_return_floor_violations',0) for r in records),production_admitted=False,scope='Localized candidate only: original return remains bit-exact at every owned native cell except preidentified zero-step floor violations. Those cells transfer increments onto their unchanged native start. All326 constraints have representable conservative pre-erosion bounds; no post-erosion clamp. All52 contexts compared. No production adoption, completed erosion, volume-conservation or terrain approval claimed.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))

if __name__=='__main__':
    import sys
    prepare(sys.argv[1])
