"""B1 DIAGNOSTIC (not canon): does the smooth look come from too little high-frequency content in the base and
from droplet parameters that don't scale to the finer RF1 grid? Adds fine ridged octaves to a tile and runs the
droplet solver with a longer lifetime / stronger erosion, for comparison against the approved sweep tiles."""
import numpy as np, cv2, json, sys, importlib.util
spec=importlib.util.spec_from_file_location("er","scripts/l3_erode_rf1.py")
X,Y,S=1543,1980,1500
base=np.load("intermediates/rf1/b1/lp_base_pre_erosion.npy")[Y:Y+S,X:X+S].astype(np.float32)
plain=np.load("intermediates/rf1/b1/lp_plain.npy")[Y:Y+S,X:X+S].astype(np.float32)
z=np.load("intermediates/rf1/lp_rf1_masks.npz")
LAND=z["land"][Y:Y+S,X:X+S]; ER=(z["land"]&~z["lakes"]&~z["rift"])[Y:Y+S,X:X+S]
np.random.seed(5)
def fbm(oct0,base_c,persist,ridged=True):
    tot=np.zeros((S,S),np.float32); amp=1.0; nm=0.0; c=float(base_c)
    for _ in range(oct0):
        g=np.random.randn(max(2,int(c)),max(2,int(c))).astype(np.float32)
        n=cv2.resize(g,(S,S),interpolation=cv2.INTER_CUBIC)
        if ridged: n=1.0-np.abs(n); n*=n
        tot+=amp*n; nm+=amp; amp*=persist; c*=2
    return tot/nm
relief=np.clip((base-plain)/1000.,0,None)
out={}
from numba import njit
src=open("scripts/l3_erode_rf1.py").read().replace("cache=True","cache=False")
ns={}; exec(src[src.index("@njit(cache=False)\ndef droplet"):src.index("@njit(cache=False)\ndef d8_acc")],{"njit":njit,"np":np},ns)
droplet=ns["droplet"]
exec(src[src.index("@njit(cache=False)\ndef d8_acc"):src.index("def metrics")],{"njit":njit,"np":np},ns)
d8_acc=ns["d8_acc"]
def metrics(h,land):
    order=np.argsort(-h.ravel()).astype(np.int64)
    acc,rec=d8_acc(np.ascontiguousarray(h),land.astype(np.uint8),order)
    ch=(acc>=150)&land; r=rec.ravel(); chf=ch.ravel(); idx=np.where(chf&(r>=0))[0]
    hp=h-cv2.GaussianBlur(h,(0,0),5.0)
    sl=np.abs(cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3))+np.abs(cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3))
    flat=land&(sl<np.percentile(sl[land],40))
    return {"ch_density":round(float(ch.sum()/land.sum()),4),"trunk_p99":round(float(np.percentile(acc[ch],99))),
            "highpass_std_m":round(float(hp[land].std()),1),"pitting_m":round(float((h-cv2.GaussianBlur(h,(0,0),3.0))[flat].std()),2)}
variants={"A_approved_base":(0.0,44,1.0),"B_rough_base":(1.0,44,1.0),"C_rough+long_life":(1.0,90,1.0),"D_rough+long+strong":(1.0,90,2.5)}
for nm,(rough_w,life,strength) in variants.items():
    h=base.copy()
    if rough_w:                                    # add fine ridged octaves (8-64 px wavelength), amplitude ~ relief
        f=fbm(6,120,0.78); f=(f-f.mean())/f.std()
        h=h+rough_w*np.clip(relief*260.,0,1400)*np.clip(f,-3,3)*0.35
    src2=src.replace("life=44",f"life={life}").replace("erode=0.32",f"erode={0.32*strength}").replace("cap=5.0",f"cap={5.0*strength}")
    ns2={}; exec(src2[src2.index("@njit(cache=False)\ndef droplet"):src2.index("@njit(cache=False)\ndef d8_acc")],{"njit":njit,"np":np},ns2)
    h=ns2["droplet"](np.ascontiguousarray(h),S,S,int(1.5*S*S),ER.astype(np.uint8),7,3)
    np.save(f"intermediates/rf1/b1/diag_{nm}.npy",h.astype(np.float32))
    out[nm]=metrics(h,LAND); print(nm,out[nm],flush=True)
json.dump(out,open("intermediates/rf1/b1/_diag_roughness.json","w"),indent=1)
