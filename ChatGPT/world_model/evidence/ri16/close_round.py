"""Close round ri16 and the nf15 jobs run after its first close, in the shared ledger and retention state.

Author 2026-11-16 D-32 ("... then post and commit all"), read as including the owed ledger charge.
REUSE CHECK: nf15/close_round.py (same ledger fields, owner row shape, checkpoint and inventory files,
and the save form that keeps an existing file's BOM and line endings). Differences, stated:
(1) two real terrain attempts (21 refused, 22 completed) and one review layout are counted, each under
    the author's own release (D-26, D-28), raising the cumulative ceilings by the same amounts;
(2) the 0.7 GB storage release of D-27 is credited once to the output allowance before the charge,
    because the retained fields of attempt 22 (616,942,004 bytes) exceed what was left;
(3) candidate owners carry the authority of the released attempt; every other owner is a standing
    short test; (4) non-owner tool time was not measured and is disclosed, not charged.
Run once. Refuses if any of its outputs exist or the ledger already carries these owners.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3];E=D.parent;O=D/'checkpoint';N=E/'nf15'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def write(path,raw):
    tmp=path.with_name(path.name+'.riclose.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
def save(path,data):
    old=path.read_bytes() if path.exists() else b''
    raw=(json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(path,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
assert not O.exists()
ledger_path=E/'LP_R04_20261025/repair25_approved_cycle_20261101.json';retention_path=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(ledger_path),sha(retention_path)];ledger,retention=read(ledger_path),read(retention_path)
# The stored form must round-trip, so the save cannot change anything but the intended fields.
for path,data in ((ledger_path,ledger),(retention_path,retention)):
    old=path.read_bytes();raw=(json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    assert (b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw==old,'Stored form does not round-trip: '+path.name
plan=ledger['production_focused_plan_20261106'];allowance=plan['allowance_replacement_20261108'];balance=allowance['close_20261109'];policy=ledger['standing_short_test_policy_20261114']
assert len(ledger['owners'])==1237 and balance['owned_seconds_remaining']==.83 and 'real_inland_network_first_20261116' not in ledger
assert ledger['candidate_attempts_used']==ledger['candidate_attempts_max']==20 and balance['terrain_attempts_used_cumulative']==20
assert balance['comparison_layouts_used_cumulative']==197 and allowance['comparison_layouts_cumulative_ceiling']==157
assert shutil.disk_usage(R).free>=ledger['min_free_bytes']
control=read(D/'CONTROL.json');assert control['attempts_started']==2 and control['layouts_started']==1 and control['storage_released'] is True
attestation_path=R/'ChatGPT/world_model/attestations/20261116_ri16_local.json';attestation=read(attestation_path)
assert attestation['passed'] and attestation['tests_run']==472 and not attestation['skips'] and attestation['full_suite_rerun']
for row in attestation['files']:assert sha(R/row['path'])==row['sha256'],row['path']
inputs=read(D/'TEST_INPUTS.json')
actual=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*inputs['pathspecs']],cwd=R).decode('utf-8').strip('\0').split('\0')))
assert actual==[v['path'] for v in inputs['files']]
for row in inputs['files']:assert sha(R/row['path'])==row['sha256'],row['path']
known={v.get('result') for v in ledger['owners']};owners=[];rounds={}
for name,folder,source in (('nf15_after_first_close',N,'claude_network_first_constructor'),('ri16',D,'claude_real_inland_network_first')):
    rows=[]
    for result_path in sorted(folder.glob('*_owner.result.json')):
        if str(result_path) in known:continue
        result=read(result_path);big=result_path.name.startswith('candidate_')
        assert result['accounting']['active_processes']==0 and result['elapsed_seconds']<=(900 if big else 600)
        rows.append(dict(result=str(result_path),seconds=result['elapsed_seconds'],state=result['state'],exit_code=result['exit_code'],active_processes=0,
            peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],source=source,
            authority='author_released_terrain_attempt_20261116' if big else 'standing_short_test_20261114'))
    assert rows
    rounds[name]=dict(owners=len(rows),seconds=sum(v['seconds'] for v in rows),failed_owners=sum(v['exit_code']!=0 for v in rows),longest_seconds=max(v['seconds'] for v in rows))
    owners+=rows
assert rounds['ri16']['owners']==len(list(D.glob('*_owner.result.json')))
owned=sum(v['seconds'] for v in owners);tests=sum(v['seconds'] for v in owners if v['authority']=='standing_short_test_20261114')
stamp=datetime.now(timezone.utc).isoformat();status='NETWORK_FIRST_REAL_FRAME_DRAINS_MORPHOLOGY_HELD_LEVEL_FORM_INTEGRATED'
next_work=('Third real inland comparison with plains_feathered_graded_follow_level_v1 (producer v151), only on the release by the author of one attempt, one review layout and storage. '
    'Fresh round: new request and approval, fresh full-suite pass with input hash, preflight, one candidate, independent readback, one layout; no automatic retry. '
    'Open author decisions: the look of the plain (19 a), options B, C, D (20), trunk-rooted tiles and dispatch (7). Handoff: CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-16.md.')
record=R/'ChatGPT/world_model/NETWORK_FIRST_CONSTRUCTOR_2026-11-15.md';log=R/'ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md'
failed=sum(v['failed_owners'] for v in rounds.values())
pointer=('**16 November - round ri16 and the later nf15 jobs closed; local attestation written.** Author D-32. '
    'The complete suite ran through run_contract_tests_v5 in one owned worker at committed revision '+inputs['tested_revision'][:9]+': 472 tests, zero skips, Clarabel imported; '
    f'all {len(inputs["files"])} source identities and the file set match before and after. Attestation: ChatGPT/world_model/attestations/20261116_ri16_local.json. '
    f'{len(owners)} owners ({rounds["nf15_after_first_close"]["owners"]} nf15, {rounds["ri16"]["owners"]} ri16), {failed} retained failures, charge {owned:.6f} owned seconds, of which {tests:.6f} under the standing 600-second test authority and the rest under the two released attempts. '
    'Terrain attempts 22 used of 22 (two released by the author under D-26 and D-28); review layouts 198 against allowance 158 (one released under D-26; the historical 40 overrun is preserved). '
    'The 0.7 GB storage release of D-27 is credited once and the retained fields of attempt 22 are charged against it. Ordinary non-test balance stays 0.83 seconds; non-owner tool time was not measured and is disclosed, not charged. '
    'No terrain is accepted. Full LP held. Start with CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-16.md.')
assert '—' not in pointer
edits={}
for rel in ('AGENTS.md','CEAROI_CURRENT_STATE_MANIFEST.md'):
    path=R/rel;raw=path.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    edits[path]=bom+pointer.encode()+nl*2+raw[len(bom):]
index=R/'ChatGPT/world_model/attestations/README.md';raw=index.read_bytes();line=next(v for v in raw.splitlines() if v.startswith(b'Current evidence:'));nl=b'\r\n' if b'\r\n' in raw else b'\n'
edits[index]=raw.replace(line,b'Current evidence: [16 November ri16 fresh local pass](20261116_ri16_local.json), 472 tests with zero skips at a committed revision, all '+str(len(inputs['files'])).encode()+
    b' source identities and the file set verified before and after. Network-first plains forms in producers v149 to v151 and real-unit schema v3; every earlier route is unchanged. Real attempt 22 drains the inland frame with exact controls and is held on relief. No accepted terrain.'+nl*2+line.replace(b'Current evidence:',b'Earlier evidence:',1),1)
O.mkdir()
for number,path in enumerate((ledger_path,retention_path)):shutil.copy2(path,O/f'before_{number}_{path.name}')
source_files=['ChatGPT/world_model/network_first.py','ChatGPT/world_model/district_carver.py','ChatGPT/world_model/tests/test_network_first.py','ChatGPT/world_model/tests/test_network_first_producer.py',
    'v3_new_world/modeling/scripts/l3_plains_stage_v149.py','v3_new_world/modeling/scripts/l3_plains_stage_v150.py','v3_new_world/modeling/scripts/l3_plains_stage_v151.py',
    'v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v149.py','v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v150.py','v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v151.py',
    'ChatGPT/world_model/PLAINS_CARVER_LESSONS_2026-11-15.md','ChatGPT/world_model/PATH_ASSESSMENT_2026-11-15.md','CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-16.md',
    'consulting - claude/proposed_prompts/CEAROI_CODING_MASTER_PROMPT_2026-11-16.md','consulting - claude/proposed_prompts/CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v5.md']
for path,raw in edits.items():write(path,raw)
earlier={v['path'] for v in read(N/'checkpoint/RETENTION.json')['files']}
paths={p for p in D.rglob('*') if p.is_file()}|{p for p in N.rglob('*') if p.is_file() and p.relative_to(R).as_posix() not in earlier}|{attestation_path}|{R/rel for rel in source_files}
paths={p for p in paths if O not in p.parents}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
inventory_path,summary_path=O/'RETENTION.json',O/'CHECKPOINT.json'
save(inventory_path,dict(written_utc=stamp,files=entries,file_bytes=sum(v['bytes'] for v in entries),checkpoint_summary_reserve_bytes=4096,
    note='Charge is file_bytes plus this inventory plus the reserve. Files already in the nf15 inventory of 15 November are not charged again, although some records there have grown; the growth is small text and is not recharged.',active_owners_uncharged=[]))
charge=sum(v['bytes'] for v in entries)+inventory_path.stat().st_size+4096;released=700_000_000
capacity=balance['new_output_bytes_remaining']+released;assert 0<charge<capacity,(charge,capacity)
summary=dict(written_utc=stamp,rounds=rounds,owners_reconciled=len(owners),retained_failed_owners=failed,owned_seconds_charged=owned,owned_test_seconds_under_standing_authority=tests,
    owned_seconds_under_released_attempts=owned-tests,non_owner_tool_time='not measured; disclosed, not charged',ordinary_non_test_seconds_remaining=balance['owned_seconds_remaining'],
    standing_short_test_ceiling_seconds=600,unused_test_time_banked=False,tests_passed=472,skips=0,full_suite_rerun=True,
    local_attestation=attestation_path.relative_to(R).as_posix(),local_attestation_sha256=sha(attestation_path),tested_revision=inputs['tested_revision'],
    new_terrain_attempts=2,terrain_attempts=dict(attempt_21='refused by the constructor before any terrain; retained',attempt_22='completed, independent readback passes, 1 km relief held'),
    terrain_attempt_authority=['D-26 "Yes, release it"','D-28 "Yes, second attempt"'],new_layouts=1,layout_authority='D-26',storage_release_bytes_credited_once=released,storage_authority='D-27 "Yes, release 0.7 GB (Recommended)"',
    diagnostic_plates_not_review_layouts=['nf15 probe plates after the first close','ri16 probe_r10'],source_admissions=0,newly_qualified_banks=0,accepted_terrain=False,full_lp_plate_held=True,
    production_manifest_unchanged=True,reclaimed_bytes=0,new_payload_bytes=charge,remaining_output_bytes=capacity-charge,author_decisions='ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md D-14 to D-32',next=next_work)
raw=(json.dumps(summary,indent=2)+'\n').encode();assert len(raw)<=4096,len(raw);write(summary_path,raw)
ledger['owners'].extend(owners);ledger['new_owned_seconds']+=owned
ledger['non_owner_advisory_records'].append(dict(path=str(summary_path),seconds=0.,unreconciled_read_receipts=None,note='Claude non-owner tool time not measured; disclosed, not charged'))
ledger['new_execution_seconds_charged']=ledger['new_owned_seconds']+ledger['unowned_failed_launch_seconds']+ledger['non_owner_advisory_seconds_charged']
ledger['new_execution_seconds_remaining']=ledger['new_owned_seconds_cap']-ledger['new_execution_seconds_charged']
plan['charged_seconds_this_cycle']+=owned;plan['execution_remaining_seconds']=ledger['new_execution_seconds_remaining']
balance['charged_seconds_receiving_join_cycle']=round(balance['charged_seconds_receiving_join_cycle']+owned,2)
allowance['charged_since_approval_seconds']=round(allowance['charged_since_approval_seconds']+owned,2)
policy['actual_usage_seconds']+=tests;policy.update(latest_checkpoint=str(summary_path))
ledger['candidate_attempts_used']=ledger['candidate_attempts_max']=22
balance['terrain_attempts_used_cumulative']=22;balance['terrain_attempts_remaining']=0
balance['comparison_layouts_used_cumulative']=198;balance['comparison_layouts_remaining']=0;allowance['comparison_layouts_cumulative_ceiling']=158
balance['layout_note']+=' | 16 Nov ri16: author releases one real inland attempt, one review layout and 0.7 GB (D-26, D-27), then a second attempt (D-28). Attempt 21 refused before terrain; attempt 22 saved and independently read back; one review layout saved and inspected, no replacement. Attempts 22/22, layouts 198/allowance 158, historical 40 overrun unchanged.'
ledger['new_cycle_payload_bytes']+=charge;ledger['new_payload_inventories'].append(str(inventory_path))
balance['new_output_bytes_this_cycle']+=charge;balance['new_output_bytes_remaining']+=released-charge;allowance['new_output_bytes_remaining_at_record']+=released-charge
ledger['real_inland_network_first_20261116']=dict(record=str(record),decision_log=str(log),handoff=str(R/'CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-16.md'),checkpoint=str(summary_path),inventory=str(inventory_path),
    attestation=str(attestation_path),storage_release_bytes=released,storage_author_verbatim='Yes, release 0.7 GB (Recommended)',attempt_release_verbatim=['Yes, release it','Yes, second attempt'],
    retained_candidate=str(D/'candidate_r2'),accepted_terrain=False,next=next_work)
ledger['qualification_round_20261110']['next']=next_work;ledger['status']=plan['status']=status;ledger['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=ledger['min_free_bytes'] and [sha(ledger_path),sha(retention_path)]==before
save(ledger_path,ledger)
retention['new_payload_bytes_since_audit']+=charge;retention.update(current_free_disk_bytes=free,written_utc=stamp)
retention['reconciled_run_records'].append(dict(inventory=str(inventory_path),sha256=sha(inventory_path),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp,included_in_audit_closing_baseline=False))
save(retention_path,retention)
print(json.dumps(summary,indent=2))
