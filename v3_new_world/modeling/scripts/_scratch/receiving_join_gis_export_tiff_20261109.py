"""Venv-side GeoTIFF writer and independent readback for the unit-1 window.
REUSE CHECK: crs_adapter_v2.geographic_crs on the frozen pilot grid/datum;
rasterio from the installed pilot venv. Writes one float64 band with NaN
nodata and the exact affine, then reopens the saved file and verifies
values, CRS, transform and pixel-center coordinates against the main-python
expectation arrays. Evidence only; no terrain change.
"""
import argparse,hashlib,json,os,sys
from pathlib import Path
import numpy as np
ap=argparse.ArgumentParser()
ap.add_argument('--pilot-dir',required=True)
ap.add_argument('--grid',required=True)
ap.add_argument('--input',required=True)
ap.add_argument('--geometry',required=True)
ap.add_argument('--out',required=True)
a=ap.parse_args()
sys.path.insert(0,a.pilot_dir)
import rasterio
from affine import Affine
from crs_adapter_v2 import geographic_crs,read_json
out=Path(a.out);out.mkdir(parents=True)
grid=read_json(a.grid)
crs=geographic_crs(grid)
g=read_json(a.geometry)
with np.load(a.input) as f:band=f['band'];valid=f['valid'];lat=f['lat'];lon=f['lon']
H,W=band.shape
transform=Affine(g['dlon'],0.0,g['lon0']-g['dlon']/2.0,0.0,g['dlat'],g['lat0']-g['dlat']/2.0)
tif=out/'unit1_fitted_window.tif'
profile=dict(driver='GTiff',dtype='float64',count=1,width=W,height=H,transform=transform,crs=crs,nodata=float('nan'),compress='deflate')
with rasterio.open(tif,'w',**profile) as dst:
 dst.write(band,1)
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
import pyproj
with rasterio.open(tif) as src:
 back=src.read(1)
 values_exact=bool(np.array_equal(back,band,equal_nan=True))
 # GDAL's WKT round trip changes the representation, not the datum: compare
 # the CRS as a coordinate system, then pin the sphere radius explicitly.
 written=pyproj.CRS.from_user_input(crs.to_wkt());reread=pyproj.CRS.from_user_input(src.crs.to_wkt())
 crs_matches=bool(reread.equals(written,ignore_axis_order=True))
 radius_written=float(written.ellipsoid.semi_major_metre);radius_reread=float(reread.ellipsoid.semi_major_metre)
 crs_matches=crs_matches and radius_written==radius_reread and float(reread.ellipsoid.semi_minor_metre)==radius_reread
 transform_exact=bool(src.transform==transform)
 cols,rows=np.meshgrid(np.arange(W)+0.5,np.arange(H)+0.5)
 ex,ey=src.transform*(cols,rows)
 dlat=float(np.abs(ey-lat).max());dlon=float(np.abs(ex-lon).max())
 nodata_is_nan=bool(np.isnan(src.nodata))
rb=dict(geotiff=str(tif),geotiff_sha256=sha(tif),values_exact=values_exact,crs_matches=crs_matches,crs_note='pyproj equals (axis order ignored) on the reread WKT plus exact sphere radius; the GDAL WKT round trip changes representation only',sphere_radius_m=radius_reread,transform_exact=transform_exact,nodata_is_nan=nodata_is_nan,max_center_lat_delta_deg=dlat,max_center_lon_delta_deg=dlon,valid_cells=int(valid.sum()),gdal=rasterio.__gdal_version__,rasterio=rasterio.__version__,crs_wkt_sha256=hashlib.sha256(crs.to_wkt().encode()).hexdigest())
p=out/'EXPORT_READBACK.json'
with p.open('x',encoding='utf-8') as f:json.dump(rb,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps({k:rb[k] for k in ('values_exact','crs_matches','transform_exact','max_center_lat_delta_deg','max_center_lon_delta_deg')}))
