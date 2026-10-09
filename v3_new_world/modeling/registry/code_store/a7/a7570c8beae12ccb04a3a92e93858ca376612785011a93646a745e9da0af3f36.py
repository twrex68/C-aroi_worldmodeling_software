"""Cëaroi v3 — global composite from FLAT-ART masks.
Applies the saved per-continent registration (reflect + rotation + area-scale + centroid
placement) to the clean flat-art land/feature masks and stamps them onto the world grid.
Target world component for each continent is found by max overlap with the continent's
registered grid bbox (cols/rows in registration_all.json) — no world_components.npy needed.
Features are placed on ALL land in the continent's region (dilated component) so islands keep
their terrain. Outputs hires (1024x481) + 256x120 feature map + render.
Codes: 0 ocean, 1 land, 2 foothills, 3 ranges, 4 lake, 5 Riftlands.  (passes saved separately)
"""
import numpy as np, json, sys
from scipy import ndimage as ndi
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
U="/mnt/user-data/uploads/Cëaroi Worldbuilding/Review/"
M="/mnt/user-data/outputs/masks"; REG="/mnt/user-data/outputs/reg"; OUT="/mnt/user-data/outputs/intermediates"
import os; os.makedirs(OUT,exist_ok=True)
RED=8   # world-map reduce factor -> 1024x481

W=np.asarray(Image.open(U+"Cëaroi New World Map no grid.png").convert("RGB").reduce(RED)).astype(np.float32)
Hh,Ww,_=W.shape; Rw,Gw,Bw=W[:,:,0],W[:,:,1],W[:,:,2]
WLAND=~((Bw-Rw)>15)                                   # B-R land test (grey mtns stay land)
WLAND=ndi.binary_opening(WLAND,np.ones((2,2)))        # de-speck grid/label ink
POLAR_ROW=int(112/120*Hh)                             # Polnaria strip handled separately
wmap=WLAND.copy(); wmap[POLAR_ROW:,:]=False
lbw,nlb=ndi.label(wmap)
reg=json.load(open(f"{REG}/registration_all.json"))
fits=json.load(open(f"{REG}/rotate_fits.json"))
conts=["lp","maris","kethara","karas_guran","kal_ushar","arisca_ulthwain","alturasia","sironia","kal_torith","ela_tarem"]

def prep(m):
    ys,xs=np.where(m); return m[ys.min():ys.max()+1, xs.min():xs.max()+1]

# continent -> world component by max overlap with its registered grid bbox
tgtlab={}
for c in conts:
    c0,c1=reg[c]["cols"]; r0,r1=reg[c]["rows"]
    x0=int(c0/256*Ww); x1=int(np.ceil(c1/256*Ww)); y0=int(r0/120*Hh); y1=int(np.ceil(r1/120*Hh))
    sub=lbw[max(0,y0):min(Hh,y1+1), max(0,x0):min(Ww,x1+1)]
    v,cnt=np.unique(sub[sub>0],return_counts=True)
    tgtlab[c]=int(v[np.argmax(cnt)]) if len(v) else 0

GR=np.zeros((Hh,Ww),bool); GF=GR.copy(); GL=GR.copy(); GRIFT=GR.copy(); GP=GR.copy()

def place(cl_mask, land_full, reflect, rot, wm):
    """Transform cl_mask exactly as land_full maps onto world component wm."""
    wmc=prep(wm); wm_area=wmc.sum()
    def xf(m):
        mm=m.copy()
        if reflect: mm=mm[:,::-1]
        return ndi.rotate(mm.astype(np.uint8),rot,order=0,reshape=True)>0
    lc=xf(land_full); a=lc.sum()
    if a<5: return None
    f=np.sqrt(wm_area/a)
    def scale(m):
        nh,nw=max(1,int(round(m.shape[0]*f))),max(1,int(round(m.shape[1]*f)))
        return np.asarray(Image.fromarray(m.astype(np.uint8)*255).resize((nw,nh),Image.NEAREST))>128
    lcs=scale(lc); fs=scale(xf(cl_mask))
    H2=max(lcs.shape[0],fs.shape[0]); W2=max(lcs.shape[1],fs.shape[1])
    def padto(m):
        o=np.zeros((H2,W2),bool); o[:m.shape[0],:m.shape[1]]=m; return o
    lcs=padto(lcs); fs=padto(fs)
    ys,xs=np.where(wm); wy0,wx0=ys.min(),xs.min()
    wcent=np.array(ndi.center_of_mass(wmc)); lcent=np.array(ndi.center_of_mass(lcs))
    oy=int(round(wcent[0]-lcent[0]))+wy0; ox=int(round(wcent[1]-lcent[1]))+wx0
    return fs,oy,ox,(H2,W2)

def stamp(G,fs,oy,ox,shp,region):
    H2,W2=shp
    ys0=max(0,oy); xs0=max(0,ox); ye=min(Hh,oy+H2); xe=min(Ww,ox+W2)
    if ye<=ys0 or xe<=xs0: return
    sub=fs[ys0-oy:ys0-oy+(ye-ys0), xs0-ox:xs0-ox+(xe-xs0)]
    tgt=np.zeros((Hh,Ww),bool); tgt[ys0:ye,xs0:xe]=sub
    G|=tgt&region

