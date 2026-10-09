"""Lishan & Palantine — labeled side-by-side deliverable + registration to world grid."""
from PIL import Image
import numpy as np
from scipy import ndimage as ndi
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Patch
Image.MAX_IMAGE_PIXELS=None
base="/mnt/user-data/uploads/Cëaroi Worldbuilding/Review/Lishan and Palantine V2 no grid.png"
im=Image.open(base).convert("RGB"); K=8
comp=np.asarray(Image.open("/tmp/lp_composite.png"))
Hc,Wc=comp.shape[:2]
fig,ax=plt.subplots(1,2,figsize=(20,9.5))
ax[0].imshow(np.asarray(im.reduce(K))[:Hc,:Wc]); ax[0].set_title("Lishan & Palantine — source (no grid)"); ax[0].axis('off')
ax[1].imshow(comp); ax[1].set_title("Extraction: ranges / foothills / Riftlands / lakes / drainage"); ax[1].axis('off')
leg=[Patch(color=np.array(c)/255,label=l) for c,l in
     [((200,40,40),'mountain ranges'),((240,180,60),'foothills / rough'),((120,110,130),'Riftlands'),
      ((45,115,225),'freshwater (Carrand Sea + great lakes)'),((0,220,255),'drainage')]]
ax[1].legend(handles=leg,loc='lower left',fontsize=9,framealpha=.9)
plt.tight_layout(); plt.savefig("/tmp/lp_deliverable.png",dpi=85,bbox_inches='tight')
print("saved deliverable")

# --- Registration to world grid (coastline anchor) ---
world_land=np.load("modeling/intermediates/l1_land_grid.npy")  # 256x120
CY,CX=world_land.shape
lp_land=np.load("modeling/intermediates/lp_land.npy")           # continent close-up land (1024x946)
# continent bbox on its own sheet
ys,xs=np.where(lp_land); 
print(f"continent close-up land bbox rows {ys.min()}-{ys.max()} cols {xs.min()}-{xs.max()} of {lp_land.shape}")
# Locate Lishan+Palantine on world map: NW continent with Riftlands. Its lon/lat extent:
# From world map inspection it's the top-left large landmass. Coarse bbox search by matching area.
# report world-grid land in NW quadrant
nw=world_land[:CY//2,:CX//2]
print(f"world NW-quadrant land cells: {nw.sum()}")
