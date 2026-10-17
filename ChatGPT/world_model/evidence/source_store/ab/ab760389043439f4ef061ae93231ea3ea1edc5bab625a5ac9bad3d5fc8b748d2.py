"""Freeze a no-retry v4 queue after v3 stops on terminal metadata.

The Region121 step600 numerical receipt must have passed. V4 begins at the
already planned Region143 step58, so no completed erosion job is rerun.
"""
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, save, passed
from carrand_process_identity_v2 import process_identity
from launch_carrand_scoped_worker_v5 import bound


prior = E + 'carrand_continuation_chain_v3/'
old_plan = read(P + 'carrand_continuation_plan_v3.json')
stopped_ref = ref(prior + 'STOPPED.json')
stopped = read(stopped_ref['path'])
launch = read(E + 'carrand_continuation_chain_v3_launch.json')
identity = process_identity(launch['controller_pid'])
assert not (identity.get('live', False)
            and identity['creation_filetime'] == launch['creation_filetime'])
assert not stopped['passed'] and stopped['completed_jobs'] == 455
assert stopped['attempted_task']['region'] == 121
assert stopped['attempted_task']['step'] == 600
assert "final_checkpoint" in stopped['error']
first = old_plan['large_blocks'][0]
assert first['region'] == 121 and first['first_step'] == 145
assert first['total'] == 600 and stopped['completed_jobs'] == 600 - 145
terminal, terminal_ref = passed('carrand_fit_region_121_segment_600_v1')
growth = read(terminal['result']['control']['path'])
assert growth['passed'] and all(growth['checks'].values())
assert growth['raw_growth_complete'] and growth['completed_steps'] == 600
assert 'final_checkpoint' not in growth and 'final_commit' not in growth
for key in ('checkpoint', 'commit', 'parent_link'):
    bound(growth[key])
assert not (ROOT / prior / 'JOB_0456_RESULT.json').exists()
assert not (ROOT / E / 'carrand_fit_region_143_segment_058_v2.json').exists()

blocks = old_plan['large_blocks'][1:]
assert [b['region'] for b in blocks] == [143, 'northern', 12]
assert [(b['first_step'], b['total']) for b in blocks] == [(58, 600), (32, 300), (3, 300)]
sources = {r['path']: r for r in old_plan['sources']}
for name in ('prepare_carrand_continuation_repair_v1.py',
             'run_carrand_continuation_chain_v4.py',
             'launch_carrand_continuation_chain_v4.py'):
    path = T + name
    sources[path] = ref(path)
for row in sources.values():
    bound(row)
states = [r for r in old_plan['retained_states'] if r['region'] != 121]
states.append(dict(region=121, done=600, total=600, receipt=terminal_ref,
                   control=terminal['result']['control']))
remaining = sum(b['total'] - b['first_step'] + 1 for b in blocks)
assert remaining == 1110
plan = dict(schema='carrand-continuation-plan-v4', prior_plan=ref(P + 'carrand_continuation_plan_v3.json'),
            prior_stop=stopped_ref,
            terminal_121=dict(receipt=terminal_ref, control=terminal['result']['control']),
            remaining_small_regions=[], large_blocks=blocks,
            retained_states=states, sources=[sources[k] for k in sorted(sources)],
            remaining_jobs=remaining, serial=True, automatic_retry=False,
            policy=old_plan['policy'],
            scope='Versioned controller repair after a terminal metadata-field mismatch. '
                  'Region121 step600 was numerically successful and is retained; the new queue '
                  'starts at Region143 step58 without replaying any completed growth step. '
                  'Final native returns, whole fitting and downstream terrain remain pending.')
save(P + 'carrand_continuation_plan_v4.json', plan)
print(dict(prior_stop=stopped_ref['path'], terminal_121=terminal_ref['path'],
           next_region=143, next_step=58, remaining_jobs=remaining))
