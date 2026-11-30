"""Exact24-path documentary subset, deduplicated only against proved complete body maps."""
import hashlib,json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
A=Path(__file__).parent
S=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/availabilityhash_r1/out/CEAROI_PHYS_LOG_availability-markdown-scope_v1.json')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(S)=='16fbef4f14eb4c23e28f21ae3b813eb821b7e3a84671e2bd753129c8daed5f2d'
    scope=json.loads(S.read_text(encoding='utf-8-sig'));assert scope['path_count']==24 and len(scope['records'])==16
    proven={};maps=[]
    states={'COMPLETE_DOCUMENT_BODY_READ','COMPLETE_FULL_DOCUMENT_BODY_READ','COMPLETE_SOURCE_DOCUMENT_BODY_READ'}
    def walk(v,basis):
        if isinstance(v,list):
            for x in v:walk(x,basis)
        elif isinstance(v,dict):
            h=v.get('sha256')
            if isinstance(h,str) and any(v.get(k) in states for k in ('body_review','semantic_state','semantic_review','state','reading_state','review_state')):proven.setdefault(h,[]).append(basis)
            if v.get('status')=='COMPLETE_BOUNDED_SOURCE_BODIES_VIA_EXACT_LINES_AND_CONTEXTUAL_SNAPSHOT_DELTAS':
                for x in v.get('snapshot_records',[]):proven.setdefault(x['sha256'],[]).append(basis+'; complete exact-line/contextual snapshot body closure')
            for x in v.values():
                if isinstance(x,(list,dict)):walk(x,basis)
    for p in sorted(A.glob('CEAROI_PHYS_LOG_*coverage*.json')):
        blob=p.read_bytes();walk(json.loads(blob),p.name);maps.append(dict(path=str(p),sha256=hashlib.sha256(blob).hexdigest()))
    rows=[];sections=[]
    for r in scope['records']:
        p=Path(r['source_capture_path']);assert sha(p)==r['sha256'] and p.stat().st_size==r['bytes']
        checked=[]
        for name in r['extended_paths']:
            q=Path(name);assert sha(q)==r['sha256'] and q.stat().st_size==r['bytes'];checked.append(name)
        prior=proven.get(r['sha256'],[])
        row=dict(r,prior_complete_document_evidence=prior,original_extended_paths_fresh=checked)
        if prior:row['semantic_review']='EXACT_HASH_PREVIOUS_COMPLETE_DOCUMENT_BODY'
        else:
            text=p.read_text(encoding='utf-8-sig');row['semantic_review']='CAPTURED_PENDING_ACTUAL_DOCUMENT_READING'
            sections.append((r['sha256'],'\nDOCUMENT '+r['sha256']+' '+r['paths'][0]+'\n'+text))
        rows.append(row)
    chunks=[];seen=set();body='';members=[]
    for h,section in sections:
        for line in section.splitlines(True):
            if body and len(body)+len(line)>14000:chunks.append((body,sorted(seen)));body='';seen=set()
            body+=line;seen.add(h)
    if body:chunks.append((body,sorted(seen)))
    packets=[]
    for i,(text,hs) in enumerate(chunks):
        p=a.out/f'CEAROI_PHYS_LOG_recovered-markdown-reading-{i:03d}_v1.txt';p.write_text(text,encoding='utf-8')
        packets.append(dict(number=i,path=str(p),sha256=sha(p),bytes=p.stat().st_size,characters=len(text),identities=hs))
    result=dict(scope=str(S),scope_sha256=sha(S),path_count=24,unique_identities=16,records=rows,
        previous_complete=sum(bool(r['prior_complete_document_evidence']) for r in rows),
        pending_actual_reading=sum(not r['prior_complete_document_evidence'] for r in rows),
        pending_bytes=sum(r['bytes'] for r in rows if not r['prior_complete_document_evidence']),packets=packets,
        prior_coverage_maps=maps,source_credit=0,target_imports=0,target_executions=0,world_cells_read=0)
    p=a.out/'CEAROI_PHYS_LOG_recovered-markdown-reading-index_v1.json';p.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(unique=16,prior=result['previous_complete'],pending=result['pending_actual_reading'],bytes=result['pending_bytes'],packets=len(packets),sha256=sha(p))))
if __name__=='__main__':dispatch(main)
