"""Lossless source-reading transitions across fixed cohort, no role inference."""
import difflib
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

SOURCE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/scratchone_r1/out/CEAROI_PHYS_LOG_scratch-batch001-reading-index_v1.json')

def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()=='482688a58395bb0ba9f99979fd0187e6e34c9d54a10c093467933320ef9acb4b'
    index=json.loads(SOURCE.read_text(encoding='utf-8'))
    rows=index['identities'];assert len(rows)==137
    known=[];sections=[];proofs=[];review=[]
    for row in rows:
        r=dict(row);raw=Path(r['original']['source_capture_path']).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==r['sha256'] and len(raw)==r['bytes']
        text=raw.decode(r['original']['encoding']).replace('\r\r\n','\n').replace('\r\n','\n')
        lines=text.splitlines(True)
        choices=[(len(text),None,text,None)]
        for prior,old in known:
            delta=''.join(difflib.unified_diff(old,lines,fromfile=prior['sha256'],tofile=r['sha256'],n=5))
            choices.append((len(delta),prior,delta,old))
        _,prior,body,old=min(choices,key=lambda x:(x[0],x[1]['sha256'] if x[1] else ''))
        if prior:
            operations=difflib.SequenceMatcher(None,old,lines,autojunk=False).get_opcodes()
            rebuilt=[]
            for tag,i,j,k,l in operations:
                rebuilt.extend(old[i:j] if tag=='equal' else lines[k:l])
            assert ''.join(rebuilt)==text
            proofs.append(dict(sha256=r['sha256'],baseline_sha256=prior['sha256'],
                normalized_source_sha256=hashlib.sha256(text.encode()).hexdigest(),
                reconstructed_source_sha256=hashlib.sha256(''.join(rebuilt).encode()).hexdigest(),exact_reconstruction=True,
                operation_counts={tag:sum(1 for op in operations if op[0]==tag) for tag in ('equal','replace','delete','insert')}))
        r.update(mode='ALL_LITERAL_SOURCE_DELTAS' if prior else 'FULL_BASELINE',baseline_sha256=prior['sha256'] if prior else None,
            comparison_scope='EXACT_TEXT_TRANSITION_ONLY_NOT_SEMANTIC_FAMILY_EQUIVALENCE',reading_state='CAPTURED_NOT_YET_READ')
        sections.append((r['sha256'],'\nFAMILY '+r['family']+'\nSOURCE '+r['sha256']+' '+r['path']+'\nMODE '+r['mode']+' FIXED_ROSTER_ORDER_NOT_AUTHORITY\n'+body))
        review.append(r);known.append((r,lines))
    chunks=[];block_sources=[];chunk='';seen=set()
    for h,section in sections:
        for line in section.splitlines(True):
            if chunk and len(chunk)+len(line)>16000:
                chunks.append(chunk);block_sources.append(sorted(seen));chunk='';seen=set()
            chunk+=line;seen.add(h)
    if chunk:chunks.append(chunk);block_sources.append(sorted(seen))
    for n,text in enumerate(chunks):(a.out/('CEAROI_PHYS_LOG_scratch-batch001-reading-%03d_v1.txt'%n)).write_text(text,encoding='utf-8')
    result=dict(source_capture=str(SOURCE),source_capture_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        identities=review,identity_count=137,source_bytes=index['source_bytes'],families=index['families'],blocks=len(chunks),characters=sum(map(len,chunks)),
        block_sources=block_sources,transition_proofs=proofs,exact_reconstruction_errors=[],semantic_promotions=0,target_imports=0,target_executions=0,world_cells_read=0)
    dest=a.out/'CEAROI_PHYS_LOG_scratch-batch001-reading-index_v1.json'
    dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(identities=137,source_bytes=result['source_bytes'],blocks=len(chunks),characters=result['characters'],literal_transitions=len(proofs),exact_reconstruction_errors=[])),flush=True)

if __name__=='__main__':dispatch(main)
