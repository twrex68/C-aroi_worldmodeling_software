"""Capture fixed138 exact bodies and lossless complete literal transitions only."""
import csv
import difflib
import hashlib
import json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
A=Path(__file__).parent
SCOPE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/refscope_r1/out/CEAROI_PHYS_LOG_reference-development-source-scope_v1.json')
ROOTS={'PROJECT':Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding'),'FSTORE':Path('F:/LP-terrain')}
def sha(b):return hashlib.sha256(b).hexdigest()
def main(a):
 assert declared.record()['declaration']['no_world_region']
 assert sha(SCOPE.read_bytes())=='b819d3256b601619d40c2af9712d31439177a8f2f9ad94aa70c0fbc2ec2a28d2'
 scope=json.loads(SCOPE.read_text(encoding='utf-8'));chunk=scope['chunks'][0];assert chunk['identities']==138 and chunk['source_bytes']==1042441
 shared=A/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
 with shared.open(encoding='utf-8-sig',newline='') as f:team=list(csv.DictReader(f))
 hashes={r['sha256'] for r in chunk['records']};overlap=[r for r in team if r['sha256'] in hashes]
 assert not overlap,overlap
 groups={};errors=[]
 for item in chunk['records']:
  r=dict(item);attempts=[]
  for alias in sorted(r['aliases'],key=lambda s:(not s.startswith('PROJECT:.claude/worktrees/obligations-registry/'),'/code_store/' in s,len(s),s)):
   root,rel=alias.split(':',1)
   if root not in ROOTS:continue
   p=ROOTS[root]/rel.replace('\\','/')
   try:raw=p.read_bytes()
   except OSError as e:attempts.append(dict(alias=alias,path=str(p),error=str(e)));continue
   if len(raw)!=r['bytes'] or sha(raw)!=r['sha256']:attempts.append(dict(alias=alias,path=str(p),error='FROZEN_HASH_OR_LENGTH_MISMATCH',sha256=sha(raw),bytes=len(raw)));continue
   break
  else:errors.append(dict(sha256=r['sha256'],attempts=attempts));continue
  retained=a.out/('CEAROI_PHYS_LOG_reference-development-original-'+r['sha256']+'_v1.txt');retained.write_bytes(raw)
  try:text=raw.decode('utf-8-sig');encoding='utf-8-sig'
  except UnicodeDecodeError:text=raw.decode('cp1252');encoding='cp1252'
  text=text.replace('\r\r\n','\n').replace('\r\n','\n')
  r.update(path=str(p),captured_from_alias=alias,source_capture_path=str(retained),encoding=encoding,normalized_utf8_sha256=sha(text.encode('utf-8')),capture_attempts=attempts,family=r['assignment_family'])
  groups.setdefault(r['family'],[]).append((r,text))
 if errors:(a.out/'CEAROI_PHYS_LOG_reference-development-capture-errors_v1.json').write_text(json.dumps(errors,ensure_ascii=False,indent=2),encoding='utf-8')
 assert not errors,errors
 sections=[];identities=[]
 for family,rs in sorted(groups.items()):
  prior=None
  for r,text in sorted(rs,key=lambda x:(len(x[1]),x[0]['sha256'])):
   mode='FULL_BASELINE';body=text;baseline=None
   if prior:
    old,oldtext=prior;left=oldtext.splitlines(True);right=text.splitlines(True);matcher=difflib.SequenceMatcher(None,left,right);reconstructed=[]
    for tag,i0,i1,j0,j1 in matcher.get_opcodes():
     if tag=='equal':reconstructed.extend(left[i0:i1])
     elif tag in ('replace','insert'):reconstructed.extend(right[j0:j1])
    assert ''.join(reconstructed)==text
    delta=''.join(difflib.unified_diff(left,right,fromfile=old['sha256'],tofile=r['sha256'],n=5))
    if len(delta)<len(text):mode='ALL_LITERAL_SOURCE_DELTAS';body=delta;baseline=old['sha256']
   sections.append((r['sha256'],'\nFAMILY '+family+'\nSOURCE '+r['sha256']+' '+r['path']+'\nMODE '+mode+' ORDER_SIZE_SHA_NOT_AUTHORITY\n'+body));identities.append(dict(r,mode=mode,baseline_sha256=baseline,semantic_review='CAPTURED_NOT_YET_READ'));prior=(r,text)
 packets=[];text='';seen=set()
 def flush():
  nonlocal text,seen
  n=len(packets);p=a.out/f'CEAROI_PHYS_LOG_reference-development-reading-{n:03d}_v1.txt';p.write_text(text,encoding='utf-8');packets.append(dict(number=n,path=str(p),bytes=p.stat().st_size,sha256=sha(p.read_bytes()),characters=len(text),sources=sorted(seen)));text='';seen=set()
 for h,section in sections:
  for line in section.splitlines(True):
   if text and len(text)+len(line)>15000:flush()
   text+=line;seen.add(h)
 if text:flush()
 result=dict(scope=scope['scope'],source_scope=str(SCOPE),source_scope_sha256=sha(SCOPE.read_bytes()),identity_count=len(identities),source_bytes=sum(r['bytes'] for r in identities),families=len(groups),identities=identities,packets=packets,characters=sum(p['characters'] for p in packets),errors=errors,normalized_delta_reconstruction_checked=True,excluded_predecessor_context=chunk['complete_predecessor_family_context'],shared_rows=len(team),shared_sha256=sha(shared.read_bytes()),target_imports=0,target_executions=0,world_cells_read=0,semantic_promotions=0)
 dest=a.out/'CEAROI_PHYS_LOG_reference-development-source-reading-index_v1.json';dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(dict(identities=len(identities),source_bytes=result['source_bytes'],families=len(groups),packets=len(packets),characters=result['characters'],errors=errors,index_sha256=sha(dest.read_bytes()))),flush=True)
if __name__=='__main__':dispatch(main)


