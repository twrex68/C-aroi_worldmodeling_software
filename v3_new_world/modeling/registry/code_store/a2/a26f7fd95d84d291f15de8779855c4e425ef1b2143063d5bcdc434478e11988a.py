"""Faithful per-continent registration via ICP similarity fit (scale+rotation+translation)
of each close-up coastline onto its assigned world-landmass coastline, at 1024x481.
Then rasterize feature masks into a high-res composite; downsample to 256x120."""
import numpy as np, json
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image
Image.MAX_IMAGE_PIXELS=None

# world land at 1024x481 (reduce-8 of 8192x3848) via B-R
W=np.asarray(Image.open("/mnt/user-data/uploads/Cëaroi Worldbuilding/Review/Cëaroi New World Map no grid.png").convert("RGB").reduce(8)).astype(np.float32)
Hh,Ww,_=W.shape; Rr,Gg,Bb=W[:,:,0],W[:,:,1],W[:,:,2]
WLAND=~((Bb-Rr)>15)
reg=json.load(open("modeling/intermediates/registration_all.json"))
sf=Ww/256.0   # scale from 256-grid cols to 1024 px  (~4)
sfy=Hh/120.0
# label world components at hi-res, drop polar strip
w2=WLAND.copy(); w2[int(112*sfy):,:]=False
lbw,nw=ndi.label(w2)

def coast_pts(mask):
    c=mask&~ndi.binary_erosion(mask,np.ones((3,3)))
    ys,xs=np.where(c); return np.stack([xs,ys],1).astype(float)

def umeyama_sim(src,dst):
    # similarity transform src->dst (scale, R, t) least squares
    mu_s=src.mean(0); mu_d=dst.mean(0); S=src-mu_s; D=dst-mu_d
    C=(D.T@S)/len(src); U,d,Vt=np.linalg.svd(C)
    R=U@Vt
    if np.linalg.det(R)<0: U[:,-1]*=-1; R=U@Vt
    var=(S**2).sum()/len(src); s=(d.sum())/var if var>0 else 1
    t=mu_d-s*(R@mu_s); return s,R,t

conts=["lp","maris","kethara","karas_guran","kal_ushar","arisca_ulthwain","alturasia","sironia","kal_torith","ela_tarem"]
comp_of={c:reg[c]["world_comp"] for c in conts}
# map world_comp (from 256-grid labeling) to hi-res label by centroid
lbw_lo=np.load("modeling/intermediates/world_components.npy")
hires_comp={}
for c in conts:
    ci=comp_of[c]; ys,xs=np.where(lbw_lo==ci)
    cx,cy=xs.mean()*sf, ys.mean()*sfy
    hl=lbw[int(cy),int(cx)]
    if hl==0:  # nearest labeled
        yy,xx=np.where(lbw>0); k=np.argmin((xx-cx)**2+(yy-cy)**2); hl=lbw[yy[k],xx[k]]
    hires_comp[c]=hl

