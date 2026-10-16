"""Freeze metadata for delivery while the replacement controller waits at its gate."""
import datetime
import subprocess
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import process_identity
from launch_carrand_scoped_worker_v5 import validate_policy

chain=E+'carrand_continuation_chain_v3/'
launch=read(E+'carrand_continuation_chain_v3_launch.json');state=process_identity(launch['controller_pid'])
assert state['live'] and state['creation_filetime']==launch['creation_filetime']
assert not (ROOT/chain/'RUN_RELEASE.json').exists() and not list((ROOT/chain).glob('JOB_*'))
raw=subprocess.run(['git','ls-files','--others','--exclude-standard','-z'],cwd=ROOT,check=True,capture_output=True).stdout
paths={p.decode('utf-8') for p in raw.split(b'\0') if p}
paths={p for p in paths if p.startswith((T,P,E)) and not p.endswith(('_stdout.log','_stderr.log'))}
paths.update('ChatGPT/world_model/'+n for n in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md',
    'CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md'))
forensic=read(E+'carrand_controller_interruption_v2.json');paths.update(r['identity']['path'] for r in forensic['zero_filled_files'])
stem='carrand_boundary_delivery_v1';inventory=E+stem+'_inventory.json'
save(inventory,dict(schema='carrand-initial-gate-delivery-v1',written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    files=[ref(p) for p in sorted(paths)],count=len(paths),controller_observation=state,
    scope='Fresh Carrand records and six maintained documents before controller release. Historical malformed bytes are preserved as forensic evidence.'))
cfg=read(P+'carrand_texture_dependencies_metadata_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
sources={r['path']:r for r in deps['sources']}
for name in ('prepare_carrand_restart_delivery_v1.py','carrand_process_identity_v2.py','carrand_durable_metadata_v1.py'):
    sources[T+name]=ref(T+name)
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps)
recovery,_=passed('carrand_boundary_recovery_v1')
cfg['inputs']=dict(runtime_probe=cfg['inputs']['runtime_probe'],provenance_dependencies=ref(P+stem+'_dependencies.json'),
    preservation=ref(E+'carrand_data_preservation_v62.json'),metadata_inventory=ref(inventory),
    held_contract=ref(P+'carrand_system_contract_v101.json'),current_contract=ref(P+'carrand_system_contract_v114.json'),
    verification=recovery['result']['control'],controller_start=ref(chain+'START.json'),
    controller_launch=ref(E+'carrand_continuation_chain_v3_launch.json'),interruption=ref(E+'carrand_controller_interruption_v2.json'),
    current_interruption=ref(E+'carrand_controller_interruption_v3.json'))
validate_policy(cfg);save(P+stem+'.json',cfg)
print(dict(profile=P+stem+'.json',metadata_files=len(paths),controller_pid=launch['controller_pid'],initial_gate_held=True))
