"""Render the detailed L3 elevation as a hillshade + hypsometric relief sheet.
Land/ocean by the LAND mask (so the dry Riftlands basin renders as arid land, not sea).
argv[1]=width used in the build (default 4096). argv[2]=optional crop 'lon0,lon1,lat0,lat1'."""
import sys, numpy as np
from scipy import ndimage as ndi
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
IN="/mnt/user-data/outputs/intermediates"
Wb=int(sys.argv[1]) if len(sys.argv)>1 else 4096
elev=np.load(f"{IN}/l3_elevation_detail_{Wb}.npy")
LAND=np.load(f"{IN}/l3_land_detail_{Wb}.npy")
LAKE=np.load(f"{IN}/l3_lake_detail_{Wb}.npy")
try: SALT=np.load(f"{IN}/l3_salt_detail_{Wb}.npy")
except: SALT=np.zeros_like(LAND)
try: RIFT=(ndi.zoom((np.load(f"{IN}/global_feature_hires.npy")==5).astype(np.float32),(elev.shape[0]/481,elev.shape[1]/1024),order=0)>0.4)
except: RIFT=np.zeros_like(LAND)
H,W=elev.shape
land_cols=[(0.0,"#3f6b39"),(0.09,"#5f8540"),(0.22,"#8fa956"),(0.40,"#c3b46b"),
           (0.60,"#a9825a"),(0.78,"#8a6a54"),(0.90,"#b7aea8"),(1.0,"#ffffff")]
ocean_cols=[(0.0,"#081a33"),(0.32,"#0f2b52"),(0.6,"#1b4576"),(0.85,"#2f6ea6"),(1.0,"#93c3da")]
lc=LinearSegmentedColormap.from_list("l",land_cols); oc=LinearSegmentedColormap.from_list("o",ocean_cols)
img=np.zeros((H,W,3),np.float32)
sea=~LAND
dn=np.clip((-elev)/6000.0,0,1)**0.85
img[sea]=oc(np.clip(1-dn[sea],0,1))[:,:3]
ln=np.clip(elev/8424.0,0,1)**0.72
img[LAND]=lc(ln[LAND])[:,:3]
# Riftlands = arid basin (salt-tan), overriding the elevation tint
img[RIFT&LAND]=np.array([0.80,0.74,0.58])
img[SALT]=np.array([0.90,0.90,0.86])
# freshwater lakes
img[LAKE]=np.array([0.20,0.47,0.76])
# hillshade
zf=6.0; g=ndi.gaussian_filter(elev,0.8)
gy,gx=np.gradient(g)
az,alt=315.0,45.0; azr=np.radians(360-az+90); altr=np.radians(alt)
sl=np.arctan(0.00022*np.hypot(gx,gy)*zf*(W/4096)); asp=np.arctan2(gy,-gx)
hs=np.clip(np.sin(altr)*np.cos(sl)+np.cos(altr)*np.sin(sl)*np.cos(azr-asp),0,1)
hs=0.5+0.8*hs
img=np.clip(img*hs[...,None],0,1)
extent=[0,360,-84.375,84.375]
if len(sys.argv)>2:
    lo0,lo1,la0,la1=[float(v) for v in sys.argv[2].split(",")]
    x0=int(lo0/360*W); x1=int(lo1/360*W); y0=int((84.375-la1)/168.75*H); y1=int((84.375-la0)/168.75*H)
    img=img[y0:y1,x0:x1]; extent=[lo0,lo1,la0,la1]; tag=f"_crop_{int(lo0)}_{int(la0)}"
else: tag=""
fig,ax=plt.subplots(figsize=(20,20*img.shape[0]/img.shape[1]))
ax.imshow(img,extent=extent,interpolation='bilinear',aspect='equal')
ax.set_xlabel("longitude °E"); ax.set_ylabel("latitude °")
ax.grid(True,color='k',lw=0.3,alpha=0.18)
import json; m=json.load(open(f"{IN}/l3_detail_{Wb}.json"))
ax.set_title(f"Cëaroi v3 — L3 detailed relief ({Wb}px)  land mean {m['land_mean']} · max {m['land_max']} · ocean {m['ocean_mean']} · >3km {m['pct_gt3km']}%",fontsize=12)
fig.patch.set_facecolor("#f2efe9")
out=f"/mnt/user-data/outputs/Review/_l3_detail{tag}.png"
plt.tight_layout(); plt.savefig(out,dpi=115,bbox_inches='tight',facecolor="#f2efe9")
print("saved",out,img.shape)
