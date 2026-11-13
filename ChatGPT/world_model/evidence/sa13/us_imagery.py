"""Complete the approved US windows using dated, explicitly locked NAIP items."""
import argparse, hashlib, json, time
from pathlib import Path
from urllib.parse import urlencode, urlparse
from c1_etopo_windows_v11 import verified_windows_response

ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=a.root/'ChatGPT/world_model/evidence/sq13'
meta=read(old/'metadata_r1/out/REPORT.json')
start=time.monotonic();report=dict(status='IN_PROGRESS',responses=[],sources=[],qualified=False)
def save():(a.out/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
def fetch(name,url,seconds=25,binary=False):
    row=dict(id=name,url=url);report['responses'].append(row)
    if time.monotonic()-start+seconds+4>198:
        row['status']='NOT_ATTEMPTED_TIME_RESERVE';save();return None
    try:
        with verified_windows_response(url,25_000_000 if binary else 5_000_000,a.out/name,request_seconds=seconds):pass
        p=a.out/name/'response.bin';v=p if binary else read(p)
        if not binary:
            assert not v.get('error'),v.get('error')
            (a.out/(name+'.json')).write_text(json.dumps(v,indent=2),encoding='utf-8')
        row.update(status='RETAINED',path=p.relative_to(a.root).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
        save();return v
    except Exception as exc:
        row.update(status='FAILED',failure=f'{type(exc).__name__}: {exc}');save();return None
base='https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer'
for ident in ('flat_tops','western_cascades'):
    source=next(r for r in meta['sources'] if r['id']==ident)
    result=dict(id=ident,qualified=False,unobserved_is_not_excluded=True);report['sources'].append(result)
    features=[]
    if ident=='flat_tops':
        ids=read(old/'metadata_r1/out/flat_tops_image_ids.json')['objectIds']
        features=read(old/'screen_r1/out/flat_tops_catalogue_0.json')['features']
        result['reused_catalogue']='ChatGPT/world_model/evidence/sq13/screen_r1/out/flat_tops_catalogue_0.json'
    else:
        q=dict(f='json',geometry=','.join(map(str,source['study_bounds']['4326'])),geometryType='esriGeometryEnvelope',
            inSR=4326,spatialRel='esriSpatialRelIntersects',where='Category=1',returnIdsOnly='true')
        data=fetch(ident+'_ids',base+'/query?'+urlencode(q),30)
        if data is None:continue
        ids=data.get('objectIds') or []
    already={f['attributes']['OBJECTID'] for f in features}
    missing=[i for i in ids if i not in already]
    for offset in range(0,len(missing),40):
        page=missing[offset:offset+40]
        q=dict(f='json',objectIds=','.join(map(str,page)),outFields='*',returnGeometry='false')
        data=fetch(ident+'_attributes_'+str(offset),base+'/query?'+urlencode(q),25)
        if data is None:break
        assert not data.get('exceededTransferLimit')
        assert {f['attributes']['OBJECTID'] for f in data['features']}==set(page)
        features.extend(data['features'])
    result.update(catalogue_ids=len(ids),catalogue_records=len(features),catalogue_complete=len(features)==len(ids))
    if len(features)!=len(ids) or not ids:save();continue
    (a.out/(ident+'_catalogue.json')).write_text(json.dumps(dict(features=features),indent=2),encoding='utf-8')
    # Keep all dated records, including distinct capture years where geographic
    # coverage differs. The exact item list is the date authority, not a label.
    assert all(f['attributes'].get('acquisition_date') for f in features)
    locked=sorted(ids)
    result['capture_years']=sorted({f['attributes']['Year'] for f in features})
    result['acquisition_dates_epoch_ms']=sorted({f['attributes']['acquisition_date'] for f in features})
    bounds=source['study_bounds']['3857']
    q=dict(f='json',bbox=','.join(map(str,bounds)),bboxSR=3857,imageSR=3857,size='2048,2048',format='png32',
        interpolation='RSP_BilinearInterpolation',mosaicRule=json.dumps(dict(mosaicMethod='esriMosaicLockRaster',lockRasterIds=locked,mosaicOperation='MT_FIRST')),
        renderingRule=json.dumps(dict(rasterFunction='NaturalColor')))
    export=fetch(ident+'_export',base+'/exportImage?'+urlencode(q),30)
    if not export:continue
    e=export['extent'];assert e['spatialReference'].get('latestWkid',e['spatialReference'].get('wkid'))==3857
    assert max(abs(x-y) for x,y in zip(bounds,[e[k] for k in ('xmin','ymin','xmax','ymax')]))<100
    href=export['href'];assert urlparse(href).scheme=='https' and urlparse(href).hostname==urlparse(base).hostname
    raw=fetch(ident+'_image',href,20,True)
    if raw:
        p=a.out/(ident+'_naip.png');raw.rename(p)
        report['responses'][-1]['path']=p.relative_to(a.root).as_posix()
        result['image']=dict(path=p.relative_to(a.root).as_posix(),sha256=sha(p),extent=e,
            width=export['width'],height=export['height'],lock_raster_ids=locked,overview_only=True)
    save()
report.update(status='BOUNDED_IMAGERY_PASS_COMPLETE_NOT_QUALIFIED',seconds=time.monotonic()-start)
save()
