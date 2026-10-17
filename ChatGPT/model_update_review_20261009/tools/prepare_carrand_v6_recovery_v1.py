"""Prepare a no-replay v6 queue after v5's step-97 metadata-process fault.

This is stdlib-only metadata work. The existing step-97 profile is retained and
bound; no numerical worker or profile builder runs here.
"""
import copy
import datetime

from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import process_identity


PRIOR = E + 'carrand_continuation_chain_v5/'
PLAN5 = P + 'carrand_continuation_plan_v5.json'
PLAN6 = P + 'carrand_continuation_plan_v6.json'
INCIDENT = E + 'carrand_v5_step97_profile_fault_v1.json'
PROFILE97 = P + 'carrand_northern_segment_097_v2.json'
DEPENDENCIES97 = P + 'carrand_northern_segment_097_v2_dependencies.json'


def main():
    assert not (ROOT / INCIDENT).exists() and not (ROOT / PLAN6).exists()
    launch = read(E + 'carrand_continuation_chain_v5_launch.json')
    assert launch['controller_pid'] == 65868
    assert launch['creation_filetime'] == 134366820238465270
    identity = process_identity(launch['controller_pid'])
    assert not (identity.get('present') and identity.get('live')
                and identity.get('creation_filetime') == launch['creation_filetime'])
    stop = read(PRIOR + 'STOPPED.json')
    assert not stop['passed'] and stop['completed_jobs'] == 580
    assert stop['attempted_task']['region'] == 'northern'
    assert stop['attempted_task']['step'] == 97
    assert stop['error'] == "ValueError('Profile construction failed: 3221225477')"
    assert not (ROOT / PRIOR / 'COMPLETE.json').exists()
    assert not (ROOT / PRIOR / 'JOB_0581_RESULT.json').exists()
    assert not (ROOT / E / 'carrand_northern_segment_097_v2.json').exists()
    assert not (ROOT / E / 'carrand_northern_segment_097_v2.work').exists()
    stdout = (ROOT / E / 'carrand_continuation_chain_v5_stdout.log').read_text(
        encoding='utf-8', errors='replace')
    stderr = (ROOT / E / 'carrand_continuation_chain_v5_stderr.log').read_text(
        encoding='utf-8', errors='replace')
    assert stdout.rstrip().endswith(E + 'carrand_northern_segment_097_v2.json')
    assert 'Windows fatal exception: access violation' in stderr
    assert 'Garbage-collecting' in stderr

    for number in range(1, 581):
        result = read(PRIOR + f'JOB_{number:04d}_RESULT.json')
        assert result['passed']
        expected_region = 143 if number <= 515 else 'northern'
        expected_step = number + 85 if number <= 515 else number - 484
        assert result['task']['region'] == expected_region
        assert result['task']['step'] == expected_step
    final = read(PRIOR + 'JOB_0580_RESULT.json')
    terminal96, terminal96_ref = passed('carrand_northern_segment_096_v2')
    assert final['receipt'] == terminal96_ref
    assert final['control'] == terminal96['result']['control']
    control96 = read(final['control']['path'])
    assert control96['passed'] and all(control96['checks'].values())
    assert control96['completed_steps'] == 96 and control96['remaining_steps'] == 204
    for name in ('checkpoint', 'commit', 'parent_link'):
        assert ref(control96[name]['path']) == control96[name]

    cfg = read(PROFILE97)
    deps = read(DEPENDENCIES97)
    assert cfg['target_step'] == 97
    assert cfg['worker_module'] == 'grow_carrand_northern_segment_v1'
    assert cfg['inputs']['previous_growth'] == final['control']
    assert cfg['inputs']['provenance_dependencies'] == ref(DEPENDENCIES97)
    assert ref(cfg['worker_source']['path']) == cfg['worker_source']
    assert ref(cfg['execution']['policy']['path']) == cfg['execution']['policy']
    for item in cfg['inputs'].values():
        if isinstance(item, dict) and 'path' in item and 'sha256' in item:
            assert ref(item['path']) == item
    for item in deps['sources']:
        assert ref(item['path']) == item
    assert len(deps['sources']) == 111
    catalogue = read(E + 'carrand_data_preservation_v99.json')
    assert catalogue['passed'] and not catalogue['failures']
    assert catalogue['previous_catalogue'] == ref(E + 'carrand_data_preservation_v98.json')

    save(INCIDENT, dict(schema='carrand-v5-step97-profile-fault-v1',
        written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        prior_controller=identity, launch=ref(E + 'carrand_continuation_chain_v5_launch.json'),
        stop=ref(PRIOR + 'STOPPED.json'), start97=ref(PRIOR + 'JOB_0581_START.json'),
        last_passing_result=ref(PRIOR + 'JOB_0580_RESULT.json'),
        profile97=ref(PROFILE97), dependencies97=ref(DEPENDENCIES97),
        stdout=ref(E + 'carrand_continuation_chain_v5_stdout.log'),
        stderr=ref(E + 'carrand_continuation_chain_v5_stderr.log'),
        preservation=ref(E + 'carrand_data_preservation_v99.json'),
        completed_jobs_verified=580, step97_result_exists=False,
        step97_numerical_worker_started=False, automatic_retry=False,
        observed_failure='Profile builder exited with 0xC0000005 during Python garbage collection after publishing its metadata.',
        root_cause_established=False,
        recovery='Use the exact preserved step-97 profile once in a new serial v6 controller; do not rebuild it or replay the 580 passed jobs.'))

    old = read(PLAN5)
    plan = copy.deepcopy(old)
    for key in ('failed_release', 'acknowledged_hold', 'acknowledged_boundary',
                'terminal_143_step85'):
        plan.pop(key, None)
    terminal143, terminal143_ref = passed('carrand_fit_region_143_segment_600_v2')
    plan.update(schema='carrand-continuation-plan-v6', prior_plan=ref(PLAN5),
        prior_stop=ref(PRIOR + 'STOPPED.json'),
        prior_last_result=ref(PRIOR + 'JOB_0580_RESULT.json'),
        incident=ref(INCIDENT), preservation=ref(E + 'carrand_data_preservation_v99.json'),
        terminal_143=dict(receipt=terminal143_ref,
                          control=terminal143['result']['control']),
        terminal_northern_step96=dict(receipt=terminal96_ref,
                                      control=terminal96['result']['control']),
        prebuilt_step97_profile=ref(PROFILE97),
        prebuilt_step97_dependencies=ref(DEPENDENCIES97),
        remaining_small_regions=[], remaining_jobs=502,
        large_blocks=[dict(region='northern', parent_stem='carrand_northern_segment_096_v2',
                           first_step=97, total=300,
                           builder='prepare_carrand_northern_segment_v2.py',
                           stem_pattern='carrand_northern_segment_%03d_v2'),
                      dict(region=12, parent_stem='carrand_fit_region_012_segment_002_v1',
                           first_step=3, total=300,
                           builder='prepare_carrand_region012_segment_v2.py',
                           stem_pattern='carrand_fit_region_012_segment_%03d_v2')],
        scope='No replay: 580 v5 jobs retained and preservation99 passed. Reuse complete unpublished step97 profile after source-only verification, then continue northern97–300 and Region12 steps3–300 serially. Numerical recipes and limits unchanged; native returns, whole fitting and hydrology remain pending.')
    plan['retained_states'] = [row for row in old['retained_states']
                               if row['region'] not in (143, 'northern')]
    plan['retained_states'].extend((
        dict(region=143, done=600, total=600, receipt=terminal143_ref,
             control=terminal143['result']['control']),
        dict(region='northern', done=96, total=300, receipt=terminal96_ref,
             control=terminal96['result']['control'])))
    sources = {row['path']: row for row in old['sources']}
    for path in (T + 'prepare_carrand_v6_recovery_v1.py',
                 T + 'run_carrand_continuation_chain_v6.py',
                 T + 'launch_carrand_continuation_chain_v6.py',
                 T + 'release_carrand_continuation_v6.py',
                 INCIDENT, E + 'carrand_data_preservation_v99.json',
                 PROFILE97, DEPENDENCIES97):
        sources[path] = ref(path)
    plan['sources'] = [sources[key] for key in sorted(sources)]
    assert plan['remaining_jobs'] == (300 - 96) + (300 - 2)
    save(PLAN6, plan)
    print(dict(incident=ref(INCIDENT), plan=ref(PLAN6),
               completed_jobs_verified=580, remaining_jobs=502,
               reused_unpublished_profile=True, numerical_jobs_launched=False))


if __name__ == '__main__':
    main()
