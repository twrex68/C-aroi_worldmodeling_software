"""Stage an explicit bounded diagnostic from the stopped context batch."""
from prepare_carrand_region143_context_v3 import read,ref,save,P,E,T,passed


def main():
    probe,_=passed('carrand_region143_setup_diagnostic_v1')
    cfg=read(P+'carrand_fit_region_143_context_part_03_v2.json');module='inspect_carrand_context_lake_gap_v2';name='carrand_region143_context_lake_gaps_v2'
    failed=read(E+'carrand_fit_region_143_context_part_03_v2.json');assert not failed['passed'] and failed['accounting']['active_processes']==0
    assert 'Original replaced lake has unsupported current cells' in failed['result']['error']
    deps=read(cfg['inputs']['provenance_dependencies']['path']);deps['sources'].append(ref(T+module+'.py'))
    save(P+name+'_dependencies.json',deps)
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py');cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json')
    cfg['inputs'].update(failed_export=ref(E+'carrand_fit_region_143_context_part_03_v2.json'),failed_diagnostic=ref(E+'carrand_region143_context_lake_gaps_v1.json'),individual_mask_profile=ref(P+'carrand_individual_masks_v1.json'))
    save(P+name+'.json',cfg)
    print(name)


if __name__=='__main__':main()
