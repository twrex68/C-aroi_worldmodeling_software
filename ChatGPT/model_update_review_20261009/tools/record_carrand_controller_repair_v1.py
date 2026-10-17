"""Record the passed Region121 terminal and preserved v4 restart gate."""
import copy
import os
import re

from prepare_carrand_region143_context_v3 import ROOT, P, E, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import process_identity


chain = E + 'carrand_continuation_chain_v4/'
launch = read(E + 'carrand_continuation_chain_v4_launch.json')
state = process_identity(launch['controller_pid'])
assert state['live'] and state['creation_filetime'] == launch['creation_filetime']
assert not (ROOT / chain / 'RUN_RELEASE.json').exists()
assert not list((ROOT / chain).glob('JOB_*'))
stop = read(E + 'carrand_continuation_chain_v3/STOPPED.json')
assert stop['error'] == "KeyError('final_checkpoint')" and stop['completed_jobs'] == 455
terminal, terminal_ref = passed('carrand_fit_region_121_segment_600_v1')
growth = read(terminal['result']['control']['path'])
assert growth['raw_growth_complete'] and growth['completed_steps'] == 600
assert growth['passed'] and all(growth['checks'].values())
preservation, preservation_ref = passed('carrand_controller_repair_preservation_v1')
catalogue = read(preservation['result']['control']['path'])
assert catalogue['passed'] and not catalogue['failures']
assert catalogue['summary']['prior_assets_checked'] == 11853
assert catalogue['summary']['asset_count'] >= 11853
plan_ref = ref(P + 'carrand_continuation_plan_v4.json')
plan = read(plan_ref['path'])
assert plan['prior_stop'] == ref(E + 'carrand_continuation_chain_v3/STOPPED.json')
assert plan['terminal_121'] == dict(receipt=terminal_ref,
                                    control=terminal['result']['control'])
assert plan['remaining_jobs'] == 1110
for name in ('START.json',):
    assert read(chain + name)['plan'] == plan_ref

old_path = P + 'carrand_system_contract_v143.json'
new_path = P + 'carrand_system_contract_v144.json'
assert not (ROOT / new_path).exists()
assert not (ROOT / E / 'carrand_data_preservation_v92.json').exists()
old = read(old_path)
new = copy.deepcopy(old)
new['supersedes'] = ref(old_path)
new['status'] = ('Region121 completed all600 original erosion steps; every numerical check passed. '
                 'The v3 controller stopped afterward on a terminal metadata-key mismatch. '
                 'Its retained step600 checkpoint is bound to a v4 continuation at Region143 step58. '
                 'The replacement controller is waiting at its initial gate. Three principal '
                 'schedules, all four terminal native returns, whole fitting, joins and hydrology remain.')
new['controller_repair_v144'] = dict(
    prior_stop=plan['prior_stop'], terminal_121=plan['terminal_121'],
    plan=plan_ref, launch=ref(E + 'carrand_continuation_chain_v4_launch.json'),
    start=ref(chain + 'START.json'), preservation=ref(E + 'carrand_data_preservation_v92.json')
    if (ROOT / E / 'carrand_data_preservation_v92.json').exists() else preservation['result']['control'],
    preservation_receipt=preservation_ref,
    controller_identity=state, initial_release_required=True,
    no_completed_step_replayed=True, terrain_complete=False, hydrology_complete=False)
new['next_work'][0] = ('After local preservation and release of the v4 initial gate, continue unchanged '
                       'Region143 at step58, then northern4 and Region12. Run four terminal native returns '
                       'and independent proofs from the completed v4 queue, assemble all126 original owners, '
                       'then qualify and execute the whole fitting and downstream terrain/hydrology.')
new['next_work'][-1] = (f"Catalogue92 verifies {catalogue['summary']['asset_count']} assets, including "
                        'all11853 catalogue91 assets and the exact Region121 step600 checkpoint. '
                        'The v3 KeyError and all stopped/restart records are retained. Policyv4 unchanged.')

