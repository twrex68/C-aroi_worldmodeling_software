"""Bind all completed simple type-3 owner controls for independent reconciliation."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from prepare_carrand_type3_owner_stage_v1 import name
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy

STAGES=('context','verified','growth','pilot','journal','numeric')


def main():
    stem='carrand_type3_screen_completion_v2'
    module='verify_carrand_type3_screen_completion_v2'
    screen,screen_receipt=passed('carrand_type3_owner_screen_v2')
    census,census_receipt=passed('carrand_owned_missing_tiles_v1')
    selected=read(screen['result']['control']['path'])['candidates']
    base=read(P+'carrand_type3_owner_screen_v2.json')
    deps=read(base['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for title in (module,'prepare_carrand_type3_screen_completion_v2'):
        sources[T+title+'.py']=ref(T+title+'.py')
    deps['sources']=[sources[key] for key in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    inputs=dict(runtime_probe=base['inputs']['runtime_probe'],
                screen=screen['result']['control'],owner_census=census['result']['control'],
                provenance_dependencies=ref(P+stem+'_dependencies.json'))
    prereqs=[dict(stage='screen',receipt=screen_receipt,control=screen['result']['control']),
             dict(stage='owner_census',receipt=census_receipt,control=census['result']['control'])]
    label_fix,label_receipt=passed('carrand_type3_owner25_label_fix_v1')
    inputs['tile25_label_fix']=label_fix['result']['control']
    prereqs.append(dict(stage='tile25_label_fix',receipt=label_receipt,
                        control=label_fix['result']['control']))
    for ti,tag in ((14,'tile14'),(25,'tile25'),(138,'tile138')):
        check,receipt=passed(('carrand_tile14_pilot_verified_v1' if ti==14 else
                              'carrand_type3_owner25_pilot_verified_v2' if ti==25 else
                              'carrand_tile138_pilot_verified_v1'))
        inputs[tag+'_journal']=check['result']['control']
        prereqs.append(dict(stage=tag+'_journal',receipt=receipt,control=check['result']['control']))
        if ti in (14,25):
            numeric,nreceipt=passed('carrand_tile14_numeric_inputs_v1' if ti==14 else
                                    'carrand_type3_owner25_numeric_inputs_v1')
            inputs[tag+'_numeric']=numeric['result']['control']
            prereqs.append(dict(stage=tag+'_numeric',receipt=nreceipt,control=numeric['result']['control']))
    for ti,stem_name in ((106,'carrand_final_tile106_pilot_verified_v2'),
                         (32,'carrand_tile32_pilot_verified_v1'),
                         (28,'carrand_tile28_pilot_verified_v3')):
        other,other_receipt=passed(stem_name)
        inputs[f'other_tile{ti}_journal']=other['result']['control']
        prereqs.append(dict(stage=f'other_tile{ti}_journal',receipt=other_receipt,
                            control=other['result']['control']))
    for row in selected:
        ti=row['tile_id']
        if not row['ready_for_generic_type3_preparation'] or ti in (14,25,138):continue
        for stage in STAGES:
            result,receipt=passed(name(ti,stage))
            inputs[f'tile{ti}_{stage}']=result['result']['control']
            prereqs.append(dict(stage=f'tile{ti}_{stage}',receipt=receipt,
                                control=result['result']['control']))
    cfg=dict(worker_api='profile',inputs=inputs,
        execution=dict(scope_id=base['execution']['scope_id'],phase='policy-check',
                       policy=base['execution']['policy'],prerequisites=prereqs),
        worker_module=module,worker_source=ref(T+module+'.py'),
        algorithm_signature='carrand-screened-type3-owner-reconciliation-v2')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',controls=len(inputs)))


if __name__=='__main__':main()
