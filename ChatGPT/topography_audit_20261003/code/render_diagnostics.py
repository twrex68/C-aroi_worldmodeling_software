"""Read-only saved-array diagnostics. NumPy/Pillow; no production imports or builds.
Equal 480 km AEQD views, 2 km samples, nine subpixel bilinear samples per cell.
Source ET placement has zero rotation/no reflection, explicitly asserted below.
Scientific visualization only, not image editing or new terrain generation.
"""
from pathlib import Path
import json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
OUT=Path(__file__).resolve().parents[1]; ROOT=OUT.parents[1]
RF=ROOT/'v3_new_world/modeling/intermediates/rf1'
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
tr=rd(RF/'c1/refit_drymatched_20260918/ela_tarem/candidate_transform.json')
assert tr['rotation_deg']==0 and not tr['reflect']
sh=np.array(tr['source_shape']); rh=np.array(tr['reduced_shape']); cr=tr['crop_yxyx']
scale=np.array(tr['scaled_shape'])/np.array([cr[1]-cr[0],cr[3]-cr[2]])
offset=np.array(tr['offset_yx']); wh,ww=tr['world_shape']; R=10512.07
def to_ll(y,x):
 w=(np.array([y,x])+.5)*rh/sh-.5
 w=(w-np.array([cr[0],cr[2]])+.5)*scale-.5+offset
 return 84.375-(w[0]+.5)*168.75/wh, (w[1]+.5)*360/ww
def to_yx(lat,lon):
 wy=(84.375-lat)*wh/168.75-.5; wx=lon*ww/360-.5
 ry=(wy-offset[0]+.5)/scale[0]-.5+cr[0]; rx=(wx-offset[1]+.5)/scale[1]-.5+cr[2]
 return (ry+.5)*sh[0]/rh[0]-.5,(rx+.5)*sh[1]/rh[1]-.5
def aeqd(lat0,lon0,radius,dx=0,dy=0):
 q=(np.arange(240)-119.5)*2
 e,n=np.meshgrid(q+dx,-q+dy); rho=np.hypot(e,n); c=rho/radius
 p=np.deg2rad(lat0); l=np.deg2rad(lon0); sc=np.sin(c); cc=np.cos(c)
 lat=np.arcsin(cc*np.sin(p)+n*sc*np.cos(p)/np.maximum(rho,1e-10))
 lon=l+np.arctan2(e*sc,rho*np.cos(p)*cc-n*np.sin(p)*sc)
 return np.rad2deg(lat),np.rad2deg(lon)
def bilinear(z,y,x):
 ok=(y>=0)&(x>=0)&(y<z.shape[0]-1)&(x<z.shape[1]-1)
 y=np.clip(y,0,z.shape[0]-1.001); x=np.clip(x,0,z.shape[1]-1.001)
 i=y.astype(int); j=x.astype(int); fy=y-i; fx=x-j
 a=z[i,j]*(1-fy)*(1-fx)+z[i+1,j]*fy*(1-fx)+z[i,j+1]*(1-fy)*fx+z[i+1,j+1]*fy*fx
 return np.where(ok,a,np.nan)
def sample(z,lat0,lon0,earth=None):
 results=[]
 for dy in (-2/3,0,2/3):
  for dx in (-2/3,0,2/3):
   lat,lon=aeqd(lat0,lon0,6371.0088 if earth else R,dx,dy)
   if earth is None:y,x=to_yx(lat,lon)
   else:
    la,lo=earth; y=(lat-la[0])/(la[1]-la[0]); x=(lon-lo[0])/(lo[1]-lo[0])
   results.append(bilinear(z,y,x))
 return np.mean(results,axis=0)
def arr(gen,suffix):return np.load(RF/gen/f'ela_tarem_{suffix}.npy',mmap_mode='r')
st={
 'Baseline final':arr('drainage_integrity_20261001_c2_ela_tarem','elev_integrity'),
 'm2 Stage D fitted':arr('mountain_lem_20261003_m2_ela_tarem','lem'),
 'm2 after glacial':arr('glacial_20261003_m2_ela_tarem','glacial'),
 'm2 after collapse':arr('sea_cliff_collapse_20261003_m2_ela_tarem','elev_collapsed'),
 'm2 interiors A':arr('interiors_a_20261003_m2_ela_tarem','elev_interiors'),
 'm2 interiors B2':arr('interiors_b2_20261003_m2_ela_tarem','elev_interiors'),
 'm2 final':arr('drainage_integrity_20261003_m2_ela_tarem','elev_integrity')}
