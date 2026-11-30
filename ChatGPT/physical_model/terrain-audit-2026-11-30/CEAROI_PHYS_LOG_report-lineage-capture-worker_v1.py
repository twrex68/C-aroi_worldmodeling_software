"""Freeze only parent-assigned historical REPORT identities250-365 as text."""
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

CAPTURE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/reports_r1/out/CEAROI_PHYS_LOG_report-document-capture_v1.json')
def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(CAPTURE.read_bytes()) == '58331600a8364843e0001d568bbdb3bba4b0f00bfa682b1d6396d1ddb3869af7'
    doc=json.loads(CAPTURE.read_text(encoding='utf-8'))
    rows=[r for r in doc['records'] if 250<=r['number']<=365]
    assert len(rows)==116 and sum(r['bytes'] for r in rows)==636209
    assert len({r['sha256'] for r in rows})==116
    sections=[]
    for r in rows:
        assert not r['credential_url_redactions']
        raw=Path(r['retained_original']).read_bytes()
        assert sha(raw)==r['sha256'] and len(raw)==r['bytes']
        try: text=raw.decode('utf-8-sig')
        except UnicodeDecodeError: text=raw.decode('cp1252')
        sections.append((r['number'],'\nDOCUMENT %03d SHA256 %s\nPATH %s\nFULL_BODY_NOT_AUTHORITY_CHRONOLOGY\n%s\n' % (r['number'],r['sha256'],r['path'],text)))
    packets=[]; chunk=''; sources=set()
    for n,section in sections:
        for line in section.splitlines(True):
            if chunk and len(chunk)+len(line)>15000:
                packets.append((chunk,sorted(sources))); chunk=''; sources=set()
            chunk+=line; sources.add(n)
    if chunk: packets.append((chunk,sorted(sources)))
    mapped=[]
    for n,(text,ids) in enumerate(packets):
        p=a.out/('CEAROI_PHYS_LOG_report-lineage-reading-%03d_v1.txt' % n)
        p.write_text(text,encoding='utf-8')
        mapped.append(dict(number=n,path=str(p),characters=len(text),sha256=sha(p.read_bytes()),documents=ids))
    result=dict(scope='PARENT_REPORT_IDS250_THROUGH365_ONLY',capture=str(CAPTURE),capture_sha256=sha(CAPTURE.read_bytes()),
        count=116,source_bytes=636209,first=250,last=365,records=rows,packets=mapped,reading_state='CAPTURED_NOT_SEMANTICALLY_REVIEWED',
        target_imports=0,target_executions=0,world_cells_read=0)
    p=a.out/'CEAROI_PHYS_LOG_report-lineage-reading-index_v1.json'
    p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(count=116,source_bytes=636209,packets=len(mapped),characters=sum(x['characters'] for x in mapped),index_sha256=sha(p.read_bytes()))),flush=True)

if __name__ == '__main__': dispatch(main)
