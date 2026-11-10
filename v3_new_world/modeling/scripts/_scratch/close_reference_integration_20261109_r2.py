"""Close reference integration using close_iowa_readback_20261109 conventions.
REUSE CHECK: extend the existing owner/clock, snapshot, self-sizing inventory,
pointer and binary-append protocol. No new launcher or terrain producer.
"""
from pathlib import Path
import datetime,hashlib,json,shutil,site,subprocess
root=Path(__file__).resolve().parents[4]; ev=root/'ChatGPT/world_model/evidence'; cycle=ev/'LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,j):p.write_bytes((json.dumps(j,indent=2,ensure_ascii=False)+'\n').encode())
lp=cycle/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp); ret=read(rp); now=datetime.datetime.now(datetime.timezone.utc).isoformat()
assert len(j['owners'])==357 and j['status']=='IOWA_GRID_READBACK_RECORDED' and j['candidate_attempts_used']==7
assert ret['new_payload_bytes_since_audit']==13449354635
test=read(root/'test-results/reference-integration-20261109-r2.json')
assert test['passed'] and test['tests_run']==266 and not test['skipped']
result=ev/'clarabel_restore_20261109_owner_r2.result.json';r=read(result)
assert r['exit_code']==0 and r['accounting']['active_processes']==0
assert all(Path(x['result'])!=result for x in j['owners'])
out=cycle/'reference_integration_close_20261109';out.mkdir()
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
files=set()
for i,p in enumerate([lp,rp]+[root/x for x in docs]):
    q=out/('before_close_%d_'%i+p.name);shutil.copy2(p,q);files.add(q)
used=r['elapsed_seconds']; row=dict(result=str(result),seconds=used,state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes'])
j['owners'].append(row);j['new_owned_seconds']+=used
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp=j['production_focused_plan_20261106'];fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2)
cl['owned_seconds_remaining']=round(cl['owned_seconds_remaining']-used,2)
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2)
al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
assert cl['comparison_layouts_used_cumulative']==93
imported=subprocess.check_output(['git','diff','--name-only','2026e312c...73a2d7bc0']).decode().splitlines()
assert len(imported)==22
files.update(root/x for x in imported)
for folder in [cycle/'clarabel_restore_20261109_r2',cycle/'_w_clarabel_restore_20261109_r2',cycle/'_owner_clre_20261109_r2',Path(site.getusersitepackages())]:
    files.update(p for p in folder.rglob('*') if p.is_file())
files.update(ev.glob('clarabel_restore_20261109_owner_r2.*'))
files.update([Path(__file__),root/'v3_new_world/modeling/scripts/_scratch/clarabel_restore_20261109_r2.py',root/'v3_new_world/modeling/scripts/_scratch/close_reference_integration_20261109.py'])
files.update(root.glob('test-results/reference-integration*20261109*'))
prior=set()
for invpath in j['new_payload_inventories']:
    p=Path(invpath)
    if p.is_file():prior.update(str(Path(x['path']).resolve()) for x in read(p).get('files',[]))
files={p for p in files if str(p.resolve()) not in prior}
receipt=ev/'stereo_install_integration_20261109.json';assert not receipt.exists()
info=dict(schema='reference-integration-readback-v1',written_utc=now,source_commit='73a2d7bc0b8871d02c20e9e3b2e08ea58aaf5025',imported_document_count=22,distribution='Ubuntu-24.04',asp_version='3.7.0',asp_build='4d34ce366',archive_sha256='46ac51b282ca1b90e7089f6bb808d7cff548953eeab6c36cb12334089b2706d2',wsl_apparent_bytes=dict(installation=2272514650,archive_directory=649011566),measurement='du -sb; conservative retention charge includes directory/symlink overhead; no double charge for WSL virtual disk',initial_readonly_failure='There is no distribution with the supplied name. Error code: Wsl/Service/WSL_E_DISTRO_NOT_FOUND',synthetic_alignment_replayed=False,real_stereo_tested=False,original_install_seconds=None,original_deleted_smoke_payload_bytes=None,solver_restore=dict(receipt=result.relative_to(root).as_posix(),version='0.11.1',seconds=used,prior_user_site_existed=False,cause='unknown; repeated absence after earlier successful restore; copied restore script retains historical host-loss wording'),tests=dict(first_report='test-results/reference-integration-20261109-r1.json',first_skips=6,final_report='test-results/reference-integration-20261109-r2.json',tests_run=266,skipped=0,seconds=test['seconds']),production_ready=False,mask_round_held=True)
save(receipt,info);files.add(receipt)
rows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)]
external=2921526216;payload=sum(x['bytes'] for x in rows)+external
ip=out/'RETENTION.json'
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,external_payload_bytes=external,external_measurement='ASP install/archive du -sb, conservative including directory/symlink overhead; original install/smoke time and deleted payloads unavailable',payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing document/ledger rewrites, previously charged files, Git objects and WSL VHD container; no scientific output produced')
for _ in range(8):
    save(ip,inv);size=ip.stat().st_size
    if size==inv['inventory_bytes']:break
    inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes']
