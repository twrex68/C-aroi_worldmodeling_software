"""L1 — world-map base masks (v3), take 2.
Land/ocean/ice masks -> 256x120 model grid, land fraction, land-by-latitude.
Palette (measured): ocean blue-grey (B>G), land olive (B<<G), ice near-white.
"""
from PIL import Image
import numpy as np
Image.MAX_IMAGE_PIXELS = None

SRC = "/mnt/user-data/uploads/Cëaroi Worldbuilding/Review/Cëaroi New World Map no grid.png"
im = Image.open(SRC).convert("RGB")
w0, h0 = im.size
im4 = im.reduce(4)
a = np.asarray(im4).astype(np.float32)
h, w, _ = a.shape
R, G, B = a[:,:,0], a[:,:,1], a[:,:,2]

# discriminators
BmG = B - G                       # ocean positive, land strongly negative
mx = a.max(2); mn = a.min(2)
sat = mx - mn                     # low for white/grey ice
bright = a.mean(2)

ICE   = (bright > 200) & (sat < 30)          # near-white, low saturation
OCEAN = (~ICE) & (BmG > -20)                 # blue-grey (B >= G-ish)
LAND  = (~ICE) & (~OCEAN)                     # olive land

print(f"pixel fractions @ {w}x{h}: land {LAND.mean()*100:.2f}%  ocean {OCEAN.mean()*100:.2f}%  ice {ICE.mean()*100:.2f}%")

# --- downsample to model grid 256x120 by majority within each cell ---
CX, CY = 256, 120
# map full image to grid; land counts as land if >50% of cell pixels are land
def grid_frac(mask):
    out = np.zeros((CY, CX))
    ys = (np.arange(h) * CY // h)
    xs = (np.arange(w) * CX // w)
    for j in range(CY):
        rowsel = ys == j
        if not rowsel.any(): continue
        sub = mask[rowsel]
        for i in range(CX):
            colsel = xs == i
            out[j,i] = sub[:,colsel].mean() if colsel.any() else 0
    return out

landf = grid_frac(LAND.astype(float))
icef  = grid_frac(ICE.astype(float))
LANDG = landf > 0.5
ICEG  = (icef > 0.5) & (~LANDG)

# --- latitude axis: row 0 = +84.375, row 119 = -84.375 ---
lat_edges = np.linspace(84.375, -84.375, CY+1)
lat_ctr = (lat_edges[:-1] + lat_edges[1:]) / 2
coslat = np.cos(np.radians(lat_ctr))

# area-weighted land fraction (cos-lat weighting for cell area)
cell_area = np.repeat(coslat[:,None], CX, axis=1)
land_area = (LANDG * cell_area).sum()
total_area = cell_area.sum()
print(f"\nAREA-WEIGHTED land fraction (model grid): {100*land_area/total_area:.2f}%")

# --- land distribution by latitude band ---
def band_land(lo, hi):
    sel = (np.abs(lat_ctr) >= lo) & (np.abs(lat_ctr) < hi)
    la = (LANDG[sel] * cell_area[sel]).sum()
    return la
tot_land = (LANDG * cell_area).sum()
print("\nLAND DISTRIBUTION BY LATITUDE (v3, cos-weighted, % of all land):")
bands = [(0,10),(10,20),(20,25),(25,30),(30,40),(40,50),(50,60),(60,70),(70,90)]
cum=0
for lo,hi in bands:
    f = 100*band_land(lo,hi)/tot_land
    cum+=f
    print(f"  |lat| {lo:2d}-{hi:2d}°: {f:5.1f}%   (cum {cum:5.1f}%)")

# key design metrics
within25 = 100*sum(band_land(lo,hi) for lo,hi in [(0,10),(10,20),(20,25)])/tot_land
within40 = 100*sum(band_land(lo,hi) for lo,hi in [(0,10),(10,20),(20,25),(25,30),(30,40)])/tot_land
poleward40 = 100 - within40
print(f"\n  Land within 25° of equator: {within25:.1f}%  (Earth ~28%; goals doc claimed ~50% for old world)")
print(f"  Land within 40°:            {within40:.1f}%")
print(f"  Land poleward of 40°:       {poleward40:.1f}%  (Earth ~50%)")

np.save("modeling/intermediates/l1_land_grid.npy", LANDG)
np.save("modeling/intermediates/l1_ice_grid.npy", ICEG)
np.save("modeling/intermediates/l1_landfrac_grid.npy", landf)
print("\nsaved: l1_land_grid.npy, l1_ice_grid.npy, l1_landfrac_grid.npy")
