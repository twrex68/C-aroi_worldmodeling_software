"""Verify the current milestone inside the owned bounded metadata runtime."""
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from run_carrand_small_growth_chain_v1 import parent_hold
import diagnose_carrand_metadata_runtime_v1 as diagnostic


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def worker(report,profile):
    cfg=load_json(profile)
    prior=load_json(bound(cfg['inputs']['prior_diagnostic']))
    receipt=load_json(bound(cfg['inputs']['prior_diagnostic_receipt']))
    assert prior['passed'] and all(prior['checks'].values())
    assert receipt['passed'] and receipt['accounting']['active_processes']==0 and not receipt['changed']
    assert receipt['result']['control']==cfg['inputs']['prior_diagnostic']
    current=load_json(bound(cfg['inputs']['current_contract']))
    assert current['bounded_runtime_recovery_v102']['diagnostic']==cfg['inputs']['prior_diagnostic']
    parent_hold()
    start=load_json(bound(cfg['inputs']['controller_start']))
    assert not (ROOT/'ChatGPT/world_model/evidence/carrand_small_growth_chain_v1/STOPPED.json').exists()
    assert start['controller_pid']==40240 and not (ROOT/'ChatGPT/world_model/evidence/carrand_small_growth_chain_v1/RUN_RELEASE.json').exists()
    assert (ROOT/'ChatGPT/world_model/evidence/carrand_small_growth_chain_v1/HOLD_carrand_delivery_native_fault_v1.json').exists()
    sub=report.parent/'metadata_worker.json';diagnostic.worker(sub,profile)
    result=load_json(sub);proof=load_json(bound(result['control']))
    assert result['passed'] and proof['passed'] and all(proof['checks'].values())
    files={r['path'] for r in proof['files_verified']}
    for path in report.parent.rglob('*'):
        if path.is_file():files.add(path.relative_to(ROOT).as_posix())
    run_start=load_json(report.parent/'start.json')
    for snapshot in run_start['snapshots']:
        files.add((ROOT/snapshot['stored']).relative_to(ROOT).as_posix())
    files.add(cfg['inputs']['metadata_inventory']['path'])
    files.add(profile.relative_to(ROOT).as_posix())
    files.add(cfg['inputs']['provenance_dependencies']['path'])
    # The supervisor publishes these only after worker success and source checks.
    generated_later=[report.relative_to(ROOT).as_posix(),(report.parent/'import_policy.json').relative_to(ROOT).as_posix(),
        'ChatGPT/world_model/evidence/carrand_small_growth_delivery_v2.json']
    files.update(generated_later)
    dest=report.parent/'CARRAND_SMALL_GROWTH_DELIVERY_v2.json';files.add(dest.relative_to(ROOT).as_posix())
    checks=dict(all_metadata_and_source_checks_pass=proof['passed'] and all(proof['checks'].values()),
        all_asset_identities_pass=proof['checks']['all_catalogued_assets_exact'],
        unchanged_controller_sources=all(file_identity(ROOT/r['path'])=={k:r[k] for k in ('bytes','sha256')} for r in start['sources']),
        no_terrain_retry=proof['numerical_terrain_rerun'] is False,
        original_stop_retained=(ROOT/'ChatGPT/world_model/evidence/carrand_small_growth_chain_v1/HOLD_carrand_delivery_native_fault_v1.json').exists(),
        all_parents_still_held=all(not (ROOT/'ChatGPT/world_model/evidence'/p).exists() for p in (
            'carrand_small_growth_chain_v1/RUN_RELEASE.json',
            'carrand_region121_growth_chain_v1/RELEASE_carrand_remaining_fine_v1.json',
            'carrand_region143_growth_chain_v1/RELEASE_carrand_region121_growth_v1.json',
            'carrand_northern_growth_chain_v2/RELEASE_carrand_region143_fine_v1.json')))
    assert all(checks.values())
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],contract=cfg['inputs']['current_contract'],
        metadata_proof=result['control'],diagnostic=cfg['inputs']['prior_diagnostic'],assets_reverified=proof['asset_count'],
        original_inputs_reverified=proof['original_inputs'],python_sources_parsed=proof['python_sources'],json_files=proof['json_files'],
        files_to_stage=sorted(files),supervisor_files_pending=generated_later,
        release_requires_terminal_supervisor_success=True,native_fault_root_cause_established=False,
        scope='Current milestone files, retained failures and metadata native-fault recovery checked inside the owned runtime. Release remains conditional on terminal supervisor success, local commit and exact hold identities. No numerical terrain output or source was changed.'))
    write_new_json(report,dict(passed=True,control=ref(dest)))
