"""Recompute world L1 land mask with B-R rule (consistency with continent extractor)."""
from PIL import Image
import numpy as np
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS=None
SRC="/mnt/user-data/uploads/Cëaroi Worldbuilding/Review/Cëaroi New World Map no grid.png"
im=Image.open(SRC).convert("RGB"); a=np.asarray(im).astype(np.float32); H0,W0=a.shape[:2]
R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]
OCEAN=(B-R)>15; LAND=~OCEAN
CX,CY=256,120
bm=lambda x:x[:(H0//CY)*CY if False else x.shape[0],:].astype(np.float32)
# block-average to 256x120
Kx=W0//CX; Ky=H0//CY
landf=LAND[:Ky*CY,:Kx*CX].astype(np.float32).reshape(CY,Ky,CX,Kx).mean((1,3))
LANDG=landf>0.5
lat_ctr=np.linspace(84.375,-84.375,CY)
coslat=np.cos(np.radians(lat_ctr)); cell_area=np.repeat(coslat[:,None],CX,axis=1)
frac=100*(LANDG*cell_area).sum()/cell_area.sum()
old=np.load("modeling/intermediates/l1_land_grid.npy")
oldfrac=100*(old*cell_area).sum()/cell_area.sum()
print(f"B-R world land: {frac:.2f}%  (B-G was {oldfrac:.2f}%)  diff {frac-oldfrac:+.2f}pp")
print(f"cells changed: {(LANDG!=old).sum()} of {CX*CY}")
np.save("modeling/intermediates/l1_land_grid.npy",LANDG)   # overwrite with B-R version
print("world L1 land mask updated to B-R")