font=lambda s:ImageFont.truetype('C:/Windows/Fonts/arial.ttf',s)
F=font(19); FS=font(16); FT=font(28)
metadata=[]
def shade(z):
 valid=np.isfinite(z); zz=np.nan_to_num(z); gy,gx=np.gradient(zz/1000,2,2)
 az=np.deg2rad(315); alt=np.deg2rad(40)
 v=(-gx*np.sin(az)+gy*np.cos(az))*np.cos(alt)+np.sin(alt)
 v=v/np.sqrt(1+gx*gx+gy*gy); hs=np.clip(.55+.65*(v-.5),.22,1)
 levels=[0,200,800,1600,3000,4500,6500]; colors=np.array([[160,187,153],[180,200,161],[202,204,171],[210,194,161],[199,179,154],[211,207,202],[248,248,248]])
 rgb=np.stack([np.interp(zz,levels,colors[:,i]) for i in range(3)],axis=-1)*hs[...,None]
 rgb[zz<=0]=[62,97,117]; rgb[~valid]=[226,226,226]
 return Image.fromarray(np.uint8(np.clip(rgb,0,255))).resize((480,480),Image.Resampling.NEAREST)
def draw_plate(name,title,panels,decision):
 cols=3; rows=math.ceil(len(panels)/cols); W=1584; H=100+rows*562+135
 im=Image.new('RGB',(W,H),'#f6f3ed'); d=ImageDraw.Draw(im)
 d.text((26,18),title,font=FT,fill='#152d38')
 d.text((26,55),'Every panel: 480 x 480 km, north up, 2 km cells; same 0-6500 m tint; hillshade vertical scale 1x.',font=FS,fill='#233a44')
 for k,p in enumerate(panels):
  x=26+(k%cols)*520; y=100+(k//cols)*562
  z,label,loc=p
  im.paste(shade(z),(x,y+50));d.text((x,y),label,font=F,fill='#122f3e');d.text((x,y+25),loc,font=FS,fill='#354951')
  d.rectangle((x+15,y+496,x+115,y+515),fill='#f6f3ed');d.line((x+20,y+503,x+120,y+503),fill='black',width=3)
  d.text((x+130,y+493),'100 km',font=FS,fill='white',stroke_width=2,stroke_fill='#152d38')
  d.text((x+446,y+63),'N',font=F,fill='white',stroke_width=2,stroke_fill='#152d38')
  metadata.append(dict(figure=name,label=label,location=loc,valid_fraction=float(np.isfinite(z).mean())))
 y=100+rows*562
 d.text((26,y),decision,font=F,fill='#152d38')
 d.text((26,y+31),'Grey = outside cached coverage. Blue = elevation <= 0 (not an independently classified water mask).',font=FS,fill='#354951')
 d.text((26,y+58),'Nine bilinear subpixel samples per 2 km cell; display pixels doubled, no added terrain detail. AEQD radius:',font=FS,fill='#354951')
 d.text((26,y+82),'Cearoi 10,512.07 km; Earth 6,371.0088 km. Saved data, no simulation. See figures/README.md.',font=FS,fill='#354951')
 im.save(OUT/'figures'/name)
def et_panel(key,y,x):
 la,lo=to_ll(y,x);return sample(st[key],la,lo),key,f'ET y={y}, x={x}; {la:.2f} deg N, {lo:.2f} deg E'
def ref_panel(key):
 p=RF/'etopo2022_windows_20260924_v1'/f'{key}.npz';a=np.load(p);la=a['lat'];lo=a['lon']
 center=(float(np.mean(la)),float(np.mean(lo)))
 return sample(a['z'],*center,earth=(la,lo)),f'ETOPO: {key.replace("_"," ")}',f'{center[0]:.2f} deg N, {center[1]:.2f} deg E; cached 30 arcsec'
draw_plate('01_fjord_stages.png','Southeast Ela Tarem: the combed district through the saved stages',[
 et_panel(k,7386,3891) for k in ('Baseline final','m2 Stage D fitted','m2 after glacial','m2 interiors A','m2 final')]+[ref_panel('norway_fjords')],
 'Decision: the valley skeleton needs design review before further incision. Norway is a morphology comparator, not a height target.')
draw_plate('02_outlet_stages.png','Ela Tarem: a major final unresolved basin and its surrounding outlets',[
 et_panel(k,2201,4241) for k in ('Baseline final','m2 Stage D fitted','m2 after collapse','m2 interiors A','m2 interiors B2','m2 final')],
 'Decision: inspect the final physical surface and full basin list. A local outlets_complete flag does not prove final drainage.')
draw_plate('03_canyon_and_ranges.png','Ela Tarem: retained and changed regional character',[
 et_panel('Baseline final',1535,2326),et_panel('m2 final',1535,2326),ref_panel('colorado_plateau'),
 et_panel('Baseline final',2395,4195),et_panel('m2 final',2395,4195),ref_panel('andes_central')],
 'Decision: assess major valley layout, quiet interfluves, and regional relief separately from small-scale roughness.')
draw_plate('04_reference_diversity.png','Earth exemplars: process differences at one physical viewing scale',[
 ref_panel(k) for k in ('alps','himalaya_front','ethiopian_rift','iceland','hawaii_big_island','tibet_interior')],
 'Decision: a single erosion recipe cannot substitute for glacial, volcanic, rift, plateau and mountain-front design.')
(OUT/'evidence/figure_metadata.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
summary=rd(OUT/'evidence/all_sheet_report_summary.json'); lines=[]
for s,v in summary.items():
 gates=(v.get('stageD') or {}).get('gates') or {};red=[k for k,w in gates.items() if w is False]
 lines.append(dict(sheet=s,unresolved_share=v['after'].get('unresolved_share_of_land'),unresolved_gt1000_in_top40=len(v['reported_unresolved_gt1000_top40']),red_stageD=red,super_rivers=v.get('stageF_super_rivers')))
(OUT/'evidence/all_sheet_compact.json').write_text(json.dumps(lines,indent=2),encoding='utf-8')
for row in lines:
 print(row['sheet'],row['unresolved_share'],row['unresolved_gt1000_in_top40'],row['red_stageD'])
# A separate sheet locator retains readable maps on the diagnostic plates.
loc=Image.new('RGB',(1100,900),'#f6f3ed');dr=ImageDraw.Draw(loc)
zz=np.asarray(st['Baseline final'][::10,::10]); preview=np.zeros((*zz.shape,3),dtype=np.uint8)
preview[:]=[62,97,117];preview[zz>0]=[166,182,147]
loc.paste(Image.fromarray(preview).resize((491,819)),(30,65))
dr.text((30,18),'Diagnostic locations on Ela Tarem',font=FT,fill='#152d38')
sites=[('Fjord: plate 01',7386,3891),('Basin: plate 02',2201,4241),('Canyon: plate 03 top',1535,2326),('Range / valley: plate 03 bottom',2395,4195)]
for i,(label,y,x) in enumerate(sites):
 px=30+x/10;py=65+y/10;dr.ellipse((px-7,py-7,px+7,py+7),fill='#eb6242',outline='white',width=2)
 dr.text((px+9,py-14),str(i+1),font=F,fill='white',stroke_width=2,stroke_fill='#152d38')
 la,lo=to_ll(y,x);dr.text((550,100+i*110),f'{i+1}. {label}',font=F,fill='#152d38')
 dr.text((550,130+i*110),f'Native y={y}, x={x}; {la:.2f} N, {lo:.2f} E',font=FS,fill='#354951')
dr.text((550,600),'Locator is in native sheet coordinates.',font=FS,fill='#354951')
dr.text((550,630),'Main plates use local AEQD, with north up.',font=FS,fill='#354951')
dr.text((550,660),'Coordinates use the project 0-360 E convention.',font=FS,fill='#354951')
dr.text((550,690),'Numbered points are panel centers.',font=FS,fill='#354951')
loc.save(OUT/'figures/05_sheet_locator.png')
print('Saved four equal-footprint plates and locator.')
