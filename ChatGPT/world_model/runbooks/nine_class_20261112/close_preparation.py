"""Administrative CAS closure, reusing the established ledger/retention protocol."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, shutil

R=Path(__file__).resolve().parents[4]
P=Path(__file__).resolve().parent
B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
D=R/'ChatGPT/world_model/evidence/rbp12'
O=D/'checkpoint'
A=R/'consulting - claude/d3_20261112'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,raw):
    tmp=p.with_name(p.name+'.roster-close.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,value):
    prior=p.read_bytes() if p.exists() else b''
    raw=(json.dumps(value,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in prior:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if prior.startswith(b'\xef\xbb\xbf') else b'')+raw)

lp=B/'repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];j,ret=read(lp),read(rp)
fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==893 and cl['owned_seconds_remaining']==1231.45
assert cl['new_output_bytes_remaining']==4097648004 and j['candidate_attempts_used']==15
assert cl['comparison_layouts_used_cumulative']==127 and cl['comparison_layouts_remaining']==0
assert al['comparison_layouts_cumulative_ceiling']==127
check=read(D/'check_r1/out/CHECK.json');tests=read(D/'tests_r1/out/TESTS.json')
assert check['passed'] and check['advisory_extra_layouts']==40 and len(check['advisory_renders'])==53
assert tests['passed'] and tests['tests_run']==394 and tests['skipped']==[]
for item in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/item['path'])==item['sha256']
for item in check['package_files']:assert sha(R/item['path'])==item['sha256']
owners=[]
paths=sorted((A/'receipts').glob('*_owner.result.json'))+sorted(D.glob('*_owner.result.json'))
assert len(paths)==10
for p in paths:
    value=read(p);assert value['accounting']['active_processes']==0
    assert not any(old.get('result')==str(p) for old in j['owners'])
    owners.append(dict(result=str(p),seconds=value['elapsed_seconds'],state=value['state'],exit_code=value['exit_code'],
        active_processes=0,peak_memory_bytes=value['accounting']['reported_peak_job_memory_bytes'],
        source='claude_advisory' if p.is_relative_to(A) else 'codex_runbook_preparation'))
owned=sum(x['seconds'] for x in owners);pre_owner=1;charged=owned+pre_owner
remaining=round(cl['owned_seconds_remaining']-charged,2);capacity=cl['new_output_bytes_remaining']
assert remaining>=900,'Continuation reservation no longer fits; update runbooks before closure'
O.mkdir(exist_ok=False)
for i,path in enumerate((lp,rp)):shutil.copy2(path,O/f'before_{i}_{path.name}')
stamp=datetime.now(timezone.utc).isoformat()
record=R/'ChatGPT/world_model/NINE_CLASS_RUNBOOK_PREPARATION_2026-11-12.md'
pointer=('**12 November - full Codex roster runbooks and LP decisions integrated; execution not started.** '
    'Author: "prepare runbooks for codex", then "full instruction set". D1/D2 set LP shelves/coastal water to 250 m, deep basins to 1 km, for Libera/Kunis plus remaining shelf to the break; snapped polygons still need confirmation. '
    'D3 binds 43 D09 proposals, limits labelled fill to D09 A2-A5/D01/D15 with proof gate pending, and holds the full LP plate until the nine no-bank classes qualify; no two-pass placeholder build. '
    'D4 retains all stages on configured F: storage; D5 grants 60% aggregate production resources, not roster/proof budgets. '
    'T1-T8 define eleven banks; only D02-front, D02-hinterland, D05, D06, D07, D08, D11, D13, D16, D17-mouth and D17-lake may use the evidenced T6 minimum of five qualified examples. Sample/total-area and quality laws remain. '
    'Codex runner instructions replace the earlier Sonnet assignment for this package. No acquisition, terrain, roster layout or runner launch occurred. '
    f'394 local tests pass, zero skips; {remaining:.2f} seconds remain after exact advisory and preparation charges. '
    'D3 saved 53 renders, not only 13 final pages: cumulative layouts 180; 40 historical replacements remain an explicit allowance overrun. Eleven requested future roster layouts are scoped separately and not started. Attempts stay 15/15. '
    'Package: ChatGPT/world_model/runbooks/nine_class_20261112/README.md. Record: ChatGPT/world_model/NINE_CLASS_RUNBOOK_PREPARATION_2026-11-12.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    path=R/rel;raw=path.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(path,bom+pointer.encode()+nl*2+raw[len(bom):])
advisory_seconds=check['advisory_owned_seconds']+1
base=record.read_bytes()+(
    '\n## Closed preparation checkpoint\n\n'+pointer+'\n\n'+
    f'Exact advisory charge: {check["advisory_owned_seconds"]:.9f} owned seconds plus one pre-owner second = {advisory_seconds:.9f} seconds (the rounded handoff said 36.45). '
    'Both new preparation owners passed; all eight advisory owners are closed, including three retained failures. '
    'The complete local suite passed 394 tests with zero skips. The independent documentation check verified exact source-prompt copies, all package links, eleven bank IDs, policy values, advisory receipts, all 53 image headers/hashes and unchanged prior-candidate code identities. '
    'No new terrain, screening payload, roster page or runner agent was produced.\n').encode()
consulting_names=['2026-11-12_LP_TEST_PLATE_AUTHOR_DECISIONS.md','2026-11-12_NINE_CLASS_ROSTER_ACCELERATION.md',
    '2026-11-12_D3_DISTRICT_COVERAGE_DECISION_TREE.md','2026-11-12_LP_TEST_PLATE_SHORTEST_PATH.md']
files={R/x for x in docs+['README.md']}|{record}|{R/'consulting - claude'/n for n in consulting_names}
for folder in (P,D,A):files.update(p for p in folder.rglob('*') if p.is_file())
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0
wall=max(0,datetime.now(timezone.utc).timestamp()-(P/'AUTHOR_MASTER_PROMPT_SOURCE.md').stat().st_ctime)
summary=dict(written_utc=stamp,advisory_owned_seconds=check['advisory_owned_seconds'],advisory_pre_owner_seconds=1,
    new_preparation_owned_seconds=owned-check['advisory_owned_seconds'],total_charged_seconds=charged,remaining_seconds=remaining,
    owners_reconciled=10,tests=394,skips=0,new_terrain_attempts=0,new_layouts=0,
    advisory_rendered_layouts=53,advisory_final_layouts=13,advisory_unbudgeted_revisions=40,
    cumulative_layouts=180,recorded_layout_ceiling_after_original_requested_pages=140,prospective_roster_layout_scope=11,
    prospective_scope_executed=False,full_lp_plate_held=True,production_manifest_unchanged=True,
    package='ChatGPT/world_model/runbooks/nine_class_20261112/README.md',
    document_check=dict(path=(D/'check_r1/out/CHECK.json').relative_to(R).as_posix(),sha256=sha(D/'check_r1/out/CHECK.json')))
for _ in range(16):
    tail=(f'\nRemaining: **{remaining:.2f} processing seconds and {capacity-charge:,} output bytes**. The 900-second/500-MB continuation reservation fits; it has not been spent or launched. '
        'Layout accounting records 180 rendered against the prior ceiling plus 13 explicitly requested advisory pages (140), leaving 40 historical unbudgeted revisions. '
        'The eleven roster deliverables in the handoff have a separate prospective scope. On continuation the integrator issues those exact permits from a fresh baseline, preserving the historical overrun; no repeat source-content approval or retroactive waiver is implied.\n\n'
        f'Wall-clock spent: {wall:.1f} seconds in the measured package-authoring interval; earlier reading was not separately timed.\n'
        f'Compute and disk consumed: {charged:.9f} charged seconds (including advisory); {charge:,} newly inventoried bytes.\n'
        f'Files added or changed: {len(entries)+2} inventoried paths, including retained advisory evidence; file count is not a cap.\n'
        'Product value: complete Codex instructions and eleven bank assignments make the next roster round executable without repeating taxonomy decisions or admitting unqualified terrain.\n')
    write(record,base+tail.encode())
    row=next(x for x in entries if x['path']==record.relative_to(R).as_posix());row.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge)
    raw=(json.dumps(summary,indent=2)+'\n').encode();total=sum(x['bytes'] for x in entries)+len(raw)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],
        inventory_bytes=size,new_payload_bytes=total,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(x['bytes'] for x in entries)+len(raw)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,raw);assert 0<charge<100000000 and capacity-charge>500000000
j['owners'].extend(owners);j['new_owned_seconds']+=owned;j['unowned_failed_launch_seconds']+=1
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=charged;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+charged,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+charged,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-charged,2)
cl['terrain_attempts_used_cumulative']=15
cl['comparison_layouts_used_cumulative']=180;cl['comparison_layouts_remaining']=0
al['comparison_layouts_cumulative_ceiling']=140
cl['layout_note']+=' | 12 Nov Claude D3 reconciliation: 53 retained renders, 13 final requested pages and 40 unbudgeted superseded/partial pages. No historical waiver. Eleven future roster plates are a separate unstarted scope.'
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
next_work='On author continuation, execute prepared Codex roster Stages 1-3 for eleven banks and stop at one batch roster approval; no fine acquisition or terrain generation.'
j['nine_class_runbook_preparation_20261112']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),
    historical_layout_overrun=40,prospective_roster_layouts=11,roster_execution_started=False,next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']='CODEX_ROSTER_RUNBOOKS_PREPARED_FULL_LP_PLATE_HELD';fp['status']=j['status'];j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes']
assert ret['new_payload_bytes_since_audit']+charge<50000000000
assert [sha(lp),sha(rp)]==before,'Concurrent shared-ledger change'
save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));save(rp,ret)
print(json.dumps(summary,indent=2))