charge=inv['new_payload_bytes'];j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['reference_integration_20261109']=dict(receipt=str(receipt),restore_owner=row,new_payload_inventory=str(ip),asp_original_timing_unmeasured=True)
j['written_utc']=now;save(lp,j)
free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes'] and cl['new_output_bytes_remaining']>=0
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=now
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=inv['new_file_count'],written_utc=now))
ret['byte_accounting_status']='Scoped inventories plus conservative ASP install/archive apparent bytes; original deleted smoke-test bytes unavailable. No historical audit or zero-cost install claimed.'
save(rp,ret)
pointer=f'**9 November (integration verification) - solver restored; all 266 tests pass without skips.** Missing Clarabel user-site packages were restored from the same three approved, hash-verified wheels using the existing owner (1.82 s; cause of the repeated absence unknown). ASP archive/version readback is recorded; real stereo remains untested. Receipt: ChatGPT/world_model/evidence/stereo_install_integration_20261109.json. Owners 358; remaining {cl["owned_seconds_remaining"]:.2f} s; attempts 7/14, layouts 93/101; output remaining {cl["new_output_bytes_remaining"]} bytes. LP-E024 exclusion masks remain HELD.'
for name in docs:
    p=root/name;old=p.read_bytes();nl=b'\r\n' if old.split(b'\n',1)[0].endswith(b'\r') else b'\n';p.write_bytes(pointer.encode()+nl+old)
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';old=plan.read_bytes();assert old.count(b'\r\n')==498
entry=f'\nIntegration validation: manifest valid (75 identities), production_ready false. Initial suite: 266 run, 6 solver skips; import diagnosis: ModuleNotFoundError: No module named "clarabel". The user-site directory was absent again, cause unknown. Reused the approved three-wheel restore with fresh r2 paths under owned_process_v3, {used:.6f} s, 66,879,488 bytes peak; final suite: 266 run, zero skips, 34.80 s. The first integration close script failed Python parsing before any ledger mutation (SyntaxError: unexpected character after line continuation character); retained as evidence, corrected in r2. No new dependency/version or terrain launch. Plain git diff --check flags preserved CRLF as trailing whitespace under the byte-preserving attributes; the cr-at-eol-aware check is clean. Before-close snapshots and the self-sizing retention inventory preserve accounting; the ASP charge includes unmeasured directory overhead conservatively, and original install/smoke timing remains unavailable.\nWall-clock spent: integration through this close on 9 November; session start was not timestamped, so exact elapsed is unmeasured.\nCompute and disk consumed: {used:.6f} s owned restore; 27.48 s first suite and 34.80 s final suite (engineering checks); {charge} newly accounted bytes, including prior ASP install/archive; free disk {free} bytes.\nFiles added: 22 imported assembly documents plus {len(rows)-22+1} inventoried restore, verification and close files (including user-site package files; no file-count cap).\nProduct value: approved reference-bank decisions are available to the production track, its installed stereo route is bound to evidence, and the supported local solver tests execute again; qualification and author holds remain intact.\n'
plan.write_bytes(old+entry.encode());assert plan.read_bytes().count(b'\r\n')==498
handoff=root/'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'
with handoff.open('ab') as f:f.write(('\n## 11. Integration verification checkpoint, 9 November\n\n'+pointer+'\n\nThe local solver package directory was absent again. Reuse of the approved retained wheels restored Clarabel 0.11.1; the cause remains unknown. Initial suite: 6 skips; final suite: all 266 tests pass, no skips. Manifest valid, 75 identities checked; production_ready remains false. Retention counter: '+str(ret['new_payload_bytes_since_audit'])+' bytes since audit, including a conservative ASP install/archive charge. Original install/smoke timing and deleted output sizes remain unknown. Recheck imports before the next owned production step.\n').encode())
print(json.dumps(dict(owners=len(j['owners']),owned_seconds=used,remaining_seconds=cl['owned_seconds_remaining'],new_bytes=charge,output_remaining=cl['new_output_bytes_remaining'],retention_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free,files=len(rows)+1),indent=2))
