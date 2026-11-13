"""Read alternate GNS geological units and a date-filtered ECAN imagery window."""
import argparse,hashlib,json,time
from pathlib import Path
from urllib.parse import urlencode,urlparse
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
D=a.root/'ChatGPT/world_model/evidence/sa13';M=read(a.root/'ChatGPT/world_model/evidence/sq13/metadata_r1/out/REPORT.json')['sources'][2]
start=time.monotonic();report=dict(status='IN_PROGRESS',responses=[],qualified=False)
def save():(a.out/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
def fetch(name,url,seconds=25,binary=False):
    row=dict(id=name,url=url);report['responses'].append(row)
    if time.monotonic()-start+seconds+4>111:row['status']='NOT_ATTEMPTED_TIME_RESERVE';save();return None
    try:
        with verified_windows_response(url,25_000_000,a.out/name,request_seconds=seconds):pass
        p=a.out/name/'response.bin';v=p if binary else read(p)
        if not binary:
            assert not v.get('error'),v.get('error')
            (a.out/(name+'.json')).write_text(json.dumps(v,indent=2),encoding='utf-8')
        row.update(status='RETAINED',path=p.relative_to(a.root).as_posix(),sha256=sha(p),bytes=p.stat().st_size);save();return v
    except Exception as exc:row.update(status='FAILED',failure=f'{type(exc).__name__}: {exc}');save();return None
layers=read(D/'nz_discovery_r1/out/REPORT.json')['gns_layers']
name='gns:NZL_GNS_250K_geological_units_scale500k'
assert any(l['Name']==name for l in layers)
q=dict(service='WFS',request='GetFeature',version='1.0.0',typeName=name,outputFormat='application/json',
    srsName='EPSG:4326',bbox=','.join(map(str,M['study_bounds']['4326']))+',EPSG:4326',maxFeatures=3000)
g=fetch('canterbury_geology_wfs','https://maps.gns.cri.nz/geology/wfs?'+urlencode(q),30)
if g:
    report['geology']=dict(features=len(g.get('features',[])),total_features=g.get('totalFeatures'),
        number_returned=g.get('numberReturned'),number_matched=g.get('numberMatched'),
        crs=g.get('crs'),edition_not_assumed_2023=True,query_complete=False)
    n=g.get('numberMatched',g.get('totalFeatures'))
    report['geology']['query_complete']=isinstance(n,int) and n==len(g.get('features',[]))
base='https://gisimagery.ecan.govt.nz/arcgis/rest/services/Imagery/Latest_Imagery/ImageServer'
where="Category=1 AND SURVEY_NAME LIKE '%2024%'"
q=dict(f='json',where=where,geometry=','.join(map(str,M['study_bounds']['2193'])),geometryType='esriGeometryEnvelope',inSR=2193,
    spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry='true',outSR=2193)
data=fetch('ecan_2024_items',base+'/query?'+urlencode(q),20)
if data:
    features=data.get('features',[])
    report['imagery_catalogue']=dict(features=len(features),complete=not data.get('exceededTransferLimit',False))
    if features and not data.get('exceededTransferLimit'):
        # Confirm actual date fields, never infer capture from a name alone.
        assert all(1704067200000<=f['attributes']['DATE_FLOWN']<1735689600000 for f in features)
        ids=[f['attributes']['OBJECTID'] for f in features]
        report['imagery_catalogue']['dates_epoch_ms']=sorted({f['attributes']['DATE_FLOWN'] for f in features})
        report['imagery_catalogue']['surveys']=sorted({f['attributes']['SURVEY_NAME'] for f in features})
        if len(ids)<=300:
            b=M['study_bounds']['2193']
            q=dict(f='json',bbox=','.join(map(str,b)),bboxSR=2193,imageSR=2193,size='2048,2048',format='png32',
                interpolation='RSP_BilinearInterpolation',mosaicRule=json.dumps(dict(mosaicMethod='esriMosaicLockRaster',lockRasterIds=ids,mosaicOperation='MT_FIRST')))
            ex=fetch('canterbury_export',base+'/exportImage?'+urlencode(q),30)
            if ex:
                e=ex['extent'];assert e['spatialReference'].get('latestWkid',e['spatialReference'].get('wkid'))==2193
                assert max(abs(x-y) for x,y in zip(b,[e[k] for k in ('xmin','ymin','xmax','ymax')]))<100
                href=ex['href'];assert urlparse(href).scheme=='https' and urlparse(href).hostname==urlparse(base).hostname
                p=fetch('canterbury_image',href,20,True)
                if p:
                    dst=a.out/'canterbury_2024.png';p.rename(dst);report['responses'][-1]['path']=dst.relative_to(a.root).as_posix()
                    report['image']=dict(path=dst.relative_to(a.root).as_posix(),sha256=sha(dst),extent=e,width=ex['width'],height=ex['height'],lock_raster_ids=ids,overview_only=True)
        else:report['imagery_hold']='More than 300 items; explicit spatial partition is required before a locked export'
report.update(status='ALTERNATE_SOURCE_PASS_COMPLETE_NOT_QUALIFIED',seconds=time.monotonic()-start);save()
