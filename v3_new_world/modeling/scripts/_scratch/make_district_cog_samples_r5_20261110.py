"""Keep the original full VRT frame while reading only intersecting blocks.
r4 changed the VRT frame and failed the real-grid parity check; it is not adopted.
"""
from pathlib import Path
import hashlib
p=Path(__file__).parent;s=(p/'district_cog_samples_20261110_r4.py').read_text(encoding='utf-8')
old="with WarpedVRT(src,crs=f'EPSG:{epsg}',transform=local_tr,height=r1-r0,width=c1-c0,resampling=Resampling.average,nodata=-9999,dtype='float32',warp_mem_limit=128) as vrt:a=vrt.read(1)"
new="with WarpedVRT(src,crs=f'EPSG:{epsg}',transform=transform,height=n,width=n,resampling=Resampling.average,nodata=-9999,dtype='float32',warp_mem_limit=128) as vrt:a=vrt.read(1,window=win)"
assert old in s;s=s.replace(old,new)
d=p/'district_cog_samples_20261110_r5.py'
with d.open('x',encoding='utf-8') as f:f.write(s)
print(hashlib.sha256(d.read_bytes()).hexdigest())
