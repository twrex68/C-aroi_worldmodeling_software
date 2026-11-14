"""Reserve the bounded audit follow-up; reconcile existing audit time at close."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,v):
    assert not p.exists();p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1139 and cl['owned_seconds_remaining']==67.54 and cl['new_output_bytes_remaining']==619190427
assert j['candidate_attempts_used']==j['candidate_attempts_max']==20 and cl['comparison_layouts_remaining']==0
audit=R/'ChatGPT/terrain_progress_audit_20261114'
files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(audit.iterdir()) if p.is_file()]
seconds=sum(read(audit/name)['seconds'] for name in ('independent_direction_check.json','independent_forest_agreement.json'))
assert round(seconds,2)==34.15 and not any('af14' in s for s in j['new_payload_inventories'])
stamp=datetime.now(timezone.utc).isoformat()
save(D/'AUDIT_INTAKE.json',dict(written_utc=stamp,files=files,reported_advisory_seconds=seconds,
    timing_precision='Two hundredth-second rounded durations reported by the external auditor; no owned-process receipts.',
    already_charged=False,credit=0,prior_approximately_637_second_gap='Not newly charged, not treated as missing execution, unchanged historical accounting.',
    integrating_scope='Adopt the delivered audit recommendations within standing bounded-diagnosis authority; no new production or real-terrain release.'))
save(D/'CONTROL.json',dict(run_id='af14',written_utc=stamp,status='APPROVED_UNSTARTED',
    reservation_owned_seconds=28,reservation_output_bytes=5000000,network_bytes_cap=0,mandatory_test_reserve_seconds=0,
    starting_owned_seconds=67.54,starting_output_bytes=619190427,audit_advisory_seconds_to_charge=seconds,
    spendable_after_audit_seconds=33.39,preparation_cap_seconds=2.5,
    ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),aggregate_cpu_count=4,memory_bytes=2147483648,
    min_free_C_bytes=68719476736,layouts_authorized=0,terrain_attempts_authorized=0,attempts_started=0,render_jobs_started=0,
    jobs=[],unowned_failed_launch_seconds=0,production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')))
(D/'check_test_scope.py').write_text((D.parent/'pd14/check_test_scope.py').read_text(),encoding='utf-8')
(D/'run_job.ps1').write_text((D.parent/'pd14/run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/pd14','evidence/af14'),encoding='utf-8')
print('Reserved 28 owned seconds after the 34.15-second reported audit charge; zero new credits.')
