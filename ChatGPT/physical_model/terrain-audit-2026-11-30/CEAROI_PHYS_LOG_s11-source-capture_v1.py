"""Freeze and capture the unreviewed S11 patcher directory, source text only."""
import csv
import difflib
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit = Path(__file__).parent
    shared = audit / 'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
    with shared.open(encoding='utf-8-sig', newline='') as f:
        covered = {r['sha256'] for r in csv.DictReader(f)}
    meta = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/remfamily_r2/out/CEAROI_PHYS_LOG_remaining-all-alias-code-metadata_v1.jsonl')
    rows = []
    for line in meta.read_text(encoding='utf-8').splitlines():
        r = json.loads(line)
        names = [n for n in r['meaningful_name_candidates'] if '/modeling/scripts/_s11_patchers/' in n['normalized_alias']]
        if names and r['sha256'] not in covered:
            rows.append(dict(r, selected_context=names))
    rows.sort(key=lambda r:(r['selected_context'][0]['family_basename'],r['bytes'],r['sha256']))
    assert len(rows) <= 400 and sum(r['bytes'] for r in rows) <= 5000000
    records = []
    texts = {}
    sections = []
    for r in rows:
        candidates = sorted(r['alias_availability'], key=lambda c:('/obligations-registry/' not in c['path'].replace('\\','/'),c['path']))
        p = next(Path(c['path']) for c in candidates if c['status']=='AVAILABLE_STAT_ONLY' and Path(c['path']).is_file())
        raw = p.read_bytes()
        assert len(raw)==r['bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256']
        retained = a.out / ('CEAROI_PHYS_LOG_s11-original-'+r['sha256']+'_v1.txt')
        retained.write_bytes(raw)
        text = raw.decode('utf-8-sig').replace('\r\r\n','\n').replace('\r\n','\n')
        lines = text.splitlines(True)
        family = r['selected_context'][0]['family_basename']
        options = [(len(text),'',text)]
        for prior_sha,(prior_family,prior_lines) in texts.items():
            if prior_family==family:
                delta=''.join(difflib.unified_diff(prior_lines,lines,fromfile=prior_sha,tofile=r['sha256'],n=3))
                options.append((len(delta),prior_sha,delta))
        _,base,body=min(options)
        if base:
            delta=list(difflib.ndiff(texts[base][1],lines))
            assert list(difflib.restore(delta,1))==texts[base][1]
            assert list(difflib.restore(delta,2))==lines
        texts[r['sha256']]=(family,lines)
        mode='ALL_LITERAL_SOURCE_DELTAS' if base else 'FULL_BASELINE'
        sections.append((r['sha256'],'\nSOURCE '+r['sha256']+' '+str(p)+'\nMODE '+mode+'\n'+body))
        records.append(dict(sha256=r['sha256'],path=str(p),aliases=r['aliases'],bytes=len(raw),family=family,
            retained_original=str(retained),baseline_sha256=base or None,mode=mode,state='CAPTURED_NOT_READ'))
    packets=[]
    text=''
    identities=set()
    def emit():
        p=a.out / ('CEAROI_PHYS_LOG_s11-source-reading-%03d_v1.txt'%len(packets))
        p.write_text(text,encoding='utf-8')
        packets.append(dict(path=str(p),sha256=sha(p),sources=sorted(identities)))
    for identity,section in sections:
        for line in section.splitlines(True):
            if text and len(text)+len(line)>14000:
                emit()
                text=''
                identities=set()
            text+=line
            identities.add(identity)
    if text:
        emit()
    result=dict(records=records,identities=len(records),source_bytes=sum(r['bytes'] for r in records),
        packets=packets,metadata_path=str(meta),metadata_sha256=sha(meta),shared_sha256=sha(shared),
        semantic_promotions=0,targets_imported=0,targets_executed=0,world_cells_read=0,
        selection='All remaining original-catalog hashes with a meaningful alias in modeling/scripts/_s11_patchers; names do not establish semantics.')
    (a.out/'CEAROI_PHYS_LOG_s11-source-reading-index_v1.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(identities=len(records),source_bytes=result['source_bytes'],packets=len(packets))))


if __name__=='__main__':
    dispatch(main)
