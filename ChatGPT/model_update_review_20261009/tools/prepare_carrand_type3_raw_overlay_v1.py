"""Bind every screened type-3 owner to a candidate sparse raw overlay."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from prepare_carrand_type3_owner_stage_v1 import name
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def stems(ti):
    if ti==14:return ('carrand_tile14_growth_v1','carrand_tile14_pilot_v1',
                      'carrand_tile14_pilot_verified_v1','carrand_tile14_numeric_inputs_v1')
    if ti==25:return ('carrand_type3_owner25_growth_v2','carrand_type3_owner25_pilot_v1',
                      'carrand_type3_owner25_pilot_verified_v2','carrand_type3_owner25_numeric_inputs_v1')
    if ti==138:return ('carrand_tile138_growth_v1','carrand_tile138_pilot_v1',
                       'carrand_tile138_pilot_verified_v1','carrand_tile138_numeric_inputs_v1')
    return tuple(name(ti,stage) for stage in ('growth','pilot','journal','numeric'))


def main():
    stem='carrand_type3_raw_overlay_v1'
    module='assemble_carrand_type3_raw_overlay_v1'
    screen,screen_receipt=passed('carrand_type3_owner_screen_v2')
    completion,completion_receipt=passed('carrand_type3_screen_completion_v2')
    label_fix,label_receipt=passed('carrand_type3_owner25_label_fix_v1')
    selected=[r for r in read(screen['result']['control']['path'])['candidates']
              if r['ready_for_generic_type3_preparation']]
    base=read(P+'carrand_type3_screen_completion_v2.json')
    deps=read(base['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for title in (module,'prepare_carrand_type3_raw_overlay_v1',
                  'certify_carrand_type3_owner_numeric_inputs_v1'):
        sources[T+title+'.py']=ref(T+title+'.py')
    deps['sources']=[sources[key] for key in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    screen_profile=read(P+'carrand_type3_owner_screen_v2.json')
    inputs=dict(runtime_probe=base['inputs']['runtime_probe'],
                screen=screen['result']['control'],
                old_sparse_raw=screen_profile['inputs']['raw_control'],
                completion=completion['result']['control'],
                tile25_label_fix=label_fix['result']['control'],
                provenance_dependencies=ref(P+stem+'_dependencies.json'))
    prereqs=[dict(stage='screen',receipt=screen_receipt,control=screen['result']['control']),
             dict(stage='independent_completion',receipt=completion_receipt,
                  control=completion['result']['control']),
             dict(stage='tile25_label_fix',receipt=label_receipt,control=label_fix['result']['control'])]
    for row in selected:
        ti=row['tile_id']
        for key,source_stem in zip(('pre_growth','pilot','journal','numeric'),stems(ti)):
            result,receipt=passed(source_stem)
            inputs[f'tile{ti}_{key}']=result['result']['control']
            prereqs.append(dict(stage=f'tile{ti}_{key}',receipt=receipt,
                                control=result['result']['control']))
    cfg=dict(worker_api='profile',inputs=inputs,
        execution=dict(scope_id=base['execution']['scope_id'],phase='policy-check',
                       policy=base['execution']['policy'],prerequisites=prereqs),
        worker_module=module,worker_source=ref(T+module+'.py'),
        algorithm_signature='carrand-screened-type3-sparse-raw-overlay-v1')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',controls=len(inputs)))


if __name__=='__main__':main()
