"""austral_scan_v11.py -- find the true narrowest point of the Austral circumpolar passage.

Canon records a 939-mile pinch at lon 38.5E. The 2026-09-14 audit measured ~414 mi there,
and separately found the strait's canonical west-end coordinate to be stale -- so the pinch
longitude may be stale too. This scans every longitude for the actual narrowest open-water
gap between Polnaria and the nearest land to its north, and reports the profile.
"""
import sys, json
import numpy as np
from scipy import ndimage
sys.path.insert(0,'.')
from helpers_v11 import *

land=np.load('g9_land_v11.npy')
lab,n=ndimage.label(land,np.ones((3,3)))
sizes=ndimage.sum(land,lab,np.arange(1,n+1))
pol=int(np.argmax(sizes))+1
rows=[]
for d in np.arange(0,360,1.0):
    c=int(col_of_lon(d))
    col_lab=lab[:,c]; col_land=land[:,c]
    pr=np.where(col_lab==pol)[0]
    if len(pr)==0: continue
    top=pr.min()                        # northernmost Polnaria row
    north=np.where(col_land[:top])[0]   # any land north of it
    if len(north)==0:
        gap_deg=(top)*DEG_PER_ROW; other=None
    else:
        nb=north.max()
        gap_deg=(top-nb-1)*DEG_PER_ROW; other=float(lat_of_row(nb))
    rows.append((d,float(lat_of_row(top)),other,gap_deg*MI_PER_DEG))
rows.sort(key=lambda r:r[3])
print("=== 12 narrowest longitudes ===")
print(f"{'lon':>6}{'Polnaria N':>12}{'land to N':>11}{'gap (mi)':>10}")
for d,p,o,g in rows[:12]:
    print(f"{d:>6.0f}{p:>12.1f}{(('%.1f'%o) if o is not None else '  --'):>11}{g:>10.0f}")
byd={r[0]:r for r in rows}
print("\n=== at the canonical pinch ===")
for d in (37.0,38.0,38.5,39.0,40.0):
    dd=min(byd,key=lambda x:abs(x-d)); r=byd[dd]
    print(f"  lon {dd:>5.1f}E : Polnaria {r[1]:.1f}N, land N {r[2]}, gap {r[3]:.0f} mi")
g=np.array([r[3] for r in rows])
print("\nprofile: min %.0f  median %.0f  max %.0f mi"%(g.min(),np.median(g),g.max()))
print("canon figure: 939 mi")
json.dump([dict(lon=r[0],polnaria_n=r[1],land_n=r[2],gap_mi=r[3]) for r in sorted(rows)],
          open('austral_profile_v11.json','w'),indent=1)
