"""Check retained full-context noise arrays against original recipes and moments."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from prepare_carrand_region143_noise_v2 import NAMES

def prepare():
    from carrand_controller_identity_v2 import held,CHAIN
    from carrand_durable_metadata_v1 import save
    from launch_carrand_scoped_worker_v5 import validate_policy
    tag='growth_noise_v1';state=held(tag)
    cfg=read(P+'carrand_region110_real_context_verified_v1.json')
    deps=read(cfg['inputs']['provenance_dependencies']['path'])
    r,rr=passed('carrand_growth_spatial_measurements_v3')
    cfg['inputs']['spatial_contexts']=r['result']['control']
    cfg['inputs']['noise_chain_complete']=ref(E+'carrand_growth_noise_chain_v1/COMPLETE.json')
    assert read(cfg['inputs']['noise_chain_complete']['path'])['passed']
    cfg['inputs']['boundary_hold']=ref(CHAIN+'HOLD_'+tag+'.json');cfg['inputs']['boundary_ack']=ref(CHAIN+'ACK_'+tag+'.json')
    cfg['controller_pid']=state['controller_pid']
    cfg['execution']['prerequisites'].append(dict(stage='growth_noise_spatial',receipt=rr,control=r['result']['control']))
    cfg['noise_batches']={}
    for name in NAMES:
        r,rr=passed('carrand_growth_noise_'+name+'_v1');cfg['noise_batches'][name]=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='growth_noise_'+name,receipt=rr,control=r['result']['control']))
    module='verify_carrand_growth_noise_v1';stem='carrand_growth_noise_verified_v1'
    cfg.update(worker_module=module,worker_source=ref(T+module+'.py'))
    sources={r['path']:r for r in deps['sources']};sources[T+module+'.py']=ref(T+module+'.py')
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')

def worker(report,profile):
    import hashlib
    import numpy as np
    from carrand_bounded_job_v1 import load_json,write_new_json,file_identity
    from launch_carrand_scoped_worker_v5 import bound
    def identity(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))
    def digest(a):return hashlib.sha256(memoryview(np.ascontiguousarray(a)).cast('B')).hexdigest()
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    spatial=load_json(bound(cfg['inputs']['spatial_contexts']));assert spatial['passed']
    expected={r['initial_region']:r for r in spatial['regions']};assert len(expected)==52
    checks={};noises={};numeric_checks=0;array_bytes=0
    for name,control in cfg['noise_batches'].items():
        batch=load_json(bound(control));reference=load_json(bound(batch['inputs']['noise_reference']))
        assert batch['passed'] and all(batch['checks'].values()) and reference['passed']
        assert batch['inputs']['context_schedule']==batch['inputs']['context_survey']==cfg['inputs']['spatial_contexts']
        assert batch['spec']==reference['spec'] and batch['spec']['id']==name
        assert batch['global_float32_sha256']==reference['global_float32_sha256']
        assert batch['driver_mean']==reference['driver_mean'] and batch['driver_std']==reference['driver_std']
        rows={}
        for item in batch['regions']:
            label=item['initial_region'];region=expected[label];d=load_json(bound(item['control']))
            assert d['passed'] and all(d['checks'].values()) and d['payload']==item['payload']
            with np.load(bound(item['payload']),allow_pickle=False) as f:
                raw=f['raw_noise'];unit=f['driver_normalized_noise'];bbox=f['native_bbox'].tolist()
            normalized=(raw-np.float32(reference['driver_mean']))/reference['driver_std']
            if d['spec']['keys'][2]!='family_k':normalized=np.clip(normalized,-2.5,2.5)
            local=dict(registration=bbox==d['native_bbox']==region['native_bbox'],
                raw_dtype_shape=raw.dtype==np.float32 and raw.shape==(bbox[1]-bbox[0],bbox[3]-bbox[2]),
                normalization=unit.dtype==normalized.dtype and np.array_equal(unit,normalized),
                recipe_moments=d['spec']==reference['spec'] and d['driver_mean']==reference['driver_mean'] and d['driver_std']==reference['driver_std'] and d['driver_moment_dtype']=='<f4',
                full_field_hash=d['global_float32_sha256']==reference['global_float32_sha256'],
                raw_hash=digest(raw)==d['fields']['raw_noise']['sha256'],
                unit_hash=digest(unit)==d['fields']['driver_normalized_noise']['sha256'])
            assert all(local.values()),(label,name,local)
            checks['region_%03d_noise_%s'%(label,name)]=True;numeric_checks+=len(local);array_bytes+=item['payload']['bytes']
            assert label not in rows;rows[label]=item['control']
        assert set(rows)==set(expected);noises[name]=rows
    assert set(noises)==set(NAMES)
    rows=[dict(initial_region=label,native_bbox=row['native_bbox'],payload=row['payload'],geometry=row['geometry'],noises={name:noises[name][label] for name in NAMES}) for label,row in expected.items()]
    dest=report.parent/'CARRAND_GROWTH_NOISE_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=True,checks=checks,inputs=cfg['inputs'],noise_batches=cfg['noise_batches'],regions=rows,noise_array_pairs=len(rows)*len(noises),noise_numeric_checks=numeric_checks,noise_payload_bytes=array_bytes,context_cells=sum((r['native_bbox'][1]-r['native_bbox'][0])*(r['native_bbox'][3]-r['native_bbox'][2]) for r in rows),noise_operands_complete=True,independent_global_geometry_verified=False,whole_group_statistics_verified=False,preparation_inputs_complete=False,full_driver_prepared=False,new_erosion_admitted=False,scope='All572 saved original noise operands checked. Each batch regenerated full native field and matched the original full-field hash and float32 moments; every saved context crop and normalization rechecked here. Global geometry/group statistics and original numerical native preparation remain unproven.'))
    write_new_json(report,dict(passed=True,control=identity(dest)))

if __name__=='__main__':prepare()
