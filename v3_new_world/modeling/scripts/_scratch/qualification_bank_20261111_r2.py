"""Partial-source review using the existing registration and house renderer.
REUSE CHECK: qualification_bank_20261110.py supplies registered_image, arrays,
sha/save and cearoi_render_v2. This bounded review preserves heights and uses
explicit missing-data colour. Same-source anchor masks are reprojected only
for display and overlap avoidance; original approvals remain untouched.
"""
from pathlib import Path
import json,os,sys,textwrap
import numpy as np
import rasterio
from rasterio.warp import reproject,Resampling
from rasterio.transform import Affine
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import binary_erosion,distance_transform_edt
from qualification_bank_20261110 import root,b,read,sha,save,arrays,registered_image,RD
O=b/'district_priority_screen_20261111/out'
FONT=ImageFont.truetype('arial.ttf',24);SMALL=ImageFont.truetype('arial.ttf',21);TITLE=ImageFont.truetype('arial.ttf',31)
def text(d,xy,s,font=SMALL,width=70):
 x,y=xy
 for line in textwrap.wrap(s,width):
  assert d.textbbox((x,y),line,font=font)[2]<2140
  d.text((x,y),line,font=font,fill='#17212b');y+=29
 return y
def locator(d,x,y,centre):
 w,h=360,150;d.text((x,y-30),'Earth locator: longitude / latitude',font=SMALL,fill='black');d.rectangle((x,y,x+w,y+h),outline='gray')
 for v in [-120,-60,0,60,120]:px=x+(v+180)/360*w;d.line((px,y,px,y+h),fill='#cccccc')
 for v in [-60,0,60]:py=y+(90-v)/180*h;d.line((x,py,x+w,py),fill='#cccccc')
 lat,lon=centre;px=x+(lon+180)/360*w;py=y+(90-lat)/180*h;d.ellipse((px-5,py-5,px+5,py+5),fill='#c00070')
 text(d,(x,y+h+5),f'{lat:.4f}, {lon:.4f}; north up',width=36)
def pictures(z,valid,photo,old,selected=None,water=None):
 terrain=RD.render(np.where(valid,z,0),.025,exag=2,shade_transfer=(0.,1.));rgb=photo[:3].transpose(1,2,0).copy()
 # Display-only invalid edge: avoid casting a false height wall into valid cells.
 terrain[valid&~binary_erosion(valid,iterations=2)]=[210,210,210];terrain[~valid]=[224,224,224]
 edge=old&~binary_erosion(old,iterations=6)
 for pic in [terrain,rgb]:
  if selected is not None:pic[~selected]=(pic[~selected]*.35+255*.65).astype('uint8')
  if water is not None:pic[water]=[45,110,205]
  if selected is not None:pic[selected&~binary_erosion(selected,iterations=5)]=[210,0,130]
  pic[edge]=[0,170,185]
 rgb[photo[3]<255]=[224,224,224]
 return terrain,rgb
def maps(page,d,pics,top,size=800):
 for x,pic,label in zip([30,860],pics,['Retained 25 m elevation: fixed light 315/45, x2','Registered Landsat WELD 2000 imagery']):
  text(d,(x,top),label,width=61);page.paste(Image.fromarray(pic).resize((size,size),Image.Resampling.LANCZOS),(x,top+39));d.rectangle((x,top+39,x+size,top+39+size),outline='black')
  length=round(size*10/65);sy=top+size+58;d.line((x,sy,x+length,sy),fill='black',width=5);text(d,(x+length+12,sy-13),'10 km',width=10)
def prepare():
 O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
 folder=b/'priority_source_imagery_20261111/out';im=read(folder/'manifest.json');assert im['download_complete'];rows=[]
 inv=read(b/'qualification_screen_20261110/out/READBACK.json');anchor=next(r for r in inv['references'] if r['id']=='uruguay_lomadas');approval=read(b/'qualification_confirmation_20261110/APPROVAL.json');assert sha(approval['mask_path'])==approval['mask_sha256']
 for spec in read(b/'priority_source_plan_20261111/contexts.json')['rows']:
  assert sha(root/spec['grid'])==spec['grid_sha256']
  with rasterio.open(root/spec['grid']) as ds:z=ds.read(1);valid=ds.read_masks(1)!=0;t=ds.transform;crs=ds.crs
  assert z.shape==(2600,2600) and ds.res==(25,25);old=np.zeros(z.shape,'uint8')
  ir=next(a for a in im['assets'] if a['id']==spec['id']+'_imagery');photo=registered_image(folder,'raw_gis_assets.zip',ir,t,crs,z.shape)
  if spec['id']=='uruguay_lomadas_expanded':
   with np.load(approval['mask_path']) as f:prior=f['uruguay_lomadas_proposed']
   reproject(prior.astype('uint8'),old,src_transform=Affine(*anchor['transform'][:6]),src_crs=anchor['crs_wkt'],dst_transform=t,dst_crs=crs,resampling=Resampling.nearest)
  path=O/(spec['id']+'.npz');arrays(path,photo=photo,valid=valid,prior_anchor=old.astype(bool))
  record=dict(spec,shape=list(z.shape),transform=list(t),crs_wkt=crs.to_wkt(),cache=str(path.relative_to(root)),cache_sha256=sha(path),valid_cells=int(valid.sum()),opaque_cells=int((photo[3]==255).sum()),prior_anchor_overlay_cells=int(old.sum()),imagery=ir,imagery_archive_sha256=sha(folder/'raw_gis_assets.zip'));rows.append(record)
  if spec['id']=='uruguay_lomadas_expanded':
   page=Image.new('RGB',(2140,1180),'white');d=ImageDraw.Draw(page);text(d,(30,20),'1 / 3 | Uruguay A1 expansion: source screening',TITLE);text(d,(30,65),'Does the retained extension show the rolling dendritic plains intended for A1?',FONT)
   text(d,(30,105),'Both maps: same 65 x 65 km context. Gray elevation = missing data; cyan = accepted 144 km2 anchor.',width=150)
   maps(page,d,pictures(z,valid,photo,old.astype(bool)),165)
   y=text(d,(1700,180),'Uruguay IDE national photogrammetric MDT. Native 2.5 m; saved 25 m. EGM2008 product lineage.',width=34)
   y=text(d,(1700,y+22),f'{valid.sum()/1600:,.2f} km2 has numeric data. This is the same source as the accepted anchor, not a new example.',width=34)
   y=text(d,(1700,y+22),'Grass/crop country and drainage must be screened before proposing extra area. Missing tiles and small works remain explicit.',width=34)
   y=text(d,(1700,y+22),'Image: historical 2000 Landsat, 30 m source support; not current-cover or absolute-accuracy certification.',width=34)
   locator(d,1720,800,spec['centre_latlon']);text(d,(30,1110),'Review only. Accepted heights and masks unchanged. No new area admitted, composition or terrain fit.',width=150)
   p=O/'screening_1.png';page.save(p);record['plate']=dict(path=str(p),sha256=sha(p),dimensions=list(page.size),question='Does the retained extension show the rolling dendritic plains intended for A1?')
 save(O/'READBACK.json',dict(status='SCREENING_ONLY_AWAITING_MASK_PROPOSAL',references=rows,layouts=1,terrain_attempts=0,physical_steps=0,renderer_sha256=sha(RD.__file__),accepted_mask_sha256=approval['mask_sha256']))
if __name__=='__main__':prepare()
