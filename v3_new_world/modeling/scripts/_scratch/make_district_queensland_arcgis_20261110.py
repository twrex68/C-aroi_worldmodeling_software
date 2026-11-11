"""Bind Queensland's documented fine lidar DEMs, excluding coarse and rendered products."""
from pathlib import Path
import json,hashlib
p=Path(__file__).parent;root=p.parents[3];b=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=(p/'district_arcgis_samples_20261110_r3.py').read_text(encoding='utf-8')
s=s.replace("service={'ARCTICDEM':","service={'ELVIS':'https://spatial-img.information.qld.gov.au/arcgis/rest/services/Elevation/DEM_TimeSeries_AllUsers/ImageServer','ARCTICDEM':")
needle="        scale=111320 if provider=='DEMNAS' else 1"
s=s.replace(needle,"""        if provider=='ELVIS':
            feats=[dict(f,lowps=f['res_value']) for f in feats if f.get('category')==1 and f.get('product_type')==8 and f.get('res_type')==1 and 0<float(f.get('res_value',999))<=1 and 'lidar' in str(f.get('title','')).lower()]
            result['actual_provider']='Queensland government lidar DEM service, fine lidar raster IDs locked; ELVIS roster source'
        scale=111320 if provider=='DEMNAS' else 1""")
assert s.count("provider=='ELVIS'")==1
d=p/'district_queensland_arcgis_20261110.py'
with d.open('x',encoding='utf-8') as f:f.write(s)
bindings={}
for ident,key in [('darling_downs_plain','qld_darling'),('wallum_wide_bay','qld_wallum'),('hinchinbrook','qld_hinchinbrook')]:
    q=b/f'district_access_followup_20261110/out/{key}/{key}_https/response.bin';raw=q.read_bytes();j=json.loads(raw);assert j.get('features') and not j.get('exceededTransferLimit');bindings[ident]=dict(path=str(q.relative_to(root)),sha256=hashlib.sha256(raw).hexdigest())
out=b/'district_queensland_samples_20261110';out.mkdir()
(out/'PLAN.json').write_text(json.dumps(dict(campaign=str(out.relative_to(root)),worker_seconds=800,ids=list(bindings),catalogue_bindings=bindings,block_pixels=1024),indent=2),encoding='utf-8')
print(hashlib.sha256(d.read_bytes()).hexdigest())
