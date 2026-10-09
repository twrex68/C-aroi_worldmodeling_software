"""
build_bathy_v15.py -- v14 plus the L1 geometry lever (author ruling: L1+L4+L5, +4.8 C).

L1 ASKS FOR 20% LESS SEA AREA. The obvious ways to get it both fail:

  * narrowing the sectors in LONGITUDE cuts the coasts out. The Marisian sector must span
    25-116E to hold both L/P's north fjord coast (25-78E) and Maris (78-116.5E); there is
    nothing to trim.
  * raising the ring LATITUDE also cuts coasts out. L/P's north fjord coast tops out at
    59.3N, so a ring at 60N puts it outside its own sea -- which is exactly the trap the v14
    scan found, where tightening raised the basin-mean warming but LOWERED the coasts.

So the area comes off the POLEWARD side instead, where there are no coasts at all: a second
ring ridge at 75N cuts the central polar region out of the three seas, leaving each as an
annular sector from 56N to 75N.

    area(56->90) = 1 - sin 56 = 0.171
    area(56->75) = sin 75 - sin 56 = 0.137      -> 20.0% smaller, exactly the lever

The central polar basin beyond 75N is left cold and unwalled. Nothing there has a coast.
Nothing breaks the surface: the new ridge crests at -600 m like the others.
"""
import numpy as np, json
NROW, NCOL = 2625, 5250
land = np.load("g9_land_v11b.npy"); ocean = ~land
d = np.load("g9_bathy_v14.npy").astype(np.float64)
before = d.copy()
LAT = np.linspace(90-90/NROW, -90+90/NROW, NROW)
LON = np.linspace(0, 360, NCOL, endpoint=False)
POLAR_RING_LAT, CREST = 75.0, -600.0
SECT = [(35.0,115.0,"Marisian"),(180.0,250.0,"Torithic"),(310.0,30.0,"Sironian")]

def lonband(a,b): return ((LON>=a)&(LON<=b)) if b>a else ((LON>=a)|(LON<=b))
def ridge_lat(dep, lm, la_c, crest, half=1.6):
    prof=np.clip(1.0-np.abs(LAT-la_c)/half,0,1)[:,None]*lm[None,:]
    return np.where((prof>0)&ocean, np.maximum(dep, crest+(dep-crest)*(1.0-prof)), dep)

for (w,e,nm) in SECT:
    d = ridge_lat(d, lonband(w,e), POLAR_RING_LAT, CREST)

ch = ocean & (np.abs(d-before) > 1.0)
print("polar ring at %.0fN added across the three sectors" % POLAR_RING_LAT)
print("cells changed vs v14: %d ; shallowest new crest %.0f m" % (ch.sum(), d[ch].max()))
assert d[ch].max() < -400, "a ridge broke above 400 m"

R_MI=6530.0
CA=(R_MI**2)*np.radians(360.0/NCOL)*(np.sin(np.radians(LAT+90.0/NROW))-np.sin(np.radians(LAT-90.0/NROW)))
print("\nsea areas, v14 -> v15:")
tot={}
for (w,e,nm) in SECT:
    m14 = ocean & (LAT[:,None]>=56.0) & lonband(w,e)[None,:]
    m15 = m14 & (LAT[:,None]<=POLAR_RING_LAT)
    a14=float((m14.sum(1)*CA).sum())/1e6; a15=float((m15.sum(1)*CA).sum())/1e6
    tot[nm]=round(a15,2)
    print("   %-10s %6.2f -> %6.2f M sq mi  (%.0f%% smaller)"%(nm,a14,a15,100*(1-a15/a14)))
np.save("g9_bathy_v15.npy", d.astype(np.float32))
np.savez_compressed("g9_bathy_v15.npz", bathy=d.astype(np.float32),
    _meta=np.array(["v15 = v14 + a polar ring ridge at 75N across the three sectors (L1 lever). "
                    "Seas become annular 56-75N, 20%% smaller, with no coast excluded. Central "
                    "polar basin beyond 75N left cold and unwalled. Nothing breaks the surface."]))
json.dump(dict(polar_ring_lat=POLAR_RING_LAT, crest=CREST, sea_areas_M_sq_mi=tot,
               cells_changed=int(ch.sum())), open("g9_bathy_v15_report.json","w"), indent=2)
print("\nwrote g9_bathy_v15.npy/.npz")
