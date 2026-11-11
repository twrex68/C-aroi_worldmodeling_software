"""Bounded next-round metadata using the existing verified HTTPS reader.
REUSE: district_alternatives_probe_20261111 and c1_etopo_windows_v10 response
custody. Each independent request retains errors; no blind repeated retries.
"""
from pathlib import Path
from urllib.parse import urlencode
import json,time,sys,hashlib
from c1_etopo_windows_v10 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'district_qualification_probe_r2_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
base='https://geoservices.big.go.id/raster/rest/services/DEMNAS/DEM_Indonesia/ImageServer';items=[]
items.append(('modern_imagery_capabilities','https://titiler.terrascope.be/wms?'+urlencode(dict(service='WMS',request='GetCapabilities',version='1.1.1'))))
# Exact tile-name query replaces the previous expensive spatial query.
items.append(('demnas_exact_tiles',base+'/query?'+urlencode(dict(f='json',where="Name LIKE '%3213-61%' OR Name LIKE '%3213-62%' OR Name LIKE '%3313-41%' OR Name LIKE '%3313-42%'",outFields='OBJECTID,Name,Category,LowPS,HighPS',returnGeometry='true',outSR=4326))))
for name,x,y in [('north_west',137.875,-2.375),('north_east',138.125,-2.375),('south_control',138.125,-2.625)]:
 items.append(('demnas_'+name,base+'/identify?'+urlencode(dict(f='json',geometry=f'{x},{y}',geometryType='esriGeometryPoint',sr=4326,returnGeometry='false',returnCatalogItems='true',returnPixelValues='true'))))
items.append(('uruguay_ortho_capabilities','https://mapas.ide.uy/geoserver/ortofotos/wms?'+urlencode(dict(service='WMS',request='GetCapabilities',version='1.1.1'))))
items.append(('haiti_geonode_search','https://haitidata.org/api/v2/resources/?search=DTM&page_size=10'))
results=[];deadline=time.monotonic()+230
for name,url in items:
 if time.monotonic()+35>deadline:break
 p=O/name;row=dict(id=name,url=url)
 try:
  with verified_windows_response(url,8_000_000,p):pass
  raw=(p/'response.bin').read_bytes();row.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),response=str((p/'response.bin').relative_to(R)))
  if raw.lstrip().startswith((b'{',b'[')):row['parsed']=json.loads(raw)
 except Exception as e:row['failure']=repr(e)
 results.append(row);(O/(name+'.json')).write_text(json.dumps(row,indent=2),encoding='utf-8')
(O/'REPORT.json').write_text(json.dumps(dict(results=results,unattempted=[n for n,u in items if n not in {r['id'] for r in results}],layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
print([{k:v for k,v in r.items() if k!='parsed'} for r in results])
