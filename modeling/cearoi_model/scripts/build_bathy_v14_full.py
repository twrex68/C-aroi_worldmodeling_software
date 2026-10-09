"""
build_bathy_v14_full.py -- write g9_bathy_v14 at full 2625x5250 resolution.

CHOSEN CONFIGURATION (author ruling: run P1+P2, then check whether P3 is needed).
P1+P2 as two basins gave the Marisian coasts +5.4..+7.1 but left Sironia and Kal Torith at
+1.6, because the outer basin stayed 27 M sq mi. Adding the P3 element -- meridional walls
shoaled to -40 m so they break the surface -- bought +0.1 to +0.3 C and nothing more: the
binding constraint is the OVERFLOW (rotating hydraulic control caps one channel near 4.2 Sv
whatever the sill depth), not the trapping.

What actually boosted was giving each coast group its own compact sea, since warming goes as
Q/A and every new sea adds an overflow channel while shrinking the area it must warm. So P3
is NOT used. Nothing in v14 breaks the surface; the shallowest crest is 427 m down.

    ring:  right around the polar ocean at 56N, crest -600 m
    seas:  35-115E   (Maris, L/P north fjord)   mouth 45-75E   at -427 m
           180-250E  (Kal Torith)               mouth 200-230E at -427 m
           310-30E   (Sironia)                  mouth 330-355E at -427 m
    walls: meridional, crest -600 m, from 56N to the pole at each sea's edges
"""
import numpy as np, json
NROW, NCOL = 2625, 5250
land = np.load("g9_land_v11b.npy"); ocean = ~land
d = np.load("g9_bathy_v13.npy").astype(np.float64)
LAT = np.linspace(90-90/NROW, -90+90/NROW, NROW)
LON = np.linspace(0, 360, NCOL, endpoint=False)
RING_LAT, RING_CREST, SILL_CREST = 56.0, -600.0, -427.0
SECT = [(35.0,115.0,45.0,75.0),(180.0,250.0,200.0,230.0),(310.0,30.0,330.0,355.0)]

def lonband(a,b): return ((LON>=a)&(LON<=b)) if b>a else ((LON>=a)|(LON<=b))
def ridge_lat(dep, lm, la_c, crest, half=1.6):
    prof=np.clip(1.0-np.abs(LAT-la_c)/half,0,1)[:,None]*lm[None,:]
    tgt=crest+(dep-crest)*(1.0-prof)
    return np.where((prof>0)&ocean, np.maximum(dep,tgt), dep)
def ridge_lon(dep, lon_c, la0, la1, crest, half_deg=2.0):
    dl=np.abs(((LON-lon_c+180.0)%360.0)-180.0)[None,:]
    hw=half_deg/np.maximum(np.cos(np.radians(LAT)),0.15)[:,None]
    prof=np.clip(1.0-dl/hw,0,1)*((LAT>=la0)&(LAT<=la1))[:,None]
    tgt=crest+(dep-crest)*(1.0-prof)
    return np.where((prof>0)&ocean, np.maximum(dep,tgt), dep)

before = d.copy()
d = ridge_lat(d, np.ones(NCOL,bool), RING_LAT, RING_CREST)
for (w,e,m0,m1) in SECT:
    d = ridge_lat(d, lonband(m0,m1), RING_LAT, SILL_CREST)
    d = ridge_lon(d, w, RING_LAT, 90.0, RING_CREST)
    d = ridge_lon(d, e, RING_LAT, 90.0, RING_CREST)

ch = ocean & (np.abs(d-before) > 1.0)
print("cells changed: %d (%.2f%% of ocean)" % (ch.sum(), 100*ch.sum()/ocean.sum()))
print("shallowest new crest: %.0f m  (nothing breaks the surface: max is %.0f m)"
      % (d[ch].max(), d[ch].max()))
assert d[ch].max() < -400, "a ridge broke above 400 m -- that would change the drawn map"
print("deepest point unchanged: %.0f m" % d.min())
np.save("g9_bathy_v14.npy", d.astype(np.float32))
np.savez_compressed("g9_bathy_v14.npz", bathy=d.astype(np.float32),
    _meta=np.array(["v14 = v13 bathymetry + northern sea walls. Ring 56N crest -600 m; "
                    "three compact seas 35-115E, 180-250E, 310-30E, each with a mouth at the "
                    "canon Sill crest -427 m; meridional walls -600 m to the pole. Nothing "
                    "breaks the surface -- the drawn map is unchanged."]))
json.dump(dict(ring_lat=RING_LAT, ring_crest=RING_CREST, sill_crest=SILL_CREST,
               sectors=SECT, cells_changed=int(ch.sum()),
               shallowest_crest_m=round(float(d[ch].max()))),
          open("g9_bathy_v14_report.json","w"), indent=2)
print("wrote g9_bathy_v14.npy/.npz")
