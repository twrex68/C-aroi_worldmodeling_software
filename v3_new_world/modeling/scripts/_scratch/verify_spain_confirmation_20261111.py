"""Independent saved-grid/custody audit using raw coordinates and counts.

REUSE CHECK: uruguay_final_receipts and prior mask confirmation establish
the readback pattern; this checks the new binding and Spain nested crops.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import rasterio
from pyproj import Transformer

R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True)
out=ap.parse_args().out; out.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=read(B/'uruguay_confirmation_20261111/out/APPROVAL.json')
base=R/a['base_approval']['path']; assert sha(base)==a['base_approval']['sha256']
old=read(base); assert sha(Path(old['mask_path']))==old['mask_sha256']
with np.load(old['mask_path']) as f:
    cells=sum(int(f[k+'_proposed'].sum()) for k in old['source_areas_km2'])
p=R/a['addition']['mask_path']; assert sha(p)==a['addition']['mask_sha256']
with np.load(p) as f:
    mask=f[a['addition']['mask_key']]; cells+=int(mask.sum())
    assert np.all(~mask|f['original_candidate']) and not (mask&f['prior_anchor']).any()
assert cells/1600==a['admitted_area_km2']==sum(a['source_areas_km2'].values())==7254.796875
assert 7774-cells/1600==a['shortfall_before_selection_losses_km2']
for row in a['plates']:
    assert sha(R/row['path'])==row['sha256']
small=read(B/'spain_registration_20261111/out/REPORT.json')
wide=read(B/'spain_metadata_capacity_20261111/out/REPORT.json')
checks=[]
for row in [r for r in wide['results'] if r.get('numeric_readback')]:
    name=row['id'].removesuffix('_30km'); p=R/row['path']; assert sha(p)==row['sha256']
    probe=next(r for r in small['results'] if r['id']==name+'_25')
    q=R/probe['path']; assert sha(q)==probe['sha256']
    with rasterio.open(p) as ds, rasterio.open(q) as other:
        z=ds.read(1); sub=other.read(1)
        col=(other.transform.c-ds.transform.c)/25
        line=(ds.transform.f-other.transform.f)/25
        assert col==int(col) and line==int(line)
        crop=z[int(line):int(line)+sub.shape[0],int(col):int(col)+sub.shape[1]]
        diff=crop.astype(float)-sub
        assert np.array_equal(crop,sub)
        yy,xx=np.nonzero(z==0); zero_bounds=None
        if len(xx):
            x=ds.transform.c+(xx+.5)*25; y=ds.transform.f-(yy+.5)*25
            lon,lat=Transformer.from_crs(ds.crs,4326,always_xy=True).transform(x,y)
            zero_bounds=[float(min(lon)),float(min(lat)),float(max(lon)),float(max(lat))]
        checks.append(dict(id=name,raw_sha256=row['sha256'],read_cells=z.size,nested_probe_cells=sub.size,
            exact_nested_probe=True,zero_cells=len(xx),zero_cell_centre_bbox_lonlat=zero_bounds,
            negative_cells=int((z<0).sum()),phase_m=[float((ds.transform.c+12.5+19475)%25),float((ds.transform.f-12.5-4865700)%25)]))
assert len(checks)==2 and all(c['phase_m']==[0,0] for c in checks)
report=dict(passed=True,approval_sha256=sha(B/'uruguay_confirmation_20261111/out/APPROVAL.json'),
    admitted_area_km2=cells/1600,checks=checks,newly_admitted_spain_km2=0,layouts=0,
    limitations='Registration, exact nested values and custody only. Zeros/negative coastal cells are unclassified; no scientific imagery or exclusion approval is implied.')
(out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(checks))
