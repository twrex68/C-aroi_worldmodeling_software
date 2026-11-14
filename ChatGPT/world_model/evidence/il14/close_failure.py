"""Close the publication stop without accepting or mutating its orphan payload."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,runpy,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,raw):
    tmp=p.with_name(p.name+'.ilclose.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
ctl=read(D/'CONTROL.json');runpy.run_path(str(D/'check_test_scope.py'))
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']] and not O.exists()
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1126 and cl['owned_seconds_remaining']==524.3 and cl['new_output_bytes_remaining']==1823906266
assert j['candidate_attempts_used']==19 and j['candidate_attempts_max']==20 and cl['terrain_attempts_remaining']==1
assert cl['comparison_layouts_used_cumulative']==196 and cl['comparison_layouts_remaining']==1 and al['comparison_layouts_cumulative_ceiling']==157
assert ret['new_payload_bytes_since_audit']==1423425991
attp=R/'ChatGPT/world_model/attestations/20261114_il14_local.json';att=read(attp)
assert att['passed'] and att['tests_run']==421 and not att['skips'] and not att['full_suite_rerun'] and att['real_candidate_failed']
for row in att['files']+att['run_evidence_files']:assert sha(R/row['path'])==row['sha256'],row['path']
diag=read(D/'publication_r2/out/DIAGNOSIS.json');assert diag['passed'] and diag['same_file_identity'] and diag['crc_readback_passed']
blob,alias=(R/diag[k] for k in ('blob_relative_path','staging_relative_path'))
assert os.path.samefile(blob,alias) and not list((D/'candidate_r1/out/journal').glob('commit-*.json')) and not (D/'candidate_r1/out/REPORT.json').exists()
owners=[]
for job in ctl['jobs']:
    p=D/(job['id']+'_owner.result.json');v=read(p);expected={'candidate_r1':124,'publication_r1':1}.get(job['id'],0)
    assert v['accounting']['active_processes']==0 and v['exit_code']==expected
    assert not any(x.get('result')==str(p) for x in j['owners']) and sha(R/job['worker'])==job['sha256']
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],exit_code=v['exit_code'],active_processes=0,
        peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],source='codex_inland_l2_publication_stop'))
    job.update(status=v['state'],elapsed_seconds=v['elapsed_seconds'])
assert len(owners)==4 and ctl['attempts_started']==1 and ctl['render_jobs_started']==0
owned=sum(v['seconds'] for v in owners);advisory=read(D/'ADVISORY_ACCOUNTING.json')['charged_shell_seconds'];total=owned+advisory+ctl['unowned_failed_launch_seconds']
remaining=round(ctl['starting_owned_seconds']-total,2);assert total<500 and remaining>=90
stamp=datetime.now(timezone.utc).isoformat();wall=(datetime.fromisoformat(stamp)-datetime.fromisoformat(ctl['written_utc'])).total_seconds()
status='L2_INLAND_PUBLICATION_STOP_ORPHAN_INTACT_UNVERIFIED'
ctl.update(status=status,closed_utc=stamp,owned_seconds_charged=owned,advisory_seconds_charged=advisory,total_processing_seconds_charged=total,
    owned_seconds_remaining=remaining,retained_failed_owners=2,tests_passed=421,tests_skipped=0,full_suite_rerun=False,
    new_terrain_attempts=1,completed_terrain_candidates=0,new_layouts=0,unused_approved_layouts=1,source_admissions=0)
save(D/'CONTROL.json',ctl);candidate=read(D/'candidate_r1_owner.result.json');next_work=read(D/'NEXT_STEP.json')['next_action']
record=R/'ChatGPT/world_model/INLAND_L2_PUBLICATION_STOP_2026-11-14.md';assert not record.exists()
base=f'''# Inland L2 publication stop, 14 November 2026

Serves S1 on the shortest path to the50 m Lishan/Palantine test plate. Author:
"Continue", following the exact one-attempt/one-layout ib14 proposal. One attempt
and one layout were credited, with no extra processing time/storage. The421-test
pass carries under all10948 unchanged input identities and the complete file set.
No production source or test changed, and no fresh suite or Linux run is claimed.

## Actual outcome and diagnosed planning error

Attempt20 stopped during checkpoint publication after{candidate['elapsed_seconds']:.6f}
owned seconds. The owner reports **DISK_LIMIT**, "Output/free-disk budget exceeded",
and2,373,684,882 logical output bytes. Its reported peak memory was
{candidate['accounting']['reported_peak_job_memory_bytes']:,} bytes, within16GiB.
The420-second time cap did not cause this stop. The progress log reaches
blob_flushed at371.485438 seconds and blob_published at372.360427 seconds.
No commit record or production REPORT.json was published. No completed checkpoint,
verified terrain, morphology result or scientific acceptance is claimed.

The1.25GB per-job logical-path cap was a Codex planning error. Existing
checkpoint_v2.commit_file intentionally links the staging file under its content
hash, verifies the published blob, writes/reads the commit and only then removes
the staging alias. During that interval the owner counts both names. The earlier
2.5GB per-job cap allowed this; the new1.25GB cap did not. The reusable checkpoint
protocol and owner behaved as documented. No guard was weakened.

Read-only diagnosis proves both names share the same NTFS volume/file identity
and link count2. They contain **1,186,423,906 unique bytes**, while the two logical
names total2,372,847,812 bytes. SHA-256 matches the blob filename; full ZIP CRC
readback and all22 primitive4179x2839 field headers pass, totaling1,186,418,100 raw
array bytes. Free disk is{diag['free_disk_bytes']:,} bytes, above the64GiB floor.
This was not physical disk exhaustion. No file was deleted, moved or promoted.

The first diagnostic failed because this NumPy build has no private
_read_array_header. That receipt and source remain. The versioned correction uses
the public version1/version2 header readers and passes. It never allocates the
full arrays, runs a constructor, publishes recovery or calls the failed terrain
again. Hashes/CRCs/headers do not establish finite values, drainage, controls,
physical bounds, descriptors or morphology. Both aliases remain uncommitted and
the existing checkpoint reader correctly ignores them.

## Retention, remaining approval and shortest next step

The single review layout remains unused. The prepared verifier and renderer were
not run because their normal committed state/report inputs do not exist. Their
preparation is retained. No substitute producer report or commit was fabricated.

The inventory lists both names and their common file identity. New retained-byte
accounting charges the verified shared payload once and records zero charged
bytes for its second hard-link name. The owner's2.373GB logical-path count remains
unchanged in its receipt. Unique retained data and transient logical-path limits
are explicitly separate; no historical accounting was rewritten.

{next_work}

That next90-second pass is prepared, not run in this stopped generation round.
It will derive clearly labelled independent diagnostics from existing arrays,
without claiming to recover missing producer metadata. Complete production
publication still needs a separately justified recovery or a future authorized
attempt. The full LP, bank, novelty, final shoreline and marine holds remain.

Evidence: [publication diagnosis](evidence/il14/publication_r2/out/DIAGNOSIS.json),
[owner stop](evidence/il14/candidate_r1_owner.result.json),
[local attestation](attestations/20261114_il14_local.json).
'''.encode()
pointer=(f'**14 November - inland L2 publication stopped; retained payload intact but unverified.** Attempt20 stopped at376.916020 seconds with DISK_LIMIT during hard-link publication. '
    'The1.25GB logical-path cap overlooked two temporary names for one payload, a Codex planning error. Owner observed2.373GB logical output; physical disk had ample space. '
    'Read-only checks prove shared NTFS identity, matching SHA256, complete CRCs and22 field headers. Unique payload1,186,423,906 bytes is charged once; both names remain. '
    'No commit or production report exists, so no completed terrain or scientific result. One diagnostic private-API failure is retained; corrected public-reader check passes. '
    f'Four owners closed, two failures;421-test zero-skip pass carries under10948 unchanged inputs/file set. {remaining:.2f} processing seconds remain. '
    'Attempts20/20; layouts196/allowance157 preserve historical40 overrun and one unused approved layout. '
    'Prepared90-second/50MB read-only orphan audit and diagnostic review fits existing resources, with no new terrain attempt or credits. '
    'Full LP held. Record: ChatGPT/world_model/INLAND_L2_PUBLICATION_STOP_2026-11-14.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
def replace(rel,old,new):
    p=R/rel;raw=p.read_bytes();assert raw.count(old.encode())==1,rel;write(p,raw.replace(old.encode(),new.encode()))
replace('README.md','Its analytical fixture improves height error, bias and median slope; real-frame morphology remains unverified. One new inland comparison and review are proposed using existing time/storage.',
    'Its analytical fixture improves height error, bias and median slope. The [approved inland attempt](ChatGPT/world_model/INLAND_L2_PUBLICATION_STOP_2026-11-14.md) wrote all22 field payloads but stopped before checkpoint commit because the1.25GB logical output cap omitted the temporary second hard-link name. Shared identity, hash/CRC/header checks pass; no completed terrain or morphology result is claimed. The unused review layout and a bounded read-only diagnostic pass can inspect these retained arrays without generating terrain again.')
replace('ChatGPT/world_model/attestations/README.md',
    'Current evidence: [14 November ib14 fresh local pass](20261114_ib14_local.json),421 tests with zero skips under all10948 pre-run identities and the complete input set. Six new regressions cover explicit bounded L2 selection, default preservation and stored authority/custody. Independent analytical oracles pass; new real morphology is unverified. The prior ft14 held terrain and fu14/fm14 records remain unchanged.',
    'Current evidence: [14 November il14 carried local pass](20261114_il14_local.json),421 tests with zero skips under all10948 unchanged identities and the complete input set. No production edit or fresh suite. The approved attempt stopped during hard-link publication; its intact orphan payload is not a checkpoint or verified terrain. Prior ib14/ft14/fu14/fm14 records remain unchanged.')
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
summary=dict(written_utc=stamp,owners_reconciled=4,retained_failed_owners=2,wall_seconds_since_reservation=wall,
    owned_seconds_charged=owned,advisory_seconds_charged=advisory,total_processing_seconds_charged=total,remaining_seconds=remaining,
    carried_tests_passed=421,skips=0,full_suite_rerun=False,local_attestation=attp.relative_to(R).as_posix(),local_attestation_sha256=sha(attp),
    new_terrain_attempts=1,completed_terrain_candidates=0,new_layouts=0,unused_approved_layouts=1,source_admissions=0,newly_qualified_banks=0,
    full_lp_plate_held=True,production_manifest_unchanged=True,reclaimed_bytes=0,next=next_work)
write(record,base)
paths={p for p in D.rglob('*') if p.is_file()}|{record,attp,R/'README.md',R/'ChatGPT/world_model/attestations/README.md'}|{R/x for x in docs}
entries=[];identities={}
for p in sorted(paths):
    stat=p.stat();identity=(stat.st_dev,stat.st_ino);rel=p.relative_to(R).as_posix()
    row=dict(path=rel,bytes=stat.st_size,sha256=sha(p),filesystem_identity=[str(x) for x in identity],charged_bytes=stat.st_size)
    if identity in identities:
        assert os.path.samefile(p,R/identities[identity]);row.update(charged_bytes=0,hard_link_alias_of=identities[identity])
    else:identities[identity]=rel
    entries.append(row)
assert sum(v['bytes']-v['charged_bytes'] for v in entries)==1186423906
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed resources\n\nCharged **{total:.9f} processing seconds** ({owned:.9f} owned plus{advisory:.7f} reported runner preparation) and **{charge:,} unique retained bytes**. '
        f'Remaining: **{remaining:.2f} seconds and {capacity-charge:,} bytes**. Attempts20/20; layouts196/allowance157 retain the historical40 overrun and one unused approved layout. '
        f'Three verifier preparation shell calls had no timing metadata and are not assigned invented durations. No new credit, deletion or move. Wall-clock since approval: {wall:.3f} seconds. Files inventoried: {len(entries)+2}.\n')
    write(record,base+tail.encode());row=next(v for v in entries if v['path']==record.relative_to(R).as_posix());row.update(bytes=record.stat().st_size,charged_bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge,hard_link_alias_bytes_not_double_charged=1186423906)
    raw=(json.dumps(summary,indent=2)+'\n').encode();payload=sum(v['charged_bytes'] for v in entries)+len(raw)+size
    save(ip,dict(written_utc=stamp,accounting_basis='Unique retained filesystem objects, proven by NTFS volume/file identity; each path and logical size retained below.',
        files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),charged_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],inventory_bytes=size,new_payload_bytes=payload,
        logical_bytes_exceed_unique_by=1186423906,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and payload==charge:break
    size=actual;charge=sum(v['charged_bytes'] for v in entries)+len(raw)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,raw);assert 0<charge<ctl['reservation_output_bytes'] and capacity-charge>50000000
j['owners'].extend(owners);j['new_owned_seconds']+=owned;j['unowned_failed_launch_seconds']+=ctl['unowned_failed_launch_seconds']
j['non_owner_advisory_seconds_charged']=j.get('non_owner_advisory_seconds_charged',0)+advisory
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']+j.get('non_owner_advisory_seconds_charged',0)
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=total;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+total,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+total,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-total,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge
cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['candidate_attempts_used']=20;cl['terrain_attempts_used_cumulative']=20;cl['terrain_attempts_remaining']=0
cl['layout_note']+=' | il14: attempt20 stopped before commit on two-name logical publication cap; one approved layout remains unused. Unique shared payload charged once; both aliases retained.'
j['inland_l2_publication_stop_20261114']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),attestation=str(attp),next=next_work,
    unique_payload_accounting='Shared NTFS volume/file ID verified; hard-link alias is listed but not double-charged.')
j['qualification_round_20261110']['next']=next_work;j['status']=fp['status']=status;j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and [sha(lp),sha(rp)]==before
save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret.update(current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp,included_in_audit_closing_baseline=False));save(rp,ret)
print(json.dumps(summary,indent=2))
