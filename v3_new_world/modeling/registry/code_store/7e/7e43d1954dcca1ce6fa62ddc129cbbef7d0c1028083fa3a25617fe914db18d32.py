"""Assemble global terrain-feature composite on the 256x120 world grid."""
import numpy as np, json
from scipy import ndimage as ndi
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
world=np.load("modeling/intermediates/l1_land_grid.npy").astype(bool); CY,CX=world.shape
lbw=np.load("modeling/intermediates/world_components.npy")
reg=json.load(open("modeling/intermediates/registration_all.json"))
conts=["lp","maris","kethara","karas_guran","kal_ushar","arisca_ulthwain","alturasia","sironia","kal_torith","ela_tarem"]
G={k:np.zeros((CY,CX),bool) for k in ["ranges","foothills","lakes","passes","riftlands"]}
def rs(mask,w,h): return np.asarray(Image.fromarray((mask*255).astype(np.uint8)).resize((w,h),Image.NEAREST))>128
for c in conts:
    ci=reg[c]["world_comp"]; comp=(lbw==ci)
    y0,y1=reg[c]["rows"]; x0,x1=reg[c]["cols"]; h,w=y1-y0,x1-x0
    csub=comp[y0:y1,x0:x1]
    for cls,gk in [("ranges","ranges"),("scatter","foothills"),("lakes","lakes"),("passes","passes")]:
        m=np.load(f"modeling/intermediates/{c}_{cls}.npy")
        mr=rs(m,w,h)&csub
        G[gk][y0:y1,x0:x1]|=mr
    if c=="lp":
        rf=np.load("modeling/intermediates/lp_rift.npy"); G["riftlands"][y0:y1,x0:x1]|=rs(rf,w,h)&csub
# precedence: riftlands > lakes > ranges > foothills > plain land
comp_map=np.zeros((CY,CX),np.uint8)  # 0 ocean,1 land,2 foothills,3 ranges,4 lake,5 rift
comp_map[world]=1
comp_map[G["foothills"]&world]=2
comp_map[G["ranges"]&world]=3
comp_map[G["lakes"]&world]=4
comp_map[G["riftlands"]&world]=5
# Polnaria polar strip stays land (1)
np.save("modeling/intermediates/global_feature_map.npy",comp_map)
for k,v in G.items(): np.save(f"modeling/intermediates/global_{k}.npy",v)
# stats (cos-weighted)
lat=np.linspace(84.375,-84.375,CY); ca=np.repeat(np.cos(np.radians(lat))[:,None],CX,1)
tot=(world*ca).sum()
print("GLOBAL land-feature composition (cos-weighted % of land):")
for lbl,val in [("ranges",3),("foothills",2),("lakes",4),("riftlands",5)]:
    print(f"  {lbl:10s}: {100*((comp_map==val)*ca).sum()/tot:.1f}%")
print(f"  passes: {G['passes'].sum()} cells")
# render
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
cmap=ListedColormap([(0.16,0.28,0.5),(0.45,0.6,0.35),(0.85,0.7,0.35),(0.75,0.2,0.15),(0.2,0.5,0.85),(0.5,0.3,0.55)])
fig,ax=plt.subplots(figsize=(17,8.5))
ax.imshow(comp_map,cmap=cmap,vmin=0,vmax=5,extent=[0,360,-84.375,84.375],interpolation='nearest')
py,px=np.where(G["passes"]); ax.scatter(px*1.40625,84.375-py*1.40625,s=8,c='lime',marker='s',label='passes')
for c in conts:
    lon=(reg[c]['lon_deg'][0]+reg[c]['lon_deg'][1])/2; lat_=(reg[c]['lat_deg'][0]+reg[c]['lat_deg'][1])/2
    ax.text(lon,lat_,reg[c]['name'],color='white',fontsize=7,ha='center',weight='bold')
ax.text(180,-80,"Polnaria (polar)",color='white',fontsize=7,ha='center')
ax.set_title("Cëaroi v3 — global terrain composite (ocean/land/foothills/ranges/lakes/Riftlands)")
ax.set_xlabel("longitude E"); ax.set_ylabel("latitude"); ax.set_xlim(0,360); ax.set_ylim(-84.375,84.375)
plt.tight_layout(); plt.savefig("/tmp/global_composite.png",dpi=95)
print("saved /tmp/global_composite.png")
