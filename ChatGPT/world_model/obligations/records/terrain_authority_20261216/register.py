"""Append the signed terrain authority ruling without rewriting other registry rows."""
from pathlib import Path
import csv,io,json
from collections import Counter

def register():
    folder=Path(__file__).resolve().parent
    root=folder.parents[1]
    source=folder/'RULING.txt'
    relative=source.relative_to(root.parents[2]).as_posix()
    control=relative.replace('RULING.txt','scope.json')
    row=dict(obligation_id=json.loads((folder/'scope.json').read_bytes())['id'],
        source_id='AUTHOR-20261216-TERRAIN-AUTHORITY',date='2026-12-16',sheets=['world','lp'],
        place='Terrain test data and authored geography',
        decision='Only author-supplied maps and text or spreadsheet definitions establish authored features. Treat all generated test terrain and derived routing as nonbinding experimental data. Preserve historical outputs for comparisons.',
        values=[],source_file=relative,source_line=3,author_verbatim=source.read_text(encoding='utf8').splitlines()[2],
        status='CURRENT',status_reason='Clarifies authority for all terrain test outputs. Specific authored definitions stand.',
        carrier='STANDING_RULE',carrier_evidence=control,locator=None,named_artifacts=[relative,control])
    path=root/'REGISTRY.json'
    projection=root/'REGISTRY.csv'
    data=path.read_bytes().decode('utf8')
    doc=json.loads(data)
    prior=doc['obligations']
    with projection.open(encoding='utf8',newline='') as f:
        reader=csv.DictReader(f)
        keys=reader.fieldnames
        existing=list(reader)
    assert [x['obligation_id'] for x in prior]==[x['obligation_id'] for x in existing]
    for old in prior:
        if old['obligation_id']==row['obligation_id']:
            assert old==row
            return
    counts=doc['meta']['counts']
    for key,name in [('status','CURRENT'),('carrier','STANDING_RULE'),('current_by_sheet','world'),('current_by_sheet','lp')]:
        n=counts[key][name]
        text=json.dumps(name)+': '+str(n)
        assert data.count(text)==1
        data=data.replace(text,json.dumps(name)+': '+str(n+1))
    pos=data.rindex('\n ]')
    data=data[:pos].rstrip()+',\n  '+json.dumps(row,ensure_ascii=False,separators=(',',':'))+data[pos:]
    new=json.loads(data)
    assert new['obligations']==prior+[row]
    for k in ('status','carrier'):
        assert new['meta']['counts'][k]==Counter(x[k] for x in new['obligations'] if x[k])
    csvrow=dict(row,sheets=' '.join(row['sheets']),values='',has_locator=False)
    stream=io.StringIO(newline='')
    csv.writer(stream).writerow([csvrow[k] for k in keys])
    before=projection.read_bytes()
    assert before.endswith(b'\n')
    projection.write_bytes(before+stream.getvalue().encode('utf8'))
    path.write_bytes(data.encode('utf8'))

if __name__=='__main__':
    register()
