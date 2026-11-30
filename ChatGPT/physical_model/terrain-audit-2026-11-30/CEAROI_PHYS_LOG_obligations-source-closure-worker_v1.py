"""Reconcile fixed20 original source identities, one new body and one unavailable epoch."""
import collections
import hashlib
import json
import ntpath
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
SCOPE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/obligationsscope_r1/out/CEAROI_PHYS_LOG_obligations-source-scope_v1.json')
CAPTURE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/obligationscapture_r1/out/CEAROI_PHYS_LOG_obligations-capture_v1.json')
ROOTS={'PROJECT':Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding'),'FSTORE':Path('F:/LP-terrain')}
def sha(b):return hashlib.sha256(b).hexdigest()
def main(a):
 assert declared.record()['declaration']['no_world_region']
 sb=SCOPE.read_bytes();cb=CAPTURE.read_bytes()
 assert sha(sb)=='c13cbfb98d31bf0e000f07871cf638b0daffb870d34fdbd9b60614f306cd0a5c'
 assert sha(cb)=='ad7a7cc2668e03681b34eaf6a12764a18acbe284203bd9a7d3c3a8612c3dd6e7'
 s=json.loads(sb);c=json.loads(cb);records=[];new=next(r for r in c['records'] if r['availability']=='EXACT_FROZEN_BYTES_CAPTURED')
 assert new['sha256']=='c679b3f715bc4dd4f641174872e844dcc5a388c41f1dbb72ba9873a9f350fc62'
 b=Path(new['source_capture_path']).read_bytes();assert sha(b)==new['sha256'] and len(b)==5210
 for p in c['packets']:
  b=Path(p['path']).read_bytes();assert sha(b)==p['sha256'] and len(b)==p['bytes']
 for r in s['records']:
  alias_checks=[]
  for alias in r['aliases']:
   root,rel=alias.split(':',1)
   if root not in ROOTS:continue
   ordinary=ROOTS[root]/rel.replace('\\','/');p=Path('\\\\?\\'+ntpath.abspath(str(ordinary)))
   try:
    b=p.read_bytes();alias_checks.append(dict(alias=alias,path=str(ordinary),observed_sha256=sha(b),observed_bytes=len(b),frozen_hash_matches=sha(b)==r['sha256'] and len(b)==r['bytes']))
   except OSError as exc:alias_checks.append(dict(alias=alias,path=str(ordinary),error=repr(exc),frozen_hash_matches=False))
  if r['complete_evidence']:state='PRIOR_COMPLETE_BODY_EXACT_HASH';basis=r['complete_evidence']
  elif r['sha256']==new['sha256']:state='COMPLETE_LITERAL_BODY_READ';basis=[dict(source_capture_path=new['source_capture_path'],reading_packet=new['reading_packet'],semantic_note='Full5210bytebodyread: sourcepaint/registration masks, exact overlap and sample geometry, priorcandidate comparison, registryCSVselectedfields and D107blocking/place lookups. No verification/lookup executed; conservative shorevicinity does not establish lake/terrain elevations or fullCSVfield parity.')]
  else:state='UNAVAILABLE_FROZEN_IDENTITY_NOT_READ';basis=[next(x for x in c['records'] if x['sha256']==r['sha256'])]
  records.append(dict(r,semantic_review=state,evidence_basis=basis,fresh_alias_checks=alias_checks,any_frozen_alias_currently_matches=any(x['frozen_hash_matches'] for x in alias_checks)))
 result=dict(scope='ORIGINAL20_OBLIGATIONS_SOURCE_LOCATION_RECONCILIATION',source_scope=str(SCOPE),source_scope_sha256=sha(sb),capture=str(CAPTURE),capture_sha256=sha(cb),
  original_identities=20,original_source_bytes=133679,prior_complete_identities=18,new_complete_identities=1,new_complete_source_bytes=5210,
  unavailable_frozen_identities=1,unavailable_frozen_sha256='bfd892cd27216a3a9960fdd960524c6c200ee527700da01d71d02ec86c0015ca',unavailable_frozen_bytes=12862,
  records=records,current_frozen_hash_matching_identities=sum(r['any_frozen_alias_currently_matches'] for r in records),
  all_location_complete=False,shared_rows=s['shared_rows'],shared_sha256=s['shared_sha256'],approved168_map=s['recent_approved_map'],active138_scope=s['active_scope'],active_assignment_overlaps=s['active_assigned_identities'],
  target_executions=0,target_imports=0,registry_data_reads=0,lookup_commands_run=0,world_cells_read=0,shared_writes=0)
 dest=a.out/'CEAROI_PHYS_LOG_obligations-source-coverage_v1.json';dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:v for k,v in result.items() if k!='records'}),flush=True)
if __name__=='__main__':dispatch(main)
