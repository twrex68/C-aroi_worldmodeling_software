"""Next-version metadata probe: use observed official endpoints and preserve failures.
REUSE: r2 bounded response loop. No further DEMNAS requests after its catalogue,
two northern probes and southern control all timed out.
"""
from pathlib import Path
from urllib.parse import urlencode
import json,time,sys,hashlib
from c1_etopo_windows_v10 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'district_qualification_probe_r3_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
items=[('modern_imagery_uppercase','https://titiler.terrascope.be/wms?SERVICE=WMS&REQUEST=GetCapabilities&VERSION=1.3.0'),('uruguay_official_ortho','https://mapas.ide.uy/geoservicios/WMS/WMS_Uruguay_IDEuy_Ortofotos?SERVICE=WMS&REQUEST=GetCapabilities&VERSION=1.1.1'),('s2_public_index','https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/?list-type=2&max-keys=5'),('haitidata_home','https://haitidata.org/'),('haiti_ignfi_lineage','https://www.ignfi.fr/wp-content/uploads/2017/03/CARTOGRAPHY.IGNFI_.brochure.2016.EN_.pdf')]
results=[];deadline=time.monotonic()+165
for name,url in items:
 if time.monotonic()+35>deadline:break
 p=O/name;row=dict(id=name,url=url)
 try:
  with verified_windows_response(url,12_000_000,p):pass
  raw=(p/'response.bin').read_bytes();row.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),response=str((p/'response.bin').relative_to(R)))
 except Exception as e:row['failure']=repr(e)
 results.append(row);(O/(name+'.json')).write_text(json.dumps(row,indent=2),encoding='utf-8')
(O/'REPORT.json').write_text(json.dumps(dict(results=results,unattempted=[n for n,u in items if n not in {r['id'] for r in results}],layouts=0,terrain_attempts=0),indent=2),encoding='utf-8');print(results)
