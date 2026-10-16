"""Bind complete spatial proofs and verify all saved original noise operands."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from prepare_carrand_texture_dependencies_v1 import base,finish
from prepare_carrand_region143_noise_v2 import NAMES


def prepare():
    module='close_carrand_texture_dependencies_v1';stem='carrand_texture_dependencies_closed_v1'
    cfg,deps,sources=base(stem,module)
    r,rr=passed('carrand_texture_extended_contexts_verified_v2');cfg['inputs']['spatial_contexts']=r['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='spatial_contexts',receipt=rr,control=r['result']['control']))
    cfg['noise_batches']={}
    for name in NAMES:
        r,rr=passed('carrand_texture_noise_'+name+'_v1');cfg['noise_batches'][name]=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='original_noise_'+name,receipt=rr,control=r['result']['control']))
    assert read(E+'carrand_texture_noise_chain_v1/COMPLETE.json')['passed']
    cfg['inputs']['noise_chain_complete']=ref(E+'carrand_texture_noise_chain_v1/COMPLETE.json')
    finish(stem,cfg,deps,sources)


def worker(report,profile):
    import hashlib
    import numpy as np
    from carrand_bounded_job_v1 import load_json,write_new_json,file_identity
    from launch_carrand_scoped_worker_v5 import bound
    def identity(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    spatial=load_json(bound(cfg['inputs']['spatial_contexts']))
    assert spatial['passed'] and spatial['checks']['all_measured_spatial_dependencies_closed']
    expected={r['initial_region']:r for r in spatial['regions']}
    noises={};checks={};numeric_checks=0;array_bytes=0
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
            assert d['passed'] and all(d['checks'].values())
            with np.load(bound(item['payload']),allow_pickle=False) as f:
                raw=f['raw_noise'];unit=f['driver_normalized_noise'];bbox=f['native_bbox'].tolist()
            normalized=(raw-np.float32(reference['driver_mean']))/reference['driver_std']
            if d['spec']['keys'][2]!='family_k':normalized=np.clip(normalized,-2.5,2.5)
            local=dict(full_context_registration_exact=bbox==d['native_bbox']==region['native_bbox'],
                raw_float32_shape_exact=raw.dtype==np.float32 and raw.shape==(bbox[1]-bbox[0],bbox[3]-bbox[2]),
                original_normalization_exact=np.array_equal(unit,normalized),
                original_recipe_and_global_moments=d['spec']==reference['spec'] and d['driver_mean']==reference['driver_mean'] and d['driver_std']==reference['driver_std'] and d['driver_moment_dtype']=='<f4',
                full_native_field_hash_preserved=d['global_float32_sha256']==reference['global_float32_sha256'],
                saved_raw_hash_exact=hashlib.sha256(memoryview(np.ascontiguousarray(raw)).cast('B')).hexdigest()==d['fields']['raw_noise']['sha256'],
                saved_unit_hash_exact=hashlib.sha256(memoryview(np.ascontiguousarray(unit)).cast('B')).hexdigest()==d['fields']['driver_normalized_noise']['sha256'])
            checks['region_%03d_noise_%s'%(label,name)]=all(local.values());numeric_checks+=len(local);array_bytes+=item['payload']['bytes']
            rows[label]=item['control']
        assert set(rows)==set(expected);noises[name]=rows
    checks['all11_original_operands']=set(noises)==set(NAMES)
    rows=[]
    for label,row in expected.items():
        assert row['spatial_context_complete'] and all(row['spatial_checks'].values())
        bound(row['payload']);bound(row['geometry'])
        proof=load_json(bound(row['context']));assert proof['passed']
        operands={name:by_id[label] for name,by_id in noises.items()}
        rows.append(dict(row,noises=operands,preparation_inputs_complete=True,full_driver_prepared=False,
            adapter_note='Use the actual saved saddle fields and new complete context registration. The older neutral-saddle-only adapter cannot consume all these regions unchanged.'))
    checks['all59_separate_regions']=len(rows)==59
    checks['all_original_owned_cells']=sum(r['owned_cells'] for r in rows)==28670
    dest=report.parent/'CARRAND_TEXTURE_DEPENDENCIES_CLOSED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],noise_batches=cfg['noise_batches'],regions=rows,
        noise_array_pairs=len(rows)*len(noises),noise_numeric_checks=numeric_checks,noise_payload_bytes=array_bytes,
        context_cells=sum(r['context_cells'] for r in rows),owned_cells=28670,preparation_inputs_complete=all(checks.values()),
        full_driver_prepared=False,terrain_grown=False,whole_fits_complete=False,
        scope='All59 complete spatial contexts and all11 original full-sheet noise operands bound. Every saved raw/normalized noise array checked with unchanged full-sheet hash and moments. Actual preparation, new context adapter validation, working-grid conversion and erosion remain.'))
    write_new_json(report,dict(passed=all(checks.values()),control=identity(dest)))


if __name__=='__main__':prepare()
