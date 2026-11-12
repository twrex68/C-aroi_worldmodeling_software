"""Bounded official context acquisition for the two existing Spanish centres.

REUSE CHECK: uruguay_final_imagery uses tiled scientific source imagery and
verified transport. Reuse the earlier named-year Spanish PNOA layers and exact
UTM source bounds. Raw provider images do not consume comparison layouts.
"""
from pathlib import Path
from urllib.parse import urlencode
import argparse, hashlib, json, time
import xml.etree.ElementTree as ET
from PIL import Image
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True)
out=ap.parse_args().out; out.mkdir(); rows=[]; deadline=time.monotonic()+165
def fetch(name,url,cap=6_000_000):
    row=dict(id=name,url=url); rows.append(row)
    try:
        with verified_windows_response(url,cap,out/name,request_seconds=14): pass
        p=out/name/'response.bin'; raw=p.read_bytes()
        row.update(path=str(p.relative_to(R)),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        return p,row
    except Exception as exc: row['failure']=repr(exc); return None,row
p,row=fetch('feature_catalogue','https://api-features.idee.es/collections?f=json')
if p: row['collections']=[dict(id=c['id'],title=c['title'],description=c.get('description','')) for c in read(p)['collections']]
p,row=fetch('ortho_capabilities','https://www.ign.es/wms/pnoa-historico?SERVICE=WMS&REQUEST=GetCapabilities&VERSION=1.3.0')
if p:
    tree=ET.fromstring(p.read_bytes())
    row['selected_layers']=[ET.tostring(e,encoding='unicode') for e in tree.iter() if e.tag.endswith('}Layer') and any(n.text in ('PNOA2013','PNOA2016') for n in e if n.tag.endswith('}Name'))]
url='https://www.idee.es/csw-inspire-idee/srv/spa/csw?'+urlencode(dict(SERVICE='CSW',VERSION='2.0.2',REQUEST='GetRecordById',outputSchema='http://www.isotc211.org/2005/gmd',ElementSetName='full',ID='spaignMDT25'))
p,row=fetch('mdt25_metadata',url)
if p:
    tree=ET.fromstring(p.read_bytes()); row['lineage']=[' '.join(e.itertext()).strip() for e in tree.iter() if e.tag.rsplit('}',1)[-1] in ('title','abstract','statement','otherConstraints','linkage')]
grids=[r for r in read(B/'spain_metadata_capacity_20261111/out/REPORT.json')['results'] if r.get('numeric_readback')]
todo=[]
for source in grids:
    name=source['id'].removesuffix('_30km'); l,b,r,t=source['requested_bounds']; layer='PNOA2013' if name=='campina_cordoba' else 'PNOA2016'
    for iy in range(3):
        for ix in range(3):
            bounds=[l+10000*ix,t-10000*(iy+1),l+10000*(ix+1),t-10000*iy]
            todo.append(dict(id=f'{name}_r{iy}_c{ix}',source=name,layer=layer,bounds_utm=bounds))
for tile in todo:
    if time.monotonic()+16>deadline: break
    params=dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',SRS='EPSG:25830',BBOX=','.join(map(str,tile['bounds_utm'])),
        WIDTH=2000,HEIGHT=2000,LAYERS=tile['layer'],STYLES='',FORMAT='image/png',TRANSPARENT='TRUE')
    p,row=fetch(tile['id'],'https://www.ign.es/wms/pnoa-historico?'+urlencode(params),12_000_000); row.update(tile)
    if p:
        with Image.open(p) as im:
            assert im.size==(2000,2000) and im.format=='PNG'; im.verify()
        row.update(requested_sampling_m=5,requested_size=[2000,2000],crs='EPSG:25830',raw_source_image=True)
    (out/(tile['id']+'.json')).write_text(json.dumps(row,indent=2)+'\n',encoding='utf-8')
    print(tile['id'],row.get('bytes'),row.get('failure'),flush=True)
report=dict(results=rows,unattempted=[x['id'] for x in todo if x['id'] not in {r['id'] for r in rows}],layouts=0,
    attribution='PNOA2013 / PNOA2016, IGN/CNIG and contributing administrations; CC BY 4.0 scne.es. Native orthophotos delivered at requested 5 m sampling.',
    limitations='Dated imagery and requested sampling are not a current local completeness certificate or native-photo resolution claim.')
(out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
