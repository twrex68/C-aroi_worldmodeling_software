"""Record audit identities, test observations, payload accounting and style QA."""
from pathlib import Path
import hashlib,json,re
from datetime import datetime,timezone
OUT=Path(__file__).parent;ROOT=OUT.parents[1]
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
paths=[
 'AGENTS.md','AUTHOR_DECISION_QUEUE.md',
 'consulting - claude/proposed_prompts/CEAROI_OPERATING_LAW.md',
 'ChatGPT/world_model/LP_PRODUCTION_INTEGRATION_PLAN_2026-11-07.md',
 'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md',
 'ChatGPT/world_model/LP_UNIT1_PREFLIGHT_2026-11-08.md',
 'ChatGPT/world_model/LP_RECEIVING_JOIN_SPEC_2026-11-08.md',
 'ChatGPT/world_model/LP_TEST_PLATE_MARINE_SCOPE_2026-11-08.md',
 'ChatGPT/world_model/TESTING.md',
 'ChatGPT/world_model/profiles/lp_production_manifest_v2.json',
 'ChatGPT/terrain_progress_audit_20261108/AUDIT.md',
 'ChatGPT/terrain_progress_audit_20261101/AUDIT.md',
 'ChatGPT/terrain_progress_audit_20261101/standing_source_annex_snapshot.md',
 'ChatGPT/terrain_progress_audit_20261101/SOURCE_DELTA.md',
 'v3_new_world/modeling/scripts/s13_complete_v10.py',
 'v3_new_world/modeling/scripts/c1_s12_medium_chain_v60.py',
 'v3_new_world/modeling/scripts/l3_plains_stage_v126.py',
 'v3_new_world/modeling/scripts/_scratch/receiving_join_fit_20261108_r5.py',
 'v3_new_world/modeling/scripts/_scratch/receiving_fit_water_interpretation_20261109.py',
 'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json',
 'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json',
 'ChatGPT/world_model/evidence/LP_R04_20261025/holistic_profile_integrity_20261103_r6/diagnostic_surface.npz',
 'ChatGPT/world_model/evidence/LP_R04_20261025/receiving_join_fit_view_20261108_r2/visual/comparison.png']
identities={p:{'sha256':sha(ROOT/p),'bytes':(ROOT/p).stat().st_size} for p in paths}
annex=(ROOT/paths[12]).read_text(encoding='utf-8-sig')
ids={prefix:len(set(re.findall(r'\b'+prefix+r'\d{'+str(width)+r'}\b',annex))) for prefix,width in [('U',2),('S',2),('D',3)]}
(OUT/'evidence_identities.json').write_text(json.dumps({'sources':identities,'annex_identifier_counts':ids},indent=2),encoding='utf-8')
test={'command':'python -B -m unittest world_model.tests.test_production_readiness',
 'interpreter':'C:/Users/Zakalwe/AppData/Local/Programs/Python/Python313/python.exe',
 'python':'3.13.9','numpy':'2.5.3','tests_run':15,'seconds':0.452,'failures':0,'errors':0,
 'scope':'Existing focused readiness tests, observed tool output; no claim of full local suite replay.',
 'readiness':'manifest valid, production_ready false, 72 identities checked, 12 blockers',
 'terrain_attempts':0,'layouts':0,'correction_plan_executed':False}
(OUT/'audit_checks.json').write_text(json.dumps(test,indent=2),encoding='utf-8')
qa=[]
for p in OUT.iterdir():
    if p.is_file() and p.suffix in ['.md','.txt','.json','.py']:
        content=p.read_text(encoding='utf-8-sig')
        if chr(0x2014) in content:qa.append(str(p))
report=(OUT/'REPORT.md').read_text(encoding='utf-8')
assert not qa,qa
assert all('## '+letter+'. ' in report for letter in 'ABCDEFGHIJ')
assert all('TA-'+str(i).zfill(3) in report for i in range(1,20))
account={'cutoff_utc':'2026-11-09T17:47:41Z','written_utc':datetime.now(timezone.utc).isoformat(),
 'scope':'All audit writes confined to this folder. No shared-ledger reconciliation performed.',
 'terrain_attempts':0,'comparison_layouts':0,'installs':0,'commits_pushes_merges':0,
 'em_dash_count':0,'sections_A_to_J_present':True,
 'payloads':[{'path':p.name,'bytes':p.stat().st_size,'sha256':sha(p)} for p in OUT.iterdir() if p.is_file() and p.name!='AUDIT_ACCOUNTING.json']}
account['new_payload_bytes_excluding_this_accounting_file']=sum(x['bytes'] for x in account['payloads'])
(OUT/'AUDIT_ACCOUNTING.json').write_text(json.dumps(account,indent=2),encoding='utf-8')
print(json.dumps({'report_bytes':(OUT/'REPORT.md').stat().st_size,'annex_ids':ids,'audit_payload_bytes':account['new_payload_bytes_excluding_this_accounting_file']+(OUT/'AUDIT_ACCOUNTING.json').stat().st_size,'style_check':'PASS','r6_hash':identities[paths[21]]['sha256']},indent=2))
