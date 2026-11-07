"""Repair only v6's rounded outer native merge edge, retaining proven support."""
from pathlib import Path
import ast,hashlib
root=Path(__file__).resolve().parents[1]
raw=(root/'c1_dem_anchors_v6.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='8a9897bfb3c4b37a901cf0187f07ff20f617d68451e6a2b521dcdb8f93d78f17'
s=raw.decode('utf-8')
needle="        _need(np.isfinite(native).all(),'native mosaic has missing averaging support')"
assert s.count(needle)==1
s=s.replace(needle,"""        # Rasterio merge can leave a rounded final edge unpopulated even when
        # source pixels exist. Remove only the surplus one-cell outer collar,
        # then PROVE that the actual requested footprint and averaging support
        # remain contained. Interior no-data is still a hard failure.
        from affine import Affine
        native=native[:,1:-1,1:-1]
        affine=affine*Affine.translation(1,1)
        actual=array_bounds(native.shape[1],native.shape[2],affine)
        required=transform_bounds(target,first.crs,*array_bounds(*shape,transform),densify_pts=41)
        _need(actual[0]<=required[0]-2*step_m and actual[1]<=required[1]-2*step_m
              and actual[2]>=required[2]+2*step_m and actual[3]>=required[3]+2*step_m,
              'rounded-edge exclusion would remove required averaging support')
"""+needle,1)
s=s.replace('native_mosaic_crs=first.crs.to_string(),native_mosaic_complete_support=True,collar_m=pad,',
            'native_mosaic_crs=first.crs.to_string(),native_mosaic_complete_support=True,minimum_proven_collar_m=2*step_m,excluded_outer_native_pixels=1,',1)
ast.parse(s);out=root/'c1_dem_anchors_v7.py';assert not out.exists();out.write_bytes(s.encode())
check=(root/'_scratch/projected_source_check_20261031_v2.py').read_bytes()
assert hashlib.sha256(check).hexdigest()=='2b34b7ce48f96d9842f16d80c0b88e8dba34641c1c322ef5f3a4ddd8cb80a162'
c=check.decode().replace('import c1_dem_anchors_v6 as A','import c1_dem_anchors_v7 as A')
target=root/'_scratch/projected_source_check_20261031_v3.py';assert not target.exists();target.write_bytes(c.encode())
print(hashlib.sha256(out.read_bytes()).hexdigest())
