"""Bounded imagery/thematic evidence for already retained Spanish strips.

REUSE CHECK: spain_review_jpeg_20261111 supplies dated registered requests;
spain_review_features_20261111 supplies advertised collection identifiers and
completeness semantics. Extend pagination inside bounded requests, keeping
every raw response and partial failure. This neither renders nor admits masks.
"""
from pathlib import Path
from urllib.parse import urlencode,urlparse
import argparse,hashlib,json,time
from PIL import Image
from rasterio.warp import transform_bounds
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--mode',choices=['imagery','features'],required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--extension',action='store_true')
a=ap.parse_args();O=a.out;O.mkdir();rows=[];start=time.monotonic()
sources=read(B/('a1_extension_evidence_20261112/out/REPORT.json' if a.extension else 'a1_gap_strips_20261111/out/REPORT.json'))['sources']
assert not a.extension or a.mode=='features'
report=dict(mode=a.mode,results=rows,layouts=0,newly_admitted_km2=0,attribution='IGN/CNIG and contributing administrations; PNOA2013 and PNOA2016, CC BY 4.0 scne.es.',
    limitations='Requested imagery sampling is not native resolution. Dated thematic data and incomplete responses cannot establish absence of features. No source admission or terrain generation.')
def save(): (O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
def fetch(ident,url,cap,seconds):
    with verified_windows_response(url,cap,O/ident,request_seconds=seconds):pass
    p=O/ident/'response.bin'
    return p,dict(path=str(p.relative_to(R)),sha256=sha(p),bytes=p.stat().st_size,url=url)
if a.mode=='imagery':
    todo=[]
    for c in range(5):
        for src in sources:
            l,b,r,t=src['bounds_utm'];bounds=[l+c*10000,b,l+(c+1)*10000,t]
            todo.append(dict(id=src['id']+f'_c{c}',source=src['id'],column=c,bounds_utm=bounds,
                layer='PNOA2013' if src['id']=='campina_cordoba' else 'PNOA2016',sampling_m=5,width=2000,height=2020))
    for tile in todo:
        if time.monotonic()-start>195:break
        row=dict(tile);rows.append(row)
        params=dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',SRS='EPSG:25830',BBOX=','.join(map(str,tile['bounds_utm'])),
            WIDTH=tile['width'],HEIGHT=tile['height'],LAYERS=tile['layer'],STYLES='',FORMAT='image/jpeg')
        url='https://www.ign.es/wms/pnoa-historico?'+urlencode(params);row['url']=url
        try:
            p,receipt=fetch(tile['id'],url,6_000_000,18)
            with Image.open(p) as im:assert im.size==(2000,2020) and im.format=='JPEG';im.verify()
            row.update(receipt)
        except Exception as exc:row['failure']=repr(exc)
        save();print(tile['id'],row.get('bytes'),row.get('failure'),flush=True)
    report['unattempted']=[t['id'] for t in todo if t['id'] not in {r['id'] for r in rows}]
else:
    catalogue=read(B/'spain_review_context_20261111/out/feature_catalogue/response.bin')
    ids={c['id'] for c in catalogue['collections']}
    report['landcover_query']='Earlier SIOSE transfers failed. No repeated failed query here; use complete imagery and explicit uncertainty exclusions.'
    for collection in ['standingwater','wetland','roadlink']:
        assert collection in ids
        for src in sources:
            bounds=transform_bounds('EPSG:25830','EPSG:4326',*src['bounds_utm'],densify_pts=21)
            row=dict(id=src['id']+'_'+collection,source=src['id'],collection=collection,bbox_lonlat=bounds,pages=[],complete=False)
            rows.append(row);seen=set();features=[];next_url='https://api-features.idee.es/collections/'+collection+'/items?'+urlencode(dict(f='json',bbox=','.join(map(str,bounds)),limit=2000))
            for page in range(4 if collection=='roadlink' else 2):
                if time.monotonic()-start>130:row['stop']='Request reserve reached';break
                u=urlparse(next_url);assert u.scheme=='https' and u.hostname=='api-features.idee.es'
                page_record=dict(page=page,url=next_url);row['pages'].append(page_record)
                try:
                    p,receipt=fetch(row['id']+f'_p{page}',next_url,6_000_000,11);data=read(p);page_record.update(receipt)
                    matched=data.get('numberMatched');row.setdefault('number_matched',matched)
                    assert row['number_matched']==matched
                    for feature in data['features']:
                        identity=str(feature.get('id',json.dumps(feature,sort_keys=True)))
                        assert identity not in seen,'Duplicate feature across pages'
                        seen.add(identity);features.append(feature)
                    links=[l['href'] for l in data.get('links',[]) if l.get('rel')=='next']
                    row['next_links']=links;row['count']=len(features)
                    if not links:
                        row['complete']=matched is None or len(features)==matched
                        break
                    next_url=links[0]
                except Exception as exc:page_record['failure']=repr(exc);break
                save()
            if features or (row['complete'] and row.get('count')==0):
                p=O/(row['id']+'.geojson');p.write_text(json.dumps(dict(type='FeatureCollection',features=features),ensure_ascii=False),encoding='utf-8')
                row.update(path=str(p.relative_to(R)),sha256=sha(p),bytes=p.stat().st_size,count=len(features))
            save();print(row['id'],row.get('count'),row['complete'],flush=True)
save()
