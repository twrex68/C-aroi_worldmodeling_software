"""Read the actual attempt 24 unintended minima and their native routing context."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from cearoi_metric_v1 import gc_km
from cearoi_s12_sheet_geom_v3 import sheet_geom

D = Path(__file__).resolve().parent
JP = D.parent / "jp21"
RC = D.parent / "rc21"


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def write(path, record):
    path.write_text(json.dumps(record,indent=2,allow_nan=False)+"\n",encoding="utf8")


def diagnose(out):
    binding=read(RC/"bind_r1/out/C2.json")
    proof=read(JP/"verify_r1/out/VERIFY.json")
    height_path=JP/"candidate_r1/out/FRONT.npy"
    chart_path=RC/"chart_r2/out/CHART.npz"
    assert sha(height_path)==proof["front"]["file_sha256"]
    assert sha(chart_path)==read(RC/"chart_r2/out/CHART.json")["chart_sha256"]
    saved=np.load(height_path,mmap_mode="r")
    h,w=saved.shape
    with np.load(chart_path) as f:
        base=f["parent_halo_m"]
        fixed=f["fixed"][:,:w]
    ext=read(RC/"verify_r3/out/EXTERIOR.json")
    y0,_,x0,_=binding["window"]
    sy,sx=binding["subdivisions"]
    ey,_,ex,_=ext["context_half_open"]
    g=sheet_geom("lp",*binding["shape"])
    rows=[]
    for term in proof["front_routing"]["terminals"]:
        if term["sanctioned"] or not term["raw_terminal"] or term["exterior_unbound"]:
            continue
        iy,ix=term["context_yx"]
        y,x=iy-(y0-ey)*sy,ix-(x0-ex)*sx
        assert 0<=y<h and 0<=x<w-1
        old=base[y+1,x+1]
        new=saved[y,x]
        lat,lon=g.latlon(y0+(y-sy//2)/sy,x0+(x-sx//2)/sx)
        before=[]
        after=[]
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if not (dy or dx): continue
                ny,nx=y+dy,x+dx
                prev=base[ny+1,nx+1]
                now=saved[ny,nx] if 0<=ny<h and 0<=nx<w else prev
                length=gc_km(lat,lon,*g.latlon(y0+(ny-sy//2)/sy,x0+(nx-sx//2)/sx))*1000.
                before.append(((old-prev)/length,ny,nx,float(prev),float(now)))
                after.append(float(new-now))
        rate,ny,nx,prev,now=max(before,key=lambda a:a[0])
        assert rate>0 and max(after)<=0
        rows.append(dict(chart_yx=[y,x],upstream_cells=term["chart_cells"],fixed=bool(fixed[y,x]),
                         original_receiver_yx=[ny,nx],original_drop_m=float(old-prev),candidate_drop_m=float(new-now),
                         sink_rise_m=float(new-old),receiver_rise_m=float(now-prev)))
    assert len(rows)==220 and sum(v["upstream_cells"] for v in rows)==495320
    rows.sort(key=lambda v:(-v["upstream_cells"],v["chart_yx"]))
    write(out/"DIAGNOSIS.json",dict(sinks=len(rows),fixed_sinks=sum(r["fixed"] for r in rows),
        editable_sinks=sum(not r["fixed"] for r in rows),all_original_receivers_lost_strict_drop=True,
        contributing_cells=495320,largest=rows[0],minima=rows,
        inputs={str(p.relative_to(D.parents[3])):sha(p) for p in [chart_path,height_path,JP/"verify_r1/out/VERIFY.json"]}))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("root","work","out"): p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(exist_ok=True)
    diagnose(a.out)
