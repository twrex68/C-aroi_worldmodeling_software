"""Stdlib replacement for PowerShell metadata setup after repeated CLR faults."""
import argparse
import datetime
import subprocess
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    ap=argparse.ArgumentParser()
    for name in ('stem','base-profile','verification-stem','hold'):ap.add_argument('--'+name,required=True)
    ap.add_argument('--contract',type=int,required=True);ap.add_argument('--catalogue',type=int,required=True)
    a=ap.parse_args()
    for value in (a.stem,a.verification_stem,a.hold):assert value.replace('_','').isalnum()
    identity=held(a.hold);chain=E+'carrand_continuation_chain_v3/'
    raw=subprocess.run(['git','ls-files','--others','--exclude-standard','-z'],cwd=ROOT,check=True,capture_output=True).stdout
    paths={p.decode('utf-8') for p in raw.split(b'\0') if p}
    paths={p for p in paths if p.startswith((T,P,E)) and not p.endswith(('_stdout.log','_stderr.log'))}
    paths.update('ChatGPT/world_model/'+n for n in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md',
                 'CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md'))
    incident=read(E+'carrand_controller_interruption_v2.json')
    paths.update(row['identity']['path'] for row in incident['zero_filled_files'])
    inventory=E+a.stem+'_inventory.json'
    rows=[ref(p) for p in sorted(paths)]
    save(inventory,dict(schema='carrand-held-delivery-inventory-v2',written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        files=rows,count=len(rows),controller_observation=identity,
        scope='Fresh Carrand records and six maintained documents at an acknowledged boundary. Known malformed forensic bytes remain hashed; unrelated files and mutable logs excluded.'))
    cfg=read(a.base_profile);deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for name in ('diagnose_carrand_metadata_runtime_v1.py','diagnose_carrand_metadata_runtime_v2.py',
                 'prepare_carrand_held_delivery_v2.py','prepare_carrand_held_delivery_v3.py','carrand_controller_identity_v2.py','carrand_process_identity_v2.py','carrand_durable_metadata_v1.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[k] for k in sorted(sources)];save(P+a.stem+'_dependencies.json',deps)
    proof,_=passed(a.verification_stem)
    cfg['worker_module']='diagnose_carrand_metadata_runtime_v2';cfg['worker_source']=ref(T+'diagnose_carrand_metadata_runtime_v2.py')
    cfg['inputs']=dict(runtime_probe=cfg['inputs']['runtime_probe'],provenance_dependencies=ref(P+a.stem+'_dependencies.json'),
        preservation=ref(E+'carrand_data_preservation_v%d.json'%a.catalogue),metadata_inventory=ref(inventory),
        held_contract=ref(P+'carrand_system_contract_v101.json'),current_contract=ref(P+'carrand_system_contract_v%d.json'%a.contract),
        verification=proof['result']['control'],boundary_ack=ref(chain+'ACK_'+a.hold+'.json'),boundary_hold=ref(chain+'HOLD_'+a.hold+'.json'),
        controller_start=ref(chain+'START.json'),controller_launch=ref(E+'carrand_continuation_chain_v3_launch.json'),
        interruption=ref(E+'carrand_controller_interruption_v2.json'))
    cfg['execution']['phase']='policy-check';cfg['execution']['prerequisites']=[]
    validate_policy(cfg);save(P+a.stem+'.json',cfg)
    print(dict(profile=P+a.stem+'.json',metadata_files=len(rows),controller_pid=identity['controller_pid']))


if __name__=='__main__':main()
