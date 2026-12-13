"""Close only the frozen269 literal source readings after all three spans finish."""
import csv
import difflib
import hashlib
import json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

A = Path(__file__).parent
INDEX = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r55/out/CEAROI_PHYS_LOG_scratch-process-remainder-source-reading-index_v1.json')
SPAN_MAPS = [
    ('process', range(0,30), 'CEAROI_PHYS_LOG_scratch-process-span-coverage_v1.json', 'CEAROI_PHYS_LOG_scratch-process-remainder-source-evidence_v1.md'),
    ('data', range(30,60), 'CEAROI_PHYS_LOG_scratch-data-span-coverage_v1.json', 'CEAROI_PHYS_LOG_scratch-data-span-evidence_v1.md'),
    ('conversation', range(60,95), 'CEAROI_PHYS_LOG_scratch-complement-conversation-span-coverage_v1.json', 'CEAROI_PHYS_LOG_scratch-complement-conversation-source-evidence_v1.md'),
]

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(INDEX)=='41792fe4d5ff0ca8c420b7228206bc91d646fcad82d42e810f1358817b9eb0e0'
    j=json.loads(INDEX.read_text(encoding='utf-8-sig'))
    assert len(j['identities'])==269 and len(j['packets'])==95
    readers={}; proofs=[]; spans={r['sha256']:[] for r in j['identities']}
    for reader,numbers,map_name,note in SPAN_MAPS:
        p=A/map_name
        doc=json.loads(p.read_text(encoding='utf-8-sig'))
        packets=doc['packets']
        assert {r['number'] for r in packets}==set(numbers), (reader, 'packet-set')
        for r in packets:
            assert r['number'] not in readers
            readers[r['number']]=reader
        proofs.append(dict(reader=reader,map=map_name,map_sha256=sha(p),note=note,note_sha256=sha(A/note)))
    assert set(readers)==set(range(95))
    all_text=[]
    for p in j['packets']:
        q=Path(p['path'])
        assert sha(q)==p['sha256'] and q.stat().st_size==p['bytes']
        all_text.append(q.read_text(encoding='utf-8'))
        for s in p['sources']:spans[s].append(p['number'])
    records=[]; source_text={}; sections=[]; mode_counts={}
    for r in j['identities']:
        raw=Path(r['source_capture_path']);current=Path(r['path'])
        assert sha(raw)==sha(current)==r['sha256']
        assert raw.stat().st_size==current.stat().st_size==r['bytes']
        text=raw.read_bytes().decode(r['encoding']).replace('\r\r\n','\n').replace('\r\n','\n')
        assert hashlib.sha256(text.encode()).hexdigest()==r['normalized_utf8_sha256']
        body=text
        if r['mode']=='ALL_LITERAL_SOURCE_DELTAS':
            old=source_text[r['baseline_sha256']]
            assert old['family']==r['family']
            left,right=old['text'].splitlines(True),text.splitlines(True)
            body=''.join(difflib.unified_diff(left,right,fromfile=r['baseline_sha256'],tofile=r['sha256'],n=5))
        else:assert r['mode']=='FULL_BASELINE' and r['baseline_sha256'] is None
        sections.append('\nFAMILY '+r['family']+'\nSOURCE '+r['sha256']+' '+r['path']+'\nMODE '+r['mode']+' ORDER_SIZE_SHA_NOT_AUTHORITY\n'+body)
        source_text[r['sha256']]=dict(text=text,family=r['family'])
        mode_counts[r['mode']]=mode_counts.get(r['mode'],0)+1
        record=dict(r)
        record['semantic_review']='COMPLETE_SOURCE_BODY_READ' if r['mode']=='FULL_BASELINE' else 'COMPLETE_LITERAL_BASELINE_AND_ALL_DELTAS_READ'
        record['packet_readers']=[dict(packet=n,reader=readers[n]) for n in spans[r['sha256']]]
        record['evidence_notes']=[p['note'] for p in proofs if p['reader'] in {readers[n] for n in spans[r['sha256']]}]
        records.append(record)
    assert ''.join(sections)==''.join(all_text), 'Lossless literal packet stream differs'
    shell=json.loads((A/'CEAROI_PHYS_LOG_shell-source-coverage_v1.json').read_text(encoding='utf-8-sig'))
    shell_overlap=sorted({r['sha256'] for r in shell['records']}&set(spans))
    assert len(shell_overlap)==10
    shared=A/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
    with shared.open(encoding='utf-8-sig',newline='') as f:shared_hashes={r['sha256'] for r in csv.DictReader(f)}
    result=dict(scope='EXACT_FROZEN_SCRATCH269_ALL95_TEAM_LITERAL_READING',
        index=str(INDEX),index_sha256=sha(INDEX),records=records,span_proofs=proofs,
        source_bytes=sum(r['bytes'] for r in records),mode_counts=mode_counts,
        packet_count=95,lossless_full_and_literal_stream_reconstructed=True,
        shell_intersection=shell_overlap,already_shared_hashes=sorted(shared_hashes&set(spans)),
        targets_imported=0,targets_executed=0,world_cells_read=0,shared_not_mutated=True)
    (a.out/'CEAROI_PHYS_LOG_scratch-remainder-team-source-coverage_v1.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(records=len(records),bytes=result['source_bytes'],modes=mode_counts,shared=len(result['already_shared_hashes']))))

if __name__=='__main__':dispatch(main)
