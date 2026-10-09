"""L3 relief render — hillshade + hypsometric tint. Verification sheet + reusable relief base.
Upsamples the 481x1024 model field for a smooth global equirectangular sheet."""
import numpy as np, json
from scipy import ndimage as ndi
from PIL import Image
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
Image.MAX_IMAGE_PIXELS=None
IN="/mnt/user-data/outputs/intermediates"
elev=np.load(f"{IN}/l3_elevation_hires.npy").astype(np.float32)
lake=np.load(f"{IN}/l3_lake_mask_hires.npy")
H,W=elev.shape
UP=3
E=ndi.zoom(elev,UP,order=1); LK=ndi.zoom(lake.astype(float),UP,order=1)>0.5
Hh,Ww=E.shape
land=E>0
# ---- hypsometric colour ----
land_cols=[(0.0,"#4a6f3a"),(0.10,"#6a8a44"),(0.25,"#9caf5a"),(0.45,"#c9b96e"),
           (0.65,"#a9825a"),(0.82,"#8c6b57"),(0.93,"#b9b0ab"),(1.0,"#ffffff")]
ocean_cols=[(0.0,"#0a1f3a"),(0.35,"#12315a"),(0.65,"#1c4a7e"),(0.86,"#2f6ea6"),(1.0,"#8fc0d8")]
lc=LinearSegmentedColormap.from_list("land",land_cols)
oc=LinearSegmentedColormap.from_list("ocean",ocean_cols)
img=np.zeros((Hh,Ww,3),np.float32)
# land tint by elevation (0..8424)
ln=np.clip(E/8424.0,0,1)**0.72
img[land]=lc(ln[land])[:,:3]
# ocean tint by depth (0..-6000 emphasis; trenches darker)
dn=np.clip((-E)/6000.0,0,1)**0.85
sea=~land
img[sea]=oc(1-dn[sea])[:,:3]         # shallow bright -> deep dark: invert so 0 depth=bright
# actually map: depth 0 -> bright (index1), deep -> dark (index0)
img[sea]=oc(np.clip(1-dn[sea],0,1))[:,:3]
# lakes as freshwater blue
img[LK]=np.array([0.23,0.5,0.78])
# ---- hillshade ----
zf=8.0
gy,gx=np.gradient(ndi.gaussian_filter(E,1.0)*zf)
slope=np.pi/2-np.arctan(np.hypot(gx,gy)/ (2*Ww/360*111000/ (Ww/W)) *1.0)
# simpler analytic hillshade
az,alt=315.0,45.0
azr=np.radians(360-az+90); altr=np.radians(alt)
dzdx=gx/ (Ww/W); dzdy=gy/ (Ww/W)
sl=np.arctan(0.00013*np.hypot(dzdx,dzdy)*zf)
asp=np.arctan2(dzdy,-dzdx)
hs=(np.sin(altr)*np.cos(sl)+np.cos(altr)*np.sin(sl)*np.cos(azr-asp))
hs=np.clip(hs,0,1)
hs=0.55+0.75*hs                      # keep midtones, avoid black
img=np.clip(img*hs[...,None],0,1)
# ---- draw ----
fig,ax=plt.subplots(figsize=(20,10))
ax.imshow(img,extent=[0,360,-84.375,84.375],interpolation='bilinear',aspect='equal')
ax.set_xticks(range(0,361,30)); ax.set_yticks(range(-80,81,20))
ax.grid(True,color='k',lw=0.3,alpha=0.22)
ax.set_xlabel("longitude °E"); ax.set_ylabel("latitude °")
meta=json.load(open(f"{IN}/l3_topo_bathy.json"))
ax.set_title(f"Cëaroi v3 — L3 topography & bathymetry   land mean {meta['land_mean_m']} m · max {meta['land_max_m']} m · "
  f"ocean mean {meta['ocean_mean_depth_m']} m · deepest {meta['deepest_m']} m   (ceiling 8,424 m)",fontsize=13)
fig.patch.set_facecolor("#f2efe9")
plt.tight_layout(); plt.savefig("/mnt/user-data/outputs/Review/_l3_relief.png",dpi=115,bbox_inches='tight',facecolor="#f2efe9")
print("saved _l3_relief.png",Hh,Ww)
