"""Fresh bounded dependency profiles at a cooperative numerical boundary."""
import argparse
import datetime
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v1 import held, snapshot
from launch_carrand_scoped_worker_v5 import validate_policy

HOLD = 'texture_dependencies_v1'


def base(stem, module):
    held(HOLD)
    cfg = read(P+'carrand_texture_saddle_contexts_verified_v1.json')
    receipt, rr = passed('carrand_texture_saddle_contexts_verified_v1')
    cfg['inputs']['contexts_verified'] = receipt['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='post_saddle_contexts',receipt=rr,control=receipt['result']['control']))
    cfg['inputs']['boundary_hold'] = ref(E+'carrand_continuation_chain_v2/HOLD_'+HOLD+'.json')
    cfg['inputs']['boundary_ack'] = ref(E+'carrand_continuation_chain_v2/ACK_'+HOLD+'.json')
    cfg['worker_module'] = module; cfg['worker_source'] = ref(T+module+'.py')
    deps = read(cfg['inputs']['provenance_dependencies']['path'])
    sources = {r['path']:r for r in deps['sources']}
    for name in (module+'.py','prepare_carrand_texture_dependencies_v1.py','carrand_controller_identity_v1.py'):
        sources[T+name] = ref(T+name)
    return cfg,deps,sources


def finish(stem,cfg,deps,sources):
    deps['sources'] = [sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies'] = ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')


def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('hold','measure'));a=ap.parse_args()
    if a.phase=='hold':
        s=snapshot()
        save(E+'carrand_continuation_chain_v2/HOLD_'+HOLD+'.json',dict(controller_pid=s['controller_pid'],creation_filetime=s['creation_filetime'],
             requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
             reason='Close additional texture context water/stamp/group dependencies using serial bounded jobs; preserve all arrays and unchanged large queue.'))
        print(s);return
    stem='carrand_texture_driver_requirements_v1';module='inspect_carrand_texture_requirements_v1'
    cfg,deps,sources=base(stem,module)
    cfg['inputs']['global_groups']=ref(E+'carrand_global_pass_donors_v1.work/CARRAND_GLOBAL_POSTPASS_UPLAND_GROUPS_v1.json')
    providers=[]
    for folder in sorted((ROOT/E).glob('*noise*.work')):
        for path in sorted(folder.glob('*.json')):
            d=read(path.relative_to(ROOT).as_posix())
            if d.get('passed') and all(k in d for k in ('spec','native_bbox','payload','driver_mean','driver_std','driver_moment_dtype')):
                if d['spec']['id'] in ('fjord25','fjord8','fjord60','upland12','upland4','family12','family6','family3','familyk16','familyk8','familyk4'):
                    providers.append(dict(id=d['spec']['id'],native_bbox=d['native_bbox'],control=ref(path.relative_to(ROOT).as_posix()),payload=d['payload']))
    inventory=E+'carrand_texture_noise_providers_v1.json';save(inventory,dict(providers=providers,scope='Saved raw driver noise and global moments; numerical reuse must still verify identities and recipe equivalence.'))
    cfg['inputs']['noise_inventory']=ref(inventory)
    finish(stem,cfg,deps,sources)


if __name__=='__main__':main()
