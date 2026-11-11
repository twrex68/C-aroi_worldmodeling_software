"""Scoped metadata plan and native witness; no source admission.
REUSE: r6 COG frame, r4 native witness, Lungau Schannel header evidence.
The fixed inputs are approved roster rows and retained official metadata.
"""
from pathlib import Path
import json, os, hashlib, subprocess, shutil, traceback, xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O=B/'district_alternatives_probe_20261111/out';O.mkdir();W=O.with_name('work');W.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
M=B/'district_alternatives_metadata_r2_20261111/out'
os.environ['GDAL_CURL_CA_BUNDLE']='C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/certifi/cacert.pem'
os.environ['PROJ_CURL_CA_BUNDLE']=os.environ['GDAL_CURL_CA_BUNDLE']
import numpy as np
import rasterio
from rasterio.windows import Window
from pyproj import Transformer
rows={r['id']:r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows']}
row=rows['haiti_massif_de_la_selle'];assert row['centre_latlon']==[18.35,-72.1] and row['approved_half_km']==25
lat,lon=row['centre_latlon'];cx,cy=Transformer.from_crs(4326,32618,always_xy=True).transform(lon,lat)
cx,cy=round(cx/25)*25,round(cy/25)*25;bounds=[cx-32500,cy-32500,cx+32500,cy+32500]
vrt=ET.fromstring((M/'haiti_vrt/haiti_vrt_https/response.bin').read_bytes());gt=list(map(float,vrt.findtext('GeoTransform').split(',')))
index=ET.fromstring((M/'haiti_be_index/haiti_be_index_https/response.bin').read_bytes());ns={'s':'http://s3.amazonaws.com/doc/2006-03-01/'}
assert index.findtext('s:IsTruncated',namespaces=ns)=='false'
sizes={x.findtext('s:Key',namespaces=ns):int(x.findtext('s:Size',namespaces=ns)) for x in index.findall('s:Contents',ns)}
assets=[];central=None
for s in vrt.find('VRTRasterBand').findall('ComplexSource'):
 d=s.find('DstRect').attrib;x=gt[0]+float(d['xOff'])*gt[1];y=gt[3]+float(d['yOff'])*gt[5]
 bb=[x,y+float(d['ySize'])*gt[5],x+float(d['xSize'])*gt[1],y]
 if bb[2]<=bounds[0] or bb[0]>=bounds[2] or bb[3]<=bounds[1] or bb[1]>=bounds[3]:continue
 key='Haiti_16/'+s.findtext('SourceFilename');a=dict(url='https://opentopography.s3.sdsc.edu/raster/'+key,bounds_utm18=bb,bytes=sizes[key],source_metadata='Haiti_16_be.vrt')
 assets.append(a)
 if bb[0]<cx<bb[2] and bb[1]<cy<bb[3]:central=a
assert central and assets
plan=dict(campaign='ChatGPT/world_model/evidence/LP_R04_20261025/district_haiti_samples_20261111',worker_seconds=850,ids=[row['id']],assets={row['id']:assets},actual_providers={row['id']:'OpenTopography Haiti 2014-2016 DTM; source lineage and datum qualification pending'})
(O/'HAITI_PLAN.json').write_text(json.dumps(plan,indent=2),encoding='utf-8')
record=dict(approved_row=row,bounds_utm18=bounds,tile_count=len(assets),full_native_bytes=sum(a['bytes'] for a in assets),probe_only=True)
try:
 with rasterio.Env(GDAL_CACHEMAX=64*2**20,GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='30',GDAL_HTTP_CONNECTTIMEOUT='10',GDAL_HTTP_MAX_RETRY='0'):
  with rasterio.open('/vsicurl/'+central['url']) as src:
   y,x=src.index(cx,cy);assert 32<=x<src.width-32 and 32<=y<src.height-32
   a=src.read(1,window=Window(x-32,y-32,64,64),masked=True)
   record.update(native_url=central['url'],crs=src.crs.to_string(),dtype=src.dtypes[0],res=src.res,nodata=src.nodata,scales=src.scales,offsets=src.offsets,tags=src.tags(),overviews=src.overviews(1),valid_cells=int(a.count()),minimum=float(a.min()),maximum=float(a.max()))
   np.savez_compressed(O/'haiti_native_witness.npz',height=a.data,valid=~np.ma.getmaskarray(a));record['native_witness_sha256']=hashlib.sha256((O/'haiti_native_witness.npz').read_bytes()).hexdigest()
except Exception as e:record.update(failure=repr(e));(W/'haiti_failure.txt').write_text(traceback.format_exc())
url=read(M/'nc_item/nc_item_https/response.bin')['url'];exe=shutil.which('curl.exe');assert b'Schannel' in subprocess.check_output([exe,'--version'])
cmd=[exe,'--silent','--show-error','--head','--location','--proto','=https','--proto-redir','=https','--connect-timeout','10','--max-time','30','--dump-header',str(O/'nc_headers.txt'),'--output',str(W/'nc_head.txt'),'--write-out','%{json}',url]
r=subprocess.run(cmd,capture_output=True,timeout=35);(O/'nc_curl.json').write_bytes(r.stdout);(W/'nc_stderr.txt').write_bytes(r.stderr)
j=json.loads(r.stdout);record['nc_header_request']=dict(url=url,returncode=r.returncode,http_code=j['http_code'],tls_verified=j['ssl_verify_result']==0)
(O/'REPORT.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps(record))
