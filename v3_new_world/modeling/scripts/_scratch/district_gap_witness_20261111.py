"""Reuse native-to-saved range and hash checks for the new source intake.
REUSE: district_unit_witness_20261111.py and district_wcs_diagnostic_20261110.py.
This bounded scratch check does not admit sources or resolve vertical datum.
"""
from pathlib import Path
import hashlib,json,os
import numpy as np
import rasterio
from rasterio.windows import Window
from pyproj import Transformer
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O=B/'district_gap_witness_20261111/out';O.mkdir();O.with_name('work').mkdir()
native=B/'district_gap_native_20261111/out/tahiti_native_2013_https/response.bin'
grid=B/'district_gap_tahiti_20261111/out/tahiti_nui.tif'
with native.open('rb') as f:sha1=hashlib.file_digest(f,'sha1').hexdigest()
assert sha1=='b651adf4edda2c34fc00a68f2aa25005e7e9d109'
with rasterio.open(native) as src,rasterio.open(grid) as dst:
    assert src.count==1 and src.res==(5,5) and dst.res==(25,25)
    y,x=dst.height//2,dst.width//2;east,north=dst.xy(y,x)
    sx,sy=Transformer.from_crs(dst.crs,src.crs,always_xy=True).transform(east,north)
    row,col=src.index(sx,sy);a=src.read(1,window=Window(col-32,row-32,64,64),masked=True)
    values=a.compressed();values=values[np.isfinite(values)];assert values.size
    saved=dst.read(1,window=Window(x,y,1,1),masked=True);assert saved.count()==1
    lo,hi=float(values.min()),float(values.max());z=float(saved.item());assert lo-5<=z<=hi+5
    np.savez_compressed(O/'tahiti_native_witness.npz',height=a.data,valid=~np.ma.getmaskarray(a))
    tahiti=dict(native_sha1=sha1,publisher_sha1_match=True,native_crs=src.crs.to_wkt(),native_spacing_m=list(src.res),native_dtype=src.dtypes[0],native_nodata=src.nodata,native_units=list(src.units),native_scales=list(src.scales),native_offsets=list(src.offsets),native_range=[lo,hi],saved_centre=z,range_check_passed=True,datum_qualified=False)
witness=B/'district_gap_metadata_r4_20261111/out/tinitaly_witness/tinitaly_witness_https/response.bin'
with rasterio.open(witness) as ds:
    a=ds.read(1,masked=True);v=a.compressed();v=v[np.isfinite(v)]
    italy=dict(crs=ds.crs.to_wkt(),spacing=list(ds.res),shape=list(ds.shape),dtype=ds.dtypes[0],nodata=ds.nodata,units=list(ds.units),tags=ds.tags(),valid_cells=int(v.size),minimum=float(v.min()),maximum=float(v.max()),source_metadata_unit_conflict='DescribeCoverage reports W.m-2.Sr-1 for the DEM band; unresolved. No full source sample or admission.')
report=dict(passed=True,tahiti=tahiti,tinitaly_diagnostic_only=italy,scientific_qualification=False,layouts=0,terrain_attempts=0)
with (O/'REPORT.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(report))
