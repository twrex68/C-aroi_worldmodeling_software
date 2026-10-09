"""L3 Polnaria orogeny — extract Tyler's hand-drawn mountain stamps from 'Polnaria V2.png'
(south-polar azimuthal view, RIM=25deg colat, center=S pole) and build Polnaria's elevation,
capped at ~3000 m (+/-200 for highest ridges/peaks). Merges into the global L3 elevation arrays.

Reproduces the interactive build of 2026-09-16. Source image lives in the Review folder.
"""
import numpy as np
from PIL import Image
from scipy.ndimage import binary_closing, gaussian_filter, distance_transform_edt
Image.MAX_IMAGE_PIXELS=None
SRC="/mnt/user-data/uploads/Cëaroi Worldbuilding/Review/Polnaria V2.png"
CAP=3200.0            # absolute ceiling (3000 + 200 tolerance, Tyler)
RIDGE_MAX=2650.0      # relief added above base at max stamp density
RIM=25.0             # polar-plot edge colatitude (=65S)

a=np.asarray(Image.open(SRC).convert("RGB")).astype(int); H,W,_=a.shape
R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]; g=(R+G+B)/3
ocean=(B>G+8)&(B>200)&(R<235)
mtn=binary_closing((g<165)&~ocean,iterations=2)
ys,xs=np.where(ocean); cx=(xs.min()+xs.max())/2; cy=(ys.min()+ys.max())/2
rad=max(xs.max()-cx,cx-xs.min(),ys.max()-cy,cy-ys.min())

# mountain density field (block-avg mtn mask -> 640, smooth, normalize)
K=H//640; md=mtn[:640*K,:640*K].reshape(640,K,640,K).mean((1,3))
md=gaussian_filter(md,3); md/=md.max()

def dens_at(lat,lon):
    r=(90+lat)/RIM                                   # colat/RIM (lat<0)
    if r>1.02: return 0.0
    th=np.radians(lon); px=r*np.cos(th)*rad+cx; py=r*np.sin(th)*rad+cy
    gx=int(px/H*640); gy=int(py/H*640)
    return md[gy,gx] if (0<=gy<640 and 0<=gx<640) else 0.0

# hi-res L3 grid 481x1024
NYh,NXh=481,1024
lath=84.375-(np.arange(NYh)+0.5)*(168.75/NYh); lonh=(np.arange(NXh)+0.5)*(360/NXh)
feat=np.load("modeling/intermediates/global_feature_hires.npy"); land_h=feat>0
poln_h=np.zeros((NYh,NXh),bool); dens_h=np.zeros((NYh,NXh))
for j in range(NYh):
    if lath[j]>-76: continue
    for i in range(NXh):
        if land_h[j,i]:
            poln_h[j,i]=True; dens_h[j,i]=dens_at(lath[j],lonh[i])

rng=np.random.default_rng(7)
dc=distance_transform_edt(poln_h)
base=np.where(poln_h,200+np.clip(dc,0,12)/12*250,0)     # 200->450 m interior base
d=dens_h/max(dens_h.max(),1e-9)
relief=(d**0.75)*RIDGE_MAX
noise=gaussian_filter(rng.normal(0,1,(NYh,NXh)),1)*180
elevP=np.clip(np.where(poln_h,base+relief+np.where(relief>800,noise,0),0),0,CAP)

# merge into global arrays
eh=np.load("modeling/intermediates/l3_elevation_hires.npy").astype(float)
eh[poln_h]=elevP[poln_h]; np.save("modeling/intermediates/l3_elevation_hires.npy",eh)
np.save("modeling/intermediates/polnaria_elev_hires.npy",elevP)
np.save("modeling/intermediates/polnaria_hires_mask.npy",poln_h)
# downsample to 256x120
NY,NX=120,256; lat=84.375-(np.arange(NY)+0.5)*(168.75/NY)
elo=np.load("modeling/intermediates/l3_elevation.npy").astype(float)
pg=np.load("modeling/intermediates/polnaria_grid_mask.npy")
for j in range(NY):
    if lat[j]>-76: continue
    for i in range(NX):
        if not pg[j,i]: continue
        j0=int(j/NY*NYh); j1=int((j+1)/NY*NYh); i0=int(i/NX*NXh); i1=int((i+1)/NX*NXh)
        sub=eh[j0:j1+1,i0:i1+1]; ph=poln_h[j0:j1+1,i0:i1+1]
        if ph.any(): elo[j,i]=sub[ph].mean()
np.save("modeling/intermediates/l3_elevation.npy",elo.astype(np.float32))
print(f"Polnaria orogeny merged. hi-res max {elevP[poln_h].max():.0f} mean {elevP[poln_h].mean():.0f} "
      f"| model-grid max {elo[pg].max():.0f} mean {elo[pg].mean():.0f} | global max {eh.max():.0f}")
