"""Resolve metadata links from retained service responses, without redownload.

The first selector omitted the advertised _PB suffix and selected no records.
Reuse its collection list and WCS1 metadata link; preserve that empty result.
"""
from pathlib import Path
import argparse
import hashlib
import json
import xml.etree.ElementTree as ET
from c1_etopo_windows_v11 import verified_windows_response

R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True)
out=ap.parse_args().out; out.mkdir()
prior=B/'spain_metadata_capacity_20261111/out'
index=json.loads((prior/'api_collections/response.bin').read_text())
selected=[c for c in index['collections'] if c['id'] in (
    'EL.ElevationGridCoverage_25830_25_PB','EL.ElevationGridCoverage_25830_5_PB')]
assert len(selected)==2
urls={l['href'] for c in selected for l in c['links'] if l.get('type')=='text/xml' and l.get('rel')=='about'}
tree=ET.fromstring((prior/'describe_v1/response.bin').read_bytes())
urls.update(e.attrib['{http://www.w3.org/1999/xlink}href'] for e in tree.iter() if e.tag.endswith('}metadataLink'))
rows=[]
for i,url in enumerate(sorted(urls)):
    name=f'metadata_{i}'; row=dict(id=name,url=url); rows.append(row)
    try:
        with verified_windows_response(url,4_000_000,out/name,request_seconds=22):
            pass
        p=out/name/'response.bin'; raw=p.read_bytes()
        row.update(path=str(p.relative_to(R)),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        tree=ET.fromstring(raw)
        row['lineage_and_constraints']=[' '.join(e.itertext()).strip() for e in tree.iter()
            if e.tag.rsplit('}',1)[-1] in ('statement','otherConstraints','abstract','title','code','linkage')]
    except Exception as exc:
        row['failure']=repr(exc)
report=dict(selected_collections=selected,results=rows,newly_admitted_area_km2=0,layouts=0,
    correction='Original selection used an incomplete identifier suffix. Existing response reused; no repeated capacity downloads.',
    interpretation='The API product descriptions are evidence for the linked API lineage, not proof that the WCS serves identical source files.')
(out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps([{k:r[k] for k in ('id','failure') if k in r} for r in rows]))
