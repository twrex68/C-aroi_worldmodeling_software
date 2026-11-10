"""Register the author's first-build target map and locate the river terminal.
REUSE CHECK: the P1b world-image affine (exact lon/lat anchors from
P1b_libera_western_opening_followup.json), the established land/red mask
conventions of the P1 boundary registrations, and the saved unit-1 terminal
(unit1_preconditions_20261109 P2). The author's 9 Nov image marks Lishan,
Palantine, ulthwain and arisca with the surrounding ocean/sea boundaries and
is declared "the target for the first build". This run registers the crop to
the world frame by land-mask correlation, seals the water with the red
boundary strokes, flood-fills from the terminal and reports which labeled
water contains it. Evidence only: no polygon freezing, no terrain, no
layout, no acceptance.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback
import numpy as np
from scipy import ndimage
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'first_build_target_registration_20261109';work=ev/'_w_fbt_20261109';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x',encoding='utf-8') as f:json.dump(j,f,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist());f.flush();os.fsync(f.fileno())
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 from PIL import Image
 Image.MAX_IMAGE_PIXELS=None
 crop_path=root/'Review/Cearoi reference images/first build target boundaries 2026-11-09.webp'
 world_path=root/'Review/Cearoi reference images/Cëaroi New World Map flat oceans and seas.png'
 crop_sha=sha(crop_path)
 crop=np.asarray(Image.open(crop_path).convert('RGB'),dtype=np.int16)
 world=np.asarray(Image.open(world_path).convert('RGB'),dtype=np.int16)
 ch,cw=crop.shape[:2];wh,ww=world.shape[:2]
 def landmask(a):
  r,g,b=a[...,0],a[...,1],a[...,2]
  return (g>r+10)&(g>b+10)
 def redmask(a):
  r,g,b=a[...,0],a[...,1],a[...,2]
  return (r>140)&(r>g+60)&(r>b+60)
 cl=landmask(crop);wl=landmask(world)
 # Coarse scale/offset search by FFT cross-correlation on /4 masks.
 D=4
 wls=wl[::D,::D].astype(np.float32);wls-=wls.mean()
 FW=np.fft.rfft2(wls)
 best=None
 for Wpx in range(2300,3701,50):
  s=cw/Wpx;Hpx=int(round(ch/s))
  if Hpx>wh:continue
  im=Image.fromarray((cl*255).astype(np.uint8)).resize((max(1,Wpx//D),max(1,Hpx//D)),Image.BILINEAR)
  t=np.asarray(im,np.float32)/255.;t-=t.mean()
  pad=np.zeros_like(wls);pad[:t.shape[0],:t.shape[1]]=t
  corr=np.fft.irfft2(FW*np.conj(np.fft.rfft2(pad)),s=wls.shape)
  k=np.unravel_index(np.argmax(corr),corr.shape)
  sc=float(corr[k])
  if best is None or sc>best[0]:best=(sc,Wpx,int(k[0])*D,int(k[1])*D)
 sc,Wpx,oy,ox=best
 # Fine refinement around the coarse optimum at /2.
 D2=2
 wls2=wl[::D2,::D2].astype(np.float32);wls2-=wls2.mean()
 FW2=np.fft.rfft2(wls2)
 best2=None
 for Wp in range(Wpx-45,Wpx+46,5):
  s=cw/Wp;Hp=int(round(ch/s))
  if Hp>wh:continue
  im=Image.fromarray((cl*255).astype(np.uint8)).resize((max(1,Wp//D2),max(1,Hp//D2)),Image.BILINEAR)
  t=np.asarray(im,np.float32)/255.;t-=t.mean()
  pad=np.zeros_like(wls2);pad[:t.shape[0],:t.shape[1]]=t
  corr=np.fft.irfft2(FW2*np.conj(np.fft.rfft2(pad)),s=wls2.shape)
  k=np.unravel_index(np.argmax(corr),corr.shape)
  scv=float(corr[k])
  if best2 is None or scv>best2[0]:best2=(scv,Wp,int(k[0])*D2,int(k[1])*D2)
 sc2,Wpx,oy,ox=best2
 scale=Wpx/cw   # world px per crop px
 Hpx=int(round(ch*scale))
 # Registration quality: IoU of the resized crop land mask against the world.
 imf=Image.fromarray((cl*255).astype(np.uint8)).resize((Wpx,Hpx),Image.NEAREST)
 clw=np.asarray(imf,np.uint8)>127
 sub=wl[oy:oy+Hpx,ox:ox+Wpx]
 if sub.shape!=clw.shape:
  clw=clw[:sub.shape[0],:sub.shape[1]]
 inter=int((sub&clw).sum());union=int((sub|clw).sum());iou=inter/union
 assert iou>0.80,('registration IoU too low',iou)
 # Exact world-pixel to lon/lat affine from the P1b registration anchors.
 LON0=0.022;DLON=360.0/8192.0;LAT_Y1400=22.9575;DLAT=0.0438539285714286
 def lonlat_of_world(x,y):return LON0+x*DLON,LAT_Y1400+(1400.0-y)*DLAT
 def crop_of_world(x,y):return (x-ox)/scale,(y-oy)/scale
 bbox_lon0,bbox_lat0=lonlat_of_world(ox,oy+Hpx);bbox_lon1,bbox_lat1=lonlat_of_world(ox+Wpx,oy)
 # The unit-1 river terminal (saved precondition evidence).
 pc=read(ev/'unit1_preconditions_20261109/READBACK.json')
 tla,tlo=pc['p2']['terminal_lat_lon']
 wx=(tlo-LON0)/DLON;wy=1400.0-(tla-LAT_Y1400)/DLAT
 cx,cy=crop_of_world(wx,wy)
 assert 0<=cx<cw and 0<=cy<ch,'terminal falls outside the target map'
 # Water regions sealed by the red strokes: flood from the terminal.
 red=redmask(crop)
 redfat=ndimage.binary_dilation(red,iterations=2)
 water=~landmask(crop)&~redfat
 lab,n=ndimage.label(water,np.ones((3,3),bool))
 ty,tx=int(round(cy)),int(round(cx))
 # Robust: the terminal pixel may sit on the coast stroke; snap to the
 # nearest water pixel and record the snap distance implicitly via indices.
 if not water[ty,tx]:
  edt,inds=ndimage.distance_transform_edt(~water,return_indices=True)
  ty2,tx2=int(inds[0][ty,tx]),int(inds[1][ty,tx])
 else:ty2,tx2=ty,tx
 region=int(lab[ty2,tx2]);assert region>0
 # Label anchors read from the author's image (fractions of the crop size).
 anchors={'Kunis sea':(0.672,0.612),'Palan Sea':(0.889,0.440),'Libera Sea':(0.296,0.601),
  'Minith Strait':(0.515,0.604),'Jenti Ocean':(0.139,0.344),'Iridescent Sea':(0.672,0.019),
  'Runiric Ocean':(0.956,0.252),'Cyeras Sea':(0.806,0.975),'Carrand Sea':(0.566,0.228)}
 edt,inds=ndimage.distance_transform_edt(~water,return_indices=True)
 members={}
 for name,(fx,fy) in anchors.items():
  ay,axp=int(fy*ch),int(fx*cw)
  wy2,wx2=int(inds[0][ay,axp]),int(inds[1][ay,axp])
  members[name]=dict(region=int(lab[wy2,wx2]),anchor_crop_xy=[axp,ay],water_sample_xy=[int(wx2),int(wy2)],snap_px=float(edt[ay,axp]))
 same=[k for k,v in members.items() if v['region']==region]
 terminal_lonlat_check=lonlat_of_world(*((cx*scale+ox),(cy*scale+oy)))
 # Save the registered red boundary mask for the later polygon snapping work.
 with (out/'registration.npz').open('xb') as f:
  np.savez_compressed(f,red_mask=red,land_mask=cl,region_labels=lab.astype(np.int32),
   scale_world_px_per_crop_px=np.array([scale]),offset_world_xy=np.array([ox,oy]),
   terminal_crop_xy=np.array([cx,cy]));f.flush();os.fsync(f.fileno())
 report=dict(status='FIRST_BUILD_TARGET_REGISTERED_NOT_POLYGON_FREEZE',
  image='Review/Cearoi reference images/first build target boundaries 2026-11-09.webp',image_sha256=crop_sha,
  author_statement='this image has lishan, palantine, ulthwain, and arisca marked with the boundaries of the oceans and seas around them. this is the target for the first build. (2026-11-09)',
  world_image_sha256=sha(world_path),
  registration=dict(scale_world_px_per_crop_px=scale,offset_world_xy=[ox,oy],crop_size=[cw,ch],world_window_px=[ox,oy,ox+Wpx,oy+Hpx],land_iou=iou,
   lon_range=[bbox_lon0,bbox_lon1],lat_range=[bbox_lat0,bbox_lat1]),
  terminal=dict(lat_lon=[tla,tlo],crop_xy=[cx,cy],roundtrip_lon_lat=list(terminal_lonlat_check),water_region=region,snapped_px=[tx2,ty2]),
  label_regions=members,terminal_shares_region_with=same,
  water_regions_total=int(n),
  payload_sha256=sha(out/'registration.npz'),terrain_attempts=0,layouts=0,
  limitations=['Label anchors are read positions on the author image, not OCR; the snap distances are recorded.','Red strokes seal regions after a 2 px dilation; unsealed gaps would merge regions and are visible in the shared-region list.','This registers the authored target and boundaries as evidence; native-shore polygon snapping, marine spacing and all acceptance remain open.'])
 save('READBACK.json',report)
 print(json.dumps(dict(iou=iou,scale=scale,offset=[ox,oy],lon_range=report['registration']['lon_range'],lat_range=report['registration']['lat_range'],terminal_region=region,shares=same,regions=n)),flush=True)
