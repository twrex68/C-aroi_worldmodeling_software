"""Bound source-quality prefixes and inspect dated image coverage and geology."""
import argparse,hashlib,json,sys,traceback,xml.etree.ElementTree as ET,zipfile,importlib.util
from pathlib import Path
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=read(R/'ChatGPT/world_model/evidence/dv13/catalogue_r1/out/REPORT.json');bbox=base['query_bbox_lonlat'];q=[]
prefix='StagedProducts/Elevation/metadata/CA_FEMAR9Southeast_D24/'
for ident,p in [('root_quality',prefix),('wu5_quality',prefix+'CA_FEMAR9Southeast_5_D24/spatial_metadata/contractor_provided/'),('wu5_reports',prefix+'CA_FEMAR9Southeast_5_D24/reports/')]:
 q.append(dict(id=ident,url='https://prd-tnm.s3.amazonaws.com/?'+urlencode({'list-type':2,'prefix':p,'delimiter':'/','max-keys':1000}),kind='listing',cap=1000000,seconds=8))
params=dict(f='json',where='Category=1',geometry=','.join(map(str,bbox)),geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry='true',outSR=4326,resultRecordCount=1000)
q.append(dict(id='imagery_catalogue',url='https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer/query?'+urlencode(params),kind='json',cap=4000000,seconds=8))
q.append(dict(id='geology_archive',url='https://pubs.usgs.gov/sim/3013/downloads/DataFiles.zip',kind='zip',cap=65000000,seconds=18))
def fetch(row):
 row=dict(row);folder=a.out/row['id']
 try:
  with verified_windows_response(row['url'],row['cap'],folder,request_seconds=row['seconds']):pass
  p=folder/'response.bin';row.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
  if row['kind']=='listing':
   root=ET.parse(p).getroot();ns={'s':'http://s3.amazonaws.com/doc/2006-03-01/'};assert root.findtext('s:IsTruncated',namespaces=ns)=='false'
   row.update(entries=[dict(key=e.findtext('s:Key',namespaces=ns),size=int(e.findtext('s:Size',namespaces=ns))) for e in root.findall('s:Contents',ns)],prefixes=[e.findtext('s:Prefix',namespaces=ns) for e in root.findall('s:CommonPrefixes',ns)])
  elif row['kind']=='json':
   data=read(p);assert 'error' not in data,data.get('error');assert not data.get('exceededTransferLimit',False),'Incomplete image population';row.update(features=data['features'])
  else:
   with zipfile.ZipFile(p) as z:row['members']=[dict(name=x.filename,bytes=x.file_size,compressed=x.compress_size,crc=x.CRC) for x in z.infolist()]
 except Exception as e:row.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
 return row
with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(fetch,q))
(a.out/'REPORT.json').write_text(json.dumps(dict(requests=rows,modules={x:importlib.util.find_spec(x) is not None for x in ('fiona','osgeo','pyogrio','shapefile','pypdf')},source_admissions=0),indent=2)+'\n',encoding='utf-8')
print(json.dumps([dict(id=x['id'],status=x['status'],bytes=x.get('bytes')) for x in rows]))
