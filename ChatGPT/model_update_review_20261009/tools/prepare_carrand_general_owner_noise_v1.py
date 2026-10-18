"""Bind six original full-sheet noise controls for a verified owner context."""
import argparse

from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_bounded_job_v1 import ROOT
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--tile-id',type=int,required=True)
    a=ap.parse_args()
    context_result,context_receipt=passed(f'carrand_general_owner{a.tile_id}_context_v2')
    verified_result,verified_receipt=passed(f'carrand_general_owner{a.tile_id}_verified_v2')
    context=context_result['result']['control']
    verified=verified_result['result']['control']
    stem=f'carrand_general_owner{a.tile_id}_noise_v1'
    for suffix in ('.json','_dependencies.json'):
        if (ROOT/(P+stem+suffix)).exists():raise FileExistsError(P+stem+suffix)
    template=read(P+'carrand_tile34_upland_noise_v1.json')
    cfg=dict(template)
    cfg['selection']=dict(tile_id=a.tile_id)
    cfg['inputs']=dict(template['inputs'])
    cfg['inputs'].pop('classification')
    cfg['inputs'].pop('upland12')
    cfg['inputs'].pop('upland4')
    cfg['inputs']['tile_context']=context
    cfg['inputs']['tile_verified']=verified
    names=('start12','start6','start3','rim6','upland12','upland4')
    for name in names:
        if name.startswith('upland'):
            path=P.replace('profiles/','evidence/')+f'carrand_fit_region_143_noise_{name}_v2.work/CARRAND_FIT_REGION_NOISE_v2.json'
        else:
            path=P.replace('profiles/','evidence/')+f'carrand_fit_region_143_saddle_noise_{name}_v1.work/CARRAND_HELD_NOISE_v1.json'
        cfg['inputs']['noise_'+name]=ref(path)
    cfg['execution']=dict(template['execution'])
    cfg['execution']['prerequisites']=[
        dict(stage='retained_general_owner_context',receipt=context_receipt,control=context),
        dict(stage='independent_current_source_owner_check',receipt=verified_receipt,control=verified)]
    cfg['worker_module']='export_carrand_general_owner_noise_v1'
    cfg['worker_source']=ref(T+'export_carrand_general_owner_noise_v1.py')
    cfg['algorithm_signature']=f'carrand-general-owner{a.tile_id}-seeded-noise-v1'
    deps=read(template['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    sources[T+'export_carrand_general_owner_noise_v1.py']=cfg['worker_source']
    sources[T+'prepare_carrand_general_owner_noise_v1.py']=ref(T+'prepare_carrand_general_owner_noise_v1.py')
    deps['sources']=[sources[key] for key in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',tile=a.tile_id,fields=list(names)))


if __name__=='__main__':main()
