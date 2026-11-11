"""Proposed physical-coordinate cuts and confirm plates on retained source grids.
REUSE CHECK: qualification_bank_20261110 retains the existing registered-image,
mask and renderer path. No terrain resampling, adaptation or composition.
"""
from pathlib import Path
import argparse, textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from rasterio.features import rasterize
from rasterio.transform import Affine
from scipy.ndimage import binary_erosion, distance_transform_edt, label
from pyproj import Geod
from qualification_bank_20261110 import b, root, read, sha, save, arrays, prepare, RD
def make_masks(out,config):
 cfg=read(config);assert cfg['status']=='PROPOSED_FOR_AUTHOR_CONFIRMATION' and cfg['spacing_m']==25
 inventory=read(b/'qualification_screen_20261110/out/READBACK.json');rows=[];payload={};pictures=[]
 for spec in cfg['references']:
  r=next(v for v in inventory['references'] if v['id']==spec['id']);assert sha(r['grid'])==r['grid_sha256'] and sha(r['cache'])==r['cache_sha256']
  with np.load(r['grid']) as f:z=f['height_m']
  with np.load(r['cache']) as f:photo=f['photo_rgba'];water=f['water'];old=f['previous_approved'];priorwater=f['prior_water']
  t=Affine(*r['transform'][:6]);yy,xx=np.indices(z.shape);east=(t.c+(xx+.5)*t.a)/1000;north=(t.f+(yy+.5)*t.e)/1000
  selected=old.copy() if spec.get('preserve_previous') else np.zeros(z.shape,bool)
  for x0,y0,x1,y1 in spec.get('include_boxes_km',[]):selected|=(east>=x0)&(east<x1)&(north>=y0)&(north<y1)
  before=selected.copy();cuts=np.zeros(z.shape,bool)
  for x0,y0,x1,y1 in spec.get('exclude_boxes_km',[]):cuts|=(east>=x0)&(east<x1)&(north>=y0)&(north<y1)
  for corridor in spec.get('exclude_corridors',[]):
   geom=dict(type='LineString',coordinates=[[x*1000,y*1000] for x,y in corridor['points_km']]);line=rasterize([(geom,1)],out_shape=z.shape,transform=t,all_touched=True).astype(bool)
   cuts|=distance_transform_edt(~line,sampling=25)<=corridor['half_width_m']
  selected&=~cuts&~water&(photo[3]==255)
  assert selected.any() and not np.any(selected&priorwater) and np.isfinite(z[selected]).all()
  if spec.get('preserve_previous'):assert np.array_equal(selected,old)
  gy,gx=np.gradient(z.astype(float),25);slope=np.degrees(np.arctan(np.hypot(gx,gy)))
  groups,count=label(selected,np.ones((3,3),bool));sizes=np.bincount(groups.ravel())[1:]
  area=float(selected.sum()*25*25/1e6)
  record=dict(id=r['id'],provider=spec['provider'],proposed_area_km2=area,newly_admitted_area_km2=0,prior_approved_dry_area_km2=r['prior_dry_area_km2'],raw_area_km2=r['raw_area_km2'],before_cuts_km2=float(before.sum()*.000625),manual_cut_area_km2=float((before&cuts).sum()*.000625),mapped_water_cut_area_km2=float((before&~cuts&water).sum()*.000625),missing_image_cut_area_km2=float((before&~cuts&~water&(photo[3]!=255)).sum()*.000625),selected_cells=int(selected.sum()),largest_pixel_component_km2=float(sizes.max()*.000625),pixel_components=int(count),height_percentiles_m=np.percentile(z[selected],[0,5,50,95,100]).tolist(),slope_percentiles_degrees=np.percentile(slope[selected],[5,50,95]).tolist(),grid=r['grid'],grid_sha256=r['grid_sha256'],cache_sha256=r['cache_sha256'],centre_latlon=r['centre_latlon'],source_spec=spec,mask_status='AWAITING_AUTHOR_CONFIRMATION',source_confidence='Bare-earth product lineage and registered finite coverage verified; local absolute accuracy and residual human/vegetation effects unquantified.')
  rows.append(record);payload[r['id']+'_proposed']=selected;payload[r['id']+'_manual_cuts']=cuts;payload[r['id']+'_water']=water;payload[r['id']+'_prior_approved']=old
  terrain=RD.render(z,.025,exag=2,shade_transfer=(0.,1.));rgb=photo[:3].transpose(1,2,0).copy();edge=selected&~binary_erosion(selected,iterations=4);oldedge=old&~binary_erosion(old,iterations=3)
  for img in (terrain,rgb):
   img[~selected]=(img[~selected]*.35+255*.65).astype('uint8');img[water]=[45,110,205];img[edge]=[210,0,130];img[oldedge]=[0,170,185]
  pictures.append((terrain,rgb))
 p=out/'proposed_masks.npz';arrays(p,**payload)
 providers={}
 for r in rows:providers[r['provider']]=providers.get(r['provider'],0)+r['proposed_area_km2']
 geod=Geod(ellps='WGS84');pairs=[]
 for i,a in enumerate(rows):
  for j in range(i+1,len(rows)):
   c=rows[j];la,lo=a['centre_latlon'];lb,lp=c['centre_latlon'];distance=geod.inv(lo,la,lp,lb)[2]/1000
   # Diagonal circles enclose the complete source squares, a conservative no-overlap check.
   radius=(np.sqrt(a['raw_area_km2'])+np.sqrt(c['raw_area_km2']))/np.sqrt(2)
   assert distance>radius;pairs.append(dict(a=a['id'],b=c['id'],distance_km=distance,enclosing_radii_km=radius))
 assert len({r['grid_sha256'] for r in rows})==8
 plates=render(out,rows,pictures)
 total=sum(r['proposed_area_km2'] for r in rows)
 result=dict(status='PROPOSED_MASKS_AWAIT_AUTHOR_CONFIRMATION',references=rows,providers_km2=providers,total_proposed_area_km2=total,unit_area_km2=cfg['unit_area_km2'],area_margin_km2=total-cfg['unit_area_km2'],newly_admitted_area_km2=0,existing_approved_dry_area_km2=sum(r['prior_approved_dry_area_km2'] for r in rows),source_count=8,count_law=[7,15],countries=['United States','New Zealand','Uruguay','Spain'],continents=['North America','Oceania','South America','Europe'],missing_regions=['Africa','Asia'],provider_share=providers['USGS 3DEP']/total,bank_no_overlap_pairs=pairs,recognizable_copy_test='Pending future composition; independent source identities and disjoint Earth footprints only are verified here.',config_sha256=sha(config),mask_sha256=sha(p),mask_readback_exact=True,plates=plates,layouts=4,terrain_attempts=0,physical_steps=0,renderer_sha256=sha(RD.__file__),limitations=cfg['limitations'])
 save(out/'READBACK.json',result)
 print({k:result[k] for k in ['total_proposed_area_km2','area_margin_km2','provider_share']},flush=True)
