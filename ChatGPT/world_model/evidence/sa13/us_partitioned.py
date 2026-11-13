"""Respect the observed 50-raster NAIP limit; keep source images separate."""
import argparse,hashlib,json,time
from pathlib import Path
from urllib.parse import urlencode,urlparse
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
D=a.root/'ChatGPT/world_model/evidence/sa13';old=a.root/'ChatGPT/world_model/evidence/sq13'
meta=read(old/'metadata_r1/out/REPORT.json');limit=read(old/'metadata_r1/out/naip_service.json')['maxMosaicImageCount']
assert limit==50
report=dict(status='IN_PROGRESS',responses=[],images=[],max_mosaic_images=limit,qualified=False);start=time.monotonic()
def save():(a.out/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
def fetch(name,url,seconds=15,binary=False):
    row=dict(id=name,url=url);report['responses'].append(row)
    if time.monotonic()-start+seconds+4>132:row['status']='NOT_ATTEMPTED_TIME_RESERVE';save();return None
    try:
        with verified_windows_response(url,25_000_000 if binary else 4_000_000,a.out/name,request_seconds=seconds):pass
        p=a.out/name/'response.bin';v=p if binary else read(p)
        if not binary:
            assert not v.get('error'),v.get('error')
            (a.out/(name+'.json')).write_text(json.dumps(v,indent=2),encoding='utf-8')
        row.update(status='RETAINED',path=p.relative_to(a.root).as_posix(),sha256=sha(p),bytes=p.stat().st_size);save();return v
    except Exception as exc:row.update(status='FAILED',failure=f'{type(exc).__name__}: {exc}');save();return None
base='https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer'
def export(ident,part,ids):
    assert 0<len(ids)<=limit
    b=next(s for s in meta['sources'] if s['id']==ident)['study_bounds']['3857']
    q=dict(f='json',bbox=','.join(map(str,b)),bboxSR=3857,imageSR=3857,size='2048,2048',format='png32',
        interpolation='RSP_BilinearInterpolation',mosaicRule=json.dumps(dict(mosaicMethod='esriMosaicLockRaster',lockRasterIds=ids,mosaicOperation='MT_FIRST')),
        renderingRule=json.dumps(dict(rasterFunction='NaturalColor')))
    name=ident+'_'+part
    ex=fetch(name+'_export',base+'/exportImage?'+urlencode(q),20)
    if not ex:return
    e=ex['extent'];assert e['spatialReference'].get('latestWkid',e['spatialReference'].get('wkid'))==3857
    assert max(abs(x-y) for x,y in zip(b,[e[k] for k in ('xmin','ymin','xmax','ymax')]))<100
    href=ex['href'];assert urlparse(href).scheme=='https' and urlparse(href).hostname==urlparse(base).hostname
    raw=fetch(name+'_image',href,12,True)
    if raw:
        p=a.out/(name+'.png');raw.rename(p);report['responses'][-1]['path']=p.relative_to(a.root).as_posix()
        report['images'].append(dict(source=ident,part=part,path=p.relative_to(a.root).as_posix(),sha256=sha(p),
            extent=e,width=ex['width'],height=ex['height'],lock_raster_ids=ids,overview_only=True));save()
flat=read(D/'us_r1/out/flat_tops_catalogue.json')['features']
south={f['attributes']['OBJECTID'] for f in read(old/'screen_r1/out/flat_tops_catalogue_0.json')['features']}
export('flat_tops','north',sorted(f['attributes']['OBJECTID'] for f in flat if f['attributes']['OBJECTID'] not in south))
ids=read(D/'us_r1/out/western_cascades_ids.json')['objectIds']
features=read(D/'us_r1/out/western_cascades_attributes_0.json')['features']
have={f['attributes']['OBJECTID'] for f in features};missing=[i for i in ids if i not in have]
for offset in range(0,len(missing),24):
    wanted=missing[offset:offset+24]
    q=dict(f='json',objectIds=','.join(map(str,wanted)),outFields='*',returnGeometry='false')
    data=fetch('western_cascades_attributes_'+str(offset),base+'/query?'+urlencode(q),15)
    if data is None:break
    assert not data.get('exceededTransferLimit') and {f['attributes']['OBJECTID'] for f in data['features']}==set(wanted)
    features.extend(data['features'])
report['western_cascades_catalogue_complete']={f['attributes']['OBJECTID'] for f in features}==set(ids)
if report['western_cascades_catalogue_complete']:
    assert all(f['attributes'].get('acquisition_date') for f in features)
    (a.out/'western_cascades_catalogue.json').write_text(json.dumps(dict(features=features),indent=2),encoding='utf-8')
    for offset in range(0,len(ids),44):export('western_cascades',str(offset),sorted(ids)[offset:offset+44])
report.update(status='PARTITIONED_EXPORT_FINISHED_NOT_QUALIFIED',seconds=time.monotonic()-start);save()