report={}
for c in conts:
    lab=tgtlab[c]
    if lab==0:
        print("WARN no target component for",c); continue
    wm=(lbw==lab)
    land_full=np.load(f"{M}/{c}_land.npy")
    reflect=fits[c]["reflect"]; rot=fits[c]["rot"]
    region_land=ndi.binary_dilation(wm,np.ones((5,5)))&WLAND        # ranges/foothills/passes: on land
    region_fill=ndi.binary_fill_holes(ndi.binary_dilation(wm,np.ones((5,5))))  # lakes/rift: interior holes ok (Carrand)
    for cls,G in [("ranges",GR),("foot",GF),("lakes",GL),("pass",GP)]+([("rift",GRIFT)] if c=="lp" else []):
        fn=f"{M}/lp_rift.npy" if cls=="rift" else f"{M}/{c}_{cls}.npy"
        try: cl=np.load(fn)
        except FileNotFoundError: continue
        r=place(cl,land_full,reflect,rot,wm)
        if r is None: continue
        fs,oy,ox,shp=r; stamp(G,fs,oy,ox,shp, region_fill if cls in ("lakes","rift") else region_land)
    report[c]={"label":lab,"land_cells_hi":int(wm.sum())}

# lakes and Riftlands are land-interior: they extend the land mask and override the world map's ocean
LAND_ALL=WLAND|GL|GRIFT
comp=np.zeros((Hh,Ww),np.uint8); comp[LAND_ALL]=1
comp[GF&LAND_ALL]=2; comp[GR&LAND_ALL]=3; comp[GRIFT&LAND_ALL]=5; comp[GL]=4
np.save(f"{OUT}/global_feature_hires.npy",comp)
np.save(f"{OUT}/global_land_hires.npy",LAND_ALL)
np.save(f"{OUT}/global_passes_hires.npy",GP)

# downsample 256x120 by COVERAGE FRACTION (not 1-px priority, which inflates land/ranges):
# land cell if land-coverage>0.5; among land cells assign the feature whose cell-coverage is
# highest AND above its threshold, else plain land.  Thresholds: rift/range/foot 0.12, lake 0.30.
CY,CX=120,256; Ky=Hh/CY; Kx=Ww/CX
THR={5:0.12,3:0.12,2:0.12,4:0.30}
lo=np.zeros((CY,CX),np.uint8)
for j in range(CY):
    for i in range(CX):
        blk=comp[int(j*Ky):int((j+1)*Ky), int(i*Kx):int((i+1)*Kx)]
        n=blk.size
        if n==0: continue
        if (blk>0).mean()<=0.5: continue                       # ocean
        lo[j,i]=1                                              # plain land
        cov={code:(blk==code).mean() for code in (5,3,2,4)}
        cand=[(code,cov[code]) for code in (5,3,2,4) if cov[code]>=THR[code]]
        if cand: lo[j,i]=max(cand,key=lambda kv:kv[1])[0]
np.save(f"{OUT}/global_feature_map.npy",lo)

# ACCURATE area-weighted fractions come from the HIRES composite (coarse map is categorical only)
lat=np.linspace(84.375,-84.375,CY); ca=np.repeat(np.cos(np.radians(lat))[:,None],CX,1)
laH=np.linspace(84.375,-84.375,Hh); caH=np.repeat(np.cos(np.radians(laH))[:,None],Ww,1)
totH=((comp>0)*caH).sum()
frac={k:round(100*((comp==v)*caH).sum()/totH,2) for k,v in [("foot",2),("ranges",3),("lakes",4),("rift",5)]}
landpct=round(100*totH/caH.sum(),2)
print("land% area-wtd (hires):",landpct,"| of land:",frac,"| passes px:",int(GP.sum()))
json.dump({"report":report,"frac_of_land":frac,"land_pct":landpct,
           "_meta":"L1/L2 composite v3-flat: saved registration (reflect+rot+area-scale+bbox-target) applied to flat-art masks; 1024x481 hires -> 256x120"},
          open(f"{OUT}/composite_v3flat.json","w"),indent=1)

# render
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import matplotlib.patches as mp
cmap=ListedColormap([(0.16,0.28,0.5),(0.45,0.6,0.35),(0.85,0.7,0.35),(0.75,0.2,0.15),(0.2,0.5,0.85),(0.55,0.3,0.6)])
fig,ax=plt.subplots(figsize=(18,9))
ax.imshow(comp,cmap=cmap,vmin=0,vmax=5,extent=[0,360,-84.375,84.375],interpolation='nearest')
# passes as green dots
py,px=np.where(GP); ax.scatter(px/Ww*360,84.375-py/Hh*168.75,s=3,c='#00e63c',marker='.',linewidths=0)
ax.set_title(f"Cëaroi v3 — global composite from flat-art masks   land {landpct}%  ·  ranges {frac['ranges']}% foothills {frac['foot']}% lakes {frac['lakes']}% (of land)",fontsize=12)
ax.set_xlabel("longitude °E"); ax.set_ylabel("latitude °")
ax.set_xticks(range(0,361,30)); ax.set_yticks(range(-80,81,20)); ax.grid(alpha=0.15,color='k',lw=0.4)
leg=[("ocean","#294780"),("land","#739959"),("foothills","#d9b359"),("ranges","#bf3326"),("lake","#3380d9"),("Riftlands","#8c4d99"),("pass","#00e63c")]
ax.legend(handles=[mp.Patch(color=c,label=l) for l,c in leg],loc='lower left',ncol=7,fontsize=8,framealpha=0.9)
plt.tight_layout(); plt.savefig("/mnt/user-data/outputs/Review/_composite_v3flat.png",dpi=100,bbox_inches='tight')
print("saved _composite_v3flat.png")
