"""Preserve the earlier ruling as superseded and update both projections."""
import csv,io,json
from pathlib import Path
from collections import Counter
folder=Path(__file__).resolve().parent
root=folder.parents[1]
path=root/'REGISTRY.json'
projection=root/'REGISTRY.csv'
source=folder/'RULING.txt'
rel=source.relative_to(root.parents[2]).as_posix()
lines=source.read_text(encoding='utf8').splitlines()
text=path.read_bytes().decode()
doc=json.loads(text)
rows=doc['obligations']
old=next(r for r in rows if r['obligation_id']=='OBL-20261215-LP-R06-OUTLET')
if old['status']=='SUPERSEDED':
    assert any(r['obligation_id']=='OBL-20261216-LP-R06-OUTLETS' for r in rows)
    raise SystemExit
def compact(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':'))
original=compact(old)
assert text.count(original)==1
old.update(status='SUPERSEDED',status_reason='Both southern outlets required by OBL-20261216-LP-R06-OUTLETS.')
text=text.replace(original,compact(old))
amend='Amendment OBL-20261215-LP-R06-OUTLET replaces only ink-10-e01 with the December outlet via E065, E024, E015 and E031.'
now='Amendment OBL-20261216-LP-R06-OUTLETS preserves both southern lake outlets on the current LP drawing.'
assert text.count(amend)==2
text=text.replace(amend,now)
added=[]
for line,name,place,decision in [
(3,'GEOGRAPHY','LP geography','Use the current LP authored rivers drawing for shorelines and required river courses. Allow bounded meanders and additional rivers and mergers. Generated terrain remains nonbinding.'),
(5,'SOURCES','LP headwaters','Provide appropriate local high ground such as a plateau or hills at apparent headwaters even without stamps.'),
(7,'R06-OUTLETS','E040 lake 4','Keep both southern lake outlets to sea and preserve all drawn inflows. No discharge split is specified.'),
(9,'CANAL','Santhoman','Preserve the orange canal and its river junction. Do not treat it as natural headwater drainage.')]:
    r=dict(old,obligation_id='OBL-20261216-LP-'+name,source_id='AUTHOR-20261216-LP-'+name,date='2026-12-16',place=place,decision=decision,source_file=rel,source_line=line,author_verbatim=lines[line-1],status='CURRENT',status_reason='Author clarification on 16 December.',carrier='STANDING_RULE',carrier_evidence=rel.replace('RULING.txt','scope.json'),locator=None,named_artifacts=[rel])
    if line==7:
        r.update(carrier='STAGED_CONTROL',locator=dict(type='bboxes',yxyx_list=[[3400,3600,5824,5312]]))
    added.append(r)
pos=text.rindex('\n ]')
text=text[:pos].rstrip()+''.join(',\n  '+compact(r) for r in added)+text[pos:]
counts=doc['meta']['counts']
for field,key,delta in [('status','CURRENT',3),('status','SUPERSEDED',1),('carrier','STAGED_CONTROL',1),('carrier','STANDING_RULE',3),('current_by_sheet','lp',3),('','with_machine_locator',1)]:
    val=(counts[field] if field else counts)[key]
    token=json.dumps(key)+': '+str(val)
    assert text.count(token)==1,token
    text=text.replace(token,json.dumps(key)+': '+str(val+delta))
new=json.loads(text)
for k in ('status','carrier'):
    assert new['meta']['counts'][k]==Counter(r[k] for r in new['obligations'] if r[k])
assert sum(bool(r['locator']) for r in new['obligations'])==new['meta']['counts']['with_machine_locator']
raw=projection.read_bytes().decode()
assert raw.count(amend)==2
raw=raw.replace(amend,now)
def project(r):
    stream=io.StringIO(newline='')
    v=dict(r,sheets='lp',values='',has_locator=bool(r['locator']))
    csv.writer(stream).writerow([v[k] for k in raw.splitlines()[0].split(',')])
    return stream.getvalue()
prior=next(t for t in raw.splitlines() if t.startswith(old['obligation_id']+','))
raw=raw.replace(prior,project(old).rstrip())+''.join(map(project,added))
csvrows=list(csv.DictReader(io.StringIO(raw)))
assert len(csvrows)==len(new['obligations'])
for a,b in zip(csvrows,new['obligations']):
    assert a['obligation_id']==b['obligation_id']
    if b in added or b['obligation_id']==old['obligation_id']:
        assert all(a[k]==str(b[k]) for k in ['status','decision','author_verbatim'])
path.write_bytes(text.encode())
projection.write_bytes(raw.encode())
