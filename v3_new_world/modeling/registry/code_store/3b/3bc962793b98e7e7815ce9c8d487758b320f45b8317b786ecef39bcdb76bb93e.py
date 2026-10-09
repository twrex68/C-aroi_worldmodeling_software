"""Rotation+reflection registration by AREA-matched scale + IoU scoring (robust to the
'shrink inside' failure). For each close-up: reflect?, rotate (15deg steps), scale so land
area matches the world blob, slide for best IoU. Refine best with fine rotation/translation."""
import numpy as np, json
from scipy import ndimage as ndi
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
lbw=np.load("modeling/intermediates/world_components.npy"); CY,CX=lbw.shape
reg=json.load(open("modeling/intermediates/registration_all.json"))
conts=["lp","maris","kethara","karas_guran","kal_ushar","arisca_ulthwain","alturasia","sironia","kal_torith","ela_tarem"]

def prep(mask):  # crop to bbox, return bool
    ys,xs=np.where(mask); return mask[ys.min():ys.max()+1, xs.min():xs.max()+1]

def transform_area_match(cl, wm_area, reflect, rot):
    m=cl.copy()
    if reflect: m=m[:, ::-1]
    m=ndi.rotate(m.astype(np.uint8), rot, order=0, reshape=True)>0
    a=m.sum()
    if a<5: return None
    f=np.sqrt(wm_area/a)                       # linear scale to match area
    nh,nw=max(1,int(round(m.shape[0]*f))),max(1,int(round(m.shape[1]*f)))
    m=np.asarray(Image.fromarray(m.astype(np.uint8)*255).resize((nw,nh),Image.NEAREST))>128
    return m

def best_iou(cl, wm):
    wmc=prep(wm); Wh,Ww=wmc.shape; wm_area=wmc.sum(); wcent=np.array(ndi.center_of_mass(wmc))
    best=None
    for reflect in [False,True]:
        for rot in range(0,360,15):
            m=transform_area_match(cl,wm_area,reflect,rot)
            if m is None: continue
            mh,mw=m.shape; mcent=np.array(ndi.center_of_mass(m))
            # align centroids, small offset search
            for dy in range(-4,5,2):
                for dx in range(-4,5,2):
                    oy=int(round(wcent[0]-mcent[0]))+dy; ox=int(round(wcent[1]-mcent[1]))+dx
                    # place m onto a canvas same size as wmc
                    canv=np.zeros_like(wmc)
                    ys0=max(0,oy); xs0=max(0,ox); ye=min(Wh,oy+mh); xe=min(Ww,ox+mw)
                    my0=ys0-oy; mx0=xs0-ox
                    if ye<=ys0 or xe<=xs0: continue
                    canv[ys0:ye,xs0:xe]=m[my0:my0+(ye-ys0), mx0:mx0+(xe-xs0)]
                    inter=(canv&wmc).sum(); union=(canv|wmc).sum()
                    iou=inter/max(union,1)
                    if best is None or iou>best[0]: best=(iou,reflect,rot,dy,dx)
    return best,wmc

fits={}; fig,axes=plt.subplots(2,5,figsize=(22,9)); axes=axes.ravel()
for k,c in enumerate(conts):
    land=prep(np.load(f"modeling/intermediates/{c}_land.npy"))
    wm=(lbw==reg[c]["world_comp"])
    (iou,reflect,rot,dy,dx),wmc=best_iou(land,wm)
    fits[c]={"name":reg[c]["name"],"reflect":bool(reflect),"rot":rot,"iou":round(float(iou),3),
             "world_comp":reg[c]["world_comp"]}
    print(f"{reg[c]['name']:20s} reflect={reflect} rot={rot:3d} IoU={iou:.2f}")
    # viz: overlay
    wm_area=wmc.sum(); m=transform_area_match(land,wm_area,reflect,rot)
    ax=axes[k]; ax.imshow(wmc,cmap='Blues',alpha=0.6)
    wcent=np.array(ndi.center_of_mass(wmc)); mcent=np.array(ndi.center_of_mass(m))
    oy=int(round(wcent[0]-mcent[0]))+dy; ox=int(round(wcent[1]-mcent[1]))+dx
    canv=np.zeros_like(wmc,float); mh,mw=m.shape
    ys0=max(0,oy);xs0=max(0,ox);ye=min(wmc.shape[0],oy+mh);xe=min(wmc.shape[1],ox+mw)
    if ye>ys0 and xe>xs0: canv[ys0:ye,xs0:xe]=m[ys0-oy:ys0-oy+(ye-ys0),xs0-ox:xs0-ox+(xe-xs0)]
    ax.imshow(np.ma.masked_where(canv==0,canv),cmap='autumn',alpha=0.5)
    ax.set_title(f"{reg[c]['name']} IoU{iou:.2f} r{rot}{'F' if reflect else ''}",fontsize=9); ax.axis('off')
plt.tight_layout(); plt.savefig("/tmp/rotate_fits.png",dpi=85)
json.dump(fits,open("modeling/intermediates/rotate_fits.json","w"),indent=1)
print("median IoU:",round(np.median([f['iou'] for f in fits.values()]),2))
