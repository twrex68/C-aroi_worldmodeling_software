"""Freeze a no-replay v5 queue after the malformed v4 hold release.

The v4 controller rejected a literal JSON null release before Region143 step86.
All 28 v4 numerical jobs through step85 must have passed; v5 begins at86.
"""
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, save, passed
from carrand_process_identity_v2 import process_identity
from launch_carrand_scoped_worker_v5 import bound


prior = E + 'carrand_continuation_chain_v4/'
old_plan_ref = ref(P + 'carrand_continuation_plan_v4.json')
old_plan = read(old_plan_ref['path'])
stop_ref = ref(prior + 'STOPPED.json')
stop = read(stop_ref['path'])
launch = read(E + 'carrand_continuation_chain_v4_launch.json')
identity = process_identity(launch['controller_pid'])
assert not (identity.get('live', False)
            and identity['creation_filetime'] == launch['creation_filetime'])
assert not stop['passed'] and stop['completed_jobs'] == 28
assert stop['attempted_task']['region'] == 143
assert stop['attempted_task']['step'] == 86
assert "NoneType" in stop['error'] and "not subscriptable" in stop['error']
failed_release_ref = ref(prior + 'RELEASE_whole_fit_source_plan_v2.json')
assert read(failed_release_ref['path']) is None
hold_ref = ref(prior + 'HOLD_whole_fit_source_plan_v2.json')
ack_ref = ref(prior + 'ACK_whole_fit_source_plan_v2.json')
ack = read(ack_ref['path'])
assert ack['controller_pid'] == launch['controller_pid']
assert ack['hold'] == hold_ref
assert ack['next_task'] == stop['attempted_task']
assert not ack['worker_active'] and not ack['numerical_job_interrupted']
assert not (ROOT / prior / 'JOB_0029_START.json').exists()
assert not (ROOT / prior / 'JOB_0029_RESULT.json').exists()
assert not (ROOT / E / 'carrand_fit_region_143_segment_086_v2.json').exists()

first = old_plan['large_blocks'][0]
assert first['region'] == 143 and first['first_step'] == 58
assert first['total'] == 600 and 85 - first['first_step'] + 1 == 28
assert old_plan['remaining_jobs'] == 1110
for job in range(1, 29):
    result = read(prior + 'JOB_%04d_RESULT.json' % job)
    expected_step = 57 + job
    assert result['passed'] and result['task']['region'] == 143
    assert result['task']['step'] == expected_step
    assert result['task']['stem'] == first['stem_pattern'] % expected_step
last_ref = ref(prior + 'JOB_0028_RESULT.json')
last = read(last_ref['path'])
terminal, terminal_ref = passed('carrand_fit_region_143_segment_085_v2')
growth = read(terminal['result']['control']['path'])
assert last['receipt'] == terminal_ref
assert last['control'] == terminal['result']['control']
assert growth['passed'] and all(growth['checks'].values())
assert growth['completed_steps'] == 85 and growth['inherited_total_steps'] == 600
assert not growth['raw_growth_complete']
for key in ('checkpoint', 'commit', 'parent_link'):
    bound(growth[key])

blocks = [dict(row) for row in old_plan['large_blocks']]
blocks[0]['first_step'] = 86
blocks[0]['parent_stem'] = 'carrand_fit_region_143_segment_085_v2'
assert [row['region'] for row in blocks] == [143, 'northern', 12]
remaining = sum(row['total'] - row['first_step'] + 1 for row in blocks)
assert remaining == 1082
sources = {row['path']: row for row in old_plan['sources']}
for name in ('prepare_carrand_continuation_repair_v2.py',
             'run_carrand_continuation_chain_v5.py',
             'launch_carrand_continuation_chain_v5.py'):
    path = T + name
    sources[path] = ref(path)
for row in sources.values():
    bound(row)
states = list(old_plan['retained_states'])
states.append(dict(region=143, done=85, total=600, receipt=terminal_ref,
                   control=terminal['result']['control']))
plan = dict(schema='carrand-continuation-plan-v5', prior_plan=old_plan_ref,
            prior_stop=stop_ref, failed_release=failed_release_ref,
            acknowledged_hold=hold_ref, acknowledged_boundary=ack_ref,
            terminal_121=old_plan['terminal_121'],
            terminal_143_step85=dict(receipt=terminal_ref,
                                      control=terminal['result']['control']),
            prior_last_result=last_ref,
            remaining_small_regions=[], large_blocks=blocks,
            retained_states=states, sources=[sources[key] for key in sorted(sources)],
            remaining_jobs=remaining, serial=True, automatic_retry=False,
            policy=old_plan['policy'],
            scope='Metadata-only continuation after the v4 controller rejected a malformed hold release. '
                  'All28 v4 jobs through Region143 step85 passed. The new queue starts at step86 '
                  'without replaying completed erosion. Numerical workers, geography and policy are unchanged.')
save(P + 'carrand_continuation_plan_v5.json', plan)
print(dict(prior_stop=stop_ref['path'], last_receipt=terminal_ref['path'],
           next_region=143, next_step=86, remaining_jobs=remaining))
