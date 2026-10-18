"""Bind one saved general owner context to a fresh-process source verifier."""
import argparse

from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_bounded_job_v1 import ROOT
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--tile-id',type=int,required=True)
    ap.add_argument('--context-version',type=int,default=2)
    a=ap.parse_args()
    prior=f'carrand_general_owner{a.tile_id}_context_v{a.context_version}'
    receipt_result,receipt=passed(prior)
    context=receipt_result['result']['control']
    source_profile=read(P+prior+'.json')
    stem=f'carrand_general_owner{a.tile_id}_verified_v2'
    for suffix in ('.json','_dependencies.json'):
        if (ROOT/(P+stem+suffix)).exists():raise FileExistsError(P+stem+suffix)
    template=read(P+'carrand_type3_owner25_verified_v1.json')
    cfg=dict(template)
    cfg['selection']=dict(source_profile['selection'])
    cfg['inputs']=dict(template['inputs'])
    cfg['inputs']['tile_context']=context
    for key in ('owner_census','final_domain_control','raw_control','driver_source'):
        cfg['inputs'][key]=source_profile['inputs'][key]
    cfg['execution']=dict(template['execution'])
    cfg['execution']['prerequisites']=[dict(stage='retained_general_owner_context',
                                         receipt=receipt,control=context)]
    cfg['worker_module']='verify_carrand_general_owner_context_v2'
    cfg['worker_source']=ref(T+'verify_carrand_general_owner_context_v2.py')
    cfg['algorithm_signature']=f'carrand-general-owner{a.tile_id}-current-context-verified-v2'
    deps=read(template['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    sources[T+'verify_carrand_general_owner_context_v2.py']=cfg['worker_source']
    sources[T+'prepare_carrand_general_owner_verified_v2.py']=ref(T+'prepare_carrand_general_owner_verified_v2.py')
    deps['sources']=[sources[key] for key in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',tile=a.tile_id,context=prior))


if __name__=='__main__':main()
