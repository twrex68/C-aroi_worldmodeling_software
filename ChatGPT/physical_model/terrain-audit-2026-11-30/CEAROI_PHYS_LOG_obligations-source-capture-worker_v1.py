"""Capture only two exact pending obligations identities, retaining unavailable debt."""
import hashlib
import json
import ntpath
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
SCOPE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/obligationsscope_r1/out/CEAROI_PHYS_LOG_obligations-source-scope_v1.json')
ROOTS={'PROJECT':Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding'),'FSTORE':Path('F:/LP-terrain')}
def sha(b):return hashlib.sha256(b).hexdigest()
def main(a):
 assert declared.record()['declaration']['no_world_region']
 blob=SCOPE.read_bytes();assert sha(blob)=='c13cbfb98d31bf0e000f07871cf638b0daffb870d34fdbd9b60614f306cd0a5c'
 j=json.loads(blob);assert len(j['pending'])==2
 rows=[];packets=[]
 for r in j['pending']:
  attempts=[];found=None
  for alias in sorted(r['aliases'],key=lambda s:(not s.startswith('PROJECT:.claude/worktrees/obligations-registry/'),len(s),s)):
   root,rel=alias.split(':',1)
   if root not in ROOTS:continue
   ordinary=ROOTS[root]/rel.replace('\\','/');path=Path('\\\\?\\'+ntpath.abspath(str(ordinary)))
   try:raw=path.read_bytes()
   except OSError as exc:attempts.append(dict(alias=alias,path=str(ordinary),error=repr(exc)));continue
   check=dict(alias=alias,path=str(ordinary),observed_sha256=sha(raw),observed_bytes=len(raw),matches=sha(raw)==r['sha256'] and len(raw)==r['bytes']);attempts.append(check)
   if check['matches']:found=(ordinary,raw);break
  row=dict(r,capture_attempts=attempts)
  if found:
   p,raw=found;original=a.out/('CEAROI_PHYS_LOG_obligations-original-'+r['sha256']+'_v1.py');original.write_bytes(raw)
   text=raw.decode('utf-8-sig').replace('\r\r\n','\n').replace('\r\n','\n')
   packet=a.out/f'CEAROI_PHYS_LOG_obligations-reading-{len(packets):03d}_v1.txt';packet.write_text('FAMILY '+r['family']+'\nSHA256 '+r['sha256']+'\nPATH '+str(p)+'\nFULL_EXACT_BODY\n'+text,encoding='utf-8')
   row.update(availability='EXACT_FROZEN_BYTES_CAPTURED',captured_from=str(p),source_capture_path=str(original),reading_packet=str(packet))
   packets.append(dict(path=str(packet),sha256=sha(packet.read_bytes()),bytes=packet.stat().st_size,source_sha256=r['sha256']))
  else:row.update(availability='NO_MATCHING_BYTES_AT_ORIGINAL_ALIASES',semantic_review='UNAVAILABLE_FROZEN_IDENTITY_NOT_READ',debt='Original epoch hash remains unavailable; no speculative reconstruction or outside search performed.')
  rows.append(row)
 result=dict(scope='FIXED_TWO_PENDING_OBLIGATIONS_IDENTITIES',source_scope=str(SCOPE),source_scope_sha256=sha(blob),records=rows,packets=packets,
  captured=sum(r['availability']=='EXACT_FROZEN_BYTES_CAPTURED' for r in rows),unavailable=sum(r['availability']!='EXACT_FROZEN_BYTES_CAPTURED' for r in rows),
  audited_target_imports=0,audited_target_executions=0,world_cells_read=0,shared_writes=0)
 p=a.out/'CEAROI_PHYS_LOG_obligations-capture_v1.json';p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(dict(captured=result['captured'],unavailable=result['unavailable'],capture_sha256=sha(p.read_bytes()))),flush=True)
if __name__=='__main__':dispatch(main)
