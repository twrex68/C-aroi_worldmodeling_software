"""Opt-in eight-source screening in the existing scientific inspector.
REUSE CHECK: 31 October eligibility and 5 November proposal use registered
RGBA, physical-coordinate cuts and cearoi_render_v2. Heights stay untouched.
"""
from pathlib import Path
import argparse, hashlib, io, json, os, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pyproj import CRS
from rasterio.transform import Affine, from_bounds
from rasterio.warp import reproject, Resampling, transform_geom
from rasterio.features import rasterize
from scipy.ndimage import binary_erosion
import cearoi_render_v2 as RD
root=Path(__file__).resolve().parents[4];b=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):
 with p.open('x',encoding='utf-8') as f:json.dump(j,f,indent=2,ensure_ascii=False);f.flush();os.fsync(f.fileno())
def arrays(p,**kw):
 with p.open('xb') as f:np.savez_compressed(f,**kw);f.flush();os.fsync(f.fileno())
 with np.load(p) as f:
  for k,v in kw.items():assert np.array_equal(f[k],v)
def registered_image(folder,archive,ir,t,crs,shape):
 with zipfile.ZipFile(folder/archive) as f:raw=f.read(ir['member'])
 assert hashlib.sha256(raw).hexdigest()==ir['sha256']
 with Image.open(io.BytesIO(raw)) as pic:rgba=np.asarray(pic.convert('RGBA'))
 photo=np.zeros((4,*shape),np.uint8)
 for k in range(4):reproject(rgba[:,:,k],photo[k],src_transform=from_bounds(*ir['bbox_wgs84'],rgba.shape[1],rgba.shape[0]),src_crs='EPSG:4326',dst_transform=t,dst_crs=crs,resampling=Resampling.average)
 return photo
def prepare(out):
 manifest=read(root/'ChatGPT/world_model/profiles/lp_production_manifest_v3.json')
 previous={r['id']:r for r in read(b/'source_variety_readback_20261105_r2/READBACK.json')['references']}
 historical={r['spec']['id']:r['spec'] for r in read(b/'source_eligibility_20261031/INSPECTION.json')['references']}
 order=['nebraska_loess','kansas_west','georgia_plain','iowa_till','nz_southland_downs','uruguay_lomadas','campina_cordoba','campina_guadalete']
 font=ImageFont.truetype('arial.ttf',23);small=ImageFont.truetype('arial.ttf',19)
 page=Image.new('RGB',(1420,120+len(order)*740),'white');d=ImageDraw.Draw(page)
 d.text((20,12),'Eight-area screening contact | Earth sources | no mask adopted',font=font,fill='black')
 d.text((20,48),'North up. Fixed light 315/45, x2; shared colour/shade. Cyan: prior footprint. Blue: mapped water.',font=small,fill='black')
 rows=[]
 for i,ident in enumerate(order):
  ref=next(r for r in manifest['reference_banks'][0]['examples'] if r['id']==ident);p=root/ref['assets'][0]['path'];assert sha(p)==ref['assets'][0]['sha256']
  with np.load(p) as f:z=f['height_m'];old=f['previous_approved'] if 'previous_approved' in f.files else np.zeros(z.shape,bool)
  prior=previous.get(ident);centre=prior['source']['centre_wgs84'] if prior else ([41.,-94.2] if ident=='iowa_till' else [-46.1,168.6])
  lat,lon=centre;n=z.shape[0];assert z.shape==(n,n) and n in (720,2000) and np.isfinite(z).all()
  half=n*25/2;t=Affine(25,0,-half,0,-25,half);crs=CRS.from_proj4(f'+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m').to_wkt()
  if i<3:folder=b/'trio_widened_acquisition_20261109_r2/imagery_widened';archive='raw_gis_assets.zip';ir=next(a for a in read(folder/'manifest.json')['assets'] if a['id']==ident+'_imagery')
  elif i<5:folder=b/'qualification_context_20261110/out/imagery';archive='raw_gis_assets.zip';ir=next(a for a in read(folder/'manifest.json')['assets'] if a['id']==ident+'_imagery')
  else:
   spec=historical[ident];folder=Path(spec['imagery']);archive=spec['imagery_archive'];ir=next(a for a in read(folder/'manifest.json')['assets'] if a['id']==spec['imagery_id'])
  photo=registered_image(folder,archive,ir,t,crs,z.shape)
  water=np.zeros(z.shape,bool);priorwater=np.zeros(z.shape,bool);featurepath=b/'qualification_context_20261110/out'/(ident+'_features.geojson')
  if featurepath.exists():
   features=read(featurepath)['features'];shapes=[(transform_geom('EPSG:4326',crs,f['geometry']),1) for f in features if f['geometry']]
   water=rasterize(shapes,out_shape=z.shape,transform=t,fill=0,all_touched=True,dtype='uint8').astype(bool)
  if i<3:
   with np.load(b/'source_water_inventory_20261106/water_overlap.npz') as f:priorwater[240:1760,240:1760]=f[ident+'_mapped_water']
   water|=priorwater
  cache=out/(ident+'.npz');arrays(cache,photo_rgba=photo,water=water,previous_approved=old,prior_water=priorwater)
  top=95+i*740;d.text((20,top),f'{ident} | centre {lat:.4f}, {lon:.4f} | {n*.025:g} km square',font=font,fill='black')
  terrain=RD.render(z,.025,exag=2,shade_transfer=(0.,1.));rgb=photo[:3].transpose(1,2,0).copy();edge=old&~binary_erosion(old,iterations=5)
  for x,img in [(20,terrain),(725,rgb)]:
   img[water]=[45,110,205];img[edge]=[0,230,230];img[photo[3]<255]=[220,220,220]
   page.paste(Image.fromarray(img).resize((660,660),Image.Resampling.LANCZOS),(x,top+35))
   for km in np.arange(-half/1000+5,half/1000,5):
    px=x+int((km*1000+half)/(2*half)*660);d.line((px,top+35,px,top+45),fill='black',width=2);d.text((px-14,top+46),str(int(km)),font=small,fill='black',stroke_width=1,stroke_fill='white')
  d.text((20,top+700),'DTM / fixed light; ticks = km east of centre',font=small,fill='black')
  epoch=ir.get('layer','Landsat WELD 2000');d.text((725,top+700),epoch+'; historical imagery',font=small,fill='black')
  rows.append(dict(id=ident,grid=str(p),grid_sha256=sha(p),centre_latlon=centre,shape=list(z.shape),transform=list(t),crs_wkt=crs,cache=str(cache),cache_sha256=sha(cache),imagery=ir,imagery_archive=str(folder/archive),imagery_archive_sha256=sha(folder/archive),opaque_image_area_km2=float(np.sum(photo[3]==255)*.025**2),raw_area_km2=n*n*.025**2,prior_area_km2=float(old.sum()*.025**2),water_area_km2=float(water.sum()*.025**2),prior_dry_area_km2=float((old&~priorwater).sum()*.025**2)))
 plate=out/'screening_contact.png';page.save(plate)
 save(out/'READBACK.json',dict(status='SCREENING_CONTACT_NO_ADMISSION',references=rows,layouts=1,terrain_attempts=0,physical_steps=0,plate=str(plate),plate_sha256=sha(plate),renderer_sha256=sha(RD.__file__)))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--qualification-bank',choices=['prepare'],required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
 a.out.mkdir();a.out.with_name('work').mkdir();prepare(a.out)
