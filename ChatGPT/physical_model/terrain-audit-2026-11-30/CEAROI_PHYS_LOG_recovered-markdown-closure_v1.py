"""Close actual documentary packet reads against raw custody and independent patch replay."""
import hashlib,json,re
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
A=Path(__file__).parent
F=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121')
I=F/'code_r76/out/CEAROI_PHYS_LOG_recovered-markdown-transition-index_v1.json'
J=F/'code_r75/out/CEAROI_PHYS_LOG_recovered-markdown-reading-index_v1.json'
KNOWN='0cdef90dba20275069234a0af71dd5840b5605beb4d16238e5b4470bdc2bb0c4'
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):return digest(p.read_bytes())
def norm(raw):return raw.decode('utf-8-sig').replace('\r\r\n','\n').replace('\r\n','\n')
def packet_stream(index):
    chunks=[]
    for p in index['packets']:
        raw=Path(p['path']).read_bytes()
        assert digest(raw)==p['sha256'] and len(raw)==p['bytes']
        chunks.append(raw.decode('utf-8-sig').replace('\r\n','\n'))
    return ''.join(chunks)
def sections(stream,withmode):
    positions=list(re.finditer(r'\nDOCUMENT ([0-9a-f]{64}) [^\n]*\n',stream));result={}
    assert positions and positions[0].start()==0
    for n,m in enumerate(positions):
        body=stream[m.end():positions[n+1].start() if n+1<len(positions) else len(stream)]
        if withmode:
            line,body=body.split('\n',1);assert line.startswith('MODE ')
        result[m.group(1)]=body
    return result
def apply_unified(base,delta):
    lines=delta.splitlines(True);old=base.splitlines(True);out=[];cursor=0;n=2
    assert lines[0].startswith('--- ') and lines[1].startswith('+++ ')
    while n<len(lines):
        h=re.fullmatch(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@\n',lines[n]);assert h,lines[n]
        start=int(h[1]);count=int(h[2] or 1);target=start if count==0 else start-1
        assert target>=cursor;out.extend(old[cursor:target]);cursor=target;n+=1;removed=added=0
        while n<len(lines) and not lines[n].startswith('@@ '):
            line=lines[n];assert line[0] in ' +-'
            if line[0] in ' -':assert old[cursor]==line[1:];cursor+=1;removed+=1
            if line[0] in ' +':out.append(line[1:]);added+=1
            n+=1
        assert removed==count and added==int(h[4] or 1)
    out.extend(old[cursor:]);return ''.join(out)
def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(I)=='2dfb938bfe88fedb1ebf56d245db7557224daa7f9761497571e18756e7246549'
    assert sha(J)=='1c888bd4c3626b0b101676acc17e34794124686f319015fdea2de4f1a9f0fa5c'
    idx=json.loads(I.read_text(encoding='utf-8-sig'));oldidx=json.loads(J.read_text(encoding='utf-8-sig'))
    progress=(A/'CEAROI_PHYS_LOG_recovered-markdown-transition-read-progress_v1.txt').read_text(encoding='utf-8-sig')
    read={int(s) for s in re.findall(r'(?m)^(\d{3}) COMPLETE(?:_LITERAL_PACKET_READ)?\s*$',progress)}
    assert read==set(range(41)),(len(read),set(range(41))-read)
    stream=packet_stream(idx);parts=sections(stream,True)
    oldparts=sections(packet_stream(oldidx),False)
    assert len(parts)==15 and len(oldparts)==16
    completed={};rows=[];alias_count=0
    for r in idx['records']:
        raw=Path(r['source_capture_path']).read_bytes();assert digest(raw)==r['sha256'] and len(raw)==r['bytes']
        for p in r['extended_paths']:
            b=Path(p).read_bytes();assert digest(b)==r['sha256'] and len(b)==r['bytes'];alias_count+=1
        expected=norm(raw);mode=r['reading_mode'];h=r['sha256']
        if mode=='PRIOR_FULL_DOCUMENT_READ_THIS_COHORT':
            assert h==KNOWN
            proof=r['prior_full_reading_proof'];assert sha(Path(proof['path']))==proof['sha256']
            assert oldparts[h]==expected
            assert [p['number'] for p in oldidx['packets'] if h in p['identities']]==[0,1,2]
            recovered=oldparts[h];state='COMPLETE_DOCUMENT_BODY_READ'
        elif mode=='FULL_DOCUMENT_BASELINE':recovered=parts[h];state='COMPLETE_DOCUMENT_BODY_READ'
        elif mode=='ALL_LITERAL_DOCUMENT_TRANSITIONS':
            recovered=apply_unified(completed[r['baseline_sha256']],parts[h]);state='FULL_DOCUMENT_BASELINE_PLUS_ALL_LITERAL_TRANSITIONS_READ'
        else:raise ValueError(mode)
        assert recovered==expected and digest(recovered.encode())==r['normalized_sha256']
        completed[h]=recovered
        rows.append(dict(r,semantic_review=state,packet_numbers=[p['number'] for p in idx['packets'] if h in p['identities']],
            body_evidence=str(A/'CEAROI_PHYS_LOG_recovered-markdown-reading-evidence_v1.md'),
            independent_whole_target_reconstruction='PASS',fresh_original_and_raw_hash='PASS',source_code_credit=0))
    assert len(rows)==16 and alias_count==24 and sum(r['bytes'] for r in rows)==938789
    result=dict(status='COMPLETE_FIXED_24_PATH_16_IDENTITY_DOCUMENTARY_READING',records=rows,
        path_count=24,unique_document_identities=16,unique_raw_bytes=938789,source_code_credit=0,
        actual_replacement_packets_read=41,original_full_packets_preserved=70,
        original_known_baseline_read_packets=[0,1,2],fresh_alias_hashes=24,fresh_raw_hashes=16,
        independently_replayed_literal_deltas=3,normalized_full_target_comparisons=16,
        normalization='utf-8-sig decode; explicit CRCRLF then CRLF to LF; no other substitution',
        transition_index=dict(path=str(I),sha256=sha(I)),original_index=dict(path=str(J),sha256=sha(J)),
        reading_progress=dict(path=str(A/'CEAROI_PHYS_LOG_recovered-markdown-transition-read-progress_v1.txt'),sha256=sha(A/'CEAROI_PHYS_LOG_recovered-markdown-transition-read-progress_v1.txt')),
        target_imports=0,target_executions=0,world_cells_read=0,authority_changes=0,
        limitations='Historical documentary claims and copied acceptances only; no linked array, runtime, scientific acceptance or current authority inferred.')
    out=a.out/'CEAROI_PHYS_LOG_recovered-markdown-semantic-coverage_v1.json'
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(status=result['status'],sha256=sha(out),documents=16,paths=24,replayed_deltas=3,source_code_credit=0)))
if __name__=='__main__':dispatch(main)
