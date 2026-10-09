"""L1 deliverable: labeled land/ocean map + land-by-latitude chart."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np
Image.MAX_IMAGE_PIXELS = None
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LANDG = np.load("modeling/intermediates/l1_land_grid.npy")
CY, CX = LANDG.shape
lat_edges = np.linspace(84.375, -84.375, CY+1)
lat_ctr = (lat_edges[:-1]+lat_edges[1:])/2
coslat = np.cos(np.radians(lat_ctr))
cell_area = np.repeat(coslat[:,None], CX, axis=1)

# --- render land/ocean at model grid, upscaled, with latitude guides ---
scale = 4
img = np.zeros((CY,CX,3),np.uint8)
img[~LANDG]=(38,72,128); img[LANDG]=(78,138,58)
im = Image.fromarray(img).resize((CX*scale,CY*scale),Image.NEAREST)
d = ImageDraw.Draw(im)
for lat in [25,-25,40,-40,0]:
    y = int((84.375-lat)/168.75*CY)*scale
    col=(255,90,90) if abs(lat)==25 else ((255,200,60) if abs(lat)==40 else (200,200,200))
    d.line([(0,y),(CX*scale,y)],fill=col,width=1)
im.save("/tmp/l1_world_grid.png")

# --- land-by-latitude chart ---
land_by_row = (LANDG*cell_area).sum(1)/cell_area.sum(1)  # fraction of each lat band that is land
fig,ax=plt.subplots(1,2,figsize=(12,5))
ax[0].barh(lat_ctr, land_by_row, height=1.4, color="#4e8a3a")
ax[0].set_ylabel("latitude"); ax[0].set_xlabel("fraction of latitude circle that is land")
ax[0].set_title("Land fraction vs latitude (v3)"); ax[0].axhline(25,color='r',ls='--',lw=.8); ax[0].axhline(-25,color='r',ls='--',lw=.8)
ax[0].axhline(40,color='orange',ls='--',lw=.8); ax[0].axhline(-40,color='orange',ls='--',lw=.8); ax[0].grid(alpha=.3)

bands=[(0,10),(10,20),(20,25),(25,30),(30,40),(40,50),(50,60),(60,70),(70,90)]
tot=(LANDG*cell_area).sum()
def bl(lo,hi):
    s=(np.abs(lat_ctr)>=lo)&(np.abs(lat_ctr)<hi); return (LANDG[s]*cell_area[s]).sum()
vals=[100*bl(lo,hi)/tot for lo,hi in bands]
labs=[f"{lo}-{hi}" for lo,hi in bands]
ax[1].bar(labs,vals,color="#3a6a8a"); ax[1].set_ylabel("% of all land"); ax[1].set_xlabel("|latitude| band")
ax[1].set_title("Share of total land by latitude band (v3)")
for i,v in enumerate(vals): ax[1].text(i,v+.3,f"{v:.0f}",ha='center',fontsize=8)
plt.tight_layout(); plt.savefig("/tmp/l1_land_latitude.png",dpi=110)
print("rendered /tmp/l1_world_grid.png and /tmp/l1_land_latitude.png")
print(f"land total (area-wtd): {100*tot/cell_area.sum():.2f}%")
