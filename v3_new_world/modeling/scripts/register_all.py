"""Register continents: optimal shape-assignment of close-ups to world landmasses."""
import numpy as np, json
from scipy import ndimage as ndi
from scipy.optimize import linear_sum_assignment
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
world=np.load("modeling/intermediates/l1_land_grid.npy").astype(bool); CY,CX=world.shape
w2=world.copy(); w2[112:,:]=False                       # drop Polnaria polar strip
lb,n=ndi.label(w2); sz=ndi.sum(np.ones_like(lb),lb,range(1,n+1))
comps=[i+1 for i in range(n) if sz[i]>=120]             # major landmasses
print(f"{len(comps)} major world landmasses")
conts=["lp","maris","kethara","karas_guran","kal_ushar","arisca_ulthwain","alturasia","sironia","kal_torith","ela_tarem"]
names={"lp":"Lishan & Palantine","maris":"Maris","kethara":"Kethara","karas_guran":"Karas Guran",
"kal_ushar":"Kal Ushar","arisca_ulthwain":"Arisca & Ulthwain","alturasia":"Alturëasia",
"sironia":"Sironia","kal_torith":"Kal Torith","ela_tarem":"Ela Tarëm"}
cl={c:np.load(f"modeling/intermediates/{c}_land.npy").astype(bool) for c in conts}
# component bboxes
cb={}
for ci in comps:
    ys,xs=np.where(lb==ci); cb[ci]=(ys.min(),ys.max()+1,xs.min(),xs.max()+1,int((lb==ci).sum()))
def iou_fit(cont,ci):
    y0,y1,x0,x1,area=cb[ci]; h,w=y1-y0,x1-x0
    if h<2 or w<2: return 0
    small=np.asarray(Image.fromarray((cl[cont]*255).astype(np.uint8)).resize((w,h),Image.NEAREST))>128
    wsub=(lb[y0:y1,x0:x1]==ci)
    inter=(small&wsub).sum(); union=(small|wsub).sum()
    return inter/max(union,1)
# cost matrix (maximize IoU)
M=np.zeros((len(conts),len(comps)))
for i,c in enumerate(conts):
    for j,ci in enumerate(comps): M[i,j]=iou_fit(c,ci)
ri,cj=linear_sum_assignment(-M)
placements={}
placed=np.zeros((CY,CX),np.int16)
for i,j in zip(ri,cj):
    c=conts[i]; ci=comps[j]; y0,y1,x0,x1,area=cb[ci]
    lon0,lon1=x0*1.40625,x1*1.40625; latN=84.375-y0*1.40625; latS=84.375-y1*1.40625
    placements[c]={"name":names[c],"iou":round(float(M[i,j]),3),"world_comp":int(ci),
      "cols":[int(x0),int(x1)],"rows":[int(y0),int(y1)],
      "lon_deg":[round(lon0,1),round(lon1,1)],"lat_deg":[round(latS,1),round(latN,1)]}
    placed[lb==ci]=i+1
    print(f"{names[c]:20s} -> comp {ci:3d} IoU {M[i,j]:.2f}  lon {lon0:.0f}-{lon1:.0f}E lat {latS:.0f}-{latN:.0f}N")
placements["polnaria"]={"name":"Polnaria","note":"south polar strip rows 112-120","lat_deg":[-84.4,-73.6]}
json.dump(placements,open("modeling/intermediates/registration_all.json","w"),ensure_ascii=False,indent=1)
np.save("modeling/intermediates/placement_map.npy",placed)
# render
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, matplotlib.cm as cm
fig,ax=plt.subplots(figsize=(16,8))
base=np.zeros((CY,CX,3),np.uint8); base[world]=(70,110,60); base[~world]=(40,72,120)
ax.imshow(base,extent=[0,360,-84.375,84.375]); cols=cm.tab10(np.linspace(0,1,10))
for i,c in enumerate(conts):
    pl=placements[c]; lon0,lon1=pl["lon_deg"]; latS,latN=pl["lat_deg"]
    ax.add_patch(plt.Rectangle((lon0,latS),lon1-lon0,latN-latS,fill=False,edgecolor=cols[i%10],lw=2))
    ax.text((lon0+lon1)/2,(latS+latN)/2,pl["name"],color='white',fontsize=8,ha='center',va='center',weight='bold')
ax.set_xlim(0,360); ax.set_ylim(-84.375,84.375); ax.set_title("Continent registration (optimal shape-assignment)")
ax.set_xlabel("longitude E"); ax.set_ylabel("latitude"); plt.tight_layout(); plt.savefig("/tmp/registration_all.png",dpi=90)
print("saved")
