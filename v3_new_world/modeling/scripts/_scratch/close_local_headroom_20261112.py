"""Close approved layouts and the diagnosed local-headroom continuation.
REUSE CHECK: close_connectivity_20261112.py and close_carver_layout_20261112.py
supply exact owner receipts, immutable backups, CAS publication and fixed-point
payload accounting. Extend that protocol without changing retained terrain.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';D=B/'dcr12'
O=B/'local_headroom_checkpoint_20261112'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ident=lambda p:dict(path=p.relative_to(R).as_posix(),sha256=sha(p))
def write(p,raw):
    t=p.with_name(p.name+'.headroom-close.tmp')
    with t.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(t,p)
def save(p,d):
    old=p.read_bytes() if p.exists() else b'';s=json.dumps(d,indent=2,ensure_ascii=False)+'\n'
    if b'\r\n' in old:s=s.replace('\n','\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+s.encode())
lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];j,ret=read(lp),read(rp)
fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
start_seconds,start_bytes=1385.,5075666198
assert len(j['owners'])==834 and cl['owned_seconds_remaining']==start_seconds and cl['new_output_bytes_remaining']==start_bytes
assert j['candidate_attempts_used']==12 and cl['comparison_layouts_used_cumulative']==124 and cl['comparison_layouts_remaining']==0
known={Path(x['result']).resolve() for x in j['owners']}
paths=[p for p in sorted(D.glob('*_owner.result.json')) if p.resolve() not in known];assert len(paths)==15
owners=[];jobfolders=[];files=set()
for p in paths:
    d=read(p);assert d['accounting']['active_processes']==0 and (d['state'],d['exit_code'])==('WORKER_EXITED',0)
    start=Path(d['start_record']);st=read(start);assert d['elapsed_seconds']<=st['limits']['wall_seconds']+1
    owners.append(dict(result=str(p),seconds=d['elapsed_seconds'],state=d['state'],active_processes=0,peak_memory_bytes=d['accounting']['reported_peak_job_memory_bytes']))
    jobfolders.append(Path(st['out']).parent);files.update((p,start));lock=p.with_name(p.name.replace('.result.json','.lock'))
    if lock.exists():files.add(lock)
charged=sum(x['seconds'] for x in owners);assert charged<690
remaining=round(start_seconds-charged,2)
tests=read(D/'tests_r2/out/TESTS.json');assert tests['passed'] and tests['tests_run']==371 and not tests['skipped']
for item in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/item['path'])==item['sha256']
candidate=D/'candidate_r6/out/REPORT.json';verified=D/'verify_r5/out/REPORT.json';c,v=read(candidate),read(verified)
assert c['status']=='COMPUTED_UNREVIEWED' and not c['scientific_acceptance'] and not c['real_unit_generated']
assert v['verification_passed'] and v['candidate_drainage_pass'] and v['candidate_report_sha256']==sha(candidate)
assert all(v['local_initialization'].values())
for i in (4,5,6):
    state=read(D/f'candidate_r{i}/out/REPORT.json')
    for rel,h in state['profile']['code'].items():
        p=D/f'adapter_candidate_r{i}.py' if i<6 and rel=='ChatGPT/world_model/district_carver.py' else R/rel
        assert sha(p)==h,(i,rel)
    for item in state['profile']['inputs'].values():assert sha(R/item['path'])==item['sha256']
assert read(D/'candidate_r5/out/REPORT.json')['status']=='COMPUTED_FAILED_DIAGNOSTICS'
approvals=[B/'connectivity_layout_approval_20261112/APPROVAL.json',B/'local_headroom_layout_approval_20261112/APPROVAL.json']
assert [read(p)['author_reply'] for p in approvals]==['Approved and proceed','Approve one layout']
plates=[]
for folder,approval,renderer in zip(('render_r1','localrender_r1'),approvals,('render_connectivity_review_20261112.py','render_local_headroom_review_20261112.py')):
    out=D/folder/'out';r=read(out/'RENDER.json');p=out/'REVIEW.png'
    assert sha(p)==r['image_sha256'] and r['renderer']==sha(R/'v3_new_world/modeling/scripts/_scratch'/renderer)
    assert read(approval)['candidate_report_sha256']==r['candidate_report_sha256'] and read(approval)['renderer_sha256']==r['renderer']
    plates.append(dict(image=ident(p),render=ident(out/'RENDER.json'),approval=ident(approval)))
O.mkdir(exist_ok=False)
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
stamp=datetime.now(timezone.utc).isoformat();record=R/'ChatGPT/world_model/DISTRICT_CONNECTIVITY_REPAIR_2026-11-12.md'
review=dict(schema='carver-visual-review-v2',written_utc=stamp,reviewer='Codex visual inspection',plates=plates,
    held_candidate='dcr12/candidate_r4',held_observation='Widespread parallel horizontal and diagonal channels after global amplitude reduction.',
    current_candidate=ident(candidate),disposition='OBSERVED_COMPONENT_DEFECT_REPAIRED_DISTRICT_MORPHOLOGY_UNQUALIFIED',
    observations=['The widespread parallel-channel artifact is substantially reduced at unchanged scale, tint and light.',
        'Branching varies across the domain and local hills/valleys remain visible through dissection.',
        'Straight reaches remain beside the manufactured central fixed channel, including a narrow parallel incision.'],
    next='Bind actual real-unit editable extent, authored course and Palan Sea receiving continuation; prepare measured variable-metric/scaling and morphology/novelty checks before requesting generation.',
    scientific_acceptance=False,author_terrain_acceptance=False,real_unit_generated=False)
save(O/'VISUAL_REVIEW.json',review)
pointer=('**12 November - local receiving-bound correction reviewed; real-unit binding remains next.** '
    'Two explicitly approved comparison layouts are complete. The first holds v134 for widespread parallel channels; the second shows v136/v17 substantially reduces that artifact while retaining 91.15 percent of requested perturbation RMS. '
    'Independent readback verifies zero pits, every cell reaching declared outlets, exact 1,274 fixed cells, bounded initial adjustments and no final conditioning raises; maximum connectivity cut 11.19 m. '
    'Straight reaches beside the manufactured fixed channel remain visible. This is an inspected component repair, not Earth-matched district morphology, novelty, physical erosion or Lishan/Palantine acceptance. '
    f'All 15 new owners closed; 371 local tests pass, zero skips; {remaining:.2f} seconds remain. '
    'Two candidates charged including retained r5 precision failure: attempts 14/14, zero remain. Layouts 126/126, zero remain. '
    'The actual control-support masks for authored protection/water are empty, and the locator is not an editable domain. Register accepted course and receiving continuation before any real-unit run; no new acquisition is indicated. '
    'Record and plates: ChatGPT/world_model/DISTRICT_CONNECTIVITY_REPAIR_2026-11-12.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
base=record.read_bytes()+('\n## Closed continuation\n\n'+pointer+'\n').encode();write(record,base)
(O/'PR_BODY.md').write_text('The previous connectivity fix reduced all initial relief to satisfy the tightest receiving-height constraint. Its approved comparison exposed widespread parallel, grid-aligned channels. This preserves positive seed relief and bounds negative excursions locally, retaining 91.15% of the requested perturbation RMS. A separate adaptive trigger repairs equal or sub-resolution edges before float32 retention; default hybrid behavior stays unchanged. Previous versions and the failed intermediate candidate are preserved.\n\nIndependent saved-array checks verify zero pits, all cells reaching original outlets, exact fixed controls and no final connectivity raises. Maximum additional cut is 11.19 m. The second approved comparison shows the widespread parallel artifact substantially reduced; straight reaches remain beside the manufactured fixed channel. Initial negative excursions are adjusted upward explicitly (maximum 28.20 m, mean 0.93 m), separate from cut-only final conditioning. This remains a component experiment, not qualified district morphology, novelty, physical erosion or real Lishan/Palantine terrain.\n\nValidation: 371 local tests pass, zero skips, under the 300-second cap. Regressions cover locality, analytical bounds, unchanged positive seed relief, fixed-cell preservation and the equal-edge failure with exact default behavior. Independent verification reconstructs the original seed field and checks all reported adjustments, raw routes and complete descriptor support. Two approved layouts and two candidate attempts are fully reconciled; no source download or installation. Real-unit course, edit-domain, receiving-shore and variable-metric/scaling bindings remain next.\n\nGenerated with Codex.\n',encoding='utf-8')
code=['ChatGPT/world_model/district_carver.py','ChatGPT/world_model/tests/test_district_connectivity.py','README.md','ChatGPT/world_model/TESTING.md']+[
    f'v3_new_world/modeling/scripts/l3_plains_stage_v{i}.py' for i in (135,136)]+['v3_new_world/modeling/scripts/l3_drainage_integrity_v17.py']
extras=['v3_new_world/modeling/scripts/_scratch/'+p for p in ('run_connectivity_step_20261112.ps1','prepare_connectivity_20261112.py','verify_connectivity_20261112.py','diagnose_directional_drainage_20261112.py','render_local_headroom_review_20261112.py')]+[
    'v3_new_world/modeling/scripts/_s12_patchers/'+p for p in ('make_plains_stage_v135.py','make_plains_stage_v136.py','make_drainage_integrity_v17.py')]
files.update({R/p for p in docs+code+extras}|{record,Path(__file__).resolve(),D/'adapter_candidate_r4.py',D/'adapter_candidate_r5.py',*approvals})
for folder in [O,*jobfolders]:files.update(p for p in folder.rglob('*') if p.is_file())
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';size=charge=0
summary=dict(written_utc=stamp,owners_charged=len(owners),charged_seconds=charged,remaining_seconds=remaining,tests=371,skips=0,
    layouts_used=2,layouts_cumulative=126,layouts_remaining=0,terrain_attempts_used=2,terrain_attempts_cumulative=14,terrain_attempts_remaining=0,
    candidate=ident(candidate),verification=ident(verified),visual_review=ident(O/'VISUAL_REVIEW.json'),real_unit_generated=False,scientific_acceptance=False)
for _ in range(16):
    write(record,base+(f'\nContinuation compute: {charged:.6f} seconds; reconciled additional payload: {charge:,} bytes. Remaining: {remaining:.2f} seconds and {start_bytes-charge:,} bytes. All 15 new owners are closed. All worker exits succeeded; r5 remains a scientific drainage failure. Both approved layouts were inspected. No pre-owner execution failure, acquisition or real-unit generation.\n').encode())
    e=next(x for x in entries if x['path']==str(record));e.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_bytes=charge,remaining_bytes=start_bytes-charge);sr=(json.dumps(summary,indent=2)+'\n').encode()
    total=sum(x['bytes'] for x in entries)+len(sr)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest())],inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(x['bytes'] for x in entries)+len(sr)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,sr);assert charge<100000000
j['owners'].extend(owners);j['new_owned_seconds']+=charged
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=charged;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+charged,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+charged,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-charged,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['candidate_attempts_used']+=2;cl['terrain_attempts_used_cumulative']+=2;cl['terrain_attempts_remaining']-=2
j['new_layouts']+=2;al['comparison_layouts_cumulative_ceiling']=126;cl['comparison_layouts_used_cumulative']=126
cl['layout_note']+=' | 12 Nov two separately approved connectivity comparisons completed and inspected; ceiling 126, zero remain.'
j['local_headroom_checkpoint_20261112']=dict(record=str(record),summary=str(sp),inventory=str(ip),approvals=[str(p) for p in approvals],visual_review=str(O/'VISUAL_REVIEW.json'))
j['qualification_round_20261110']['next']=review['next'];j['status']='LOCAL_HEADROOM_COMPONENT_REVIEWED_REAL_UNIT_UNBOUND';fp['status']=j['status'];j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];assert [sha(lp),sha(rp)]==before,'Concurrent ledger change'
save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp))
assert ret['new_payload_bytes_since_audit']<50000000000;save(rp,ret);print(json.dumps(summary,indent=2))
