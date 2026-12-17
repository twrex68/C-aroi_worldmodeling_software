"""Apply the P2 amendment in place while retaining registry IDs and provenance."""
import csv, io, json
from pathlib import Path
folder=Path(__file__).resolve().parent
root=folder.parents[1]
ref='author, 16 December 2026 (ChatGPT/world_model/obligations/records/lp_p2_20261216/RULING.txt:3)'
path=root/'REGISTRY.json'
projection=root/'REGISTRY.csv'
text=path.read_bytes().decode()
rows=json.loads(text)['obligations']
keys=['OBL-R104-4','OBL-R127-1-Palantine','OBL-R127-1-P2']
targets={r['obligation_id']:r for r in rows if r['obligation_id'] in keys}
assert len(targets)==3
if all(ref in (r.get('amended_by') or '') for r in targets.values()):
    raise SystemExit(0)
raw=projection.read_bytes().decode()
reader=csv.DictReader(io.StringIO(raw,newline=''))
lines=raw.splitlines(keepends=True)
last=1
for rec in reader:
    pos=last;last=reader.line_num
    key=rec['obligation_id']
    if key not in targets:continue
    r=targets[key]
    assert rec['decision']==r['decision']
    i=text.index('   "obligation_id": "'+key+'"')
    j=text.index('\n  }',i)
    block=text[i:j]
    if key==keys[0]:
        assert 'on LP only P2' in r['decision']
        new=r['decision'].split('The equivalent LP crops')[0].rstrip()+' On LP, P1 and P4 follow the 4 October routing. P2 has no closure protection as of 16 December.'
    elif key==keys[1]:
        new=r['decision'].replace('P2 endorheic (the kept closed basin)','P2 protection withdrawn on 16 December, no prescribed outlet')
        assert new!=r['decision']
    else:
        new='P2 protection withdrawn. No mandatory closure, protected catchment, fixed margin or prescribed outlet. Label 5693 is historical.'
    amend=', '.join(filter(None,[r.get('amended_by'),ref]))
    updates=dict(decision=new,status_reason='16 December amendment affects only LP P2. All other instructions retained.',amended_by=amend)
    if key==keys[2]:
        updates['routing']=dict(r['routing'],ledger_status='unconstrained',historical_ledger_status='endorheic')
        updates['carrier_evidence']=ref
    for field,val in updates.items():
        def formatted(v):
            return json.dumps(v,ensure_ascii=False,indent=1).replace('\n', ('\r\n' if '\r\n' in block else '\n')+'   ')
        prefix='"'+field+'": '
        assert prefix+formatted(r[field]) in block,field
        block=block.replace(prefix+formatted(r[field]),prefix+formatted(val),1)
        r[field]=val
        if field in rec:rec[field]=val
    text=text[:i]+block+text[j:]
    stream=io.StringIO(newline='')
    csv.DictWriter(stream,reader.fieldnames).writerow(rec)
    lines[pos:last]=[stream.getvalue()]+['']*(last-pos-1)
assert json.loads(text)['obligations']==rows
newcsv=''.join(lines)
projected=list(csv.DictReader(io.StringIO(newcsv,newline='')))
assert len(projected)==len(rows)
assert all(v['obligation_id']==r['obligation_id'] and v['decision']==r['decision'] for v,r in zip(projected,rows) if r['obligation_id'] in keys)
path.write_bytes(text.encode())
projection.write_bytes(newcsv.encode())
print(targets[keys[2]]['decision'])

