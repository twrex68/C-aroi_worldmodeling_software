"""Documentary custody and bounded reading views for assigned REPORT140-249."""
import hashlib
import json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

CAPTURE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/reports_r1/out/CEAROI_PHYS_LOG_report-document-capture_v1.json')
EXPECTED='58331600a8364843e0001d568bbdb3bba4b0f00bfa682b1d6396d1ddb3869af7'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(CAPTURE.read_bytes())==EXPECTED
    doc=json.loads(CAPTURE.read_text(encoding='utf-8'))
    rows=[r for r in doc['records'] if 140<=r['number']<=249]
    assert len(rows)==len({r['sha256'] for r in rows})==110
    packets=[];part='';ids=[];records=[]
    def flush():
        nonlocal part,ids
        p=a.out/f'CEAROI_PHYS_LOG_report-process-reading-{len(packets):03d}_v1.txt'
        p.write_text(part,encoding='utf-8',newline='')
        packets.append(dict(index=len(packets),path=str(p),sha256=sha(p.read_bytes()),characters=len(part),document_numbers=sorted(set(ids))))
        part='';ids=[]
    for row in rows:
        original=Path(row['path']).read_bytes();retained=Path(row['retained_original']).read_bytes()
        assert original==retained and sha(original)==row['sha256'] and len(original)==row['bytes']
        assert not row['credential_url_redactions']
        try:text=original.decode('utf-8-sig');encoding='utf-8-sig'
        except UnicodeDecodeError:text=original.decode('cp1252');encoding='cp1252'
        block=f"\nREPORT{row['number']:03d} SHA{row['sha256']} ORIGINAL {row['path']}\nMODE COMPLETE_DOCUMENT_BODY\n"+text+f"\nEND_REPORT{row['number']:03d}\n"
        records.append(dict(row,encoding=encoding,fresh_source_and_retained_exact=True,semantic_state='CAPTURED_PENDING_COMPLETE_BODY_READING'))
        while block:
            take=min(len(block),14000-len(part));part+=block[:take];block=block[take:];ids.append(row['number'])
            if len(part)==14000:flush()
    if part:flush()
    result=dict(scope='REPORT140_249_INCLUSIVE',capture=str(CAPTURE),capture_sha256=EXPECTED,count=110,
                source_bytes=sum(r['bytes'] for r in rows),records=records,packets=packets,reading_characters=sum(p['characters'] for p in packets),
                linked_arrays_opened=False,targets_imported=False,targets_executed=False,canon_or_model_changed=False)
    p=a.out/'CEAROI_PHYS_LOG_report-process-roster_v1.json';p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(roster=str(p),sha256=sha(p.read_bytes()),count=110,source_bytes=result['source_bytes'],packets=len(packets),reading_characters=result['reading_characters'])))
if __name__=='__main__':dispatch(main)