status = ('**Current Saral integration:** [Contract v144]'
          '(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/'
          'ChatGPT/world_model/profiles/carrand_system_contract_v144.json>) binds passed '
          'Region121 step600 and catalogue92. Controller v3 stopped afterward on a metadata-key '
          'mismatch; v4 is at its initial gate before Region143 step58. Terminal native returns, '
          'whole fitting, joins and hydrology remain unfinished.')
docs = {}
for name in ('README.md', 'HANDOFF_CARRAND_PILOT.md',
             'CARRAND_INPUT_CONTRACT.md', 'CARRAND_RELIEF_METHOD.md'):
    path = ROOT / 'ChatGPT/world_model' / name
    data = path.read_text(encoding='utf-8')
    data, count = re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',
                          lambda _: status, data)
    assert count == 1, name
    data = data.replace('[integrity catalogue v91]', '[integrity catalogue v92]')
    data = data.replace('/carrand_data_preservation_v91.json>) govern continuation',
                        '/carrand_data_preservation_v92.json>) govern continuation')
    if name == 'HANDOFF_CARRAND_PILOT.md':
        runtime = ('**Runtime follow-up:** Contract144/SI-327. Region121 completed600/600 '
                   'with a passed numerical receipt. Controller v3 stopped afterward on the '
                   'predicted terminal-key mismatch. Catalogue92 passes. Replacement '
                   f"controller{state['pid']} is held at its initial gate before Region143 step58; "
                   'local commit and exact release remain pending. Whole fitting and hydrology remain.')
        data, count = re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',
                              lambda _: runtime, data)
        assert count == 1
        issue = ('**Controller terminal-record issue (SI-327, current):** The predicted v3 '
                 "`KeyError('final_checkpoint')` occurred after Region121 step600 passed every "
                 'numerical check. V4 is launched behind its initial gate with a new plan '
                 'starting Region143 step58; no completed step was replayed. Catalogue92 '
                 'passes. Commit and release still require final review. The v2 terminal '
                 'return preparer/runbook target eventual v4 completion; their numerical '
                 'paths remain unexecuted.')
        data, count = re.subn(r'(?m)^\*\*Controller terminal-record issue \(SI-327, current\):\*\*[^\r\n]*',
                              lambda _: issue, data)
        assert count == 1
    docs[path] = data.encode('utf-8')

flat = E + 'carrand_data_preservation_v92.json'
with (ROOT / flat).open('xb') as stream:
    stream.write((ROOT / preservation['result']['control']['path']).read_bytes())
    stream.flush()
    os.fsync(stream.fileno())
new['controller_repair_v144']['preservation'] = ref(flat)
save(new_path, new)
for path, data in docs.items():
    path.write_bytes(data)
note = ("\n\n**Observed SI-327 closure:** The predicted `KeyError('final_checkpoint')` "
        'occurred after a passed Region121 step600 numerical receipt; the v3 controller '
        'exited without starting Region143. Versioned v4 plan and launcher passed their '
        'initial admission and remain behind `RUN_RELEASE.json`. The streaming integrity '
        f"audit passed with {catalogue['summary']['asset_count']} assets and "
        f"{catalogue['summary']['prior_assets_checked']} prior assets verified. "
        'No terminal native return, whole fit, join or hydrology result is claimed.\n')
with (ROOT / 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as stream:
    stream.write(note.encode('utf-8'))
with (ROOT / 'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as stream:
    stream.write(("\n\n## Controller v3 terminal metadata repair\n\n"
                  'Region121 step600 passed numerically. V3 stopped afterward on the '
                  "predicted `KeyError('final_checkpoint')`. V4 initial gate is held "
                  'before Region143 step58; catalogue92 and Contract144 record the state. '
                  'No completed numerical step is replayed.\n').encode('utf-8'))
print(dict(contract=144, assets=catalogue['summary']['asset_count'],
           prior_assets=catalogue['summary']['prior_assets_checked'],
           next_region=143, next_step=58))
