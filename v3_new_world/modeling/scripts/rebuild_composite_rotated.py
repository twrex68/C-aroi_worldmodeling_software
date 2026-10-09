"""Rebuild global composite with correct per-continent rotation/scale, applying the fitted
transform to feature masks. Places features on ALL land in the continent's region (keeps
islands). Works at hires 1024x481, downsamples to 256x120."""
import numpy as np, json
from scipy import ndimage as ndi
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
# hires world land + components
W=np.asarray(Image.open("/mnt/user-data/uploads/Cëaroi Worldbuilding/Review/Cëaroi New World Map no grid.png").convert("RGB").reduce(8)).astype(np.float32)
Hh,Ww,_=W.shape; R,G,B=W[:,:,0],W[:,:,1],W[:,:,2]
WLAND=~((B-R)>15)
w2=WLAND.copy(); w2[int(112/120*Hh):,:]=False
lbw,_=ndi.label(w2)
lbw_lo=np.load("modeling/intermediates/world_components.npy"); CYl,CXl=lbw_lo.shape
reg=json.load(open("modeling/intermediates/registration_all.json"))
fits=json.load(open("modeling/intermediates/rotate_fits.json"))
conts=["lp","maris","kethara","karas_guran","kal_ushar","arisca_ulthwain","alturasia","sironia","kal_torith","ela_tarem"]
def prep(m):
    ys,xs=np.where(m); return m[ys.min():ys.max()+1,xs.min():xs.max()+1]
# map each continent to hires component via lo-centroid
hcomp={}
for c in conts:
    ci=reg[c]["world_comp"]; ys,xs=np.where(lbw_lo==ci)
    cy=int(ys.mean()/CYl*Hh); cx=int(xs.mean()/CXl*Ww)
    hl=lbw[cy,cx]
    if hl==0:
        yy,xx=np.where(lbw>0); j=np.argmin((xx-cx)**2+(yy-cy)**2); hl=lbw[yy[j],xx[j]]
    hcomp[c]=hl
GR=np.zeros((Hh,Ww),bool); GF=np.zeros((Hh,Ww),bool); GL=np.zeros((Hh,Ww),bool); GRIFT=np.zeros((Hh,Ww),bool); GP=np.zeros((Hh,Ww),bool)
def place(cl_mask, land_cl, reflect, rot, wm):
    """transform cl_mask the same way land_cl maps onto wm (area-match+rot+reflect+centroid)."""
    wmc=prep(wm); wm_area=wmc.sum()
    def xf(m):
        mm=m.copy()
        if reflect: mm=mm[:,::-1]
        mm=ndi.rotate(mm.astype(np.uint8),rot,order=0,reshape=True)>0
        return mm
    lc=xf(land_cl); a=lc.sum()
    if a<5: return None,None,None,None
    f=np.sqrt(wm_area/a); 
    def scale(m):
        nh,nw=max(1,int(round(m.shape[0]*f))),max(1,int(round(m.shape[1]*f)))
        return np.asarray(Image.fromarray(m.astype(np.uint8)*255).resize((nw,nh),Image.NEAREST))>128
    lcs=scale(lc); fs=scale(xf(cl_mask))
    # pad/crop fs to lcs shape (rotate/scale of same-size inputs can differ by 1px)
    H2=max(lcs.shape[0],fs.shape[0]); W2=max(lcs.shape[1],fs.shape[1])
    def padto(m):
        o=np.zeros((H2,W2),bool); o[:m.shape[0],:m.shape[1]]=m; return o
    lcs=padto(lcs); fs=padto(fs)
    ys,xs=np.where(wm); wy0,wx0=ys.min(),xs.min()
    wcent=np.array(ndi.center_of_mass(wmc)); lcent=np.array(ndi.center_of_mass(lcs))
    oy=int(round(wcent[0]-lcent[0]))+wy0; ox=int(round(wcent[1]-lcent[1]))+wx0
    return fs,oy,ox,(H2,W2)
