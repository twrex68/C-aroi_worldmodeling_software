import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('apply','verify'));a=ap.parse_args()
    cfg=read(P+'carrand_texture_raw_contexts_verified_v1.json')
    for key,stem in (('raw_contexts','carrand_texture_raw_contexts_v1'),('raw_verified','carrand_texture_raw_contexts_verified_v1'),
                     ('saddle_application','carrand_fit_region_121_saddles_applied_v3'),('saddle_verified','carrand_fit_region_121_saddles_verified_v3')):
        r,rr=passed(stem);cfg['inputs'][key]=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='texture_saddle_'+key,receipt=rr,control=r['result']['control']))
    cfg['inputs']['held_passes']=ref(E+'carrand_held_pass_support_v1.work/CARRAND_HELD_PASS_SUPPORT_v1.json')
    cfg['inputs']['driver']=ref('ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py')
    if a.phase=='verify':
        r,rr=passed('carrand_texture_saddle_contexts_v1');cfg['inputs']['candidate']=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='texture_saddle_candidate',receipt=rr,control=r['result']['control']))
    module='apply_carrand_texture_saddle_context_v1' if a.phase=='apply' else 'verify_carrand_texture_saddle_context_v1'
    stem='carrand_texture_saddle_contexts_v1' if a.phase=='apply' else 'carrand_texture_saddle_contexts_verified_v1'
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    assert not (ROOT/E/'carrand_continuation_chain_v2/RELEASE_texture_context_v1.json').exists()
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    extra=read(P+'carrand_remaining_preparation_part_1_v2.json')
    sources.update({r['path']:r for r in read(extra['inputs']['provenance_dependencies']['path'])['sources']})
    for name in ('prepare_carrand_texture_saddle_context_v1.py','inspect_carrand_texture_context_reuse_v1.py',module+'.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')


if __name__=='__main__':main()
