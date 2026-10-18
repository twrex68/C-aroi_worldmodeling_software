"""Bind the independently generated tile23/24 noise crops to a fresh verifier."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_bounded_job_v1 import ROOT
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_general_owner_noise_pair_verified_v1'
    for suffix in ('.json','_dependencies.json'):
        if (ROOT/(P+stem+suffix)).exists():raise FileExistsError(P+stem+suffix)
    controls={};requirements=[]
    for tile in (23,24):
        result,receipt=passed(f'carrand_general_owner{tile}_noise_v1')
        control=result['result']['control']
        controls['tile'+str(tile)+'_noise']=control
        requirements.append(dict(stage=f'full_sheet_seeded_noise_tile{tile}',receipt=receipt,control=control))
    template=read(P+'carrand_tile34_upland_noise_v1.json')
    cfg=dict(template)
    cfg['inputs']=dict(template['inputs'])
    for key in ('classification','upland12','upland4'):cfg['inputs'].pop(key)
    cfg['inputs'].update(controls)
    cfg['execution']=dict(template['execution'])
    cfg['execution']['prerequisites']=requirements
    cfg['worker_module']='verify_carrand_general_owner_noise_pair_v1'
    cfg['worker_source']=ref(T+'verify_carrand_general_owner_noise_pair_v1.py')
    cfg['algorithm_signature']='carrand-general-owner23-24-noise-pair-verified-v1'
    deps=read(template['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    sources[T+'verify_carrand_general_owner_noise_pair_v1.py']=cfg['worker_source']
    sources[T+'prepare_carrand_general_owner_noise_pair_verified_v1.py']=ref(T+'prepare_carrand_general_owner_noise_pair_verified_v1.py')
    deps['sources']=[sources[key] for key in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',tiles=[23,24]))


if __name__=='__main__':main()
