"""Cëaroi v3 — L3 render STYLE studies. Three high-realism styles blending the references
(prior Cëaroi 7k cartographic frame + USA satellite naturalism + island dramatic shaded-relief
+ Alabama analytical elevation/rivers). argv[1]=style A|B|C, argv[2]=width of built data (4096).
Computes a flow-accumulation river network (cached) for the dendritic drainage overlay.
Preserved as the base styling logic for hi-res L3+ renders."""
import sys, numpy as np, json
from scipy import ndimage as ndi
from numba import njit
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
IN="/mnt/user-data/outputs/intermediates"
STYLE=(sys.argv[1] if len(sys.argv)>1 else "A").upper()
Wb=int(sys.argv[2]) if len(sys.argv)>2 else 4096
elev=np.load(f"{IN}/l3_elevation_detail_{Wb}.npy").astype(np.float32)
LAND=np.load(f"{IN}/l3_land_detail_{Wb}.npy")
LAKE=np.load(f"{IN}/l3_lake_detail_{Wb}.npy")
try: SALT=np.load(f"{IN}/l3_salt_detail_{Wb}.npy")
except: SALT=np.zeros_like(LAND)
RIFT=(ndi.zoom((np.load(f"{IN}/global_feature_hires.npy")==5).astype(np.float32),(elev.shape[0]/481,elev.shape[1]/1024),order=0)>0.4)
H,W=elev.shape
OCEAN=~LAND

# ---------- drainage (flow accumulation) for river overlay, cached ----------
@njit(cache=True)
def d8_rec(el,H,W):
    rec=np.full(H*W,-1,np.int64)
    for y in range(H):
        for x in range(W):
            i=y*W+x; e=el[y,x]; best=e; bj=-1
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    if dy==0 and dx==0: continue
                    ny=y+dy; nx=x+dx
                    if ny<0 or ny>=H or nx<0 or nx>=W: continue
                    ne=el[ny,nx]; dd=1.4142136 if (dy and dx) else 1.0
                    if ne<best:
                        best=ne; bj=ny*W+nx
            rec[i]=bj
    return rec
@njit(cache=True)
def accum(order,rec,a):
    for k in range(order.size):
        i=order[k]; r=rec[i]
        if r>=0: a[r]+=a[i]
    return a
def drainage():
    cache=f"{IN}/l3_drainage_{Wb}.npy"
    try: return np.load(cache)
    except: pass
    bnd=np.zeros((H,W),bool); bnd[0,:]=bnd[-1,:]=bnd[:,0]=bnd[:,-1]=True; bnd|=OCEAN
    F=np.where(bnd,elev,1e6).astype(np.float32)
    for _ in range(80):
        Fn=np.maximum(elev,ndi.minimum_filter(F,3)); Fn[bnd]=elev[bnd]
        if np.max(np.abs(Fn-F))<0.5: F=Fn; break
        F=Fn
    rec=d8_rec(F,H,W); a=np.ones(H*W,np.float32)
    a=accum(np.argsort(F.ravel())[::-1].astype(np.int64),rec,a).reshape(H,W)
    np.save(cache,a); return a
A=drainage()
riverstrength=np.log1p(A)/np.log1p(A.max())          # 0..1
river=(riverstrength>0.55)&LAND&~LAKE                 # channel network

# ---------- hillshade ----------
def hillshade(az,alt,zf):
    g=ndi.gaussian_filter(elev,0.7); gy,gx=np.gradient(g)
    azr=np.radians(360-az+90); altr=np.radians(alt)
    sl=np.arctan(0.00025*np.hypot(gx,gy)*zf*(W/4096)); asp=np.arctan2(gy,-gx)
    return np.clip(np.sin(altr)*np.cos(sl)+np.cos(altr)*np.sin(sl)*np.cos(azr-asp),0,1)
def multi_hs(zf):
    return (hillshade(315,45,zf)*0.5+hillshade(270,55,zf)*0.25+hillshade(0,60,zf)*0.25)

