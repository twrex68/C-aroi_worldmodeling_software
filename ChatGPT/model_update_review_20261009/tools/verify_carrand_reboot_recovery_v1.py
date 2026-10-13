"""Check the saved growth states and exact damaged setup boundary after reboot."""
import ast
import json
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from world_model.checkpoint import CheckpointStore


def worker(report, profile):
    cfg = load_json(profile)
    for value in cfg['inputs'].values():
        bound(value)
    plan = load_json(bound(cfg['inputs']['plan']))
    catalogue = load_json(bound(cfg['inputs']['preservation']))
    incident = load_json(bound(cfg['inputs']['interruption']))
    assert catalogue['passed'] and not catalogue['failures']
    for value in [*catalogue['assets'], *catalogue['original_inputs']]:
        bound(value)
    for value in plan['sources']:
        path = bound(value)
        if path.suffix == '.py':
            ast.parse(path.read_text(encoding='utf-8-sig'))
    for value in incident['zero_filled_files']:
        raw = bound(value['identity']).read_bytes()
        assert len(raw) == value['identity']['bytes'] and raw and not any(raw)
    empty_work = ROOT / incident['unpublished_work_directory']
    assert empty_work.is_dir() and not list(empty_work.iterdir())
    assert incident['live_carrand_python_processes'] == 0
    rows = []
    for item in plan['retained_states']:
        receipt = load_json(bound(item['receipt']))
        control = load_json(bound(item['control']))
        assert receipt['passed'] and not receipt['changed'] and receipt['accounting']['active_processes'] == 0
        assert receipt['result']['control'] == item['control'] and control['passed'] and all(control['checks'].values())
        prefix = 'final_' if control.get('raw_growth_complete') else ''
        cp = bound(control[prefix + 'commit'])
        blob = bound(control[prefix + 'checkpoint'])
        journal = CheckpointStore(cp.parent, control['journal_signature'], max_blob_bytes=126 * 1048576, max_entries=256)
        commits = journal.recover()
        last = commits[-1]
        assert cp.parent / last['blob']['path'] == blob and last['state']['done'] == item['done']
        with np.load(blob, allow_pickle=False) as payload:
            state = payload['z64']
            done = int(payload['done'])
            sig = str(payload['sig'])
            history = payload['hist']
            records = json.loads(str(payload['records']))
            stopped = int(payload['stopped'])
        assert state.dtype == np.float64 and np.isfinite(state).all()
        assert done == item['done'] == control['completed_steps']
        assert sig == control['journal_signature'] and len(history) == len(records) == done and stopped == -1
        rows.append(dict(region=item['region'], done=done, total=item['total'], checkpoint=control[prefix + 'checkpoint'],
                         commit=control[prefix + 'commit'], journal_entries=len(commits), passed=True))
    # Compare the new small-job constructor to the original implementation. The
    # only permitted differences are fresh path/version and metadata publication.
    old = (ROOT / 'ChatGPT/model_update_review_20261009/tools/prepare_carrand_small_growth_v2.py').read_text(encoding='utf-8-sig')
    new = (ROOT / 'ChatGPT/model_update_review_20261009/tools/prepare_carrand_small_growth_v3.py').read_text(encoding='utf-8-sig')
    expected = old.replace('from launch_carrand_scoped_worker_v5 import validate_policy',
                           'from launch_carrand_scoped_worker_v5 import validate_policy\nfrom carrand_durable_metadata_v1 import save')
    expected = expected.replace("'prepare_carrand_small_growth_v2.py'):",
                                "'prepare_carrand_small_growth_v2.py','prepare_carrand_small_growth_v3.py','carrand_durable_metadata_v1.py'):")
    expected = expected.replace("full_c%03d_v2'", "full_c%03d_v3'")
    assert new == expected
    checks = dict(all_saved_assets_exact=True, source_closure_exact=True, nine_complete_resume_states=len(rows) == 9,
                  all_five_finished_small_regions_excluded=set(plan['remaining_small_regions']).isdisjoint({66,7,5,16,38}),
                  next_small_region_42=plan['remaining_small_regions'][0] == 42,
                  exact_remaining_work=len(plan['remaining_small_regions']) == 58 and plan['remaining_jobs'] == 1675,
                  damaged_setup_retained_and_unpublished=True, small_numerical_recipe_unchanged=True)
    destination = report.parent / 'CARRAND_REBOOT_RECOVERY_PREFLIGHT_v1.json'
    write_new_json(destination, dict(passed=all(checks.values()), checks=checks, inputs=cfg['inputs'], states=rows,
        asset_count=len(catalogue['assets']), original_inputs=len(catalogue['original_inputs']), ready_to_continue=all(checks.values()),
        scope='Revalidate every catalogued asset, exact source closure and all nine published growth states after the observed reboot. Region42 has no saved computation: its zero-filled setup and empty work folder remain untouched. Fresh generation retains identical numerical recipe. Host stability and whole-machine durability are not established.'))
    write_new_json(report, dict(passed=all(checks.values()), control=dict(path=destination.relative_to(ROOT).as_posix(), **file_identity(destination))))
