"""Publish local continuation metadata for the committed recovery and architecture."""
import csv,hashlib,json,subprocess
from datetime import datetime,timezone
from pathlib import Path
from world_model.approved_construction import CATALOG,verify
from world_model.obligations import declared,epoch
from world_model.safe_io import file_identity,load_json,write_new_json
from world_model.evidence.wa33.common import dispatch

def replace(path,value):
    temporary=path.with_name(path.name+'.rc117-tmp')
    temporary.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');temporary.replace(path)

def main(a):
    assert declared.record()['declaration']['no_world_region']
    store=Path('F:/LP-terrain');base=store/'ChatGPT/world_model/evidence/rc117'
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=a.root,text=True).strip()
    scope=load_json(base/'scope_r1/out/SCOPE.json');committed={}
    for name,expected in scope['paths'].items():
        raw=subprocess.check_output(['git','show',commit+':'+name],cwd=a.root)
        actual=dict(sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
        assert actual==expected and file_identity(a.root/name)==expected,name
        committed[name]=actual
    tests=base/'tests_r1/out/CONTRACT_TESTS.json';test=load_json(tests)
    assert test['passed'] and not test['skipped'] and load_json(tests.parent/'SOURCE_READBACK.json')['unchanged']
    registry=a.root/'ChatGPT/world_model/obligations/REGISTRY.json';rows=load_json(registry)['obligations']
    with registry.with_suffix('.csv').open(encoding='utf-8',newline='') as f:flat={r['obligation_id']:r for r in csv.DictReader(f)}
    assert len(rows)==len(flat)==442
    assert all((r['author_verbatim'] or '')==flat[r['obligation_id']]['author_verbatim'] for r in rows)
    assert epoch.bridge()['current_registry_sha256']==file_identity(registry)['sha256']
    catalog=load_json(CATALOG);verification=verify(a.root,store/catalog['archived_data_root'],store)
    replay=store/'ChatGPT/world_model/evidence/rp118/replay_r1/out/REPLAY.json'
    assert load_json(replay)['passed']
    owners=[]
    for roundid in ('ph115','pv116','rc117','rp118'):
        folder=store/'ChatGPT/world_model/evidence'/roundid
        for job in load_json(folder/'CONTROL.json')['jobs']:
            if roundid=='rc117' and job['id']==a.out.parent.name:continue
            path=folder/(job['id']+'_owner.result.json');owner=load_json(path)
            assert owner['accounting']['active_processes']==0,(roundid,job['id'])
            owners.append(dict(round=roundid,job=job['id'],state=owner['state'],exit_code=owner['exit_code'],
                seconds=owner['elapsed_seconds'],output_bytes=owner['logical_output_bytes']))
    pin=lambda p:dict(path=str(p),**file_identity(p))
    summary=dict(status='APPROVED_F3_RECOVERED_COMMITTED_ARCHITECTURE_DEFINED',written_utc=datetime.now(timezone.utc).isoformat(),
        commit=commit,committed_scope=committed,all_scoped_committed_bytes_match_tested_worktree=True,
        wider_suite_context='750-test working tree; this does not attest unrelated uncommitted code as committed.',
        software=dict(report=pin(tests),tests=test['tests_run'],skips=0),
        registry=dict(rows=442,**file_identity(registry)),all_prior_committed_rulings_preserved=scope['all_prior_committed_rows_preserved'],
        approved_source_verification=verification,exact_reconstruction=pin(replay),
        architecture=pin(a.root/'ChatGPT/world_model/TERRAIN_HISTORY_ARCHITECTURE_2026-11-29.md'),
        next_action='Implement the shared complete-body/material/history adapters and rebuild the three class neighbourhoods against F3/Boulder before production expansion.',
        new_three_family_terrain_accepted=False,first_three_family_review_ready=False,
        whole_lp_complete=False,new_lp_production_cells=0,production_expansion_held=True,
        propagation_allowed=False,attempt27_released=False,final_sea_polygons_released=False,
        terrain_decisions_needed=[],owners=owners)
    write_new_json(base/'SUMMARY.json',summary)
    report=f'''# Recovered F3 and terrain architecture, 29 November 2026

The complete approved F3 construction has been recovered and committed as `{commit}`. Its original producer sources remain unchanged at their tracked paths. The complete source/input catalog, previously ignored geography inputs, unchanged native reference view, and exact reconstruction evidence are preserved. A fresh current-registry-gated run reproduced every terrain and water-stage value and the full accepted GeoTIFF identity. No historical round was reopened and no new geometry was accepted.

The shared architecture is `ChatGPT/world_model/TERRAIN_HISTORY_ARCHITECTURE_2026-11-29.md`. It uses coherent geological structure and ordered mechanical episodes on one persistent landscape, with district recipes varying material, structure, forcing and supported process history. It preserves the complete F3 quality baseline, avoids fixed incidental drainage templates and unsupported dry fills, and selects efficient implicit/analytical methods only within their physical role. The next implementation milestone is actual canyon/mesa, sharp-mountain and hill/plain neighbourhoods with natural joins and F3/Boulder fidelity. This milestone has not been delivered yet, and no inferior replacement comparison is offered for approval.

All 442 ruling records and their CSV author quotes are preserved, including every previously committed row. The current instruction and all prior recovery rulings are committed with their immutable append chain. No new terrain decision is required now. Attempt 27, final sea polygons and production expansion retain their prior holds.

The required working-tree suite passed {test['tests_run']} tests with zero skips and Clarabel present. The 50 scoped committed files match their verified working-tree bytes. The wider suite includes other uncommitted work and is not claimed as an attestation of those changes in this commit. Existing failed prototype source and unrelated changes were excluded from the preservation commit.
'''
    (base/'REPORT.md').write_text(report,encoding='utf-8')
    continuation=base/'CONTINUE.md'
    continuation.write_text('''# Continue the F3-based terrain rebuild

Read SUMMARY.json and the committed TERRAIN_HISTORY_ARCHITECTURE_2026-11-29.md. Approved F3 is recovered and reproducible bit for bit; its complete source/input catalog is approved_constructions/lp_f3_v5.json. The preservation/architecture commit is recorded in SUMMARY.json. Do not restart the retired ph115 flat-body or fixed-network prototype path.

Next implement the coherent shared terrain state, complete body/material/valley construction and ordered history within the existing carver route. Adapt by canyon/mesa, sharp-mountain and hill/plain regime. Preserve the original frozen F3 sources. Use class-appropriate structural bodies and current-terrain drainage; no inherited 57-reach tree, discarded raw-model heights or unsupported dry filling. Keep complete catchment context and water/sediment exchanges across district joins. Use the scientific/software notes without treating any package as a fully validated whole-terrain engine. Keep native 50 m throughout; no coarse DEM upsample as detail.

The first three-family F3-quality review remains required before production expansion. Inspect actual whole landforms against matched-scale F3 and Boulder before spending work on a visibly failing constructor. Preserve successful code/input/parameter versions and commit accepted producing forms. Add references only when a test identifies the missing role. All 442 author rulings, source-use limits, cargo navigation, lake stages, original raised cores, required river courses, divergent outlets and fjord corrections survive. Run registry lookups and carry the complete declarations before real LP cell work. Attempt 27 and final sea polygons remain held. No new author terrain question is needed at this stage.
''',encoding='utf-8')
    currentpath=store/'restart/reference-work/CURRENT.json';current=load_json(currentpath)
    current.update(registry_sha256=file_identity(registry)['sha256'],round='rc117',source_commit=commit,
        continuation=str(continuation),carver_continuation=str(continuation),latest_carver_progress=pin(base/'SUMMARY.json'),
        latest_recovery_report=pin(base/'REPORT.md'),latest_recovery_plan=summary['architecture'],
        work_state='F3_recovered_committed_shared_terrain_architecture_defined',current_work=summary['next_action'],
        next_action=summary['next_action'],automatic_process_evolution_stopped=False,retired_prototype_path_stopped=True,
        first_three_family_review_ready=False,production_expansion_held=True,approved_F3_unchanged=True,
        propagation_allowed=False,production_candidate_use_allowed=False,latest_candidate_propagation_allowed=False,
        last_carver_and_policy_verification=str(tests),remaining_author_terrain_decisions=[],no_new_accepted_terrain=True)
    replace(currentpath,current)
    storage=a.root/'ChatGPT/world_model/evidence/PRODUCTION_STORAGE.json';production=load_json(storage)
    production.update(registry_sha256=file_identity(registry)['sha256'],reference_source_commit=commit,
        carver_continuation=str(continuation),latest_carver_progress=pin(base/'SUMMARY.json'),production_expansion_held=True,
        terrain_architecture=summary['architecture'],approved_construction_catalog=pin(CATALOG),whole_lp_complete=False)
    replace(storage,production)
    log=a.root/'AGENTS_LOG.md';old=log.read_bytes()
    entry=(f'**29 November, complete F3 recovered and preserved; shared terrain architecture committed (rc117).** '
        f'Commit {commit[:10]} preserves the original producer/input catalog, reference view and source guards. '
        'Fresh current-gate reconstruction matches the approved terrain, water stages and full raster file bit for bit. '
        'All 442 ruling rows are preserved. The shared structure/history/process architecture and district differences are defined; '
        'three-family rebuilding is the next implementation milestone, not completed terrain. '
        f'Required working-tree suite {test["tests_run"]} tests, zero skips; scoped committed bytes verified. '
        'No new geometry accepted or production expansion released. Start with '
        'ChatGPT/world_model/TERRAIN_HISTORY_ARCHITECTURE_2026-11-29.md and F:/LP-terrain/ChatGPT/world_model/evidence/rc117/CONTINUE.md.\n\n')
    assert entry.encode() not in old;log.write_bytes(entry.encode()+old)
    write_new_json(a.out/'FINISHED.json',dict(commit=commit,summary=pin(base/'SUMMARY.json'),continuation=str(continuation),
        all_442_rulings_preserved=True,baseline_recovered=True,new_three_family_build_complete=False))
    print('Committed F3 recovery verified and continuation saved; three-family construction remains next.')

if __name__=='__main__':dispatch(main)
