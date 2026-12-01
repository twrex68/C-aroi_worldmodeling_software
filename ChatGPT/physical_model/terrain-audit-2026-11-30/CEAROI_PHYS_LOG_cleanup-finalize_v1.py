"""Summarize completed custody actions without re-auditing terrain or all files."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree
from world_model.evidence.wa33.common import dispatch
from world_model.safe_io import file_identity
from world_model.approved_construction import CATALOG,verify_sources,verify_approved_output

AUDIT='ChatGPT/physical_model/terrain-audit-2026-11-30'


def main(a):
    round_root=a.out.parents[1];audit=a.root/AUDIT
    plan_path=round_root/'prepare_r2/out/PLAN.json';plan=json.loads(plan_path.read_bytes())
    cold=Path(plan['cold_root']);completed=[];pending=[];incomplete=[]
    for i,part in enumerate(plan['parts']):
        prefix=f'{i+1:04d}-{part["cohort"]}';result=cold/(prefix+'.result.json')
        if result.is_file():
            row=json.loads(result.read_bytes());row['receipt']=str(result);row['receipt_identity']=file_identity(result)
            completed.append(row)
        else:
            pending.append(dict(job=part['job'],cohort=part['cohort'],files=len(part['items']),bytes=part['bytes']))
            partial=cold/(prefix+'.zip')
            if partial.exists():
                missing=[r['path'] for r in part['items'] if not Path(r['path']).is_file()]
                incomplete.append(dict(path=str(partial),bytes=partial.stat().st_size,planned_originals=len(part['items']),missing_originals=missing,disposition='NOT_VERIFIED_OR_PRUNED; retained pending approval to discard/retry'))
    tests=json.loads((round_root/'tests_r3/out/TESTS.json').read_bytes());assert tests['successful'] and not tests['skipped']
    assert all(file_identity(a.root/'ChatGPT/world_model'/name)==identity for name,identity in tests['sources'].items()),'Changed tested source'
    fixture=json.loads((round_root/'fixture_r2/out/FIXTURE.json').read_bytes());assert fixture['status']=='PASS'
    d05=json.loads((round_root/'dfive_r1/out/D05-REMOVAL.json').read_bytes());assert d05['status']=='COMPLETE'
    odt=audit/'CEAROI_LP_TERRAIN_PLAN_ARCHITECTURE_2026-12-01.odt'
    with ZipFile(odt) as z:
        assert z.testzip() is None and z.read('mimetype')==b'application/vnd.oasis.opendocument.text'
        for name in z.namelist():
            if name.endswith('.xml'):ElementTree.fromstring(z.read(name))
    catalog=json.loads((a.root/'ChatGPT/world_model/terrain_components.json').read_bytes())
    missing=[]
    for component in catalog['components']:
        if component['disposition'].startswith('RETIRED'):continue
        for name in component.get('paths',[component.get('path','')]):
            if name and not (Path(name) if Path(name).is_absolute() else a.root/'ChatGPT/world_model'/name).exists():missing.append(name)
    assert not missing,missing
    construction=json.loads(CATALOG.read_bytes())
    preserved_f3=dict(sources=verify_sources(a.root,construction),approved_output=verify_approved_output(Path('F:/LP-terrain'),construction))
    code=['lp_waterway.py','lp_north_waterway.py','terrain_quality.py','tests/test_lp_waterway.py','tests/test_terrain_quality.py']
    totals={key:sum(r[key] for r in completed) for key in ('verified_files','verified_logical_bytes','pruned_files','pruned_logical_bytes','archive_bytes')}
    report=dict(schema='terrain-cleanup-delivery-v1',date='2026-12-01',
        authority=file_identity(audit/'CEAROI_PHYS_REF_cleanup-architecture-direction_v1.txt'),
        d05=d05,prior_D01_D04=dict(files=18,logical_bytes=128762913),
        planned_cohorts=plan['cohorts'],cold_root=str(cold),archive_totals=totals,completed_archives=completed,pending_archives=pending,incomplete_archives=incomplete,
        live_protection=plan['retained_counts'],metadata_boundary_holds=dict(count=len(plan['metadata_boundary_holds']),examples=plan['metadata_boundary_holds'][:12],complete_list_in=str(plan_path)),
        archive_plan_identity=file_identity(plan_path),tests=tests,archive_restore_fixture=fixture,
        test_scope_note='Affected working-tree pass. Pre-existing district_carver changes were present and remain excluded from this cleanup commit; not a full-suite or committed-publication attestation.',
        delivered_plan=file_identity(odt),plan_state='PROPOSED_FOR_AUTHOR_REVIEW',
        changed_code={name:file_identity(a.root/'ChatGPT/world_model'/name) for name in code},
        cargo_policy=catalog['cargo_policy'],preserved_f3=preserved_f3,new_terrain_generated=False,new_terrain_accepted=False,
        limitations=['Conservative current/reference/dependency holds remain live. No claim that every historical-looking file is disposable.',
                     'Per-member SHA-256 readback verified archives before original pruning; no independent backup or exact physical reclamation claimed.',
                     'Archive duration extension requires the pending author decision if the pass exceeds 30 minutes.'])
    result=audit/'CEAROI_PHYS_LOG_cleanup-result_v1.json'
    result.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    (a.out/'REPORT.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    (a.out/'DELIVERY.json').write_text(json.dumps(dict(report=str(result),identity=file_identity(result),archive_totals=totals,pending=len(pending)),indent=2))
    lines=['Terrain cleanup and incorporation — 1 December 2026','',
        'Approved D05 duplicate removal: 1,186,423,906 logical bytes; identical retained blob verified. Including prior D01-D04: 19 files, 1,315,186,819 logical bytes.',
        '',f'Cold custody: {totals["verified_files"]:,} files / {totals["verified_logical_bytes"]:,} logical bytes verified; {totals["pruned_files"]:,} unchanged live originals pruned.',
        f'Archive ZIP bytes: {totals["archive_bytes"]:,}. Location: {cold}',
        f'Pending archive parts: {len(pending)}. This is a completed-action count, not the plan total.','',
        'Retained components are catalogued in ChatGPT/world_model/terrain_components.json and carried into the proposed architecture, README.txt and continuation prompt.',
        'Complete F3 remains protected. Failed whole-model terrain cannot seed/restart or be published as accepted terrain. Useful helpers, tests, world controls, references and installed dependencies remain available.',
        'Cargo trial depth is informative only; defined widths/depths remain controls. Detailed cargo review follows hydrology carving.',
        '',f'Affected tests: {tests["tests"]} passed, zero failures/errors/skips. Archive/member verification, exact restoration, overwrite refusal and path traversal refusal passed on manufactured files.',
        'This is an affected working-tree pass. Pre-existing district_carver changes were present during tests and are excluded from this cleanup commit. No full-suite or committed-publication attestation is claimed.',
        'The first archive planner hit its 300-second limit before any removal; a cached-path version completed in 148 seconds. The first focused test run exposed a new fixture field-name error, corrected before the passing run. These failed outcomes remain recorded.',
        'The first delivery writer copied a large conservative hold list and hit its 6 MB output cap. The final summary links the complete existing plan rather than duplicating that list; the failed output remains in finalize_r1.',
        'The retired-generator archive reached its 600-second copy limit before ZIP completion/readback. No original in that batch was pruned. Its partial ZIP is not a usable verified archive and is retained pending approval to discard/retry. Retry would use smaller bounded parts and a larger streaming buffer, not a larger terrain experiment.',
        'ODT: valid ZIP/XML package; reopened independently in LibreOffice as seven pages. No new terrain run or acceptance.','',
        'Architecture: CEAROI_LP_TERRAIN_PLAN_ARCHITECTURE_2026-12-01.odt and same-stem .txt. External sources, process applicability, staged integration and author review are included.',
        'Current/reference/control dependency holds remain live. Their age alone is not permission to discard them. Historical receipts are not rewritten; restore archived members to reproduce old paths.','',
        'Pending parts:']
    lines += [f'{r["job"]}: {r["cohort"]}; {r["files"]:,} files; {r["bytes"]:,} logical bytes.' for r in pending]
    lines += ['', 'Incomplete, unverified archives:']+[f'{r["path"]}: {r["bytes"]:,} bytes; {r["disposition"]}.' for r in incomplete]
    (audit/'CEAROI_PHYS_LOG_cleanup-result_v1.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(archive_totals=totals,pending=len(pending),report=str(result))),flush=True)


if __name__=='__main__':dispatch(main)