for c in conts:
    wm=(lbw==hcomp[c]); land=prep(np.load(f"modeling/intermediates/{c}_land.npy"))
    reflect=fits[c]["reflect"]; rot=fits[c]["rot"]
    # region to allow feature placement = dilated world component (include nearby islands)
    region=ndi.binary_dilation(wm,np.ones((5,5)))&WLAND
    for cls,G in [("ranges",GR),("scatter",GF),("lakes",GL),("passes",GP)]+([("rift",GRIFT)] if c=="lp" else []):
        fn=f"lp_rift.npy" if cls=="rift" else f"{c}_{cls}.npy"
        m=prep(np.load(f"modeling/intermediates/{fn}")) if cls=="rift" else np.load(f"modeling/intermediates/{c}_{cls}.npy")
        # ensure same base frame as land (crop to land bbox already done for land); use full close-up frame
        cl=np.load(f"modeling/intermediates/{c}_{cls}.npy") if cls!="rift" else np.load("modeling/intermediates/lp_rift.npy")
        fs,oy,ox,shp=place(cl,np.load(f"modeling/intermediates/{c}_land.npy"),reflect,rot,wm)
        if fs is None: continue
        H2,W2=shp
        ys0=max(0,oy);xs0=max(0,ox);ye=min(Hh,oy+H2);xe=min(Ww,ox+W2)
        if ye<=ys0 or xe<=xs0: continue
        sub=fs[ys0-oy:ys0-oy+(ye-ys0), xs0-ox:xs0-ox+(xe-xs0)]
        tgt=np.zeros((Hh,Ww),bool); tgt[ys0:ye,xs0:xe]=sub
        G|=tgt&region
comp=np.zeros((Hh,Ww),np.uint8); comp[WLAND]=1
comp[GF&WLAND]=2; comp[GR&WLAND]=3; comp[GL&WLAND]=4; comp[GRIFT&WLAND]=5
np.save("modeling/intermediates/global_feature_hires.npy",comp)
np.save("modeling/intermediates/global_passes_hires.npy",GP)
# downsample 256x120
CY,CX=120,256; Kx=Ww//CX; Ky=Hh//CY
def down(cm):
    out=np.zeros((CY,CX),np.uint8); order={5:6,3:5,4:4,2:3,1:2,0:1}
    for j in range(CY):
        for i in range(CX):
            blk=cm[j*Ky:(j+1)*Ky,i*Kx:(i+1)*Kx]
            if blk.size==0: continue
            v,cnt=np.unique(blk,return_counts=True)
            out[j,i]=max(zip(v,cnt),key=lambda vc:order.get(vc[0],0)*10000+vc[1])[0]
    return out
np.save("modeling/intermediates/global_feature_map.npy",down(comp))
# render
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
cmap=ListedColormap([(0.16,0.28,0.5),(0.45,0.6,0.35),(0.85,0.7,0.35),(0.75,0.2,0.15),(0.2,0.5,0.85),(0.5,0.3,0.55)])
plt.figure(figsize=(17,8.5)); plt.imshow(comp,cmap=cmap,vmin=0,vmax=5,extent=[0,360,-84.375,84.375],interpolation='nearest')
plt.title("Cëaroi v3 — composite REBUILT with correct rotations"); plt.xlabel("lon E"); plt.ylabel("lat")
plt.tight_layout(); plt.savefig("/tmp/composite_rotated.png",dpi=95)
lat=np.linspace(84.375,-84.375,CY); ca=np.repeat(np.cos(np.radians(lat))[:,None],CX,1)
lo=down(comp); tot=((lo>0)*ca).sum()
print("ranges %land:",round(100*((lo==3)*ca).sum()/tot,1),"foothills:",round(100*((lo==2)*ca).sum()/tot,1))
print("saved /tmp/composite_rotated.png")
