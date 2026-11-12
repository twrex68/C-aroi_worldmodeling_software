from pathlib import Path
import sys,json,math
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'feedback_landcover_index_audit_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
import numpy as np,rasterio
r=json.loads((B/'feedback_calibration_crops_20261111/out/REPORT.json').read_text());rows=[]
for row in r['results']:
 with rasterio.open(row['landcover_source']['path']) as ds:lc=ds.read(1);tr=ds.transform
 with np.load(row['pairs']) as d:
  for i,(lon,lat) in enumerate(zip(d['lon'],d['lat'])):
   col=(lon-tr.c)/tr.a; rr=(lat-tr.f)/tr.e;x=math.floor(col);y=math.floor(rr);oldx,oldy=(~tr)*(lon,lat)
   if lc[y,x]!=d['landcover'][i]:rows.append(dict(id=row['id'],shot=int(d['shot_number'][i]),direct_col=col,direct_row=rr,affine_col=oldx,affine_row=oldy,saved_class=int(d['landcover'][i]),direct_class=int(lc[y,x]),patch=lc[y-1:y+2,x-1:x+2].tolist()))
(O/'REPORT.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows))
