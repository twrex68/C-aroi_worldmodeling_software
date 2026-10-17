"""Prepare a no-replay v7 queue after the v6 host reboot.

This reads retained metadata and source hashes only. The interrupted step102
v2 work directory is preserved; v7 uses a fresh v3 directory for that step.
"""
import copy
import datetime

from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import process_identity


PRIOR = E + 'carrand_continuation_chain_v6/'
PLAN6 = P + 'carrand_continuation_plan_v6.json'
PLAN7 = P + 'carrand_continuation_plan_v7.json'
INCIDENT = E + 'carrand_v6_step102_reboot_v1.json'
OBSERVATION = E + 'carrand_v6_reboot_event_v1.json'
PARTIAL = E + 'carrand_northern_segment_102_v2.work/'
PROFILE102 = P + 'carrand_northern_segment_102_v2.json'
DEPENDENCIES102 = P + 'carrand_northern_segment_102_v2_dependencies.json'


def main():
    assert not (ROOT / INCIDENT).exists() and not (ROOT / PLAN7).exists()
    launch = read(E + 'carrand_continuation_chain_v6_launch.json')
    assert launch['controller_pid'] == 64248
    assert launch['creation_filetime'] == 134367016648115357
    identity = process_identity(launch['controller_pid'])
    assert not (identity.get('present') and identity.get('live')
                and identity.get('creation_filetime') == launch['creation_filetime'])
    assert not (ROOT / PRIOR / 'STOPPED.json').exists()
    assert not (ROOT / PRIOR / 'COMPLETE.json').exists()
    assert not (ROOT / PRIOR / 'JOB_0006_RESULT.json').exists()
    assert not (ROOT / E / 'carrand_northern_segment_102_v2.json').exists()
    assert not (ROOT / PARTIAL / 'northern.journal/commit-000002.json').exists()
    assert not (ROOT / E / 'carrand_northern_segment_102_v3.json').exists()
    assert not (ROOT / E / 'carrand_northern_segment_102_v3.work').exists()
    assert not (ROOT / P / 'carrand_northern_segment_102_v3.json').exists()
    observation = read(OBSERVATION)
    assert observation['schema'] == 'carrand-v6-host-reboot-observation-v1'
    assert observation['prior_controller_pid'] == 64248
    assert observation['python_process_count'] == 0
    assert {41, 6008} <= {event['id'] for event in observation['system_events']}

    for number in range(1, 6):
        result = read(PRIOR + f'JOB_{number:04d}_RESULT.json')
        assert result['passed'] and result['task']['region'] == 'northern'
        assert result['task']['step'] == number + 96
    final = read(PRIOR + 'JOB_0005_RESULT.json')
    start102 = read(PRIOR + 'JOB_0006_START.json')
    assert start102['task']['region'] == 'northern'
    assert start102['task']['step'] == 102
    assert start102['task']['stem'] == 'carrand_northern_segment_102_v2'
    terminal101, terminal101_ref = passed('carrand_northern_segment_101_v2')
    assert final['receipt'] == terminal101_ref
    assert final['control'] == terminal101['result']['control']
    control101 = read(final['control']['path'])
    assert control101['passed'] and all(control101['checks'].values())
    assert control101['completed_steps'] == 101 and control101['remaining_steps'] == 199
    for name in ('checkpoint', 'commit', 'parent_link'):
        assert ref(control101[name]['path']) == control101[name]

    cfg = read(PROFILE102)
    assert cfg['target_step'] == 102
    assert cfg['inputs']['previous_growth'] == final['control']
    assert cfg['inputs']['provenance_dependencies'] == ref(DEPENDENCIES102)
    deps = read(DEPENDENCIES102)
    for source in deps['sources']:
        assert ref(source['path']) == source
    parent = read(PARTIAL + 'CARRAND_SEGMENT_PARENT_v1.json')
    preflight = read(PARTIAL + 'CARRAND_SEGMENT_PREFLIGHT_v1.json')
    seed = read(PARTIAL + 'northern.journal/commit-000001.json')
    assert parent['passed'] and parent['global_step'] == 101
    assert parent['parent_commit'] == control101['commit']
    assert parent['parent_blob'] == control101['checkpoint']
    assert ref(parent['seed_commit']['path']) == parent['seed_commit']
    assert ref(parent['seed_blob']['path']) == parent['seed_blob']
    assert seed['state']['done'] == 101 and seed['previous'] is None
    assert seed['blob']['sha256'] == parent['seed_blob']['sha256']
    assert seed['blob']['bytes'] == parent['seed_blob']['bytes']
    assert preflight['passed'] and preflight['target_step'] == 102
    assert preflight['previous_growth'] == final['control']
    catalogue = read(E + 'carrand_data_preservation_v100.json')
    assert catalogue['passed'] and not catalogue['failures']
    assert catalogue['previous_catalogue'] == ref(E + 'carrand_data_preservation_v99.json')
    assert any(row['path'] == parent['seed_blob']['path'] for row in catalogue['assets'])

    save(INCIDENT, dict(schema='carrand-v6-step102-reboot-v1',
        written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        old_controller=identity,
        launch=ref(E + 'carrand_continuation_chain_v6_launch.json'),
        start=ref(PRIOR + 'START.json'), release=ref(PRIOR + 'RUN_RELEASE.json'),
        last_passing_result=ref(PRIOR + 'JOB_0005_RESULT.json'),
        interrupted_start=ref(PRIOR + 'JOB_0006_START.json'),
        profile102=ref(PROFILE102), dependencies102=ref(DEPENDENCIES102),
        partial_parent_link=ref(PARTIAL + 'CARRAND_SEGMENT_PARENT_v1.json'),
        partial_preflight=ref(PARTIAL + 'CARRAND_SEGMENT_PREFLIGHT_v1.json'),
        partial_seed_commit=ref(PARTIAL + 'northern.journal/commit-000001.json'),
        partial_seed_blob=parent['seed_blob'],
        reboot_observation=ref(OBSERVATION),
        preservation=ref(E + 'carrand_data_preservation_v100.json'),
        completed_jobs_verified=5, completed_northern_steps=101,
        step102_completed_checkpoint_exists=False,
        step102_receipt_exists=False, automatic_retry=False,
        cause='Host reboot observed; exact power or kernel cause unproven.',
        recovery='Retain interrupted step102 v2 metadata and seed journal. Run the same numerical recipe in a fresh v3 step102 target from exact step101 state, then resume v2 names from step103. No completed numerical step is replayed.'))

    old = read(PLAN6)
    plan = copy.deepcopy(old)
    for key in ('prior_stop', 'prebuilt_step97_profile',
                'prebuilt_step97_dependencies', 'terminal_northern_step96'):
        plan.pop(key, None)
    plan.update(schema='carrand-continuation-plan-v7', prior_plan=ref(PLAN6),
        prior_launch=ref(E + 'carrand_continuation_chain_v6_launch.json'),
        prior_start=ref(PRIOR + 'START.json'),
        prior_release=ref(PRIOR + 'RUN_RELEASE.json'),
        prior_last_result=ref(PRIOR + 'JOB_0005_RESULT.json'),
        interrupted_start=ref(PRIOR + 'JOB_0006_START.json'),
        interrupted_profile=ref(PROFILE102),
        interrupted_dependencies=ref(DEPENDENCIES102),
        incident=ref(INCIDENT), reboot_observation=ref(OBSERVATION),
        preservation=ref(E + 'carrand_data_preservation_v100.json'),
        terminal_northern_step101=dict(receipt=terminal101_ref,
                                       control=terminal101['result']['control']),
        remaining_small_regions=[], remaining_jobs=497,
        large_blocks=[dict(region='northern',
                           parent_stem='carrand_northern_segment_101_v2',
                           first_step=102, last_step=102, total=300,
                           builder='prepare_carrand_northern_segment_v3.py',
                           stem_pattern='carrand_northern_segment_%03d_v3'),
                      dict(region='northern',
                           parent_stem='carrand_northern_segment_102_v3',
                           first_step=103, total=300,
                           builder='prepare_carrand_northern_segment_v2.py',
                           stem_pattern='carrand_northern_segment_%03d_v2'),
                      dict(region=12,
                           parent_stem='carrand_fit_region_012_segment_002_v1',
                           first_step=3, total=300,
                           builder='prepare_carrand_region012_segment_v2.py',
                           stem_pattern='carrand_fit_region_012_segment_%03d_v2')],
        scope='No replay after unexpected v6 host reboot: five passed v6 jobs through northern101 and preservation100 retained. Interrupted step102 v2 seed-only work remains untouched. Fresh v3 step102 then northern v2 steps103–300 and Region12 steps3–300 use unchanged numerical worker and serial limits. Native returns, whole fits and hydrology remain pending.')
    plan['retained_states'] = [row for row in old['retained_states']
                               if row['region'] != 'northern']
    plan['retained_states'].append(dict(region='northern', done=101,
        total=300, receipt=terminal101_ref,
        control=terminal101['result']['control']))
    sources = {row['path']: row for row in old['sources']}
    for path in (T + 'audit_carrand_preservation_v28.ps1',
                 T + 'prepare_carrand_v7_recovery_v1.py',
                 T + 'prepare_carrand_northern_segment_v3.py',
                 T + 'run_carrand_continuation_chain_v7.py',
                 T + 'launch_carrand_continuation_chain_v7.py',
                 T + 'release_carrand_continuation_v7.py',
                 INCIDENT, OBSERVATION,
                 E + 'carrand_data_preservation_v100.json',
                 PROFILE102, DEPENDENCIES102,
                 PARTIAL + 'CARRAND_SEGMENT_PARENT_v1.json',
                 PARTIAL + 'CARRAND_SEGMENT_PREFLIGHT_v1.json',
                 PARTIAL + 'northern.journal/commit-000001.json'):
        sources[path] = ref(path)
    plan['sources'] = [sources[key] for key in sorted(sources)]
    assert plan['remaining_jobs'] == 1 + (300 - 102) + (300 - 2)
    save(PLAN7, plan)
    print(dict(incident=ref(INCIDENT), plan=ref(PLAN7),
               completed_jobs_verified=5, remaining_jobs=497,
               fresh_step102_stem='carrand_northern_segment_102_v3',
               numerical_jobs_launched=False))


if __name__ == '__main__':
    main()