# ---------- style palettes ----------
def ramp(cols): return LinearSegmentedColormap.from_list("x",cols)
STYLES={
"A":dict(name="Naturalistic Atlas",
   land=[(0,"#2f6b40"),(0.06,"#4f8148"),(0.15,"#7f9a54"),(0.30,"#bfb06a"),
         (0.5,"#a9824f"),(0.68,"#7f6244"),(0.85,"#9c8d7e"),(1,"#ffffff")],
   ocean=[(0,"#0c1d38"),(0.35,"#123a63"),(0.62,"#1c5885"),(0.85,"#3f86b0"),(1,"#a7cfe0")],
   hs=multi_hs(6.5),hs_str=0.55,river=(0.22,0.42,0.68),river_w=0.7,contour=False,frame="#f2efe9"),
"B":dict(name="Dramatic Shaded Relief",
   land=[(0,"#4a5b46"),(0.08,"#6d7350"),(0.22,"#8f8659"),(0.42,"#9c8560"),(0.62,"#836a4e"),
         (0.8,"#6f5c4c"),(0.9,"#b7aea3"),(1,"#ffffff")],
   ocean=[(0,"#08101f"),(0.4,"#0f2740"),(0.7,"#1b4460"),(0.9,"#2f6a86"),(1,"#7fb0c8")],
   hs=hillshade(315,42,10.0),hs_str=0.8,river=(0.30,0.40,0.55),river_w=0.6,contour=True,frame="#efeae0"),
"C":dict(name="Analytical Elevation",
   land=[(0,"#1c7f63"),(0.14,"#4faf4f"),(0.34,"#c8d24a"),(0.54,"#ecb03a"),
         (0.72,"#db6f2c"),(0.88,"#9a3f22"),(1,"#f2e7de")],
   ocean=[(0,"#0a1f3f"),(0.4,"#123f6e"),(0.7,"#1f6fae"),(0.9,"#4fa0cf"),(1,"#bfe3f2")],
   hs=multi_hs(7.5),hs_str=0.6,river=(0.10,0.22,0.5),river_w=1.0,contour=False,frame="#eef1f3"),
}
S=STYLES[STYLE]
lc=ramp(S["land"]); oc=ramp(S["ocean"])

def compose():
    img=np.zeros((H,W,3),np.float32)
    dn=np.clip((-elev)/6000.0,0,1)**0.85
    img[OCEAN]=oc(np.clip(1-dn[OCEAN],0,1))[:,:3]
    ln=np.clip(elev/8424.0,0,1)**0.70
    img[LAND]=lc(ln[LAND])[:,:3]
    img[RIFT&LAND]=np.array([0.80,0.73,0.57]); img[SALT]=np.array([0.92,0.92,0.88])
    img[LAKE]=np.array([0.22,0.47,0.75])
    # rivers (dendritic overlay), thicker where stronger
    rv=river.copy()
    if S["river_w"]>0.8: rv=ndi.binary_dilation(rv,np.ones((2,2)))
    img[rv]=np.array(S["river"])
    # hillshade
    hs=0.5+ (1.4 if STYLE=="B" else 1.1)*S["hs"]
    img=np.clip(img*(1-S["hs_str"]+S["hs_str"]*hs)[...,None],0,1)
    # light continental-edge outline (rollforfantasy tip)
    edge=LAND&ndi.binary_dilation(OCEAN,np.ones((3,3)))
    img[edge]=np.clip(img[edge]*0.55+0.45*np.array([0.93,0.95,0.98]),0,1)
    return img
img=compose()

def panel(ax,im,extent,title):
    ax.imshow(im,extent=extent,interpolation='bilinear',aspect='equal')
    if S["contour"]:
        lo0,lo1,la0,la1=extent
        yy=np.linspace(la1,la0,im.shape[0]); xx=np.linspace(lo0,lo1,im.shape[1])
        sub=elev if im.shape==img.shape else None
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(title,fontsize=10)

# global + LP crop
m=json.load(open(f"{IN}/l3_detail_{Wb}.json"))
fig=plt.figure(figsize=(18,15)); fig.patch.set_facecolor(S["frame"])
gs=fig.add_gridspec(2,1,height_ratios=[1.0,1.15],hspace=0.06)
axg=fig.add_subplot(gs[0]); panel(axg,img,[0,360,-84.375,84.375],"")
# contours on global for style B
if S["contour"]:
    latg=np.linspace(84.375,-84.375,H); long=np.linspace(0,360,W)
    axg.contour(long,latg,np.where(LAND,elev,np.nan),levels=range(500,8500,1000),colors="k",linewidths=0.25,alpha=0.25)
lo0,lo1,la0,la1=12,115,-14,82
x0=int(lo0/360*W); x1=int(lo1/360*W); y0=int((84.375-la1)/168.75*H); y1=int((84.375-la0)/168.75*H)
axc=fig.add_subplot(gs[1]); panel(axc,img[y0:y1,x0:x1],[lo0,lo1,la0,la1],"")
if S["contour"]:
    latc=np.linspace(la1,la0,y1-y0); lonc=np.linspace(lo0,lo1,x1-x0)
    axc.contour(lonc,latc,np.where(LAND[y0:y1,x0:x1],elev[y0:y1,x0:x1],np.nan),levels=range(500,8500,1000),colors="k",linewidths=0.3,alpha=0.3)
fig.suptitle(f"Cëaroi v3 L3 — Style {STYLE}: {S['name']}   (land max {m['land_max']} m · ocean {m['ocean_mean']} m · rivers from flow-accumulation)",
             fontsize=14,y=0.925)
out=f"/mnt/user-data/outputs/Review/_l3_style_{STYLE}.png"
plt.savefig(out,dpi=105,bbox_inches='tight',facecolor=S["frame"]); print("saved",out)
