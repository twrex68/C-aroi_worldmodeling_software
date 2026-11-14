"""Continue dependency repair and analytical scale checks within existing resources."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    assert not p.exists(),p
    p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);cl=j['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']
assert len(j['owners'])==1098 and cl['owned_seconds_remaining']==54.46 and cl['new_output_bytes_remaining']==3049831647
stamp=datetime.now(timezone.utc).isoformat()
save(D/'APPROVAL.json',dict(author_verbatim='Proceed with work, focus on shortest viable path to producing 50m resolution terrain for lishan and Palatine and associated sea areas.',written_utc=stamp,
    added_seconds=0,added_bytes=0,added_attempts=0,added_layouts=0,
    late_si14_reply='Same 200-second continuation already credited in sv14; not credited twice.',
    scope='Repair explicit helper custody; focused regression and temporary analytical scale proof; prepare plate-critical continuation.'))
save(D/'CONTROL.json',dict(run_id='fm14',written_utc=stamp,reservation_owned_seconds=54,reservation_output_bytes=50000000,
    starting_owned_seconds=54.46,starting_output_bytes=3049831647,ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),
    mandatory_test_reserve_seconds=0,full_suite_pending=True,publication_held=True,aggregate_cpu_count=4,
    memory_bytes=17179869184,min_free_C_bytes=68719476736,jobs=[],unowned_failed_launch_seconds=0,
    layouts_authorized=0,terrain_attempts_authorized=0,
    production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')))
s=(R/'ChatGPT/world_model/evidence/sv14/run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/sv14','evidence/fm14')
(D/'run_job.ps1').write_text(s,encoding='utf-8')
def replace(rel,old,new):
    p=R/rel;raw=p.read_bytes();a=old.encode();b=new.encode()
    if b'\r\n' in raw:a=a.replace(b'\n',b'\r\n');b=b.replace(b'\n',b'\r\n')
    assert raw.count(a)==1,rel
    p.write_bytes(raw.replace(a,b))
replace('ChatGPT/world_model/district_carver.py',
    "REAL_BOUNDED_CODE_PATHS = METRIC_CODE_PATHS + (\n    'v3_new_world/modeling/scripts/l3_plains_stage_v144.py',",
    "REAL_BOUNDED_CODE_PATHS = METRIC_CODE_PATHS + (\n    'v3_new_world/modeling/scripts/l3_plains_stage_v141.py',\n    'v3_new_world/modeling/scripts/l3_plains_stage_v144.py',")
replace('ChatGPT/world_model/tests/test_scoped_requested_execution.py',
    "            for rel in REAL_BOUNDED_CODE_PATHS:",
    "            helper_rel='v3_new_world/modeling/scripts/l3_plains_stage_v141.py'\n            for rel in set(REAL_BOUNDED_CODE_PATHS)|{helper_rel}:")
replace('ChatGPT/world_model/tests/test_scoped_requested_execution.py',
    "            self.assertLessEqual(blob.stat().st_size,request['journal_blob_cap_bytes'])",
    """            self.assertLessEqual(blob.stat().st_size,request['journal_blob_cap_bytes'])
            # Called geometry must stay bound for fresh execution and resume.
            helper=root/helper_rel;original=helper.read_bytes()
            helper.write_bytes(original+b' changed')
            with patch.object(scoped,'carve_reference_district_feasible',side_effect=AssertionError('changed helper reached constructor')):
                for dest,resume in ((root/'changed_helper',False),(root/'out',True)):
                    with self.assertRaisesRegex(ContractError,'Changed component code: '+helper_rel):
                        execute(root/'profile.json',root,dest,resume=resume)
            self.assertFalse((root/'changed_helper').exists())
            self.assertEqual(hashlib.sha256(blob.read_bytes()).hexdigest(),commit['blob']['sha256'])
            helper.write_bytes(original)""")
print('fm14 reserved 54 existing seconds; no credit. Helper and regression patched byte-exactly.')
