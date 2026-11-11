"""Apply the explicit incremental author allowance with preserved old ledgers.
REUSE: close_priority_review_20261111.py atomic writes and checkpoint snapshots.
No acquisition, terrain admission or physical computation occurs here.
"""
from pathlib import Path
import datetime,hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'priority_qualification_approval_20261111';O.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def publish(p,raw):
 t=p.with_name(p.name+'.approval-tmp')
 with t.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.replace(t,p)
def save(p,j):
 old=p.read_bytes() if p.exists() else b'';nl='\r\n' if b'\r\n' in old else '\n';publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+(json.dumps(j,indent=2,ensure_ascii=False)+'\n').replace('\n',nl).encode())
p=B/'repair25_approved_cycle_20261101.json';j=read(p);assert len(j['owners'])==586
al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109'];assert cl['owned_seconds_remaining']==423.31 and cl['comparison_layouts_remaining']==0 and cl['new_output_bytes_remaining']==596663428
review=read(B/'district_priority_checkpoint_20261111/REVIEW.json')
for item in review['plates']:assert hashlib.sha256((R/item['path']).read_bytes()).hexdigest()==item['sha256']
assert hashlib.sha256((R/review['mask_path']).read_bytes()).hexdigest()==review['mask_sha256']
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for i,f in enumerate([p]+[R/d for d in docs]):shutil.copy2(f,O/f'before_{i}_{f.name}')
stamp=datetime.datetime.now(datetime.timezone.utc).isoformat();approval=dict(date='2026-11-11',written_utc=stamp,author_reply_verbatim='proceed',questions_record=review['questions_record'],interpretation='All three immediately preceding continuation questions approved; no scientific admission.',retain_proposed_mask_sha256=review['mask_sha256'],plates=review['plates'],added_owned_seconds=1200,added_layouts=6,added_output_bytes=500000000,newly_admitted_area_km2=0)
cl['owned_seconds_remaining']+=1200;cl['comparison_layouts_remaining']+=6;cl['new_output_bytes_remaining']+=500000000
al['owned_seconds_total']+=1200;al['owned_seconds_remaining_at_record']+=1200;al['comparison_layouts_cumulative_ceiling']+=6;al['new_output_bytes_total']+=500000000;al['new_output_bytes_remaining_at_record']+=500000000
j['priority_qualification_approval_20261111']=approval;j['status']='PRIORITY_QUALIFICATION_AUTHORIZED_NO_NEW_ADMISSION';j['written_utc']=stamp
save(O/'APPROVAL.json',approval);save(p,j)
pointer='**11 November author continuation - priority qualification approved.** The author answered "proceed" to retaining the exact Uruguay proposal for qualification, keeping Papua/Haiti priorities, and adding 1,200 owned seconds, six layouts and 500 MB. Authoritative allowance before new work: 1,623.31 owned seconds, 1,096,663,428 output bytes, six layouts (101/107); attempts 7/14. This is not admission of the 578.805625 km2 candidate. Current A1 admission stays 6,920.196875 km2. Approval binds the prior masks and plate hashes in evidence/LP_R04_20261025/priority_qualification_approval_20261111/APPROVAL.json. Work record: ChatGPT/world_model/PRIORITY_SOURCE_QUALIFICATION_2026-11-11.md. No composition, fitting, new footprint moves, external messages or stereo production is released.'
for d in docs:
 f=R/d;publish(f,pointer.encode()+b'\n\n'+f.read_bytes())
print(json.dumps(dict(remaining_seconds=cl['owned_seconds_remaining'],remaining_bytes=cl['new_output_bytes_remaining'],layouts_remaining=cl['comparison_layouts_remaining'])))
