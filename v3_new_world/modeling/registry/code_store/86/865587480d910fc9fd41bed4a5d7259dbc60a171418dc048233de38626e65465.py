import numpy as np, json, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import matplotlib.colors as mc, matplotlib.patches as mp
from scipy.ndimage import binary_erosion
NY,NX=120,256
land=np.load("modeling/intermediates/l1_land_grid.npy"); K=np.load("modeling/climate/l7_koppen.npy")
s=json.load(open("modeling/climate/l7_koppen.json")); g=s["groups_pct"]; cd=round(g.get("C",0)+g.get("D",0),1)
NAMES=["Af","Am","Aw","BWh","BWk","BSh","BSk","Cfa","Cfb","Cfc","Csa","Csb","Cwa","Cwb",
       "Dfa","Dfb","Dfc","Dfd","Dwb","Dwc","ET","EF"]
COL={"Af":"#0000fe","Am":"#0077ff","Aw":"#46a9fa","BWh":"#fe0000","BWk":"#ff9695","BSh":"#f5a301",
 "BSk":"#ffdb63","Cfa":"#c6ff4e","Cfb":"#66ff33","Cfc":"#33c701","Csa":"#ffff00","Csb":"#c6c700",
 "Cwa":"#96ff96","Cwb":"#63c764","Dfa":"#00ffff","Dfb":"#38c7ff","Dfc":"#007e7d","Dfd":"#00465f",
 "Dwb":"#a6a7ff","Dwc":"#8583ff","ET":"#b2b2b2","EF":"#686868"}
rgb=np.ones((NY,NX,3))
for k,n in enumerate(NAMES): rgb[K==k]=np.array(mc.to_rgb(COL[n]))
rgb[~land]=[0.87,0.92,0.96]; rgb[land&~binary_erosion(land)]=[0,0,0]
fig,ax=plt.subplots(figsize=(14,7))
ax.imshow(rgb,extent=[0,360,-84.375,84.375],origin='upper',aspect='auto')
for L in [0,21.3,-21.3,25.3,-25.3,58,-58]: ax.axhline(L,color='k',lw=.25,ls=':')
present=[n for k,n in enumerate(NAMES) if (K==k).any()]
ax.legend(handles=[mp.Patch(color=COL[n],label=n) for n in present],ncol=1,fontsize=8,
          loc='center left',bbox_to_anchor=(1.005,0.5),title="Koppen")
t="Ceroi v3 - L7 Koppen-Geiger climate classification\n"
t+="rainforest+tropical (A) %s%% - temperate+continental (C+D) %s%% - true desert %s%% - polar %s%%"%(
   g.get("A",0),cd,s["true_desert_BW_pct"],g.get("E",0))
ax.set_title(t); ax.set_xlabel("longitude"); ax.set_ylabel("latitude")
plt.tight_layout(); plt.savefig("/tmp/l7_koppen_map.png",dpi=100); print("saved",g.get("A"),cd)
