"""Reuse the original context operators for separately admitted texture regions."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def add_stage(cfg, key, stem):
    r, rr = passed(stem); cfg['inputs'][key] = r['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='texture_'+key, receipt=rr, control=r['result']['control']))
    return read(r['result']['control']['path'])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('stage', choices=('support', 'batches', 'part', 'survey', 'requirements')); ap.add_argument('--part', type=int)
    a = ap.parse_args()
    if a.stage=='support':
        cfg = read(P+'carrand_remaining_preparation_support_v1.json')
        add_stage(cfg, 'complete_sources', 'carrand_texture_numeric_sources_verified_v1')
        module = 'inspect_carrand_remaining_preparation_v1'; stem = 'carrand_texture_preparation_support_v1'
        cfg['region_worker'] = ref(T+'inspect_carrand_fit_region_preparation_v3.py')
    elif a.stage=='batches':
        cfg = read(P+'carrand_texture_preparation_support_v1.json')
        add_stage(cfg, 'support', 'carrand_texture_preparation_support_v1')
        module = 'rebatch_carrand_remaining_context_v1'; stem = 'carrand_texture_context_batches_v1'
    elif a.stage=='part':
        cfg = read(P+'carrand_texture_region_source_part_01_v1.json')
        add_stage(cfg, 'complete_sources', 'carrand_texture_numeric_sources_verified_v1')
        add_stage(cfg, 'plan', 'carrand_texture_context_batches_v1')
        cfg['part'] = a.part; module = 'export_carrand_preparation_context_v4'; stem = 'carrand_texture_context_part_%02d_v1'%a.part
    elif a.stage=='survey':
        cfg = read(P+'carrand_texture_context_part_01_v1.json')
        for k, r in cfg['inputs'].items():
            if 'bytes' not in r:
                cfg['inputs'][k] = ref(r['path'])
        cfg['inputs']['context_schedule'] = cfg['inputs']['plan']; cfg['parts'] = []
        for part in read(cfg['inputs']['context_schedule']['path'])['parts']:
            r, rr = passed('carrand_texture_context_part_%02d_v1'%part['part'])
            cfg['parts'].append(dict(receipt=rr, control=r['result']['control']))
        module = 'survey_carrand_remaining_context_v1'; stem = 'carrand_texture_context_survey_v1'
        cfg['region_worker'] = ref(T+'verify_carrand_fit_region_context_v5.py')
    else:
        cfg = read(P+'carrand_texture_context_survey_v1.json')
        add_stage(cfg, 'context_survey', 'carrand_texture_context_survey_v1')
        cfg['inputs']['global_groups'] = ref(E+'carrand_global_pass_donors_v1.work/CARRAND_GLOBAL_POSTPASS_UPLAND_GROUPS_v1.json')
        module = 'inspect_carrand_remaining_driver_requirements_v1'; stem = 'carrand_texture_driver_requirements_v1'
    hold = 'texture_admission_v1'
    cfg['inputs']['boundary_hold'] = ref(E+'carrand_continuation_chain_v2/HOLD_'+hold+'.json')
    cfg['inputs']['boundary_ack'] = ref(E+'carrand_continuation_chain_v2/ACK_'+hold+'.json')
    ack = read(cfg['inputs']['boundary_ack']['path'])
    assert ack['controller_pid']==21780 and not ack['worker_active'] and ack['hold']==cfg['inputs']['boundary_hold']
    assert not (ROOT/E/('carrand_continuation_chain_v2/RELEASE_'+hold+'.json')).exists()
    cfg['worker_module'] = module; cfg['worker_source'] = ref(T+module+'.py')
    cfg['algorithm_signature'] = 'carrand-texture-context-v1|'+cfg['worker_source']['sha256']
    deps = read(cfg['inputs']['provenance_dependencies']['path']); sources = {r['path']: r for r in deps['sources']}
    inherited = read(P+'carrand_remaining_context_survey_v1.json')
    sources.update({r['path']: r for r in read(inherited['inputs']['provenance_dependencies']['path'])['sources']})
    for name in ('prepare_carrand_texture_context_v1.py', 'carrand_durable_metadata_v1.py', module+'.py'):
        sources[T+name] = ref(T+name)
    deps['sources'] = [sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json', deps); cfg['inputs']['provenance_dependencies'] = ref(P+stem+'_dependencies.json')
    validate_policy(cfg); save(P+stem+'.json', cfg); print(E+stem+'.json')


if __name__=='__main__':
    main()
