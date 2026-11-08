"""Bind a streaming integrity catalogue before releasing repaired controller v5."""
import datetime
import subprocess

from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import process_identity
from launch_carrand_scoped_worker_v5 import validate_policy


chain = E + 'carrand_continuation_chain_v5/'
launch = read(E + 'carrand_continuation_chain_v5_launch.json')
identity = process_identity(launch['controller_pid'])
assert identity['live'] and identity['creation_filetime'] == launch['creation_filetime']
assert read(chain + 'START.json')['controller_pid'] == identity['pid']
assert not (ROOT / chain / 'RUN_RELEASE.json').exists()
assert not list((ROOT / chain).glob('JOB_*'))
assert not (ROOT / E / 'carrand_data_preservation_v93.json').exists()
terminal, terminal_ref = passed('carrand_fit_region_143_segment_085_v2')
growth = read(terminal['result']['control']['path'])
assert growth['passed'] and not growth['raw_growth_complete'] and growth['completed_steps'] == 85
raw = subprocess.run(['git', 'ls-files', '--others', '--exclude-standard', '-z'],
                     cwd=ROOT, check=True, capture_output=True).stdout
paths = {p.decode('utf-8') for p in raw.split(b'\0') if p}
paths = {p for p in paths if p.startswith((T, P, E))
         and not p.endswith(('_stdout.log', '_stderr.log'))}
paths.update('ChatGPT/world_model/' + n for n in (
    'README.md', 'HANDOFF_CARRAND_PILOT.md', 'CARRAND_INPUT_CONTRACT.md',
    'CARRAND_RELIEF_METHOD.md', 'RUN_CONTROL.md',
    'SARAL_INTEGRATION_AUDIT_2026-10-11.md'))
forensic = read(E + 'carrand_controller_interruption_v2.json')
paths.update(r['identity']['path'] for r in forensic['zero_filled_files'])
stem = 'carrand_controller_repair_preservation_v2'
inventory = E + stem + '_inventory.json'
save(inventory, dict(schema='carrand-controller-repair-inventory-v2',
                     written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                     files=[ref(p) for p in sorted(paths)], count=len(paths),
                     controller_observation=identity,
                     scope='Versioned source/metadata and producer bindings before v5 release. '
                           'The malformed v4 hold release and stop are retained as forensics.'))
cfg = read(P + 'carrand_bounded_preservation_v35.json')
deps = read(cfg['inputs']['provenance_dependencies']['path'])
sources = {r['path']: r for r in deps['sources']}
for name in ('audit_carrand_preservation_bounded_v3.py',
             'prepare_carrand_controller_repair_preservation_v2.py',
             'prepare_carrand_continuation_repair_v2.py',
             'run_carrand_continuation_chain_v5.py',
             'launch_carrand_continuation_chain_v5.py',
             'carrand_process_identity_v2.py'):
    sources[T + name] = ref(T + name)
deps['sources'] = [sources[k] for k in sorted(sources)]
save(P + stem + '_dependencies.json', deps)
cfg['worker_module'] = 'audit_carrand_preservation_bounded_v3'
cfg['worker_source'] = ref(T + cfg['worker_module'] + '.py')
cfg['catalogue_version'] = 93
cfg['inputs'] = dict(runtime_probe=cfg['inputs']['runtime_probe'],
                     provenance_dependencies=ref(P + stem + '_dependencies.json'),
                     preservation=ref(E + 'carrand_data_preservation_v92.json'),
                     metadata_inventory=ref(inventory),
                     terminal_growth=terminal['result']['control'],
                     controller_start=ref(chain + 'START.json'),
                     controller_launch=ref(E + 'carrand_continuation_chain_v5_launch.json'),
                     prior_stop=ref(E + 'carrand_continuation_chain_v4/STOPPED.json'),
                     current_contract=ref(P + 'carrand_system_contract_v144.json'),
                     interruption=ref(E + 'carrand_controller_interruption_v2.json'))
cfg['execution']['phase'] = 'policy-check'
cfg['execution']['prerequisites'] = [dict(stage='verified_terminal_growth',
                                         receipt=terminal_ref,
                                         control=terminal['result']['control'])]
validate_policy(cfg)
save(P + stem + '.json', cfg)
print(dict(profile=P + stem + '.json', metadata_files=len(paths),
           controller_pid=identity['pid'], catalogue=93))
