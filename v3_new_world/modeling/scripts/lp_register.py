"""Registration: anchor on world Riftlands cell, coastline fit for scale+offset."""
import numpy as np, json
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
world=np.load("modeling/intermediates/l1_land_grid.npy"); CY,CX=world.shape
coast=lambda m:m&~ndi.binary_erosion(m,np.ones((3,3)))
wc=coast(world); wy,wx=np.where(wc); wtree=cKDTree(np.stack([wx,wy],1).astype(float))
# world Riftlands cell (from prior detection)
reg0=json.load(open("modeling/intermediates/lp_registration.json"))
wrc,wrr=reg0["world_rift_cell"]
# close-up land + its Riftlands center (grid8)
lp=np.load("modeling/intermediates/lp_land.npy"); Hc,Wc=lp.shape
RIFT=np.load("modeling/intermediates/lp_rift.npy"); ry,rx=np.where(RIFT); crc,crr=rx.mean(),ry.mean()
lp_img=Image.fromarray((lp*255).astype(np.uint8))
best=None
for wcell in range(20,66,2):                       # continent width in world cells
    s=wcell/Wc; hcell=int(round(Hc*s))
    small=np.asarray(lp_img.resize((wcell,hcell),Image.NEAREST))>128
    cc=coast(small); cy,cx=np.where(cc)
    if len(cx)<20: continue
    # place so close-up Riftlands (crc,crr)*s lands on world (wrc,wrr), +/- small search
    bx=wrc - crc*s; by=wrr - crr*s
    for dcol in range(-3,4):
        for drow in range(-3,4):
            col0=bx+dcol; row0=by+drow
            pts=np.stack([cx+col0,cy+row0],1).astype(float)
            if pts[:,0].min()<0 or pts[:,1].min()<0 or pts[:,0].max()>=CX or pts[:,1].max()>=CY: continue
            d,_=wtree.query(pts); med=np.median(d)
            if best is None or med<best[0]: best=(med,wcell,hcell,col0,row0,s)
med,wcell,hcell,col0,row0,s=best
lon0,lon1=col0*1.40625,(col0+wcell)*1.40625
latN=84.375-row0*1.40625; latS=84.375-(row0+hcell)*1.40625
print(f"coastline median {med:.2f} cells (~{med*160:.0f} mi) | continent {wcell}x{hcell} cells ({wcell*1.40625:.0f}x{hcell*1.40625:.0f} deg)")
print(f"placement cols {col0:.1f}-{col0+wcell:.1f} rows {row0:.1f}-{row0+hcell:.1f} | lon {lon0:.1f}-{lon1:.1f}E lat {latS:.1f} to {latN:.1f}N")
json.dump({"anchor":"riftlands+coastline","world_rift_cell":[wrc,wrr],
  "cols":[float(col0),float(col0+wcell)],"rows":[float(row0),float(row0+hcell)],
  "lon_deg":[float(lon0),float(lon1)],"lat_deg":[float(latS),float(latN)],
  "coast_median_cells":float(med),"scale_worldcell_per_closeupcell":float(s)},
  open("modeling/intermediates/lp_registration.json","w"))
# overlay continent coast on world grid to verify
ov=np.zeros((CY,CX,3),np.uint8); ov[world]=(70,120,60); ov[~world]=(38,72,128)
small=np.asarray(lp_img.resize((wcell,hcell),Image.NEAREST))>128; cc=coast(small); cy,cx=np.where(cc)
for x,y in zip(cx+int(round(col0)),cy+int(round(row0))):
    if 0<=x<CX and 0<=y<CY: ov[y,x]=(255,60,60)
Image.fromarray(ov).resize((CX*4,CY*4),Image.NEAREST).save("/tmp/lp_registration.png")
print("saved lp_registration.png")
