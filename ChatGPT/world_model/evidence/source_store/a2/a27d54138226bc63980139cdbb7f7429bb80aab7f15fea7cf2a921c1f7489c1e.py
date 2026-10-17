"""Batch original AST replay over51 localized candidate working inputs."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
def prepare():
    from carrand_durable_metadata_v1 import save
    from carrand_controller_identity_v2 import held
    from launch_carrand_scoped_worker_v5 import validate_policy
    held('growth_return_comparison_v1');cfg=read(P+'carrand_growth_rows_local_start_v1.json');cfg['parameters']=[]
    for key,stem in [('fine_start_batch','carrand_growth_rows_local_start_v1'),('return_rounding','carrand_local_return_verified_v1')]:
        r,rr=passed(stem);cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
    sources={r['path']:r for r in read(cfg['inputs']['provenance_dependencies']['path'])['sources']}
    for field in ('k','d','u','acc'):
        stem='carrand_growth_rows_local_'+field+'_v1';r,rr=passed(stem);cfg['parameters'].append(dict(field=field,receipt=rr,control=r['result']['control']));cfg['execution']['prerequisites'].append(dict(stage=field,receipt=rr,control=r['result']['control']))
        pc=read(P+stem+'.json')
        for row in read(pc['inputs']['provenance_dependencies']['path'])['sources']:sources[row['path']]=row
    deps=read(cfg['inputs']['provenance_dependencies']['path'])
    for n in ('verify_carrand_local_inputs_v1','verify_carrand_fit_region_fine_grid_v6','stage_carrand_local_input_verifier_v1'):sources[T+n+'.py']=ref(T+n+'.py')
    deps['sources']=[sources[k] for k in sorted(sources)];stem='carrand_local_inputs_verified_v1';save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    cfg.update(worker_module='verify_carrand_local_inputs_v1',worker_source=ref(T+'verify_carrand_local_inputs_v1.py'));validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')

def worker(report,profile):
    from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
    from launch_carrand_scoped_worker_v5 import bound
    from verify_carrand_fit_region_fine_grid_v6 import worker as verify
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    starts=load_json(bound(cfg['inputs']['fine_start_batch']));assert starts['passed'] and len(starts['regions'])==51
    params={}
    for p in cfg['parameters']:
        receipt=load_json(bound(p['receipt']));batch=load_json(bound(p['control']));assert receipt['passed'] and batch['passed'] and receipt['result']['control']==p['control'];params[p['field']]=(p,{r['initial_region']:r for r in batch['regions']})
    rows=[]
    for r in starts['regions']:
        ident=r['initial_region'];child=load_json(bound(r['profile']));child['inputs']['provenance_dependencies']=cfg['inputs']['provenance_dependencies']
        child['inputs'].update(fine_start=r['control'],fine_start_batch=cfg['inputs']['fine_start_batch'],return_rounding=cfg['inputs']['return_rounding'])
        child['parameters']=[]
        for field in ('k','d','u','acc'):
            p,entries=params[field];child['parameters'].append(dict(receipt=p['receipt'],batch_control=p['control'],control=entries[ident]['control']))
        child.update(worker_module='verify_carrand_fit_region_fine_grid_v6',worker_source=dict(path=T+'verify_carrand_fit_region_fine_grid_v6.py',**file_identity(ROOT/T/'verify_carrand_fit_region_fine_grid_v6.py')))
        directory=report.parent/('region_%03d'%ident);directory.mkdir();cp=directory/'profile.json';rp=directory/'worker.json';write_new_json(cp,child);verify(rp,cp)
        result=load_json(rp);doc=load_json(bound(result['control']));rows.append(dict(initial_region=ident,passed=doc['passed'],checks=len(doc['checks']),failed_checks=[k for k,v in doc['checks'].items() if not v],control=result['control'],model_cells=doc['model_cells'],model_owned_cells=doc['model_owned_cells'],native_floor_cells=doc['native_floor_cells'],model_floor_cells=doc['model_floor_cells']))
        print('Input AST region %d passed=%s'%(ident,doc['passed']),flush=True)
        if not doc['passed']:break
    checks=dict(all51_complete=len(rows)==51,all_original_inputs_exact=all(r['passed'] for r in rows),all326_floors=sum(r['native_floor_cells'] for r in rows)==326)
    dest=report.parent/'CARRAND_LOCAL_INPUTS_VERIFIED_v1.json';write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],parameters=cfg['parameters'],regions=rows,regional_checks=sum(r['checks'] for r in rows),full_resampling_verified=all(checks.values()),terrain_grown=False,production_admitted=False,scope='Original driver AST replay verifies start, ownership, outlets, geometry and all four numerical parameter fields for51 rows-up regions. Localized dtype-return proof carried separately. Native195 still needs native working inputs; erosion/checkpoint/terminal integration remains required.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))

if __name__=='__main__':prepare()
