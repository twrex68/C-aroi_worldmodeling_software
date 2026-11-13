"""Record the author policy using the existing cn13 metadata-only accounting."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,raw):
    t=p.with_name(p.name+'.ltpolicy.tmp')
    with t.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(t,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];j,ret=read(lp),read(rp)
al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert cl['owned_seconds_remaining']==196.45 and cl['new_output_bytes_remaining']==3701391985 and len(j['owners'])==974
assert not O.exists();O.mkdir()
stamp=datetime.now(timezone.utc).isoformat()
att=R/'ChatGPT/world_model/attestations/20261113_cn13_local.json';a=read(att)
assert a['passed'] and a['tests_run']==395 and a['skips']==[]
assert read(D/'WORKFLOW_AFTER.json')['state']=='disabled_manually'
assert not (R/'.github/workflows/production-tests.yml').exists()
pointer=('**13 November author policy - local tests and committed attestations replace hosted CI.** '
 'Author directs removal of GitHub tests after exhausting Actions minutes and use of GitHub as version control with local-pass attestations. '
 'The single test workflow is disabled and removed; repository-wide Actions and billing settings are unchanged. '
 'The local full-suite gate remains. The existing cn13 pass records 395 tests, zero skips; tracked source/test identities match, with retrospective untracked-input limitations recorded explicitly. '
 'No new full-suite or Linux run is claimed for this metadata-only change. '
 'This supersedes the publication hold immediately below and earlier requirements to wait for hosted checks; merge/sync uses the applicable local attestation. '
 'Scientific holds, manifestv6 and the 50 m LP hold remain. No new terrain or layout; local balance remains 196.45 seconds. '
 'The separate +400-second science proposal is not approved or credited. '
 'Policy: ChatGPT/world_model/LOCAL_TEST_ATTESTATION_POLICY_2026-11-13.md. '
 'Attestation: ChatGPT/world_model/attestations/20261113_cn13_local.json.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;shutil.copy2(p,O/('before_'+p.name));raw=p.read_bytes()
    bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
extra=['README.md','ChatGPT/world_model/TESTING.md','ChatGPT/project_repository_20261009/VERSION_CONTROL.md',
       'ChatGPT/world_model/LOCAL_TEST_ATTESTATION_POLICY_2026-11-13.md','ChatGPT/world_model/attestations/README.md']
paths=sorted([p for p in D.iterdir() if p.is_file()]+list(O.glob('*'))+[R/x for x in docs+extra]+[att])
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in paths]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0;capacity=cl['new_output_bytes_remaining']
summary=dict(written_utc=stamp,administrative_metadata_only=True,owned_seconds_charged=0,remaining_seconds=196.45,
    production_inputs_changed=False,tests_rerun=False,existing_local_pass=395,skips=0,
    new_layouts=0,new_terrain_attempts=0,extra_processing_seconds_approved=0,
    hosted_test_workflow_state='disabled_manually',hosted_workflow_file_removed=True,repository_wide_actions_settings_changed=False,
    publication_gate='APPLICABLE_LOCAL_FULL_SUITE_ATTESTATION',scientific_production_hold_unchanged=True)
for _ in range(12):
    summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge);raw=(json.dumps(summary,indent=2)+'\n').encode()
    total=sum(x['bytes'] for x in entries)+len(raw)+size
    save(ip,dict(files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],inventory_bytes=size,new_payload_bytes=total))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(x['bytes'] for x in entries)+len(raw)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,raw)
assert [sha(lp),sha(rp)]==before
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge
cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['local_test_attestation_policy_20261113']=dict(record=extra[3],authority=str(D/'AUTHORITY.json'),attestation=str(att),
    attestation_sha256=sha(att),publication_gate=summary['publication_gate'],supersedes_hosted_ci_hold=True,
    additional_processing_seconds_approved=0,checkpoint=str(sp),inventory=str(ip))
j['written_utc']=stamp;save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));save(rp,ret)
print(json.dumps(summary,indent=2))
