"""Independent primary-source and projected chart readback for D-57."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import traceback

import numpy as np
from cearoi_metric_v1 import RADIUS_KM, gc_km
from cearoi_s12_sheet_geom_v3 import sheet_geom


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def unpack(path):
    with np.load(path,allow_pickle=False) as f:
        return {k:f[k] for k in f.files}

def check(root,out):
    d=Path(__file__).resolve().parent
    ev=d.parent
    b=read(d/"bind_r1/out/C2.json")
    ch=read(d/"chart_r2/out/CHART.json")
    assert sha(d/"bind_r1/out/C2.json")==ch["native_binding_sha256"]
    assert sha(d/"bind_r1/out/NATIVE.npz")==b["native_sha256"]
    assert sha(d/"chart_r2/out/CHART.npz")==ch["chart_sha256"]
    n=unpack(d/"bind_r1/out/NATIVE.npz")
    f=unpack(d/"chart_r2/out/CHART.npz")
    sources=b["sources"]
    for k,item in sources.items():
        assert sha(root/item["path"])==item["sha256"], k
    z=np.load(root/sources["parent"]["path"],mmap_mode="r")
    sink=np.load(root/sources["sinks"]["path"],mmap_mode="r")
    y0,y1,x0,x1=b["window"]
    sy,sx=ch["subdivisions"]
    H,W=z.shape
    geo=sheet_geom("lp",H,W)
    with np.load(root/sources["blocks"]["path"]) as fd:
        blocks=fd["instance"]
    with np.load(root/sources["l8"]["path"]) as fd:
        l8=fd["rcv"].reshape(H,W)
        reservoirs=fd["reservoir"].reshape(H,W)
    g=dict(b["graph"])
    yy,xx=np.mgrid[y0:y1,x0:x1]
    pids=yy*W+xx
    def inside(p):
        return (y0<=p//W)&(p//W<y1)&(x0<=p%W)&(p%W<x1)
    def owner(ids):
        return blocks[(ids//W)//96,(ids%W)//96]
    def xyz(y,x):
        lat,lon=map(np.deg2rad,geo.latlon(y,x))
        return np.stack((np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)),axis=-1)
    def deltas():
        return [(y,x) for y in (-1,0,1) for x in (-1,0,1) if (y,x)!=(0,0)]
    # Use unit vectors and chord lengths independently of the binding worker's haversine.
    border_y,border_x=np.mgrid[y0-1:y1+1,x0-1:x1+1]
    audit_ids=np.unique(np.r_[list(g), (border_y*W+border_x).ravel()])
    gy,gx=np.divmod(audit_ids,W)
    center=xyz(gy,gx)
    scores=[]; neighbors=[]
    for dy,dx in deltas():
        distance=2*RADIUS_KM*np.arcsin(np.linalg.norm(xyz(gy+dy,gx+dx)-center,axis=1)/2.)
        scores.append((z[gy,gx].astype(float)-z[gy+dy,gx+dx])/distance)
        neighbors.append(audit_ids+dy*W+dx)
    grades=np.array(scores)
    best=np.argmax(grades,axis=0)
    nxt=np.array(neighbors)[best,np.arange(len(gy))]
    nxt[(grades.max(axis=0)<=0)|sink[gy,gx]]=-1
    independently=dict(zip(map(int,audit_ids),map(int,nxt)))
    assert all(independently[p]==q for p,q in g.items())
    I=inside(audit_ids)
    J=inside(nxt)&(nxt>=0)
    expected={}
    for key,take in (("enter",~I&J),("leave",I&~J&(nxt>=0)),("seam",I&J&(owner(audit_ids)!=owner(nxt.clip(0))))):
        # Incoming enumeration considers the exterior ring; farther cells cannot jump a D8 edge.
        expected[key]=set(zip(map(int,audit_ids[take]),map(int,nxt[take])))
        assert expected[key]=={(r["from_id"],r["to_id"]) for r in b[key]}
        assert all(z.flat[p]>z.flat[q] for p,q in expected[key])
    def trace(p):
        chain=[int(p)]
        while independently[chain[-1]]>=0:
            chain.append(independently[chain[-1]])
            assert z.flat[chain[-1]]<z.flat[chain[-2]]
        assert sink.flat[chain[-1]]
        return chain
    native_end=np.array([trace(p)[-1] for p in pids.flat]).reshape(yy.shape)
    np.testing.assert_array_equal(n["terminal"],native_end)
    np.testing.assert_array_equal(n["receiver"],np.array([independently[p] for p in pids.flat]).reshape(yy.shape))
    np.testing.assert_array_equal(n["parent_m"],z[yy,xx])
    oldnext=l8[yy,xx]
    historical=set(zip(pids[inside(oldnext)&(owner(pids)!=owner(oldnext.clip(0)))].tolist(),
                       oldnext[inside(oldnext)&(owner(pids)!=owner(oldnext.clip(0)))].tolist()))
    assert historical=={(r["donor"],r["l8_receiver"]) for r in b["lineage"]}
    for row in b["lineage"]:
        p=row["donor"]
        seq=trace(p)
        assert sha_bytes(seq)==row["route_sha256"] and seq[-1]==row["c2_terminal"] and row["c2_sanctioned"]
        while l8.flat[p]>=0:
            p=int(l8.flat[p])
        assert p==row["l8_terminal"] and reservoirs.flat[p]==row["l8_reservoir"]
    for group in b["groups"]:
        key=group["l8_terminal_yx"]
        actual=Counter(r["c2_terminal"] for r in b["lineage"] if r["l8_terminal"]==key[0]*W+key[1])
        assert actual=={s["c2_sink_yx"][0]*W+s["c2_sink_yx"][1]:s["donors"] for s in group["assignments"]}
    # Source protection, native collar and discrete point restrictions from original data.
    with np.load(root/sources["partition"]["path"]) as fd:
        cls=fd["cls"][yy,xx]; lake=fd["lake_id"][yy,xx]
    with np.load(root/sources["uplift"]["path"]) as fd:
        field=fd["protect"][yy,xx]
    with np.load(root/sources["v13_aux"]["path"]) as fd:
        bits=fd["protect"][yy,xx]
    wet=np.isin(cls,[0,1,2])|(lake>0)
    seal=((bits&1)!=0)&~wet&(cls!=3)
    protected=~np.isin(cls,[6,8,12])|wet|seal|field
    collar=(yy==y0)|(yy==y1-1)|(xx==x0)|(xx==x1-1)
    points=set(pids[sink[yy,xx]])
    for p,q in expected["seam"]:
        points.update((p,q))
    for r in b["witnesses"]:
        seq=trace(r["c2_trace"][0])
        assert seq==r["c2_trace"] and tuple(r["c2_end_yx"])==divmod(seq[-1],W)
        points.update(seq[:2])
    for k,arr in (("protected",protected),("collar",collar),("stage_points",np.isin(pids,list(points))),("sanctioned",sink[yy,xx]),("owner",owner(pids))):
        np.testing.assert_array_equal(n[k],arr)
    shape=tuple(ch["shape"])
    heights=f["parent_halo_m"]
    base=heights[1:-1,1:-1]
    assert heights.shape==(shape[0]+2,shape[1]+2) and heights.dtype==np.float64
    np.testing.assert_array_equal(base[sy//2::sy,sx//2::sx],z[yy,xx])
    chart_fixed=f["fixed"]
    # Independently reconstruct every value including the exterior halo by interpolating
    # first on the vertical edges, then across the two halves of the native rectangle.
    max_error=0.
    diagonal={}
    for p,q in g.items():
        py,px=divmod(p,W); ty,tx=divmod(q,W)
        if q>=0 and px!=tx and py!=ty:
            diagonal[min(py,ty),min(px,tx)]=(px-tx)*(py-ty)>0
    for ny in range(y0-1,y1):
        for nx in range(x0-1,x1):
            yidx=(ny-y0)*sy+sy//2+1; xidx=(nx-x0)*sx+sx//2+1
            h0,h1=max(yidx,0),min(yidx+sy,len(heights))
            w0,w1=max(xidx,0),min(xidx+sx,heights.shape[1])
            if h0>=h1 or w0>=w1: continue
            a,b0,c,e=z[ny:ny+2,nx:nx+2].astype(float).ravel()
            forward=diagonal.get((ny,nx),a+e<=b0+c)
            t=(np.arange(h0,h1)-yidx)/sy
            span=np.arange(w0,w1)-xidx
            for idx,tv in enumerate(t):
                linecol=round(tv*sx) if forward else sx-round(tv*sx)
                knots=[0,sx]; levels=[(1-tv)*a+tv*c,(1-tv)*b0+tv*e]
                if 0<linecol<sx:
                    knots.insert(1,linecol)
                    levels.insert(1,(1-tv)*a+tv*e if forward else (1-tv)*b0+tv*c)
                row=np.interp(span,knots,levels)
                max_error=max(max_error,float(np.abs(row-heights[h0+idx,w0:w1]).max()))
    assert max_error<1e-9
    ys=np.arange(shape[0]); xs=np.arange(shape[1])
    rows=ys[:,None]//sy; cols=xs[None,:]//sx
    on_center=(ys[:,None]%sy==sy//2)&(xs[None,:]%sx==sx//2)
    np.testing.assert_array_equal(f["owner"],n["owner"][rows,cols])
    np.testing.assert_array_equal(f["protected"],protected[rows,cols])
    np.testing.assert_array_equal(f["sanctioned"],on_center&n["sanctioned"][rows,cols])
    np.testing.assert_array_equal(chart_fixed,(protected|collar)[rows,cols]|(on_center&np.isin(pids,list(points))[rows,cols]))
    np.testing.assert_array_equal(n["fixed"],chart_fixed[sy//2::sy,sx//2::sx])
    # Rebuild all raster paths, including entry from/exits to uncut external C2 paths.
    routes={}
    arrivals=set()
    for p,q in g.items():
        if q<0: continue
        start=np.array(divmod(p,W))-np.array([y0,x0])
        end=np.array(divmod(q,W))-np.array([y0,x0])
        start=start*[sy,sx]+[sy//2,sx//2]
        end=end*[sy,sx]+[sy//2,sx//2]
        steps=max(abs(end-start))
        line=np.rint(np.linspace(start,end,steps+1)).astype(int)
        for (y,x),(ty,tx) in zip(line,line[1:]):
            source_inside=0<=y<shape[0] and 0<=x<shape[1]
            target_inside=0<=ty<shape[0] and 0<=tx<shape[1]
            if source_inside or target_inside:
                assert heights[y+1,x+1]>heights[ty+1,tx+1]
                if source_inside: routes[int(y*shape[1]+x)]=int((ty+1)*heights.shape[1]+tx+1)
                else: arrivals.add((int((y+1)*heights.shape[1]+x+1),int(ty*shape[1]+tx)))
    assert routes==dict(zip(f["route_starts"].tolist(),f["route_next_halo"].tolist()))
    old=read(ev/"fq21/verify_r2/out/REQUEST.json")
    checked=0
    for r in old["immutable_start_to_assigned_exit_conflicts"]:
        a=r["start_yx"]; p=a[0]*W+a[1]
        # A historical exterior entry may now drain elsewhere without entering.
        if p in g:
            trace(p)
        checked+=1
    summary=dict(passed=True,lineage_routes=len(historical),native_cells_checked=pids.size,
        native_graph_nodes=len(g),exterior_nodes=sum(not inside(p) for p in g),
        historical_fixed_conflicts_retired=checked,active_nondescending_edges=0,native_unsanctioned_terminals=0,
        chart_cells_checked=base.size,chart_halo_samples_checked=heights.size,
        independent_height_max_error_m=max_error,chart_control_steps=len(routes),entering_steps=len(arrivals),
        float32_flat_steps=ch["float32_flat_steps"],proof="Native D8 by physical steepest descent, every designated fine control segment has strict descent. Final terrain D8 is a post-construction test.")
    (out/"VERIFY.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf8")


def sha_bytes(seq):
    return hashlib.sha256(np.asarray(seq,dtype="<i8").tobytes()).hexdigest()


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("root","work","out"):
        p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(exist_ok=True)
    try:
        check(a.root,a.out)
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
