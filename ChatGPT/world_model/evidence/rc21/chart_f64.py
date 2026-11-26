"""Prepare pilot input controls on the D-56 chart, without running either carver."""
import argparse
import hashlib
import json
from pathlib import Path
import traceback

import numpy as np


def read(p):
    return json.loads(p.read_text(encoding="utf8"))


def digest(p):
    with p.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def prepare(root,out):
    d=Path(__file__).resolve().parent
    binding=d/"bind_r1/out/C2.json"
    b=read(binding)
    native=d/"bind_r1/out/NATIVE.npz"
    assert digest(native)==b["native_sha256"]
    src=b["sources"]["parent"]
    assert digest(root/src["path"])==src["sha256"]
    z=np.load(root/src["path"],mmap_mode="r")
    with np.load(native) as f:
        data={k:f[k] for k in f.files}
    y0,y1,x0,x1=b["window"]
    sy,sx=b["subdivisions"]
    h,w=data["owner"].shape
    shape=(h*sy,w*sx)
    assert (sy,sx)==(45,39) and z.dtype==np.float32
    graph=dict(b["graph"])
    W=z.shape[1]
    # Choose the diagonal that carries the native receiver when one is present.
    # For other quads use the lower diagonal by mean vertex elevation.
    diag={}
    for p,q in graph.items():
        if q<0:
            continue
        y,x=divmod(p,W)
        v,u=divmod(q,W)
        if x!=u and y!=v:
            key=(min(y,v),min(x,u))
            forward=(v-y)*(u-x)>0
            if key in diag and diag[key]!=forward:
                raise ValueError("Crossed incompatible native receiver diagonals")
            diag[key]=forward
    def sample(iy,ix):
        # (0,0) in this integer chart is the native center at (y0,x0).
        by,ky=np.divmod(iy,sy)
        bx,kx=np.divmod(ix,sx)
        ny,nx=by+y0,bx+x0
        a=z[ny,nx].astype(float)
        c=z[ny+1,nx].astype(float)
        b0=z[ny,nx+1].astype(float)
        e=z[ny+1,nx+1].astype(float)
        forward=(a+e<=b0+c)
        by_min,by_max=int(ny.min()),int(ny.max())
        bx_min,bx_max=int(nx.min()),int(nx.max())
        decisions=np.zeros((by_max-by_min+1,bx_max-bx_min+1),np.int8)
        for (v,u),direction in diag.items():
            if by_min<=v<=by_max and bx_min<=u<=bx_max:
                decisions[v-by_min,u-bx_min]=1 if direction else -1
        override=decisions[ny-by_min,nx-bx_min]
        forward=np.where(override==0,forward,override==1)
        t=ky/sy
        # Place the diagonal on nearest 50 m sample centers (at most half a
        # column from the straight vector). Interpolate heights on that line
        # and the two side edges, then across the two sides of each row.
        col=np.rint(t*sx).astype(int)
        cut=np.where(forward,col,sx-col)
        spine=np.where(forward,a+t*(e-a),b0+t*(c-b0))
        west=a+t*(c-a)
        east=b0+t*(e-b0)
        left=west+(spine-west)*kx/np.maximum(cut,1)
        right=spine+(east-spine)*(kx-cut)/np.maximum(sx-cut,1)
        return np.where(kx==cut,spine,np.where(kx<cut,left,right)).astype(np.float64)
    # Keep a sample of exterior context for evaluation of the fixed collar.
    ys=np.arange(shape[0])-sy//2
    xs=np.arange(shape[1])-sx//2
    assert ys[0]==-(sy//2) and xs[0]==-(sx//2)
    chart=np.empty((shape[0]+2,shape[1]+2),np.float64)
    xs_halo=np.arange(xs[0]-1,xs[-1]+2)[None,:]
    for i in range(0,len(chart),100):
        rows=np.arange(i,min(i+100,len(chart)))[:,None]+ys[0]-1
        chart[i:i+len(rows)]=sample(rows,xs_halo)
    base=chart[1:-1,1:-1]
    np.testing.assert_array_equal(base[sy//2::sy,sx//2::sx],data["parent_m"])
    def repeat(mask):
        return np.repeat(np.repeat(mask,sy,axis=0),sx,axis=1)
    protected=repeat(data["protected"])
    collar=repeat(data["collar"])
    fixed=protected|collar
    fixed[sy//2::sy,sx//2::sx]|=data["stage_points"]
    sinks=np.zeros(shape,bool)
    sinks[sy//2::sy,sx//2::sx]=data["sanctioned"]
    assert np.all(fixed[sinks])
    # Encode dense route stations separately from cell-area restrictions. In
    # particular a single native sink has exactly one high-resolution sink.
    route={}
    outarcs=0
    native_edges=0
    minimum=float("inf")
    rounded_edges=[]
    flat32_total=0
    for p,q in graph.items():
        if q<0:
            continue
        y,x=divmod(p,W)
        v,u=divmod(q,W)
        iy=(y-y0)*sy
        ix=(x-x0)*sx
        dy,dx=(v-y)*sy,(u-x)*sx
        n=max(abs(dy),abs(dx))
        k=np.arange(n+1)
        yy=iy+np.rint(k*dy/n).astype(int)
        xx=ix+np.rint(k*dx/n).astype(int)
        yy-=ys[0]
        xx-=xs[0]
        within=(yy>=0)&(yy<shape[0])&(xx>=0)&(xx<shape[1])
        if not within.any():
            continue
        native_edges+=1
        has=within[:-1]|within[1:]
        i=np.flatnonzero(has)
        drop=chart[yy[i]+1,xx[i]+1].astype(float)-chart[yy[i+1]+1,xx[i+1]+1].astype(float)
        assert (drop>0).all(), (p,q,float(drop.min()))
        source32=chart[yy[i]+1,xx[i]+1].astype(np.float32)
        target32=chart[yy[i+1]+1,xx[i+1]+1].astype(np.float32)
        flat32=int(np.count_nonzero(source32==target32))
        if flat32:
            flat32_total+=flat32
            rounded_edges.append(dict(p=p,q=q,plateau_steps=flat32,from_m=float(z.flat[p]),to_m=float(z.flat[q])))
        minimum=min(minimum,float(drop.min()))
        for j in i:
            if not within[j]:
                continue
            a=int(yy[j]*shape[1]+xx[j])
            # Exterior first steps are encoded by their haloed array index.
            dst=int((yy[j+1]+1)*(shape[1]+2)+xx[j+1]+1)
            if a in route and route[a]!=dst:
                raise ValueError("Conflicting subcell controls")
            route[a]=dst
            outarcs+=int(not within[j+1])
    start=np.array(sorted(route),dtype=np.int32)
    next_halo=np.array([route[c] for c in start],dtype=np.int32)
    path=out/"CHART.npz"
    np.savez_compressed(path,parent_halo_m=chart,owner=repeat(data["owner"]).astype(np.uint8),
        protected=protected,fixed=fixed,sanctioned=sinks,route_starts=start,route_next_halo=next_halo)
    report=dict(native_binding_sha256=digest(binding),chart_sha256=digest(path),shape=list(shape),
        subdivisions=[sy,sx],native_window=b["window"],native_centers_exact=int(data["parent_m"].size),
        interpolation="C2 center-to-center rows with a digital diagonal along the bound D8 edge, remaining rows blended between the native side edges and diagonal; lower-mean diagonal fallback. C2-only reference input.",
        protected_cells=int(protected.sum()),fixed_cells=int(fixed.sum()),editable_cells=int((~fixed).sum()),
        sink_points=int(sinks.sum()),native_edges_on_chart=native_edges,unique_chart_route_steps=len(route),
        exterior_route_steps=outarcs,min_route_drop_m=minimum,
        full_area_controls=["structural and C2 protection","one native perimeter collar"],
        point_controls=["sanctioned sinks","C2 cross-district ports","two D-55 donor locations and their C2 first receivers"],
        chart_index_rule="Row/col zero is the first subcell inside the footprint. Source arrays and routes use row-major indices. Route receivers index the (H+2,W+2) elevation array with a one-sample exterior halo.",
        float32_flat_steps=flat32_total,rounded_native_arcs=rounded_edges,
        retained_height_dtype=str(chart.dtype),attempt_started=False)
    (out/"CHART.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for key in ("root","out","work"):
        parser.add_argument("--"+key,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True)
    try:
        prepare(args.root,args.out)
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
