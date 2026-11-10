"""Acquire the fixed Southland footprint from explicitly locked LiDAR rasters.
REUSE CHECK: iowa_round3_acquisition_20261109 and c1_etopo_windows_v6 raw-GIS
mode supply the request, archive and hash-readback pattern. No new downloader.
The 3 m provider overviews are delivered at 8 m; this is not native 1 m data.
A separate single native tile preserves a bounded comparison sample.
"""
from pathlib import Path
import contextlib, hashlib, json, os, subprocess, sys, time, traceback, zipfile
from urllib.parse import urlencode, urlsplit

root = Path(__file__).resolve().parents[4]
ev = root/'ChatGPT/world_model/evidence/LP_R04_20261025'
campaign = ev/'linz_acquisition_20261110'
out = campaign/'out'; work = campaign/'work'; out.mkdir(); work.mkdir()
deadline = time.monotonic()+1500
read = lambda p: json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
    with Path(p).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def save(p, obj):
    with p.open('x',encoding='utf-8') as f:
        json.dump(obj,f,indent=2); f.flush(); os.fsync(f.fileno())
def failure(k,v,t):
    with (work/'FAILURE.log').open('x') as f: traceback.print_exception(k,v,t,file=f)
sys.excepthook = failure
def raw(folder, ident):
    m=read(folder/'manifest.json'); assert m['download_complete']
    assert sha(folder/'raw_gis_assets.zip')==m['archive_sha256']
    row=next(a for a in m['assets'] if a['id']==ident)
    with zipfile.ZipFile(folder/'raw_gis_assets.zip') as z: b=z.read(row['member'])
    assert hashlib.sha256(b).hexdigest()==row['sha256']
    return b,row
def fetch(name,assets,per,total):
    config=out/(name+'.catalog.json')
    save(config,dict(purpose='raw-gis-discovery',max_download_bytes=total,max_asset_bytes=per,assets=assets))
    seconds=min(900,int(deadline-time.monotonic()-40)); assert seconds>=40
    with (work/(name+'.log')).open('x') as log:
        subprocess.run([sys.executable,'-B',str(root/'v3_new_world/modeling/scripts/c1_etopo_windows_v6.py'),
            '--raw-gis-catalog',str(config),'--out',str(out/name),'--budget-seconds',str(seconds)],
            stdout=log,stderr=log,check=True)
    return out/name

with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
    fp=read(ev/'linz_catalogue_20261110/FOOTPRINT.json'); base=fp['service']
    metadata=ev/'linz_catalogue_20261110/out'
    b,_=raw(metadata,'overview_footprints'); catalog=json.loads(b)
    assert not catalog.get('exceededTransferLimit')
    overviews=[f for f in catalog['features'] if f['attributes']['LowPS']==3]
    ids=sorted(f['attributes']['OBJECTID'] for f in overviews)
    assert len(ids)==20 and all(f['attributes']['Category']==2 for f in overviews)
    b,_=raw(metadata,'centre_native'); native=json.loads(b)['features']; assert len(native)==1
    native=native[0]; na=native['attributes']; assert na['LowPS']==1 and na['Category']==1
    xy=[p for ring in native['geometry']['rings'] for p in ring]
    nb=[min(p[0] for p in xy),min(p[1] for p in xy),max(p[0] for p in xy),max(p[1] for p in xy)]
    left,bottom,right,top=fp['bbox_nztm']; middle=(bottom+top)//2
    assert (middle-bottom)%8==0 and (right-left)%8==0
    requests=[]
    for name,bbox,spacing,locked in [('southland_south',[left,bottom,right,middle],8,ids),
             ('southland_north',[left,middle,right,top],8,ids),('southland_native_centre',nb,1,[na['OBJECTID']])]:
        size=[int((bbox[2]-bbox[0])/spacing),int((bbox[3]-bbox[1])/spacing)]
        assert 0<size[0]<=15000 and 0<size[1]<=4100
        rule=dict(mosaicMethod='esriMosaicLockRaster',lockRasterIds=locked,mosaicOperation='MT_FIRST')
        query=dict(bbox=','.join(map(str,bbox)),bboxSR=2193,imageSR=2193,size=','.join(map(str,size)),
          adjustAspectRatio='false',format='tiff',pixelType='F32',compression='LZ77',
          interpolation='RSP_BilinearInterpolation',renderingRule=json.dumps(dict(rasterFunction='None')),
          mosaicRule=json.dumps(rule,separators=(',',':')),f='json')
        requests.append(dict(id=name,url=base+'/exportImage?'+urlencode(query),bbox_nztm=bbox,
                             size=size,spacing_m=spacing,locked_ids=locked,reference_id='nz_southland_downs'))
    save(out/'SOURCE_SELECTION.json',dict(footprint=fp,overview_attributes=[f['attributes'] for f in overviews],
       native_attributes=na,requests=requests,provider_metadata_archive_sha256=sha(metadata/'raw_gis_assets.zip'),
       support='1 m source tiles -> provider 3 m overviews -> bilinear 8 m delivery; native centre tile separate',
       version='Council service Southland_2021_2023, not asserted identical to current LINZ 2020-2024 layer'))
    meta=fetch('export_metadata',requests,8*2**20,24*2**20)
    assets=[]
    for req in requests:
        b,_=raw(meta,req['id']); response=json.loads(b)
        assert 'href' in response and urlsplit(response['href']).netloc==urlsplit(base).netloc,response
        assert [response['width'],response['height']]==req['size'],response
        extent=response['extent']; assert [extent[k] for k in ['xmin','ymin','xmax','ymax']]==req['bbox_nztm'],response
        assets.append(dict(req,url=response['href'],export_metadata=response))
    payload=fetch('elevation',assets,224*2**20,512*2**20)
    rows=[]
    for req in requests:
        b,row=raw(payload,req['id']); assert b[:4] in (b'II*\x00',b'MM\x00*')
        assert len(b)>100000
        rows.append(dict(id=req['id'],member=row['member'],sha256=row['sha256'],bytes=len(b),
                        spacing_m=req['spacing_m'],bbox_nztm=req['bbox_nztm'],size=req['size']))
    save(out/'READBACK.json',dict(status='SOUTHLAND_ACQUIRED_NOT_QUALIFIED',centre_wgs84=[-46.1,168.6],
      archive=str(payload/'raw_gis_assets.zip'),archive_sha256=sha(payload/'raw_gis_assets.zip'),members=rows,
      licence='CC BY 4.0',attribution='Environment Southland; LiDAR collected by Aerial Surveys Ltd; LINZ distribution',
      crs='EPSG:2193',vertical_datum='NZVD2016',source_kind='bare-earth LiDAR DEM',
      terrain_attempts=0,layouts=0,physical_steps=0,
      limitations=['Grid coverage and saved-array readback still pending.',
        'Provider overview filtering and 8 m delivery losses have not been qualified.',
        'Scientific imagery, exclusion masks and author confirmation are pending; mask round remains HELD.']))
    print('Southland acquisition complete',sum(r['bytes'] for r in rows),flush=True)
