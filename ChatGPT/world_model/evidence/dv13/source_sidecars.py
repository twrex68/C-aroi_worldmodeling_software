"""Read the four listed spatial-metadata sidecars; never read DEM pixels."""
import argparse,hashlib,json,sqlite3,sys,traceback
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dv13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
listing=read(D/'spatial_r1/out/REPORT.json')
queries=[]
for x in listing['requests']:
 assert x['status']=='RETAINED';matches=[v for v in x['entries'] if v['key'].endswith('_20260610.gpkg')];assert len(matches)==1
 queries.append(dict(id=x['id'],entry=matches[0],url='https://prd-tnm.s3.amazonaws.com/'+matches[0]['key']))
def fetch(q):
 q=dict(q);folder=a.out/q['id']
 try:
  with verified_windows_response(q['url'],1000000,folder,request_seconds=4):pass
  p=folder/'response.bin';assert p.stat().st_size==q['entry']['size'];assert p.read_bytes()[:16]==b'SQLite format 3\x00'
  with sqlite3.connect(p.as_uri()+'?mode=ro',uri=True) as con:
   assert con.execute('pragma quick_check').fetchone()[0]=='ok';con.row_factory=sqlite3.Row
   contents=[dict(x) for x in con.execute('select * from gpkg_contents')];geometry=[dict(x) for x in con.execute('select * from gpkg_geometry_columns')];tables=[]
   for g in geometry:
    name=g['table_name'];assert name.replace('_','').isalnum();rows=[dict(x) for x in con.execute('select * from "'+name+'"')]
    for row in rows:
     geom=row.pop(g['column_name']);row['geometry_bytes']=len(geom);row['geometry_sha256']=hashlib.sha256(geom).hexdigest()
    tables.append(dict(table=name,features=rows))
   srs=[dict(x) for x in con.execute('select * from gpkg_spatial_ref_sys')]
  q.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p),contents=contents,geometry_columns=geometry,srs=srs,tables=tables)
 except Exception as e:q.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
 return q
with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(fetch,queries))
(a.out/'REPORT.json').write_text(json.dumps(dict(requests=rows,source_admissions=0,elevation_bytes_downloaded=0,limits=['Spatial sidecar features remain to be mapped to the approved window. No raster validity or local accuracy is inferred.']),indent=2)+'\n',encoding='utf-8')
print(json.dumps([dict(id=x['id'],status=x['status'],features=sum(len(t['features']) for t in x.get('tables',[]))) for x in rows]))
