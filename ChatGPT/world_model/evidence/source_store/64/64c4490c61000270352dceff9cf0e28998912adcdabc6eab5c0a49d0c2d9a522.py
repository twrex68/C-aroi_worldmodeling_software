"""Explicit branch views of the proven52-region geometry; retain native branch."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
def prepare():
    from carrand_durable_metadata_v1 import save
    from carrand_controller_identity_v2 import held
    from launch_carrand_scoped_worker_v5 import validate_policy
    held('growth_working_v1');cfg=read(P+'carrand_growth_working_geometry_v1.json');r,rr=passed('carrand_growth_working_geometry_v1')
    cfg['inputs']['whole_geometry']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='whole_growth_geometry',receipt=rr,control=r['result']['control']))
    module='split_carrand_growth_working_branches_v1';stem='carrand_growth_working_branches_v1'
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']};sources[T+module+'.py']=ref(T+module+'.py')
    deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    cfg.update(worker_module=module,worker_source=ref(T+module+'.py'));validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
def worker(report,profile):
    from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
    from launch_carrand_scoped_worker_v5 import bound
    def ident(p):return dict(path=p.relative_to(ROOT).as_posix(),**file_identity(p))
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    whole=load_json(bound(cfg['inputs']['whole_geometry']));assert whole['passed'] and whole['branches']=={'rows_up':51,'native':1}
    outputs={};all_ids=set()
    for branch,count in (('rows_up',51),('native',1)):
        rows=[r for r in whole['regions'] if r['branch']==branch]
        assert len(rows)==count and not (all_ids & {r['initial_region'] for r in rows});all_ids|={r['initial_region'] for r in rows}
        for row in rows:assert load_json(bound(row['control']))['branch']==branch
        path=report.parent/('CARRAND_GROWTH_'+branch.upper()+'_GEOMETRY_v1.json')
        write_new_json(path,dict(passed=True,inputs=cfg['inputs'],regions=rows,branches={branch:count},model_cells=sum(r['model_cells'] for r in rows),movable_floor_cells=sum(r['movable_floor_cells'] for r in rows),whole_geometry=cfg['inputs']['whole_geometry'],full_resampling_verified=False,terrain_grown=False,scope='Exact unchanged region records for this original working-grid branch. Other branch remains required and separately retained.'))
        outputs[branch]=ident(path)
    assert len(all_ids)==52
    dest=report.parent/'CARRAND_GROWTH_WORKING_BRANCHES_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],views=outputs,regions=52,all_original_regions_retained=True,native_regions=[dict(region=r['initial_region'],native_shape=r['native_shape'],model_shape=r['model_shape'],model_cells=r['model_cells'],fiso=r['fiso'],movable_floor_cells=r['movable_floor_cells']) for r in whole['regions'] if r['branch']=='native'],scope='Measured native branch must bypass row interpolation and Gaussian return filtering. No erosion has been admitted.'))
    write_new_json(report,dict(passed=True,control=ident(dest)))
if __name__=='__main__':prepare()
