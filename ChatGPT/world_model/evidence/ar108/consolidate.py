"""Save the rejection, inspected Boulder benchmark and honest continuation."""
import csv,json
from pathlib import Path
from world_model.obligations import declared,epoch
from world_model.safe_io import file_identity,load_json,write_new_json
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    store=Path('F:/LP-terrain');evidence=store/'ChatGPT/world_model/evidence';base=evidence/'ar108'
    registry=a.root/'ChatGPT/world_model/obligations/REGISTRY.json'
    authority=load_json(base/'record_r1/out/AUTHORITY.json');assert file_identity(registry)==authority['registry']
    assert len(load_json(registry)['obligations'])==438
    assert epoch.bridge()['current_registry_sha256']==authority['registry']['sha256']
    with registry.with_suffix('.csv').open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
    assert len(rows)==438 and [r['author_verbatim'] for r in rows[-3:]]==[authority['author_quotes'][i] for i in (0,1,3)]
    tests=evidence/'ct102/suite_r2/out/CONTRACT_TESTS.json';result=load_json(tests)
    assert result['passed'] and not result['skipped']
    assert load_json(tests.parent/'SOURCE_READBACK.json')['unchanged']
    pin=lambda p:dict(path=str(p),**file_identity(p))
    reference=load_json(base/'source_r1/out/BOULDER-REFERENCES.json')
    for record in reference['records']:
        assert file_identity(record['comparison']['path'])=={k:record['comparison'][k] for k in ('sha256','bytes')}
        for crop in record['native_crops']:assert file_identity(crop['path'])==crop['identity']
        for track in record['tracks']:assert file_identity(track['path'])==track['identity'] and track['elevation_points']==0
    owners=[];roundids=('cp101','ct102','cr103','cv104','cd106','ad107','ar108')
    for roundid in roundids:
        folder=evidence/roundid
        for job in load_json(folder/'CONTROL.json')['jobs']:
            if roundid=='ar108' and job['id']=='close_r1':continue
            owner=load_json(folder/(job['id']+'_owner.result.json'))
            assert owner['accounting']['active_processes']==0,(roundid,job['id'])
            owners.append(dict(round=roundid,job=job['id'],state=owner['state'],exit_code=owner['exit_code'],
                seconds=owner['elapsed_seconds'],output_bytes=owner['logical_output_bytes']))
    assessment=a.root/'ChatGPT/world_model/evidence/ar108/ASSESSMENT.md'
    (base/'REPORT.md').write_bytes(assessment.read_bytes())
    summary=dict(status='AUTHOR_REJECTED_DETAIL_TARGETS_BOULDER_BENCHMARK_INSPECTED',
        registry=file_identity(registry),registry_rows=438,all_prior_435_rulings_preserved=True,
        authority=pin(base/'record_r1/out/AUTHORITY.json'),report=pin(base/'REPORT.md'),
        software=dict(report=pin(tests),tests=result['tests_run'],skips=0,source_readback=pin(tests.parent/'SOURCE_READBACK.json'),
            meaning='Software verification only, no morphological qualification.'),
        coupled_numerical_proof=pin(evidence/'cp101/sizes_r2/out/ORDERED.json'),
        independent_numerical_and_anatomy_review=pin(evidence/'cv104/REPORT.md'),
        mathematical_scope='Native control/order numerical tool only. Smooth analytical fixtures are not landform targets. Target-fit option tested but rejected detail targets never integrated.',
        rejected_detail_rounds={r:pin(evidence/r/'checkpoint/CHECKPOINT.json') for r in ('cd106','ad107')},
        rejected_asset_inventory=pin(a.root/'ChatGPT/world_model/profiles/worlds/cearoi/rejected_terrain_v1.json'),
        boulder_sources=pin(base/'source_r1/out/BOULDER-REFERENCES.json'),
        source_versions=pin(base/'source_r1/out/SOURCES.json'),reference_view=pin(base/'view_r1/out/BOULDER-TERRAIN-REFERENCE.png'),
        reference_scope='Author-designated visual detail benchmark for mountain fronts and through-canyons. No Earth height transfer, seed or numerical calibration. Source-resolution and existing family-specific permissions remain explicit.',
        reference_cells_50m=sum(r['shape'][0]*r['shape'][1] for r in reference['records']),
        approved_F3_unchanged=True,new_F3_acceptances=0,new_LP_world_cells=0,new_50m_production_tiles=0,
        first_three_family_review_ready=False,production_expansion_held=True,propagation_allowed=False,
        terrain_decisions_needed=[],all_other_owners_stopped=True,owners=owners,
        retained_failure_notes=[
            'cp101 sizes_r1: infeasible guessed ridge toe, independently diagnosed; original floor/crest preserved in repaired numerical fixtures.',
            'cp101 conflict_r1: old CSC problem misread as CSR; certificate_r1 absolute dual residual failed. Retained; exact independent cv104 lower-bound proof is the diagnosis.',
            'cp101 math_r4: target-weight name shadowed by edge weights. Corrected; math_r5 and final suite pass.',
            'cd106/ad107: failed naturalness despite exact fixed values. Author rejected both target pairs. No integration followed.',
            'ar108 initial precheck: invalid source_reference category. Corrected to valid earth_reference_data with identical no-world scope before any owner started.'],
        storage_cap_bytes=1000000000000,additional_reference_windows=3,no_bulk_collection_gate=True)
    write_new_json(base/'SUMMARY.json',summary)
    continuation='''# Continue from the Boulder benchmark

Read SUMMARY.json and REPORT.md here, the verbatim BOULDER_DETAIL_TARGET_2026-11-29.md registry source, and the inspected BOULDER-TERRAIN-REFERENCE.png. Registry438 preserves every earlier terrain ruling. All four cd106/ad107 detail targets are author-rejected and blocked from reuse. Never integrate them, change their names or use them as seeds. LV87 and older failed recovery outputs remain rejected. The exact approved FV32/F3 is unchanged.

The coupled numerical tool now preserves exact floors/crest values, bank ordering and raw descent on its six analytical cases, with independent exact replay. That is not F3 geometry. Some flank/profile defects remain. Do not generate another smooth Y plus slots, swept ribbon canyon, or broad cap plus grooves. Do not spend the next increment fitting those targets or collecting universal bank quotas. Use the whole-front construction correction in REPORT.md: shared basins and interfluves, coherent material geometry, appropriate convergent/spreading processes, and complete mountain-to-plain neighborhoods. Use the existing F3 process implementation as the concrete starting point, not another universal minimum-energy surface as the landform generator.

The local Boulder GPX collection contains 2D trail locators only. Three actual USGS native-source crops and 50m area-averaged surfaces now cover Boulder, Eldorado and St Vrain/Lyons, each including upland, front and foreland. They are the author's visual detail benchmark for these roles. Existing numerical/source-transfer/seed restrictions survive. The side-by-side50m/10m views expose which small rock details are unresolved at50m. Retain true finer local geometry when needed under existing authority; do not call display interpolation additional terrain.

Still owed: the agreed three-family comparison at F3 quality, with canyon/mesa, sharp alpine and hill-to-plain specimens and appropriate real references. No expansion of production before it. No additional author terrain clarification is needed now. All authored lake stages, >1km cargo connector, loaded80x30ft opposing passage, required organic megaflow courses, divergent outlets, raised-core relations, map extents, fjord openings/dry valley/shelf routes and existing specific scopes survive. Attempt27 and final sea polygons remain held. Use current lookup and complete declarations before any actual LP cells. Arrays stay onF:/LP-terrain within1TB; all cell jobs remain gated/owned and bounded. No installs without surfacing them.
'''
    (base/'CONTINUE.md').write_text(continuation,encoding='utf-8')
    currentpath=store/'restart/reference-work/CURRENT.json';current=load_json(currentpath)
    current.update(registry_sha256=authority['registry']['sha256'],round='ar108',
        continuation=str(base/'CONTINUE.md'),carver_continuation=str(base/'CONTINUE.md'),
        latest_carver_progress=pin(base/'SUMMARY.json'),latest_recovery_report=pin(base/'REPORT.md'),
        latest_recovery_plan=pin(base/'REPORT.md'),work_state='boulder_benchmark_inspected_constructor_reassessment',
        last_carver_and_policy_verification=str(tests),first_three_family_review_ready=False,
        latest_candidate_propagation_allowed=False,production_candidate_use_allowed=False,propagation_allowed=False,
        terrain_production_paused=False,production_expansion_held=True,approved_F3_unchanged=True,
        remaining_author_terrain_decisions=[],no_new_author_terrain_decision=True)
    current.setdefault('latest_source_review_records',{})['author_boulder_benchmark']=summary['boulder_sources']
    current['latest_source_review_records']['author_boulder_visual']=summary['reference_view']
    current['rejected_candidates']=list(dict.fromkeys(current.get('rejected_candidates',[])+
        ['cd106/target_r2','cd106/target_r3','ad107/build_r1','ad107/build_r2']))
    currentpath.write_text(json.dumps(current,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    metadata=a.root/'ChatGPT/world_model/evidence/PRODUCTION_STORAGE.json';production=load_json(metadata)
    production.update(registry_sha256=authority['registry']['sha256'],carver_continuation=str(base/'CONTINUE.md'),
        latest_carver_progress=pin(base/'SUMMARY.json'),production_expansion_held=True)
    metadata.write_text(json.dumps(production,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    log=a.root/'AGENTS_LOG.md';old=log.read_bytes()
    entry=('**29 November, detail targets rejected; Boulder County benchmark inspected (ar108).** The author rejected cd106/ad107. '
        'All four target payloads are blocked and no integration followed. Registry438 saves the rejection, Boulder detail benchmark and through-canyon scope verbatim; all435prior rows survive. '
        'Native USGS pixels plus50m comparisons retained for Boulder, Eldorado and StVrain/Lyons, with matched10m visual views. '
        'The coupled six-case numerical proof is independently replayed but is not morphological acceptance; some anatomy remains held. '
        f'Final local suite{result["tests_run"]}tests,zero skips. F3 unchanged; no new LP production cells. '
        'Whole-front/basin/interfluve construction needs correction before the still-owed three-family F3 review. '
        'No new author terrain decision. Continue F:/LP-terrain/ChatGPT/world_model/evidence/ar108/CONTINUE.md.\n\n')
    assert b'Boulder County benchmark inspected (ar108)' not in old
    log.write_bytes(entry.encode()+old)
    for roundid in ('cp101','ct102','ar108'):
        folder=evidence/roundid;checkpoint=folder/'checkpoint/CHECKPOINT.json';checkpoint.parent.mkdir(exist_ok=True)
        excluded=lambda p:roundid=='ar108' and (p.is_relative_to(base/'close_r1') or p.name.startswith('close_r1'))
        inventory={str(p.relative_to(folder)):file_identity(p) for p in folder.rglob('*')
            if p.is_file() and not p.is_relative_to(checkpoint.parent) and not excluded(p)}
        write_new_json(checkpoint,dict(status='CLOSED_WITH_EXPLICIT_QUALITY_HOLDS',
            owners=[r for r in owners if r['round']==roundid],inventory=inventory,
            retained_bytes=sum(i['bytes'] for i in inventory.values()),
            no_world_terrain_added=True,no_morphology_accepted=True,
            closing_integrator_owner_must_exit_successfully=roundid=='ar108'))
    write_new_json(a.out/'VERIFIED.json',dict(summary=pin(base/'SUMMARY.json'),registry=file_identity(registry),
        rows=438,tests=result['tests_run'],skips=0,all_prior_rulings_preserved=True,
        author_rejected_targets_blocked=True,reference_views_inspected=True,new_LP_production_cells=0))
    print('Boulder reference and rejection saved. Three-family F3 review remains owed; no production expansion.')


if __name__=='__main__':dispatch(main)
