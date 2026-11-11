"""Independent native-to-saved height-unit check, not terrain qualification.
The native witnesses predate acquisition. Their local ranges provide an
independent dimensional check on the two new dtype/unit cases.
"""
from pathlib import Path
import json,hashlib
import numpy as np
import rasterio
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O=B/'district_unit_witness_20261111/out';O.mkdir();O.with_name('work').mkdir()
cases=[('Haiti unscaled UInt16',B/'district_alternatives_probe_20261111/out/haiti_native_witness.npz',B/'district_haiti_samples_20261111/out/haiti_massif_de_la_selle.tif',1.0),('England integer millimetres',B/'district_alternatives_probe_r2_20261111/out/england_native_witness.npz',B/'district_england_samples_20261111/out/england_lake_district.tif',0.001)]
checks=[]
for label,witness,grid,to_m in cases:
 with np.load(witness) as z:a=z['height'][z['valid']].astype('float64')
 assert a.size==4096
 lo,hi=float(a.min())*to_m,float(a.max())*to_m
 with rasterio.open(grid) as ds:
  centre=ds.read(1,window=((ds.height//2,ds.height//2+1),(ds.width//2,ds.width//2+1))).item()
  assert ds.res==(25,25) and centre!=ds.nodata
 # A 5 m tolerance covers native/overview spatial support differences locally.
 # This is a units check only, never a claimed vertical-accuracy threshold.
 passed=lo-5<=centre<=hi+5
 checks.append(dict(case=label,native_file=str(witness.relative_to(R)),native_sha256=hashlib.sha256(witness.read_bytes()).hexdigest(),grid=str(grid.relative_to(R)),native_range_m=[lo,hi],saved_centre_m=centre,passed=passed))
report=dict(passed=all(c['passed'] for c in checks),checks=checks,scientific_qualification=False)
(O/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report));assert report['passed']
