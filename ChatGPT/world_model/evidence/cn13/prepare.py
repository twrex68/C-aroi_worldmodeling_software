"""Reserve the authorized continuation from existing resources, with no increase."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);cl=j['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']
assert cl['owned_seconds_remaining']==341.27 and cl['new_output_bytes_remaining']==3761110082
assert cl['comparison_layouts_remaining']==0 and j['candidate_attempts_used']==15
assert not (D/'CONTROL.json').exists()
ctl=dict(run_id='cn13',author='Proceed',written_utc=datetime.now(timezone.utc).isoformat(),
 purpose='Inspect the leading mapped fan, register local sector observations and determine actual complete measurement support without admitting a source.',
 reservation_owned_seconds=340,reservation_output_bytes=80000000,mandatory_test_reserve_seconds=300,
 starting_owned_seconds=341.27,starting_output_bytes=3761110082,ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),
 aggregate_cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736,layouts_authorized=0,terrain_attempts_authorized=0,
 jobs=[],unowned_failed_launch_seconds=0,production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json'),
 stages=[dict(id='focused_image',seconds=20),dict(id='local_support_checks',seconds=10),dict(id='independent_verification',seconds=10),dict(id='complete_local_suite',seconds=300)],
 reuse_check='Searched reference_use.py, district_descriptors.py and retained cf13 readers for complete windows, sectors and imagery. Reuse the owned wrapper and cf13 focused image reader as a parameterized successor because closed evidence is immutable. Reuse the existing descriptor support helpers for diagnostics; no parallel production framework.',
 stop_conditions=['Reserve the full 300-second test cap','No new layout or terrain attempt','Keep unsupported roles unqualified','Do not enlarge the study or acquire new elevation'])
(D/'CONTROL.json').write_text(json.dumps(ctl,indent=2)+'\n',encoding='utf-8')
s=(R/'ChatGPT/world_model/evidence/cf13/run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/cf13','evidence/cn13')
(D/'run_job.ps1').write_text(s,encoding='utf-8')
print(json.dumps({k:ctl[k] for k in ('run_id','reservation_owned_seconds','reservation_output_bytes','starting_owned_seconds')},indent=2))

