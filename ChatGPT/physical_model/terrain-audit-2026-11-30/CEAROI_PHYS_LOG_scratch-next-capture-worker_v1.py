"""Read and retain only the frozen160 source texts, with complete literal deltas."""
import difflib
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

SCOPE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/scratchscope_r1/out/CEAROI_PHYS_LOG_scratch-next-source-scope_v1.json')
MAIN=Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding')
def sha(raw):return hashlib.sha256(raw).hexdigest()

def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(SCOPE.read_bytes())=='b7e280680bb03c7d57e1e7b2cf68d0f14189a5f38d2150a2b3f32e946f15de97'
    doc=json.loads(SCOPE.read_text(encoding='utf-8'));families={h:f['family'] for f in doc['families'] for h in f['hashes']}
    assert doc['exact_count']==160 and doc['source_bytes']==10265209
    groups={};errors=[]
    for source in doc['records']:
        r=dict(source);h=r['sha256'];attempts=[]
        for alias in sorted(r['aliases'],key=lambda p:(not p.startswith('PROJECT:.claude/worktrees/obligations-registry/'),len(p),p)):
            if not alias.startswith('PROJECT:'):continue
            p=MAIN/alias[8:].replace('\\','/')
            try:raw=p.read_bytes()
            except OSError as exc:attempts.append(dict(path=str(p),error=str(exc)));continue
            if sha(raw)!=h or len(raw)!=r['bytes']:
                attempts.append(dict(path=str(p),error='HASH_OR_LENGTH_MISMATCH',sha256=sha(raw),bytes=len(raw)));continue
            break
        else:errors.append(dict(sha256=h,attempts=attempts));continue
        custody=a.out/('CEAROI_PHYS_LOG_scratch-next-source-'+h+'_v1.txt');custody.write_bytes(raw)
        try:text=raw.decode('utf-8-sig');encoding='utf-8-sig'
        except UnicodeDecodeError:text=raw.decode('cp1252');encoding='cp1252'
        r.update(path=str(p),source_capture_path=str(custody),encoding=encoding,capture_attempts=attempts,family=families[h])
        groups.setdefault(r['family'],[]).append((r,text.replace('\r\r\n','\n').replace('\r\n','\n')))
    assert not errors,errors
    sections=[];identities=[]
    for family,members in sorted(groups.items()):
        # Size/SHA is only a reading order, not historical authority/version order.
        prior=None
        for r,text in sorted(members,key=lambda x:(len(x[1]),x[0]['sha256'])):
            mode='FULL_BASELINE';body=text;baseline=None
            if prior:
                old,oldtext=prior;left=oldtext.splitlines(True);right=text.splitlines(True)
                matcher=difflib.SequenceMatcher(None,left,right)
                reconstructed=[]
                for tag,i0,i1,j0,j1 in matcher.get_opcodes():
                    if tag=='equal':reconstructed.extend(left[i0:i1])
                    elif tag in ('replace','insert'):reconstructed.extend(right[j0:j1])
                assert ''.join(reconstructed)==text
                delta=''.join(difflib.unified_diff(left,right,fromfile=old['sha256'],tofile=r['sha256'],n=5))
                if len(delta)<len(text):mode='ALL_LITERAL_SOURCE_DELTAS';body=delta;baseline=old['sha256']
            sections.append((r['sha256'],'\nFAMILY '+family+'\nSOURCE '+r['sha256']+' '+r['path']+'\nMODE '+mode+' ORDER_SIZE_SHA_NOT_AUTHORITY\n'+body))
            identities.append(dict(r,mode=mode,baseline_sha256=baseline,semantic_review='CAPTURED_NOT_YET_READ'))
            prior=(r,text)
    chunks=[];chunk='';seen=set();block_sources=[]
    for h,section in sections:
        for line in section.splitlines(True):
            if chunk and len(chunk)+len(line)>15000:
                chunks.append(chunk);block_sources.append(sorted(seen));chunk='';seen=set()
            chunk+=line;seen.add(h)
    if chunk:chunks.append(chunk);block_sources.append(sorted(seen))
    packets=[]
    for n,text in enumerate(chunks):
        p=a.out/('CEAROI_PHYS_LOG_scratch-next-reading-%03d_v1.txt'%n);p.write_text(text,encoding='utf-8')
        packets.append(dict(number=n,path=str(p),sha256=sha(p.read_bytes()),characters=len(text),sources=block_sources[n]))
    result=dict(scope=doc['scope'],source_scope=str(SCOPE),source_scope_sha256=sha(SCOPE.read_bytes()),
        identity_count=len(identities),source_bytes=sum(r['bytes'] for r in identities),families=len(groups),identities=identities,packets=packets,
        characters=sum(map(len,chunks)),errors=errors,delta_reconstruction_checked=True,semantic_state='CAPTURED_NOT_YET_READ',
        target_imports=0,target_executions=0,world_cells_read=0)
    p=a.out/'CEAROI_PHYS_LOG_scratch-next-source-reading-index_v1.json'
    p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(identities=len(identities),source_bytes=result['source_bytes'],families=len(groups),packets=len(packets),characters=result['characters'],errors=errors,index_sha256=sha(p.read_bytes()))),flush=True)

if __name__=='__main__':dispatch(main)
