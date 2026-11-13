"""Record an external CI refusal using cq13 metadata-only accounting."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'publication_hold'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,raw):
    t=p.with_name(p.name+'.cnhold.tmp')
    with t.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(t,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
assert not O.exists();O.mkdir()
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];j,ret=read(lp),read(rp);al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert cl['owned_seconds_remaining']==196.45 and cl['new_output_bytes_remaining']==3703435627 and len(j['owners'])==974
stamp=datetime.now(timezone.utc).isoformat()
hold=dict(written_utc=stamp,status='EXTERNAL_GITHUB_ACCOUNT_HOLD_NO_JOBS_STARTED',pr='https://github.com/twrex68/C-aroi_worldmodeling_software/pull/66',
 scientific_commit='e2a918cce001ec45aea94a1ec2625fc4b66e94cb',runs=[43516670376,43516768131],checks=[132200251675,132200251312,132200585895,132200585432],
 github_annotation='The job was not started because recent account payments have failed or your spending limit needs to be increased. Please check the Billing & plans section in your settings.',
 observed_platforms=['ubuntu-latest','windows-latest'],job_steps=[],local_tests_passed=395,local_skips=0,merged=False,
 action='Account holder must resolve the GitHub billing/spending-limit refusal. Then rerun required exact-head CI, merge only after passing checks, and sync. No account settings were changed and no manual retry was issued.',
 next_pass_request='The separate +400 processing-second proposal remains unapproved and uncredited. This is not the GitHub account spending limit.')
save(O/'CI_HOLD.json',hold)
pointer=('**13 November publication hold - GitHub jobs refused before startup.** PR #66 carries the verified Canterbury fan-support work at e2a918cce; 395 local tests pass, zero skips. '
 'Both push and pull-request Windows/Linux jobs were refused before any steps ran. GitHub reports an account payment or spending-limit issue, not a test assertion. '
 'Leave the PR unmerged; resolve the account issue before rerunning exact-head checks, then merge/sync only if green. No account settings changed and no manual retry issued. '
 'The separate project request for +400 processing seconds remains pending; 196.45 owned seconds remain. Record: ChatGPT/world_model/evidence/cn13/publication_hold/CI_HOLD.json.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;shutil.copy2(p,O/('before_'+p.name));raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
paths=[Path(__file__),*O.glob('*'),*[R/x for x in docs]]
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in paths]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0;capacity=cl['new_output_bytes_remaining']
summary=dict(written_utc=stamp,administrative_metadata_only=True,owned_seconds_charged=0,remaining_seconds=196.45,numeric_arrays_unchanged=True,
 new_layouts=0,new_terrain_attempts=0,ci_jobs_started=0,pr_merged=False,approval_credited=False)
for _ in range(12):
    summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge);raw=(json.dumps(summary,indent=2)+'\n').encode()
    total=sum(x['bytes'] for x in entries)+len(raw)+size
    save(ip,dict(files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],inventory_bytes=size,new_payload_bytes=total))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(x['bytes'] for x in entries)+len(raw)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,raw);assert read(D/'checkpoint/CHECKPOINT.json')['new_payload_bytes']+charge<80000000
assert [sha(lp),sha(rp)]==before
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge
cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['canterbury_fan_support_20261113']['publication_hold']=str(O/'CI_HOLD.json');j['written_utc']=stamp;save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));save(rp,ret)
print(json.dumps(summary,indent=2))
