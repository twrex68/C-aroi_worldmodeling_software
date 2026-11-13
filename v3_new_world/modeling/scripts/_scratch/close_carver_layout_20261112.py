"""Reconcile the explicitly approved diagnostic layout and its visual hold.
REUSE CHECK: component closure's exact receipts, immutable ledger backups and
fixed-point byte inventory. No candidate array or code binding is rewritten.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'carver_layout_checkpoint_20261112'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,raw):
    t=p.with_name(p.name+'.layout-close.tmp')
    with t.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(t,p)
def save(p,d):
    old=p.read_bytes() if p.exists() else b'';s=json.dumps(d,indent=2,ensure_ascii=False)+'\n'
    if b'\r\n' in old:s=s.replace('\n','\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+s.encode())
lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==811 and cl['owned_seconds_remaining']==1600.22 and cl['new_output_bytes_remaining']==5087789974
assert cl['comparison_layouts_remaining']==0 and cl['comparison_layouts_used_cumulative']==123
approval=B/'carver_layout_approval_20261112/APPROVAL.json';assert read(approval)['author_reply']=='Approve one layout'
owner=B/'dcp12/render_r1_owner.result.json';receipt=read(owner)
assert receipt['state']=='WORKER_EXITED' and receipt['exit_code']==0 and receipt['accounting']['active_processes']==0
charged=receipt['elapsed_seconds'];assert charged<=60
out=B/'dcp12/render_r1/out';render=read(out/'RENDER.json');plate=out/'REVIEW.png'
assert sha(plate)==render['image_sha256'] and sha(B/'dcp12/candidate_r3/out/REPORT.json')==render['candidate_report_sha256']
assert sha(R/'v3_new_world/modeling/scripts/_scratch/render_carver_review_20261112.py')==render['renderer']
tests=read(B/'dcp12/tests_r2/out/TESTS.json');assert tests['passed'] and tests['tests_run']==357 and not tests['skipped']
for item in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/item['path'])==item['sha256']
candidate=read(B/'dcp12/candidate_r3/out/REPORT.json')
for rel,h in candidate['profile']['code'].items():assert sha(R/rel)==h
O.mkdir(exist_ok=False)
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
stamp=datetime.now(timezone.utc).isoformat();remaining=round(1600.22-charged,2);record=R/'ChatGPT/world_model/DISTRICT_CARVER_PROTOTYPE_2026-11-12.md'
review=dict(schema='carver-visual-review-v1',written_utc=stamp,reviewer='Codex visual inspection',
    approval_sha256=sha(approval),plate_sha256=sha(plate),candidate_report_sha256=render['candidate_report_sha256'],
    disposition='MORPHOLOGY_HELD',observations=['Straight parallel/comb-like flow paths appear in the largest filled pocket southwest of the fixed manufactured channel.',
    'The initial field, carved field and complete filling delta are visible at a shared scale; scalar-range overlap and raw outlet reachability do not resolve this artifact.'],
    next='Diagnose and correct valley connectivity/filling before applying the recipe to real-unit terrain.',
    author_terrain_acceptance=False,scientific_acceptance=False,terrain_regenerated=False)
save(O/'VISUAL_REVIEW.json',review)
pointer=('**12 November - approved carver layout inspected; morphology held.** '
    'Author: "Approve one layout". The saved 50 m manufactured component is rendered with unchanged house tint/light and explicit 2x shading exaggeration. '
    'The largest filled pocket shows straight, comb-like raw drainage, despite four descriptor ranges and raw outlet checks passing. '
    'Do not promote this recipe to realistic A1 terrain or apply it to Lishan/Palantine. Repair valley connectivity/filling first; bind real-unit controls independently. '
    'The saved candidate, source data and production holds are unchanged. No new terrain attempt or download. '
    f'The rendering owner is closed; {remaining:.2f} seconds remain. Layouts 124/124, zero available; attempts 8/14. '
    'The 357-test local pass still covers unchanged numerical code/tests. Record and plate: ChatGPT/world_model/DISTRICT_CARVER_PROTOTYPE_2026-11-12.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
base=record.read_bytes()+('\n## Approved layout close\n\n'+pointer+'\n').encode();write(record,base)
(O/'PR_BODY.md').write_text('The district generator previously had qualified measurements but no executable component consuming them without Earth patches. This adds an opt-in route in the existing plains producer and chain: seeded scalar conditioning, geometric dissection, explicit drainage conditioning and durable saved stages. Previous functions, default production holds and historical terrain pins remain unchanged.\n\nThe manufactured 50 m demonstration preserves fixed controls and its prescribed channel. Independent all-cell readback verifies raw receiving-boundary reachability and complete-window/segment measurements. Four descriptors overlap observed ranges, but filling raises some cells by 35.49 m. The author-approved diagnostic layout exposes comb-like drainage in the largest filled pocket, so morphology is explicitly held. This is a diagnostic component, not accepted A1 morphology, novelty or generated Lishan/Palantine terrain. Repair connectivity/filling before real-unit use.\n\nValidation: 357 local tests pass with zero skips. The numerical code and test identities remain unchanged after that run; the follow-up only adds the approved house-renderer layout, wrapper dispatch and review/accounting records. Coverage includes exact null behavior, unchanged inherited functions, actual CLI hold/dispatch, deterministic seeds, fixed-depression refusal, analytical relief scaling, checkpoint resume and changed-input refusal. Failed launches and the malformed initial CLI test probe remain retained and charged. One terrain attempt and one approved layout; no downloads or installations.\n\nGenerated with Codex.\n',encoding='utf-8')
files={R/p for p in docs+['README.md','v3_new_world/modeling/scripts/_scratch/render_carver_review_20261112.py',
    'v3_new_world/modeling/scripts/_scratch/run_carver_step_20261112.ps1']}|{record,Path(__file__).resolve(),approval,owner,B/'dcp12/render_r1_owner.start.json',B/'dcp12/render_r1_owner.lock'}
for folder in (O,B/'dcp12/render_r1'):files.update(p for p in folder.rglob('*') if p.is_file())
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';size=charge=0
summary=dict(written_utc=stamp,owned_seconds=charged,remaining_seconds=remaining,layouts_used=1,layouts_cumulative=124,
    layouts_remaining=0,terrain_attempts_used=0,terrain_attempts_cumulative=8,plate_sha256=sha(plate),visual_disposition='MORPHOLOGY_HELD')
for _ in range(16):
    write(record,base+(f'\nApproved rendering used {charged:.6f} seconds; reconciled additional payload {charge:,} bytes. Remaining: {remaining:.2f} seconds and {5087789974-charge:,} bytes.\n').encode())
    e=next(x for x in entries if x['path']==str(record));e.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_bytes=charge,remaining_bytes=5087789974-charge);sr=(json.dumps(summary,indent=2)+'\n').encode()
    total=sum(x['bytes'] for x in entries)+len(sr)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest())],
        inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(x['bytes'] for x in entries)+len(sr)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,sr);assert charge<30000000
j['owners'].append(dict(result=str(owner),seconds=charged,state=receipt['state'],active_processes=0,peak_memory_bytes=receipt['accounting']['reported_peak_job_memory_bytes']))
j['new_owned_seconds']+=charged;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=charged;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+charged,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+charged,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-charged,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['new_layouts']+=1;al['comparison_layouts_cumulative_ceiling']=124;cl['comparison_layouts_used_cumulative']=124
cl['layout_note']+=' | 12 Nov author approves one manufactured carver layout; completed and inspected, morphology held. Ceiling 124, zero remain.'
j['carver_layout_checkpoint_20261112']=dict(record=str(record),summary=str(sp),inventory=str(ip),approval=str(approval),visual_review=str(O/'VISUAL_REVIEW.json'))
j['qualification_round_20261110']['next']=review['next'];j['status']='CARVER_COMPONENT_MORPHOLOGY_HELD';fp['status']=j['status'];j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];assert [sha(lp),sha(rp)]==before
save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp))
assert ret['new_payload_bytes_since_audit']<50000000000;save(rp,ret);print(json.dumps(summary,indent=2))
