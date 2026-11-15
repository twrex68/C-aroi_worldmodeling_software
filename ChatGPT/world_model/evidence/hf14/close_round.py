"""Close the original-error test through the existing accounting protocol.

REUSE CHECK: jt14/close_round.py supplies evidence binding and doc pointers;
bf14/close_round.py supplies unchanged atomic writes and accounting tail.
This script specializes those established records for two document checks, one retained failure.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
prior=D.parent/'bf14/close_round.py';original=prior.read_text(encoding='utf-8')
helpers=original[original.index('read=lambda p:'):original.index("ctl=read(D/'CONTROL.json')")].replace('.bfclose.tmp','.hfclose.tmp')
exec(compile(helpers,str(prior)+':io_helpers','exec'))
ctl=read(D/'CONTROL.json');assert not ctl.get('closed_utc') and not O.exists()
ledger_path=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
retention_path=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(ledger_path),sha(retention_path)];assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']]
ledger,retention=read(ledger_path),read(retention_path)
production_plan=ledger['production_focused_plan_20261106'];allowance=production_plan['allowance_replacement_20261108'];balance=allowance['close_20261109']
assert len(ledger['owners'])==1198 and balance['owned_seconds_remaining']==.83
assert balance['new_output_bytes_remaining']==350414367
assert ledger['candidate_attempts_used']==ledger['candidate_attempts_max']==20
assert balance['comparison_layouts_used_cumulative']==197 and balance['comparison_layouts_remaining']==0
assert allowance['comparison_layouts_cumulative_ceiling']==157 and shutil.disk_usage(R).free>=ledger['min_free_bytes']
identity=read(D/'checks_r2/out/IDENTITY.json');assert identity['passed'] and identity['tests_passed']==443 and not identity['full_suite_rerun']
inputs_path=R/identity['source_identity']['path'];assert sha(inputs_path)==identity['source_identity']['sha256'];inputs=read(inputs_path)
actual=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*inputs['pathspecs']],cwd=R).decode('utf-8').strip('\0').split('\0')))
assert actual==[v['path'] for v in inputs['files']]
for row in inputs['files']:assert sha(R/row['path'])==row['sha256'],row['path']
old_attestation_path=R/identity['carried_attestation']['path'];assert sha(old_attestation_path)==identity['carried_attestation']['sha256']
attestation=dict(read(old_attestation_path))
for row in attestation['files']:assert sha(R/row['path'])==row['sha256'],row['path']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
assert identity['checked_local_links']==156 and identity['physical_prompt_historical_bytes_preserved']
final_edit=read(D/'FINAL_DOC_EDIT.json')
for row in identity['documents']:
    if row['path']=='README.md':
        assert row['sha256']==final_edit['before_sha256'] and sha(R/row['path'])==final_edit['after_sha256']
    else:assert sha(R/row['path'])==row['sha256'],row['path']
expected={'checks_r1':1,'checks_r2':0}
assert set(expected)=={j['id'] for j in ctl['jobs']}
owners=[]
for job in ctl['jobs']:
    result_path=D/(job['id']+'_owner.result.json');result=read(result_path)
    assert result['accounting']['active_processes']==0 and result['elapsed_seconds']<=600
    assert result['exit_code']==expected[job['id']]
    assert not any(v.get('result')==str(result_path) for v in ledger['owners'])
    assert sha(R/job['worker'])==job['sha256']
    owners.append(dict(result=str(result_path),seconds=result['elapsed_seconds'],state=result['state'],exit_code=result['exit_code'],active_processes=0,
        peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],source='codex_handoff_document_checks',authority='standing_short_test_20261114'))
    job.update(status=result['state'],elapsed_seconds=result['elapsed_seconds'])
assert len(owners)==2 and ctl['unowned_failed_launch_seconds']==0
owned=sum(v['seconds'] for v in owners);advisory=administrative=0.;ordinary_remaining=ctl['ordinary_non_test_seconds_start']
stamp=datetime.now(timezone.utc).isoformat();status='CURRENT_HANDOFF_README_AND_PROMPTS_REFRESHED'
next_work=('Follow CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-14.md and the current coding prompt. Resume er14 bound-source diagnosis, preserving both original stage errors, controls, physical limits and morphology ranges. '
    'Trace lower and upper propagation before bounded path alternatives. No weights on excluded trees or new terrain/layout. Standing 600-second intended-short-test authority remains.')
attestation_path=R/'ChatGPT/world_model/attestations/20261114_hf14_local.json';assert not attestation_path.exists()
receipts=[old_attestation_path,inputs_path,D/'checks_r2/out/IDENTITY.json',D/'checks_r1/out/FAILURE.txt',D/'EDIT_RECEIPT.json',D/'FINAL_DOC_EDIT.json']
receipts += [D/(j['id']+'_owner.result.json') for j in ctl['jobs']]
attestation.update(written_utc=stamp,full_suite_rerun=False,carried_from=dict(path=old_attestation_path.relative_to(R).as_posix(),sha256=sha(old_attestation_path)),
    source_identity_authority='All 10956 tested source identities and complete file set match; documentation and evidence changes only.',
    files=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in receipts],new_diagnostic_checks_passed=True,morphology_repair_passed=False,
    limits_of_claim='Documentation-only refresh. 156 local and publication-availability links, historical byte preservation and er14 facts verify. First checker failure retained: an uncommitted historical working prompt had no HEAD blob; corrected link uses tracked author source. All 10956 software identities/file set preserve the 443-test zero-skip pass. No fresh suite, numerical experiment, formal audit, production change or terrain acceptance.')
record=R/'ChatGPT/world_model/HANDOFF_AND_PROMPT_REFRESH_2026-11-14.md';assert not record.exists()
base=(D/'WORK_RECORD_TEMPLATE.md').read_bytes()
pointer=('**14 November - current production handoff, README and prompts consolidated.** '
    'Start with [CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-14.md](CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-14.md), the 14 November coding master prompt and recurring audit v4. README now separates verified engineering, failed terrain and the shortest viable sequence: fixture repair, integrated proof, one authorized real inland comparison, required banks/classes and tile mechanics, final coast/marine, plate acceptance and later hydrology/climate refinement. '
    'Original errors, controls, physical limits, morphology, eleven-bank hold and P1f timing remain. The 600-second intended-short-test policy and local attestations supersede old small-time/hosted-CI instructions. '
    '156 local/publication links, preserved history and all 10956 software identities/file set verify; 443 tests/zero skips carry, not rerun. A retained checker failure identified an uncommitted old working prompt; the new reference uses its tracked author-source copy. '
    f'Two document-check owners charge {owned:.6f} test seconds; ordinary non-test balance stays 0.83 seconds. No new numerical experiment, terrain, layout, source, audit schedule or authority. '
    'Next numerical task remains er14 bound-source diagnosis. Record: ChatGPT/world_model/HANDOFF_AND_PROMPT_REFRESH_2026-11-14.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'];edits={}
for rel in docs:
    path=R/rel;raw=path.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    edits[path]=bom+pointer.encode()+nl*2+raw[len(bom):]
index=R/'ChatGPT/world_model/attestations/README.md';raw=index.read_bytes();line=next(v for v in raw.splitlines() if v.startswith(b'Current evidence:'))
edits[index]=raw.replace(line,b'Current evidence: [14 November hf14 carried local pass](20261114_hf14_local.json), 443 tests with zero skips under all 10956 unchanged software identities and complete file set. Documentation links, historical preservation and er14 facts verify after one retained checker correction. No fresh full suite, numerical experiment or production change.',1)
tail=original[original.index('O.mkdir()'):]
tail=tail.replace('owners_reconciled=6,retained_failed_owners=1','owners_reconciled=2,retained_failed_owners=1').replace('tests_passed=435','tests_passed=443')
tail=tail.replace('Six owned jobs, including the retained first verification failure, charged','Two documentation-check jobs, including one retained checker failure, charged')
tail=tail.replace('Advisory read durations and the unavailable patch-tool duration are disclosed in ADVISORY_RECEIPT.json','No advisory agent or numerical execution was used; ADVISORY_RECEIPT.json records zero advisory tool usage')
tail=tail.replace("ledger['shallow_baseline_failure_fixture_20261114']","ledger['handoff_prompt_refresh_20261114']")
tail=tail.replace("paths={p for p in D.rglob('*') if p.is_file()}|{record,attestation_path}|{R/rel for rel in docs+extra}",
    "paths={p for p in D.rglob('*') if p.is_file()}|{record,attestation_path}|{R/rel for rel in docs+extra}|{R/row['path'] for row in identity['documents']}")
tail_code=compile(tail,str(prior)+':reused_accounting_tail','exec')
ctl.update(status=status,closed_utc=stamp,owned_test_seconds_charged=owned,known_advisory_seconds_charged=0.,total_known_processing_seconds_charged=owned,
    ordinary_non_test_seconds_remaining=ordinary_remaining,retained_failed_owners=1,tests_passed=443,tests_skipped=0,full_suite_rerun=False,reused_closure_sha256=sha(prior))
assert [sha(ledger_path),sha(retention_path)]==before
save(attestation_path,attestation);save(D/'CONTROL.json',ctl)
save(D/'ADVISORY_RECEIPT.json',dict(design_reviewer_tool_calls=0,total_known_seconds=0,unreconciled_read_receipts=0,numerical_execution_outside_owners=False))
for path,raw in edits.items():write(path,raw)
exec(tail_code)
