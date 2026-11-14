"""Record author component acceptance; reserve a read-only header assessment."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    assert not p.exists(),p
    p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);cl=j['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']
assert len(j['owners'])==1091 and cl['owned_seconds_remaining']==132.68 and cl['new_output_bytes_remaining']==3067804841
plate=R/'ChatGPT/world_model/evidence/rr14/render_r1/out/REVIEW.png';render=read(plate.with_name('RENDER.json'));assert sha(plate)==render['image_sha256']
stamp=datetime.now(timezone.utc).isoformat()
save(D/'ACCEPTANCE.json',dict(author_verbatim='Accept the component improvement',written_utc=stamp,
    question='Are the horizontal terraces resolved while retaining appropriate district structure? This judges the manufactured component only; full-size construction, reference-bank qualification and novelty checks remain separate.',
    plate=dict(path=plate.relative_to(R).as_posix(),sha256=sha(plate)),candidate_blob_sha256=render['candidate_blob_sha256'],
    author_component_improvement_accepted=True,scope='The demonstrated v143 manufactured-component improvement',
    full_size_release=False,reference_bank_admission=False,novelty_qualified=False,physical_erosion_calibrated=False,
    added_seconds=0,added_bytes=0,added_attempts=0,added_layouts=0))
save(D/'CONTROL.json',dict(run_id='ca14',written_utc=stamp,reservation_owned_seconds=10,reservation_output_bytes=10000000,
    starting_owned_seconds=132.68,starting_output_bytes=3067804841,ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),
    aggregate_cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736,jobs=[],unowned_failed_launch_seconds=0,
    layouts_authorized=0,terrain_attempts_authorized=0,production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')))
s=(R/'ChatGPT/world_model/evidence/fp13/run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/fp13','evidence/ca14').replace('evidence/fr13/check_test_scope_v2.py','evidence/rp14/check_test_scope.py')
(D/'run_job.ps1').write_text(s,encoding='utf-8')
print('Component acceptance bound; read-only assessment uses existing resources')
