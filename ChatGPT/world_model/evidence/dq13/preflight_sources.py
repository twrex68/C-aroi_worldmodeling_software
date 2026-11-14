"""Pin 30 m sidecars, source-quality catalogue and dated imagery services."""
import argparse,hashlib,json,sqlite3,sys,traceback,xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
plan=read(R/'ChatGPT/world_model/evidence/dv13/NEXT_ROUND_PLAN.json');queries=[]
for f in plan['frozen_inputs']:assert sha(R/f['path'])==f['sha256']
for x in plan['dem_assets']:
 name=Path(x['downloadURL']).stem;queries.append(dict(id=name,url=x['downloadURL'][:-4]+'.gpkg',kind='gpkg',source_id=x['sourceId']))
queries.extend([
 dict(id='quality_catalogue',url='https://prd-tnm.s3.amazonaws.com/?'+urlencode({'list-type':2,'prefix':'StagedProducts/Elevation/metadata/CA_FEMAR9Southeast_D24/','max-keys':1000}),kind='listing'),
 dict(id='usda_imagery',url='https://gis.apfo.usda.gov/arcgis/rest/services/NAIP/USDA_CONUS_PRIME/ImageServer?f=pjson',kind='json'),
 dict(id='usgs_imagery',url='https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer?f=pjson',kind='json')])
def fetch(q):
 q=dict(q);folder=a.out/q['id']
 try:
  with verified_windows_response(q['url'],2000000,folder,request_seconds=6):pass
  p=folder/'response.bin';q.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
  if q['kind']=='gpkg':
   with sqlite3.connect(p.as_uri()+'?mode=ro',uri=True) as con:
    con.row_factory=sqlite3.Row;assert con.execute('pragma quick_check').fetchone()[0]=='ok';geometry=[dict(x) for x in con.execute('select * from gpkg_geometry_columns')];tables=[]
    for g in geometry:
     assert g['table_name'].replace('_','').isalnum();rows=[dict(x) for x in con.execute('select * from "'+g['table_name']+'"')]
     for row in rows:
      geom=row.pop(g['column_name']);row['geometry_bytes']=len(geom);row['geometry_sha256']=hashlib.sha256(geom).hexdigest()
     tables.append(dict(table=g['table_name'],features=rows))
    q.update(geometry_columns=geometry,tables=tables,srs=[dict(x) for x in con.execute('select * from gpkg_spatial_ref_sys')])
  elif q['kind']=='listing':
   root=ET.parse(p).getroot();ns={'s':'http://s3.amazonaws.com/doc/2006-03-01/'};assert root.findtext('s:IsTruncated',namespaces=ns)=='false','Catalogue truncation'
   q['entries']=[dict(key=e.findtext('s:Key',namespaces=ns),size=int(e.findtext('s:Size',namespaces=ns)),etag=e.findtext('s:ETag',namespaces=ns)) for e in root.findall('s:Contents',ns)]
  else:
   v=read(p);assert 'error' not in v,v.get('error');q['service']=v
 except Exception as e:q.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
 return q
with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(fetch,queries))
(a.out/'REPORT.json').write_text(json.dumps(dict(requests=rows,source_admissions=0),indent=2)+'\n',encoding='utf-8');print(json.dumps([dict(id=x['id'],status=x['status']) for x in rows]))
