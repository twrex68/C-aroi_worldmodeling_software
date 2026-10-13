"""Bind the dry-outlet source fix to a bounded five-branch proof."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    cfg=read(P+'carrand_fit_region_121_fine_start_v1.json')
    cfg['inputs']['old_driver']=cfg['inputs']['driver']
    candidate='ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py'
    cfg['inputs']['driver']=ref(candidate)
    cfg['inputs']['failed_fine_start']=ref(E+'carrand_fit_region_121_fine_start_v1.json')
    cfg['worker_module']='verify_saral_driver_dry_outlets_v1';cfg['worker_source']=ref(T+'verify_saral_driver_dry_outlets_v1.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for p in [candidate]+[T+n for n in ('saral_driver_controls_v2.py','make_saral_driver_v48.py','verify_saral_driver_controls_v1.py','verify_saral_driver_dry_outlets_v1.py','prepare_saral_driver_dry_outlets_v1.py')]:
        sources[p]=ref(p)
    deps['sources']=[sources[k] for k in sorted(sources)]
    name='saral_driver_dry_outlets_verified_v1';save(P+name+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json');validate_policy(cfg);save(P+name+'.json',cfg)
    print(E+name+'.json')


if __name__=='__main__':main()
