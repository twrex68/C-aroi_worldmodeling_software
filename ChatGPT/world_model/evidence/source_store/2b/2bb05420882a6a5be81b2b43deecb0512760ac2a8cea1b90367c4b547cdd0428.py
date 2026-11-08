"""Bind bounded retained-array integrity audit at the held raw-context boundary."""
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
hold_ref = ref(chain + 'HOLD_whole_fit_plan_v3.json')
ack_ref = ref(chain + 'ACK_whole_fit_plan_v3.json')
ack = read(ack_ref['path'])
assert ack['hold'] == hold_ref and ack['controller_pid'] == identity['pid']
assert not ack['worker_active'] and not ack['numerical_job_interrupted']
assert ack['next_task']['region'] == 143 and ack['next_task']['step'] == 148
assert not (ROOT / chain / 'RELEASE_whole_fit_plan_v3.json').exists()
assert not (ROOT / E / 'carrand_data_preservation_v98.json').exists()
terminal, terminal_ref = passed('carrand_fit_region_143_segment_147_v2')
growth = read(terminal['result']['control']['path'])
assert growth['passed'] and not growth['raw_growth_complete']
assert growth['completed_steps'] == 147
overlap, overlap_ref = passed('carrand_unowned_raw_context_candidate_v1')
verification, verification_ref = passed('carrand_unowned_raw_context_verified_v1')
assert read(verification['result']['control']['path'])['inputs']['candidate'] == overlap['result']['control']
fit_plan_ref = ref(E + 'carrand_whole_fit_source_plan_v3.json')
fit_plan = read(fit_plan_ref['path'])
assert fit_plan['passed'] and fit_plan['metadata_only']
assert fit_plan['postfit_context']['unowned_raw_context_cells_verified'] == 5280702
assert not fit_plan['raw_assembly_admissible'] and not fit_plan['numerical_execution_admissible']

raw = subprocess.run(['git', 'ls-files', '--others', '--exclude-standard', '-z'],
                     cwd=ROOT, check=True, capture_output=True).stdout
paths = {p.decode('utf-8') for p in raw.split(b'\0') if p}
paths = {p for p in paths if p.startswith((T, P, E))
         and not p.endswith(('_stdout.log', '_stderr.log'))}
paths.update('ChatGPT/world_model/' + name for name in (
    'README.md', 'HANDOFF_CARRAND_PILOT.md', 'CARRAND_INPUT_CONTRACT.md',
    'CARRAND_RELIEF_METHOD.md', 'RUN_CONTROL.md',
    'SARAL_INTEGRATION_AUDIT_2026-10-11.md'))
forensic = read(E + 'carrand_controller_interruption_v2.json')
paths.update(row['identity']['path'] for row in forensic['zero_filled_files'])
stem = 'carrand_whole_fit_plan_v3_preservation_v1'
inventory = E + stem + '_inventory.json'
save(inventory, dict(schema='carrand-whole-fit-plan-v3-preservation-inventory-v1',
    written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    files=[ref(path) for path in sorted(paths)], count=len(paths),
    controller_observation=identity, boundary_ack=ack_ref,
    scope='Producer-bound saved assets and source metadata at the v5 step148 idle boundary.'))
cfg = read(P + 'carrand_bounded_preservation_v35.json')
deps = read(cfg['inputs']['provenance_dependencies']['path'])
sources = {row['path']: row for row in deps['sources']}
for name in ('audit_carrand_preservation_bounded_v3',
             'prepare_carrand_whole_fit_plan_v3_preservation_v1',
             'plan_carrand_whole_fit_v3',
             'plan_carrand_whole_fit_v2',
             'release_carrand_whole_fit_plan_v3', 'carrand_process_identity_v2'):
    sources[T + name + '.py'] = ref(T + name + '.py')
deps['sources'] = [sources[key] for key in sorted(sources)]
save(P + stem + '_dependencies.json', deps)
cfg['worker_module'] = 'audit_carrand_preservation_bounded_v3'
cfg['worker_source'] = ref(T + cfg['worker_module'] + '.py')
cfg['catalogue_version'] = 98
cfg['inputs'] = dict(runtime_probe=cfg['inputs']['runtime_probe'],
    provenance_dependencies=ref(P + stem + '_dependencies.json'),
    preservation=ref(E + 'carrand_data_preservation_v97.json'),
    metadata_inventory=ref(inventory),
    terminal_growth=terminal['result']['control'],
    controller_start=ref(chain + 'START.json'),
    controller_launch=ref(E + 'carrand_continuation_chain_v5_launch.json'),
    boundary_hold=hold_ref, boundary_ack=ack_ref,
    source_gap_receipt=overlap_ref, verification_receipt=verification_ref,
    whole_fit_plan=fit_plan_ref,
    current_contract=ref(P + 'carrand_system_contract_v144.json'),
    interruption=ref(E + 'carrand_controller_interruption_v2.json'))
cfg['execution']['phase'] = 'policy-check'
cfg['execution']['prerequisites'] = [
    dict(stage='verified_growth_step147', receipt=terminal_ref,
         control=terminal['result']['control']),
    dict(stage='independent_unowned_raw_context', receipt=verification_ref,
         control=verification['result']['control'])]
validate_policy(cfg)
save(P + stem + '.json', cfg)
print(dict(profile=P + stem + '.json', metadata_files=len(paths),
           controller_pid=identity['pid'], catalogue=98))



