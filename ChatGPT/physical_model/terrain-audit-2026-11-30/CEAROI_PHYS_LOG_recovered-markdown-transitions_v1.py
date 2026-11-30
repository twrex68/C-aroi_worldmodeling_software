"""Lossless full-document baselines and all literal transitions for fixed16 recovered MDs."""
import difflib,hashlib,json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
S=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/availabilityhash_r1/out/CEAROI_PHYS_LOG_availability-markdown-scope_v1.json')
A=Path(__file__).parent
KNOWN='0cdef90dba20275069234a0af71dd5840b5605beb4d16238e5b4470bdc2bb0c4'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(S)=='16fbef4f14eb4c23e28f21ae3b813eb821b7e3a84671e2bd753129c8daed5f2d'
    scope=json.loads(S.read_text(encoding='utf-8-sig'));prior={};records=[];sections=[]
    proof=A/'CEAROI_PHYS_LOG_recovered-markdown-reading-evidence_v1.md'
    snapshot=a.out/'CEAROI_PHYS_LOG_recovered-known-baseline-proof_v1.md';snapshot.write_bytes(proof.read_bytes())
    for r in scope['records']:
        raw=Path(r['source_capture_path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==r['sha256'] and len(raw)==r['bytes']
        for p in r['extended_paths']:assert sha(Path(p))==r['sha256']
        decoded=raw.decode('utf-8-sig');text=decoded.replace('\r\r\n','\n').replace('\r\n','\n')
        family=Path(r['paths'][0]).name;mode='FULL_DOCUMENT_BASELINE';body=text;baseline=None
        if r['sha256']==KNOWN:mode='PRIOR_FULL_DOCUMENT_READ_THIS_COHORT';body=''
        elif family in prior:
            old,oldtext=prior[family];left,right=oldtext.splitlines(True),text.splitlines(True)
            restored=[]
            for tag,i0,i1,j0,j1 in difflib.SequenceMatcher(None,left,right).get_opcodes():
                if tag=='equal':restored+=left[i0:i1]
                elif tag in ('replace','insert'):restored+=right[j0:j1]
            assert ''.join(restored)==text
            delta=''.join(difflib.unified_diff(left,right,fromfile=old,tofile=r['sha256'],n=5))
            if len(delta)<len(text):mode='ALL_LITERAL_DOCUMENT_TRANSITIONS';body=delta;baseline=old
        record=dict(r,document_family=family,reading_mode=mode,baseline_sha256=baseline,normalization='utf-8-sig decode; explicit CRCRLF then CRLF to LF; no other substitution',normalized_sha256=hashlib.sha256(text.encode()).hexdigest(),raw_body_sha256=r['sha256'])
        if r['sha256']==KNOWN:record['prior_full_reading_proof']=dict(path=str(snapshot),sha256=sha(snapshot),original_packets=[0,1,2])
        records.append(record);prior[family]=(r['sha256'],text)
        if body:sections.append((r['sha256'],'\nDOCUMENT '+r['sha256']+' '+r['paths'][0]+'\nMODE '+mode+(' BASELINE '+baseline if baseline else '')+'\n'+body))
    packets=[];body='';seen=set();chunks=[]
    for h,s in sections:
        for line in s.splitlines(True):
            if body and len(body)+len(line)>14000:chunks.append((body,sorted(seen)));body='';seen=set()
            body+=line;seen.add(h)
    if body:chunks.append((body,sorted(seen)))
    for i,(body,hs) in enumerate(chunks):
        p=a.out/f'CEAROI_PHYS_LOG_recovered-markdown-transition-reading-{i:03d}_v1.txt';p.write_text(body,encoding='utf-8')
        packets.append(dict(number=i,path=str(p),bytes=p.stat().st_size,sha256=sha(p),identities=hs,characters=len(body)))
    result=dict(fixed_scope=str(S),fixed_scope_sha256=sha(S),path_count=24,identities=16,source_bytes=938789,records=records,packets=packets,original_full_capture_retained='au121/code_r75',source_code_credit=0,target_imports=0,target_executions=0,world_cells_read=0)
    p=a.out/'CEAROI_PHYS_LOG_recovered-markdown-transition-index_v1.json';p.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(packets=len(packets),reading_characters=sum(p['characters'] for p in packets),modes={m:sum(r['reading_mode']==m for r in records) for m in set(r['reading_mode'] for r in records)},sha256=sha(p))))
if __name__=='__main__':dispatch(main)