def render(out,rows,pictures):
 font=ImageFont.truetype('arial.ttf',25);small=ImageFont.truetype('arial.ttf',21);title=ImageFont.truetype('arial.ttf',30);plates=[]
 for k in range(4):
  page=Image.new('RGB',(1860,1940),'white');d=ImageDraw.Draw(page)
  d.text((25,15),f'LP-E024 source exclusions | confirm plate {k+1}/4 | Earth evidence',font=title,fill='black')
  d.text((25,56),'Confirm these proposed footprints and exclusions for the reference bank?',font=font,fill='black')
  d.text((25,95),'Magenta = proposed limit; cyan = prior footprint; blue = mapped water excluded; pale = outside proposal.',font=small,fill='black')
  for q in range(2):
   idx=k*2+q;r=rows[idx];spec=r['source_spec'];top=145+q*865;lat,lon=r['centre_latlon'];span=np.sqrt(r['raw_area_km2']);mapsize=650
   d.text((25,top),f'{r["id"]} | {r["proposed_area_km2"]:,.2f} km2 proposed | centre {lat:.4f}, {lon:.4f}',font=font,fill='black')
   d.text((25,top+37),f'{span:g} x {span:g} km, north up | retained 25 m DTM, fixed light 315/45, x2 | imagery: '+('PNOA2013' if idx==6 else 'PNOA2016' if idx==7 else 'NASA Landsat WELD 2000'),font=small,fill='black')
   for x,img in zip((25,700),pictures[idx]):
    page.paste(Image.fromarray(img).resize((mapsize,mapsize),Image.Resampling.LANCZOS),(x,top+78));d.rectangle((x,top+78,x+mapsize,top+78+mapsize),outline='black',width=1)
    km=5 if span==50 else 2;length=round(mapsize*km/span);sy=top+78+mapsize+20;d.line((x,sy,x+length,sy),fill='black',width=5);d.text((x+length+12,sy-13),f'{km} km',font=small,fill='black')
   d.text((25,top+780),'DTM and imagery show the same source window. This is not generated terrain or production approval.',font=small,fill='black')
   x=1380;y=top+78
   for text in [spec['provider'],'Datum: '+spec['datum'],spec['reason'],spec['context']]:
    for line in textwrap.wrap(text,37):d.text((x,y),line,font=small,fill='black');y+=28
    y+=16
   # Explicit Earth coordinate locator, exact points without invented coastline geometry.
   y=max(y,top+590);w=420;h=150;d.text((x,y-28),'Earth locator (lon / lat)',font=small,fill='black');d.rectangle((x,y,x+w,y+h),outline='#555555',width=1)
   for v in range(-120,181,60):px=x+(v+180)/360*w;d.line((px,y,px,y+h),fill='#cccccc');d.text((px-14,y+h+3),str(v),font=small,fill='black')
   for v in [-60,0,60]:py=y+(90-v)/180*h;d.line((x,py,x+w,py),fill='#cccccc')
   for point in rows:
    la,lo=point['centre_latlon'];px=x+(lo+180)/360*w;py=y+(90-la)/180*h;color='#d20082' if point['id']==r['id'] else '#888888';d.ellipse((px-4,py-4,px+4,py+4),fill=color)
  d.text((25,1897),'Review scope: source morphology and exclusions. Historical imagery does not certify every current pond, road or engineered feature.',font=small,fill='black')
  p=out/f'confirm_{k+1}.png';page.save(p);plates.append(dict(path=str(p),sha256=sha(p),dimensions=list(page.size)))
 return plates
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--qualification-bank',choices=['prepare','masks'],required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--config',type=Path);a=ap.parse_args()
 a.out.mkdir();a.out.with_name('work').mkdir()
 if a.qualification_bank=='prepare':prepare(a.out)
 else:assert a.config;make_masks(a.out,a.config)
