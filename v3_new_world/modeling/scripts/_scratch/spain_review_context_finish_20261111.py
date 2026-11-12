"""Finish four unattempted JPEG tiles and changed-time-limit road requests.

Reuse successful image/feature receipts. Do not repeat SIOSE polygon requests;
their completeness gap remains explicit and requires conservative screening.
"""
from pathlib import Path
from urllib.parse import urlencode
import argparse, hashlib, json, time
from PIL import Image
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True)
out=ap.parse_args().out; out.mkdir(); rows=[]
prior=read(B/'spain_review_jpeg_20261111/out/REPORT.json')
grids=[r for r in read(B/'spain_metadata_capacity_20261111/out/REPORT.json')['results'] if r.get('numeric_readback')]
for ident in prior['unattempted']:
    name,rs,cs=ident.rsplit('_',2); iy,ix=int(rs[1:]),int(cs[1:]); source=next(r for r in grids if r['id']==name+'_30km')
    l,b,r,t=source['requested_bounds']; bounds=[l+ix*10000,t-(iy+1)*10000,l+(ix+1)*10000,t-iy*10000]
    layer='PNOA2013' if name=='campina_cordoba' else 'PNOA2016'
    args=dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',SRS='EPSG:25830',BBOX=','.join(map(str,bounds)),WIDTH=2000,HEIGHT=2000,LAYERS=layer,STYLES='',FORMAT='image/jpeg')
    row=dict(id=ident,source=name,bounds_utm=bounds,layer=layer,size=2000,sampling_m=5,crs='EPSG:25830',url='https://www.ign.es/wms/pnoa-historico?'+urlencode(args)); rows.append(row)
    try:
        with verified_windows_response(row['url'],4_000_000,out/ident,request_seconds=10): pass
        p=out/ident/'response.bin'
        with Image.open(p) as im: assert im.size==(2000,2000) and im.format=='JPEG'; im.verify()
        row.update(path=str(p.relative_to(R)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    except Exception as exc: row['failure']=repr(exc)
    (out/(ident+'.json')).write_text(json.dumps(row,indent=2)+'\n',encoding='utf-8')
roads=[]
for old in read(B/'spain_review_features_20261111/out/REPORT.json')['results']:
    if old['collection']!='roadlink': continue
    row=dict(id=old['id'],source=old['source'],collection='roadlink',url=old['url'],bbox_lonlat=old['bbox_lonlat']); roads.append(row)
    try:
        with verified_windows_response(row['url'],12_000_000,out/row['id'],request_seconds=25): pass
        p=out/row['id']/'response.bin'; data=read(p); feats=data['features']; nextlinks=[l['href'] for l in data.get('links',[]) if l.get('rel')=='next']
        row.update(path=str(p.relative_to(R)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),count=len(feats),number_matched=data.get('numberMatched'),next_links=nextlinks,
            complete=not nextlinks and data.get('numberMatched',len(feats))==len(feats))
    except Exception as exc: row['failure']=repr(exc)
    (out/(row['id']+'.json')).write_text(json.dumps(row,indent=2)+'\n',encoding='utf-8')
report=dict(results=prior['results']+rows,road_results=roads,unattempted=[],layouts=0,newly_admitted_area_km2=0,
    limitations='Prior PNG partials and first road timeouts retained. Road pagination flags remain binding; dated aerial screening does not prove absence of minor works.')
(out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
