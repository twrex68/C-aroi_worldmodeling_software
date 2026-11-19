"""Record D-38 once, preserving the exact approved request and existing limits.
Administrative release only. Reuse hp17/ri16 ledger encoding and guarded writes.
"""
from datetime import datetime, timezone
from pathlib import Path
import hashlib,json,os
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def encode(v,old=b''):
    raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode('utf-8')
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    return (b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw
def new(p,v):
    with p.open('xb') as f:f.write(encode(v))
assert sha(D/'REQUEST.json')=='7b6b73996807927f9cee9612fbc055f8c0d535a836ca59133fe9b2f7be8cfaeb'
request=read(D/'REQUEST.json');stamp=datetime.now(timezone.utc).isoformat()
words='Yes, release attempt 23, one review layout and 0.7 GB, with the 16 GiB and 900-second limits and no automatic retries. Run it, verify the saved results and show me the comparison.'
approval=dict(schema='inland-50m-author-approval-v1',author_verbatim=words,written_utc=stamp,
    request=dict(path=(D/'REQUEST.json').relative_to(R).as_posix(),sha256=sha(D/'REQUEST.json')),
    execution_authorized=True,scope_release=request['requested_guard_amendment'],full_suite_required_before_constructor=True,
    added_terrain_attempts=1,added_layouts=1,added_output_bytes=700000000,attempt_number=23,
    worker_memory_bytes=17179869184,generation_wall_seconds=900,automatic_retries=0,scientific_acceptance=False)
ledger_path=D.parent/'LP_R04_20261025/repair25_approved_cycle_20261101.json'
old=ledger_path.read_bytes();ledger=read(ledger_path)
assert 'level_real_release_20261117' not in ledger
assert ledger['candidate_attempts_used']==ledger['candidate_attempts_max']==22
allowance=ledger['production_focused_plan_20261106']['allowance_replacement_20261108'];balance=allowance['close_20261109']
assert balance['comparison_layouts_used_cumulative']==198 and allowance['comparison_layouts_cumulative_ceiling']==158
assert balance['new_output_bytes_remaining']==170966889
(D/'before/release_ledger.json').write_bytes(old)
new(D/'APPROVAL.json',approval)
new(D/'CONTROL.json',dict(run_id='rl17',author=words,written_utc=stamp,terrain_attempts_authorized=1,layouts_authorized=1,
    attempts_started=0,layouts_started=0,storage_released=True,storage_author_verbatim=words,
    memory_bytes=17179869184,jobs=[]))
ledger['candidate_attempts_max']=23
allowance['comparison_layouts_cumulative_ceiling']=159
balance['comparison_layouts_remaining']=1  # One new explicit release; historical overrun stays 40.
balance['new_output_bytes_remaining']+=700000000
allowance['new_output_bytes_remaining_at_record']+=700000000
ledger['level_real_release_20261117']=dict(approval=str(D/'APPROVAL.json'),request_sha256=sha(D/'REQUEST.json'),
    author_verbatim=words,attempt=23,new_layouts=1,credited_output_bytes=700000000,credited_once=True,
    previous_attempts_used=22,previous_layouts_used=198,previous_layout_allowance=158,
    limits=dict(memory_bytes=17179869184,wall_seconds=900,automatic_retries=0),state='RELEASED_NOT_STARTED')
ledger['written_utc']=stamp
assert ledger_path.read_bytes()==old
temporary=ledger_path.with_name(ledger_path.name+'.rl17-release.tmp')
with temporary.open('xb') as f:f.write(encode(ledger,old));f.flush();os.fsync(f.fileno())
os.replace(temporary,ledger_path)
print(json.dumps(dict(approval=approval['request'],attempt_max=23,new_layout_allowance=159,output_remaining=balance['new_output_bytes_remaining'])))
