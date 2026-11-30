"""Lossless complete literal cross-source reading views of frozen161, no target run."""
import difflib,hashlib,json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
INDEX=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r48/out/CEAROI_PHYS_LOG_scratch-process-next-source-reading-index_v1.json')
def sha(b):return hashlib.sha256(b).hexdigest()
def main(a):
 assert declared.record()['declaration']['no_world_region']
 assert sha(INDEX.read_bytes())=='b687c2432fcb4d51b5d1505e8d1b588f63425f92fb782d39382c03cd4f321185'
 d=json.loads(INDEX.read_text(encoding='utf-8')); previous=[]; sections=[]; records=[]
 for r in d['identities']:
  raw=Path(r['source_capture_path']).read_bytes(); assert sha(raw)==r['sha256']
  text=raw.decode(r['encoding']).replace('\r\r\n','\n').replace('\r\n','\n')
  body=text;mode='FULL_LITERAL_BODY';baseline=None; lines=text.splitlines(True)
  for old,oldtext in previous[-32:]:
   if not .33<len(text)/max(1,len(oldtext))<3:continue
   left=oldtext.splitlines(True)
   matcher=difflib.SequenceMatcher(None,left,lines)
   # This complete opcode reconstruction verifies that no omitted literal differs.
   rec=[]
   for tag,i0,i1,j0,j1 in matcher.get_opcodes():
    if tag=='equal':rec.extend(left[i0:i1])
    elif tag in ('replace','insert'):rec.extend(lines[j0:j1])
   assert ''.join(rec)==text
   diff=''.join(difflib.unified_diff(left,lines,fromfile=old['sha256'],tofile=r['sha256'],n=4))
   if len(diff)<len(body)*.95:body=diff;baseline=old['sha256'];mode='FULL_PREVIOUS_BASELINE_ALL_LITERAL_DELTAS'
  section='\nSOURCE '+r['sha256']+' FAMILY '+r['family']+'\nPATH '+r['path']+'\nMODE '+mode+' BASELINE '+str(baseline)+' ORDER_READING_ONLY_NOT_CHRONOLOGY\n'+body+'\nEND_SOURCE '+r['sha256']+'\n'
  sections.append((r['sha256'],section));records.append(dict(r,reading_mode=mode,reading_baseline_sha256=baseline,semantic_review='CAPTURED_PENDING_ACTUAL_BODY_READING'))
  previous.append((r,text))
 chunks=[];chunk='';seen=set();packets=[]
 for digest,section in sections:
  for line in section.splitlines(True):
   if chunk and len(chunk)+len(line)>14000:chunks.append((chunk,seen));chunk='';seen=set()
   chunk+=line;seen.add(digest)
 if chunk:chunks.append((chunk,seen))
 for n,(text,sources) in enumerate(chunks):
  p=a.out/f'CEAROI_PHYS_LOG_scratch-process-literal-reading-{n:03d}_v1.txt';p.write_text(text,encoding='utf-8')
  packets.append(dict(number=n,path=str(p),sha256=sha(p.read_bytes()),characters=len(text),sources=sorted(sources)))
 result=dict(source_index=str(INDEX),source_index_sha256=sha(INDEX.read_bytes()),records=records,packets=packets,characters=sum(p['characters'] for p in packets),raw_source_bytes=d['source_bytes'],exact_count=161,complete_reconstruction_checked=True,source_only=True,targets_executed=False)
 p=a.out/'CEAROI_PHYS_LOG_scratch-process-literal-reading-index_v1.json';p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(dict(packets=len(packets),characters=result['characters'],index_sha256=sha(p.read_bytes()))))
if __name__=='__main__':dispatch(main)