CY,CX=120,256
comp_map=np.zeros((Hh,Ww),np.uint8)  # feature raster at hires
GLAKE=np.zeros((Hh,Ww),bool); GFOOT=np.zeros((Hh,Ww),bool); GRANGE=np.zeros((Hh,Ww),bool); GRIFT=np.zeros((Hh,Ww),bool)
fits={}
for c in conts:
    land=np.load(f"modeling/intermediates/{c}_land.npy")
    wmask=(lbw==hires_comp[c])
    dst=coast_pts(wmask)
    src=coast_pts(land)
    # subsample for speed
    if len(src)>4000: src=src[np.random.RandomState(0).choice(len(src),4000,False)]
    if len(dst)>4000: dst=dst[np.random.RandomState(0).choice(len(dst),4000,False)]
    # init: centroid + scale by bbox
    sb=land.shape; 
    ys,xs=np.where(wmask); bw=xs.max()-xs.min(); ys2,xs2=np.where(land); cw=xs2.max()-xs2.min()
    s0=bw/max(cw,1)
    src_t=src*s0; src_t += (dst.mean(0)-src_t.mean(0))
    tree=cKDTree(dst)
    s_cum,R_cum,t_cum=s0,np.eye(2),src_t.mean(0)-s0*src.mean(0)@np.eye(2)
    cur=src.copy()
    # apply init
    cur=(s0*(src@np.eye(2).T))+ (dst.mean(0)-s0*src.mean(0))
    for it in range(12):
        d,idx=tree.query(cur); 
        s,R,t=umeyama_sim(cur,dst[idx])
        cur=(s*(cur@R.T))+t
    # compose full transform src->cur numerically: fit once more src->cur
    s,R,t=umeyama_sim(src,cur)
    med=np.median(tree.query(cur)[0])
    fits[c]={"scale":float(s),"med_coast_px":float(med),"hires_comp":int(hires_comp[c])}
    # apply transform to all feature masks: warp by mapping each hires target pixel back
    # forward-raster: transform close-up feature pixels to hires coords
    def raster(mask):
        yy,xx=np.where(mask); pts=np.stack([xx,yy],1).astype(float)
        out=(s*(pts@R.T))+t; ox=np.round(out[:,0]).astype(int); oy=np.round(out[:,1]).astype(int)
        ok=(ox>=0)&(ox<Ww)&(oy>=0)&(oy<Hh); return oy[ok],ox[ok]
    for cls,G in [("ranges",GRANGE),("scatter",GFOOT),("lakes",GLAKE)]:
        m=np.load(f"modeling/intermediates/{c}_{cls}.npy")
        oy,ox=raster(m); sel=wmask[oy,ox]; G[oy[sel],ox[sel]]=True
    if c=="lp":
        m=np.load("modeling/intermediates/lp_rift.npy"); oy,ox=raster(m); sel=wmask[oy,ox]; GRIFT[oy[sel],ox[sel]]=True
    print(f"{reg[c]['name']:20s} scale {s:.3f} coast-med {med:.1f}px")
# clean rasters (close small gaps from forward-raster)
for G in [GRANGE,GFOOT,GLAKE,GRIFT]:
    G[:]=ndi.binary_closing(G,np.ones((3,3)))&WLAND
comp_map[WLAND]=1; comp_map[GFOOT&WLAND]=2; comp_map[GRANGE&WLAND]=3; comp_map[GLAKE&WLAND]=4; comp_map[GRIFT&WLAND]=5
np.save("modeling/intermediates/global_feature_hires.npy",comp_map)
# downsample to 256x120 by majority
def down(cm):
    Kx=Ww//CX; Ky=Hh//CY
    out=np.zeros((CY,CX),np.uint8)
    for j in range(CY):
        for i in range(CX):
            blk=cm[j*Ky:(j+1)*Ky,i*Kx:(i+1)*Kx]
            if blk.size==0: continue
            vals,cnts=np.unique(blk,return_counts=True)
            # prefer feature classes over plain land/ocean when present
            order={5:6,4:5,3:4,2:3,1:2,0:1}
            best=max(zip(vals,cnts),key=lambda vc: order.get(vc[0],0)*1000+vc[1])
            out[j,i]=best[0]
    return out
lo=down(comp_map)
np.save("modeling/intermediates/global_feature_map.npy",lo)
json.dump(fits,open("modeling/intermediates/faithful_fits.json","w"),indent=1)
print("coast median (px, 1024-wide):",np.median([f["med_coast_px"] for f in fits.values()]).round(1))
# render hires
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
cmap=ListedColormap([(0.16,0.28,0.5),(0.45,0.6,0.35),(0.85,0.7,0.35),(0.75,0.2,0.15),(0.2,0.5,0.85),(0.5,0.3,0.55)])
plt.figure(figsize=(17,8.5)); plt.imshow(comp_map,cmap=cmap,vmin=0,vmax=5,extent=[0,360,-84.375,84.375],interpolation='nearest')
plt.title("Cëaroi v3 — faithful global composite (coastline-warped, 1024px)"); plt.xlabel("lon E"); plt.ylabel("lat")
plt.tight_layout(); plt.savefig("/tmp/global_faithful.png",dpi=95); print("saved /tmp/global_faithful.png")
