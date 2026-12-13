"""Parse/capture only the fixed12 JSON/XML metadata bodies for complete review."""
import difflib
import hashlib
import json
import ntpath
from pathlib import Path
import xml.etree.ElementTree as ET
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

SCOPE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/availabilityhash_r1/out/CEAROI_PHYS_LOG_availability-metadata-scope_v1.json')
EXPECTED='0abc8b980acbf7d4ec4834bab8464edd2f8011b687ee5a9120e65ae5d823f3fa'
def sha(b):return hashlib.sha256(b).hexdigest()
def pairs(items):
 result={}
 for key,value in items:
  assert key not in result,('DUPLICATE_JSON_KEY',key)
  result[key]=value
 return result
def main(a):
 assert declared.record()['declaration']['no_world_region']
 blob=SCOPE.read_bytes();assert sha(blob)==EXPECTED
 j=json.loads(blob);assert j['identities']==12 and j['path_count']==12
 groups={}
 for rec in j['records']:
  r=dict(rec);raw=Path(r['source_capture_path']).read_bytes();assert sha(raw)==r['sha256'] and len(raw)==r['bytes']
  text=raw.decode('utf-8-sig');ext=r['extensions'][0]
  if ext=='.json':
   data=json.loads(text,object_pairs_hook=pairs);text=json.dumps(data,ensure_ascii=False,indent=2)+'\n';parse='COMPLETE_JSON_PARSE_NO_DUPLICATE_KEYS'
  else:
   ET.fromstring(text);text=text.replace('\r\r\n','\n').replace('\r\n','\n');parse='COMPLETE_XML_PARSE_AND_FULL_RAW_TEXT_INCLUDING_COMMENTS'
  r.update(parse_status=parse,reading_representation_sha256=sha(text.encode('utf-8')),semantic_review='CAPTURED_NOT_READ')
  groups.setdefault(ntpath.basename(r['paths'][0]),[]).append((r,text))
 sections=[];records=[]
 for family,rs in sorted(groups.items()):
  previous=None
  for r,text in sorted(rs,key=lambda z:(len(z[1]),z[0]['sha256'])):
   body=text;baseline=None;mode='FULL_PARSED_METADATA_BODY'
   if previous:
    old,oldtext=previous;left=oldtext.splitlines(True);right=text.splitlines(True)
    matcher=difflib.SequenceMatcher(None,left,right);rebuilt=[]
    for tag,i0,i1,j0,j1 in matcher.get_opcodes():
     if tag=='equal':rebuilt.extend(left[i0:i1])
     elif tag in ('replace','insert'):rebuilt.extend(right[j0:j1])
    assert ''.join(rebuilt)==text
    delta=''.join(difflib.unified_diff(left,right,fromfile=old['sha256'],tofile=r['sha256'],n=5))
    if len(delta)<len(text):body=delta;baseline=old['sha256'];mode='COMPLETE_PARSED_METADATA_LITERAL_DELTA'
   r.update(family=family,mode=mode,baseline_sha256=baseline)
   sections.append((r['sha256'],'\nFAMILY '+family+'\nSHA256 '+r['sha256']+'\nPATH '+r['paths'][0]+'\nMODE '+mode+' ORDER_SIZE_SHA_NOT_AUTHORITY\n'+body));records.append(r);previous=(r,text)
 packets=[];content='';seen=set()
 def flush():
  nonlocal content,seen
  n=len(packets);p=a.out/f'CEAROI_PHYS_LOG_availability-metadata-reading-{n:03d}_v1.txt';p.write_text(content,encoding='utf-8')
  packets.append(dict(number=n,path=str(p),sha256=sha(p.read_bytes()),bytes=p.stat().st_size,characters=len(content),sources=sorted(seen)));content='';seen=set()
 for h,text in sections:
  for line in text.splitlines(True):
   while line:
    if len(content)==14000:flush()
    take=min(14000-len(content),len(line));content+=line[:take];line=line[take:];seen.add(h)
 if content:flush()
 result=dict(scope='FIXED12_METADATA_COMPLETE_PARSED_BODY_CAPTURE',parent_scope=str(SCOPE),parent_scope_sha256=EXPECTED,identities=12,
  source_bytes=sum(r['bytes'] for r in records),records=records,packets=packets,reading_characters=sum(p['characters'] for p in packets),
  full_parse_complete=True,literal_transition_reconstruction_checked=True,semantic_promotions=0,target_imports=0,target_executions=0,world_cells_read=0)
 p=a.out/'CEAROI_PHYS_LOG_availability-metadata-reading-index_v1.json';p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(dict(identities=12,packets=len(packets),characters=result['reading_characters'],modes={k:sum(r['mode']==k for r in records) for k in sorted({r['mode'] for r in records})},index_sha256=sha(p.read_bytes()))),flush=True)

if __name__=='__main__':dispatch(main)
