"""Approved outer source frame, same existing average-warp and image registration.
Reuse c1_dem_anchors_v9 source_grid, registered-image reprojection and 3DHP
rasterization from qualification_bank. Old accepted heights stay immutable.
"""
from pathlib import Path
import argparse,hashlib,json,sys,traceback,zipfile
import numpy as np
import rasterio
from rasterio.transform import Affine,from_bounds
from rasterio.warp import reproject,Resampling,transform_geom
from rasterio.features import rasterize
from PIL import Image
import c1_dem_anchors_v9 as A
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
acq=B/'a1_expansion_acquire_20261112/out';r=read(acq/'REPORT.json')
r['catalogue_attributes']=read(acq/'catalogue/response.bin')['features'][0]['attributes']
dem=acq/'dem/response.bin';archive=acq/'source.zip'
with zipfile.ZipFile(archive) as f:assert hashlib.sha256(f.read('kansas_west.tif')).hexdigest()==sha(dem)
r['source']=dict(id='kansas_west_dtm',format='gdal_average_geotiff_zip',path=str(archive),sha256=sha(archive),centre_wgs84=[39.5,-100.5],members=[dict(member='kansas_west.tif',sha256=sha(dem),crs='EPSG:4326',registration='Area')],vertical_datum='North American Vertical Datum of 1988 (NAVD 88)')
images=B/'trio_widened_acquisition_20261109_r2/imagery_widened';manifest=read(images/'manifest.json');assert sha(images/'raw_gis_assets.zip')==manifest['archive_sha256']
im=next(a for a in manifest['assets'] if a['reference_id']=='kansas_west')
with zipfile.ZipFile(images/'raw_gis_assets.zip') as f:raw=f.read(im['member'])
assert hashlib.sha256(raw).hexdigest()==im['sha256'];image_path=O/'retained_imagery.png';image_path.write_bytes(raw)
r['imagery']=dict(path=str(image_path.relative_to(R)),sha256=sha(image_path),bbox_wgs84=im['bbox_wgs84'],prior_archive=str((images/'raw_gis_assets.zip').relative_to(R)),prior_member=im['member'],epoch='2000-12-01',product='NASA Landsat WELD 30 m, prior 54 km context')
water_path=B/'qualification_context_20261110/out/kansas_west_features.geojson';water_meta=read(B/'qualification_context_20261110/out/water_metadata/manifest.json');water_box=next(a['bbox_wgs84'] for a in water_meta['assets'] if a['id']=='kansas_west')
assert water_box[0]<im['bbox_wgs84'][0] and water_box[1]<im['bbox_wgs84'][1] and water_box[2]>im['bbox_wgs84'][2] and water_box[3]>im['bbox_wgs84'][3]
r['water']=dict(path=str(water_path.relative_to(R)),sha256=sha(water_path),query_bbox_wgs84=water_box,coverage='Previously complete-ID 3DHP query, covers every retained image cell; outside imagery held')
(O/'INPUTS.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
attrs=r['catalogue_attributes'];assert attrs['Name']=='n40w101' and attrs['ProductName']=='USGS_3DEP' and attrs['VerticalDatum']==r['source']['vertical_datum']
for asset in r['assets']:assert sha(R/asset['path'])==asset['sha256']
z,geo=A.source_grid(r['source'],65,.025,{});assert z.shape==(2600,2600) and np.isfinite(z).all()
t=Affine(*geo['target_transform'][:6]);assert list(t)[:6]==[25,0,-32500,0,-25,32500]
approved=read(B/'a1_binding_confirmation_20261112/out/APPROVAL.json');prior=next(x for x in approved['registered_frames'] if x['source_id']=='kansas_west')
assert sha(R/prior['grid_path'])==prior['grid_sha256'] and sha(R/prior['mask_path'])==prior['mask_sha256']
with np.load(R/prior['grid_path']) as f:old=f['height_m']
with np.load(R/prior['mask_path']) as f:oldmask=f[prior['mask_key']]
delta=z[300:2300,300:2300]-old;dx0=np.diff(old,axis=1);dy0=np.diff(old,axis=0);new=z[300:2300,300:2300]
texture=float(np.sqrt((np.diff(new,axis=1)**2).mean()+(np.diff(new,axis=0)**2).mean())/np.sqrt((dx0**2).mean()+(dy0**2).mean()))
im=r['imagery'];assert sha(R/im['path'])==im['sha256']
with Image.open(R/im['path']) as pic:rgba=np.asarray(pic.convert('RGBA'))
photo=np.zeros((4,*z.shape),np.uint8)
for k in range(4):reproject(rgba[:,:,k],photo[k],src_transform=from_bounds(*im['bbox_wgs84'],rgba.shape[1],rgba.shape[0]),src_crs='EPSG:4326',dst_transform=t,dst_crs=geo['target_crs_wkt'],resampling=Resampling.average)
features=read(water_path)['features']
shapes=[(transform_geom('EPSG:4326',geo['target_crs_wkt'],f['geometry']),1) for f in features if f['geometry']]
water=rasterize(shapes,out_shape=z.shape,transform=t,all_touched=True,dtype='uint8').astype(bool) if shapes else np.zeros(z.shape,bool)
old_view=np.zeros(z.shape,bool);old_view[300:2300,300:2300]=True;accepted=np.zeros(z.shape,bool);accepted[300:2300,300:2300]=oldmask
p=O/'registered.npz';np.savez_compressed(p,height_m=z.astype('float32'),photo_rgba=photo,water=water,old_view=old_view,old_accepted=accepted)
with np.load(p) as f:assert np.array_equal(f['height_m'],z.astype('float32')) and np.array_equal(f['old_accepted'][300:2300,300:2300],oldmask)
result=dict(status='REGISTERED_EXPANSION_NOT_ADMISSION',acquisition_sha256=sha(acq/'REPORT.json'),payload=str(p.relative_to(R)),sha256=sha(p),geometry=geo,prior=prior,overlap=dict(cells=int(old.size),difference_abs_percentiles_m=np.percentile(np.abs(delta),[50,95,99,100]).tolist(),rms_m=float(np.sqrt((delta**2).mean())),mean_m=float(delta.mean()),texture_ratio=texture),raw_view_km2=4225,outer_ring_km2=1725,water_km2=int(water.sum())/1600,opaque_image_km2=int((photo[3]==255).sum())/1600,source_kind='bare-earth DTM',vertical_datum=attrs['VerticalDatum'],licence='USGS public domain, retained service credits',source_name=attrs['Name'],source_release=attrs['title'],layouts=0,newly_admitted_km2=0,limitations=['Different export sampling phase changes numerical overlap; original heights are never replaced.','Historical WELD context and mapped water cannot certify every current engineered feature.','Absolute local vertical accuracy remains unquantified.'])
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:result[k] for k in ['overlap','water_km2','opaque_image_km2']}))
