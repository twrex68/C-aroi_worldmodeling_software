"""
build_north_v14b.py -- multi-sector northern seas.

FINDING FROM v14a: adding the P3 element (meridional walls shoaled to -40 m, breaking the
surface) buys +0.1 C. It does NOT boost. The reason is that the binding constraint is the
OVERFLOW -- rotating hydraulic control caps a single channel near 4.2 Sv whatever the sill
depth -- and not the trapping. Shoaling the walls trades a little inflow for a little
trapping and roughly cancels.

What DOES boost is more compact seas, because warming goes as Q/A and each new sea adds its
own overflow channel while cutting the area each one has to warm. So instead of one Marisian
Sea plus a 27 M sq mi leftover, partition the polar ocean into one sea per coast group.
"""
import json, sys, heapq
import numpy as np
from scipy import ndimage
exec(open("build_north_v14.py").read().split('print("=" * 78)')[0])

def build_multi(ring_lat, sectors, ring_crest=-600.0, sill_crest=-427.0, shoal=None):
    """sectors: list of (lon_w, lon_e, mouth_lo, mouth_hi)."""
    d = ridge_lat(bath_hi_ds, np.ones(MC, bool), ring_lat, ring_crest)
    for (w, e, m0, m1) in sectors:
        d = ridge_lat(d, lonband(m0, m1), ring_lat, sill_crest)
        wc = shoal if shoal is not None else ring_crest
        d = ridge_lon(d, w, ring_lat, 90.0, wc)
        d = ridge_lon(d, e, ring_lat, 90.0, wc)
    return d

def evaluate_multi(name, depth, ring_lat, sectors, surface):
    spill = spill_field(depth)
    north = ocean & (LATm[:, None] >= ring_lat - 1.0)
    trapped = north & (spill < 1e8) & (depth < spill - 100.0)
    masks, cells = [], []
    used = np.zeros(MC, bool)
    for (w, e, m0, m1) in sectors:
        lm = lonband(w, e); used |= lm
        m = lm[None, :] & trapped
        if m.sum() < 50: continue
        masks.append(m); cells.append(cell(depth, spill, m, "sea %.0f-%.0fE" % (w, e)))
    rest = (~used)[None, :] & trapped
    if rest.sum() >= 50:
        masks.append(rest); cells.append(cell(depth, spill, rest, "unwalled remainder"))
    print("\n%s   %s" % (name, "SURFACE CHANGES" if surface else "no surface change"))
    for c in cells:
        print("   %-22s %6.2f M sq mi  sill %5d m  %4.1f Sv  %5.1f W/m2  -> %+5.1f C"
              % (c["label"], c["area_M_sq_mi"], c["sill_m"], c["Q_total_sv"],
                 c["flux_W_m2"], c["warming_C"]))
    near = [ndimage.binary_dilation(m, np.ones((3,3)), iterations=10) for m in masks]
    per = {}
    for nm,(la0,la1,lo0,lo1) in COAST.items():
        box=np.zeros((MR,MC),bool)
        box[np.ix_((LATm>=la0)&(LATm<=la1), lonband(lo0,lo1))]=True
        cl = box & ocean & ndimage.binary_dilation(land,np.ones((3,3)),iterations=4)
        if cl.sum()==0: per[nm]=0.0; continue
        per[nm]=round(sum(float((cl&n).sum())/cl.sum()*c["warming_C"]
                          for n,c in zip(near,cells)),1)
    print("   per coast: " + "  ".join("%s %+.1f"%(k,v) for k,v in per.items()))
    return dict(name=name, surface_change=surface, cells=cells, per_coast=per,
                config=dict(ring_lat=ring_lat, sectors=sectors, shoal=surface))

print("="*78); print("MULTI-SECTOR NORTHERN SEAS"); print("="*78)
# Marisian 35-115E (Maris 78-116, L/P north 25-78) | Torithic 180-250E (Kal Torith 196-227)
# Sironian 310-30E (Sironia 330-360)
SECT = [(35.0,115.0,45.0,75.0),(180.0,250.0,200.0,230.0),(310.0,30.0,330.0,355.0)]
res=[]
for rl in (56.0, 58.0):
    d = build_multi(rl, SECT)
    r = evaluate_multi("M1  three seas, ring %.0fN" % rl, d, rl, SECT, False)
    res.append((r,d))
d = build_multi(58.0, SECT, shoal=-40.0)
res.append((evaluate_multi("M2  three seas, ring 58N + island arcs", d, 58.0, SECT, True), d))
json.dump([r for r,_ in res], open("north_v14b_multi.json","w"), indent=2)
np.savez_compressed("north_v14b_multi.npz",
                    **{("depth_%d"%i): dd.astype(np.float32) for i,(_,dd) in enumerate(res)},
                    land=land, _meta=np.array([json.dumps([r["name"] for r,_ in res])]))
print("\nwrote north_v14b_multi.json/.npz")
