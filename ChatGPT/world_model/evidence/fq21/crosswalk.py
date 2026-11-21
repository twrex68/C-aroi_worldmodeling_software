"""Compare the later native height surface and its sanctioned sinks to provisional L8."""
import argparse
import hashlib
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from cearoi_metric_v1 import gc_km
from cearoi_s12_sheet_geom_v3 import sheet_geom


def read(path):
    return json.loads(path.read_text(encoding="utf8"))

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()

def examine(root,out):
    here=Path(__file__).resolve().parent
    b=read(here/"native_r2/out/BINDING.json")
    z=np.load(root/b["sources"]["parent"]["path"],mmap_mode="r")
    folder=(root/b["sources"]["parent"]["path"]).parent
    P={k:folder/("lp_integrity_"+k+".npy") for k in ("sinks","basins")}
    layers={k:np.load(p,mmap_mode="r") for k,p in P.items()}
    y0,y1,x0,x1=b["window_y0_y1_x0_x1"]
    H,W=z.shape
    geo=sheet_geom("lp",H,W)
    delta=np.array([(i,j) for i in (-1,0,1) for j in (-1,0,1) if i or j])
    @lru_cache(maxsize=16000)
    def steepest(y,x):
        ys=y+delta[:,0]
        xs=x+delta[:,1]
        ok=(ys>=0)&(ys<H)&(xs>=0)&(xs<W)
        ys,xs=ys[ok],xs[ok]
        la,lo=geo.latlon(y,x)
        lats,lons=geo.latlon(ys,xs)
        slope=(float(z[y,x])-z[ys,xs].astype(float))/gc_km(la,lo,lats,lons)
        i=int(np.argmax(slope))
        return (int(ys[i]),int(xs[i])) if slope[i]>0 else None
    ports=read(here.parent/"mj21/bind_r2/out/PORTS.json")
    records=[]
    for port in ports["selected"]:
        p=tuple(port["donor_yx"])
        raw=[p]
        while (p:=steepest(*raw[-1])) is not None:
            raw.append(p)
        official=tuple(port["terminal_yx"])
        records.append(dict(reservoir=port["terminal_reservoir"],raw_c2_trace_yx=raw,
            raw_terminal_m=float(z[raw[-1]]),raw_end_is_c2_sanctioned=bool(layers["sinks"][raw[-1]]),
            l8_end_is_c2_sanctioned=bool(layers["sinks"][official]),l8_end_in_c2_basin_kind=int(layers["basins"][official]),
            identical_terminal=(raw[-1]==official)))
    with np.load(here/"verify_r1/out/BOUND_CONTROLS.npz") as f:
        receiver=f["receiver_flat"]
        native_end=f["historical_terminal"]
    same=0
    for i,j in np.ndindex(receiver.shape):
        current=(y0+i,x0+j)
        a=current
        while y0<=a[0]<y1 and x0<=a[1]<x1:
            r=int(receiver[a[0]-y0,a[1]-x0])
            if r<0: break
            a=divmod(r,W)
        c=current
        while y0<=c[0]<y1 and x0<=c[1]<x1:
            nxt=steepest(*c)
            if nxt is None: break
            c=nxt
        same+=int(a==c)
    sinks=layers["sinks"][y0:y1,x0:x1]
    @lru_cache(maxsize=20000)
    def basin_minimum(y,x):
        # Memoize path compression iteratively below to avoid recursion on long valleys.
        cell=(y,x)
        path=[]
        while cell not in representatives:
            path.append(cell)
            nxt=steepest(*cell)
            if nxt is None:
                representatives[cell]=cell
                break
            cell=nxt
        terminal=representatives[cell]
        for v in path:
            representatives[v]=terminal
        return terminal
    representatives={}
    with np.load(root/b["sources"]["l8"]["path"]) as layer:
        old_receivers=layer["rcv"].reshape(H,W)
        old_water=layer["reservoir"].reshape(H,W)
    seam=read(here/"verify_r1/out/VERIFY.json")["native_seam"]
    crossed={}
    for arc in seam:
        donor=tuple(arc["donor_yx"])
        q=donor
        seen=set()
        while int(old_receivers[q])>=0:
            assert q not in seen
            seen.add(q)
            q=divmod(int(old_receivers[q]),W)
        key=(int(old_water[q]),q)
        crossed.setdefault(key,set()).add(basin_minimum(*donor))
    crosswalk=[]
    for (reservoir,old),new in sorted(crossed.items()):
        official=basin_minimum(*old)
        crosswalk.append(dict(l8_reservoir=reservoir,l8_terminal_yx=old,c2_from_l8_terminal_yx=official,
            c2_from_donors_yx=sorted(new),mapped_sinks_sanctioned=bool(all(layers["sinks"][p] for p in new|{official})),
            unambiguous=(new=={official})))
    for row,port in zip(records,ports["selected"]):
        q=basin_minimum(*port["terminal_yx"])
        row["c2_from_l8_terminal_yx"]=q
        row["same_c2_sink_from_donor_and_old_terminal"]=(tuple(row["raw_c2_trace_yx"][-1])==q)
    r=dict(crosswalk=crosswalk,c2_sources={k:dict(path=p.relative_to(root).as_posix(),sha256=digest(p)) for k,p in P.items()},
           c2_sanctioned_pixels=int(sinks.sum()),provisional_l8_terminals=int(native_end.sum()),
           coincident_terminals=int((sinks&native_end).sum()),same_first_exit_or_terminal=same,cells=receiver.size,
           selected=records,method="Raw strict physical-metric D8 to first patch exit or interior minimum. For both selected donors also trace to the actual minimum anywhere on the sheet. C2 basin codes are classifications, not L8 reservoir IDs.")
    (out/"CROSSWALK.json").write_text(json.dumps(r,indent=2,allow_nan=False)+"\n",encoding="utf8")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("root","out","work"):
        p.add_argument("--"+name,required=True,type=Path)
    a=p.parse_args()
    a.out.mkdir(exist_ok=True)
    try:
        examine(a.root,a.out)
    except Exception:
        import traceback
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
