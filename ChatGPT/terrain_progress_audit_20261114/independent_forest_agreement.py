"""Audit 2026-11-14, read-only. How much of each saved witness forest coincides, cell for cell, with the
plain D8 steepest-descent receiver of (a) the smooth baseline, (b) the lower bound, (c) the requested surface?
Equal-weight neighbours, diagonal distance sqrt(2); cell anisotropy ignored (diagnostic only)."""
import json, sys, time, numpy as np
t0=time.time()
blob='ChatGPT/world_model/evidence/il14/candidate_r1/out/journal/blobs/bb1ff25121be01db0dc0f8e15cb7421dea383658278bcb5da8201093458816e3.bin'
offs=[(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
def d8(z):
    z=z.astype(np.float64); H,W=z.shape; c=z[1:-1,1:-1]; best=np.zeros(c.shape); arg=np.full(c.shape,-1,np.int8)
    for i,(dy,dx) in enumerate(offs):
        g=(c-z[1+dy:H-1+dy,1+dx:W-1+dx])/(2**0.5 if dy and dx else 1.0); m=g>best; best[m]=g[m]; arg[m]=i
    return arg
def recdir(r,H,W):
    idx=np.arange(H*W,dtype=np.int64).reshape(H,W); r=r.astype(np.int64)
    dy=r//W-idx//W; dx=r%W-idx%W; a=np.full((H,W),-1,np.int8)
    for i,(oy,ox) in enumerate(offs): a[(dy==oy)&(dx==ox)&(r>=0)]=i
    return a[1:-1,1:-1], int((r<0).sum()), int((r==idx).sum())
out={}
with np.load(blob,allow_pickle=False) as s:
    H,W=s['height_m'].shape; mask=s['measurement_mask'][1:-1,1:-1]
    base=s['baseline_m'].astype(np.float64)
    gy,gx=np.gradient(base); out['baseline_gradient_cell_units_m_per_cell']=dict(median=float(np.median(np.hypot(gy,gx)[1:-1,1:-1][mask])))
    out['initial_band_m']=dict(median_width=float(np.median((s['initial_upper_m'].astype(np.float64)-s['initial_lower_m'])[1:-1,1:-1][mask])))
    surf=dict(baseline=d8(base), initial_lower=d8(s['initial_lower_m']), requested_initial=d8(base+s['requested_initial_delta_m']),
              initial=d8(s['initial_m']), requested_carved=d8(s['requested_carved_m']), final=d8(s['height_m']))
    for name in ('initial_witness_receiver','witness_receiver'):
        a,neg,selfc=recdir(s[name],H,W); ok=mask&(a>=0); n=int(ok.sum())
        out[name]=dict(negative=neg,self_receiver=selfc,decoded_interior_measurement_cells=n,
            direction_fraction={str(offs[i]):round(float((a[ok]==i).sum())/n,6) for i in range(8)},
            agrees_with_d8_of={k:round(float((v[ok]==a[ok]).sum())/n,6) for k,v in surf.items()})
out['seconds']=round(time.time()-t0,2)
json.dump(out,open(sys.argv[1],'w'),indent=1); print(json.dumps(out,indent=1))
