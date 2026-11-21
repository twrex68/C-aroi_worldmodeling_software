"""Route the full 50 m input through exterior C2 hillslopes until physical sink pixels."""
import argparse
import hashlib
import json
from pathlib import Path
import traceback
import numpy as np
from scipy.ndimage import maximum_filter
from cearoi_metric_v1 import gc_km
from cearoi_s12_sheet_geom_v3 import sheet_geom


def summary(root,out):
    d=Path(__file__).resolve().parent
    read=lambda p:json.loads(p.read_text(encoding="utf8"))
    b=read(d/"bind_r1/out/C2.json")
    y0,y1,x0,x1=b["window"]
    sy,sx=b["subdivisions"]
    src=b["sources"]
    z=np.load(root/src["parent"]["path"],mmap_mode="r")
    sanctioned=np.load(root/src["sinks"]["path"],mmap_mode="r")
    H,W=z.shape
    geo=sheet_geom("lp",H,W)
    graph=dict(b["graph"])
    Y,X=np.divmod(list(graph),W)
    ymin,ymax=int(Y.min())-9,int(Y.max())+10
    xmin,xmax=int(X.min())-9,int(X.max())+10
    shape=((ymax-ymin)*sy,(xmax-xmin)*sx)
    sl=np.s_[(y0-ymin)*sy:(y1-ymin)*sy,(x0-xmin)*sx:(x1-xmin)*sx]
    # For native quads already used by the input chart, preserve the pinned
    # diagonal. Outside it pick the native receiver diagonal, then the lower mean.
    syms={}
    def assign(p,q):
        y,x=divmod(p,W); v,u=divmod(q,W)
        if q>=0 and v!=y and u!=x:
            key=(min(v,y),min(u,x))
            value=(u-x)*(v-y)>0
            assert key not in syms or syms[key]==value
            syms[key]=value
    for p,q in graph.items():
        assign(p,q)
    yy,xx=np.mgrid[ymin-2:ymax+2,xmin-2:xmax+2]
    lat,lon=geo.latlon(yy,xx)
    best=np.zeros(yy.shape,float)
    rec=np.full(yy.shape,-1)
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if not (dy or dx): continue
            la,lo=geo.latlon(yy+dy,xx+dx)
            grade=(z[yy,xx].astype(float)-z[yy+dy,xx+dx])/gc_km(lat,lon,la,lo)
            take=(grade>best)&~sanctioned[yy,xx]
            rec[take]=((yy+dy)*W+xx+dx)[take]
            best[take]=grade[take]
    for p,q in zip((yy*W+xx).flat,rec.flat):
        if q<0:continue
        y,x=divmod(int(p),W);v,u=divmod(int(q),W)
        if y0-1<=min(y,v)<y1 and x0-1<=min(x,u)<x1:continue
        assign(int(p),int(q))
    f=np.empty(shape,np.float64)
    for y in range(ymin-1,ymax):
        for x in range(xmin-1,xmax):
            row=(y-ymin)*sy+sy//2; col=(x-xmin)*sx+sx//2
            yb,ye=max(0,row),min(shape[0],row+sy)
            xb,xe=max(0,col),min(shape[1],col+sx)
            if yb>=ye or xb>=xe:continue
            a,b0,c,e=z[y:y+2,x:x+2].astype(float).ravel()
            forward=syms.get((y,x),a+e<=b0+c)
            t=(np.arange(yb,ye)[:,None]-row)/sy; k=(np.arange(xb,xe)[None,:]-col)
            pos=np.rint(t*sx).astype(int); cut=pos if forward else sx-pos
            spine=a+t*(e-a) if forward else b0+t*(c-b0)
            west=a+t*(c-a);east=b0+t*(e-b0)
            left=west+(spine-west)*k/np.maximum(cut,1)
            right=spine+(east-spine)*(k-cut)/np.maximum(sx-cut,1)
            f[yb:ye,xb:xe]=np.where(k==cut,spine,np.where(k<cut,left,right))
    with np.load(d/"chart_r2/out/CHART.npz") as pack:
        fixed=pack["fixed"]
        zh=pack["parent_halo_m"]
    # The chart and the halo used by the earlier checks must be byte-identical.
    py,px=sl[0].start,sl[1].start
    h,w=fixed.shape
    assert np.array_equal(zh,f[py-1:py+h+1,px-1:px+w+1])
    del zh
    index=np.arange(f.size,dtype=np.int32).reshape(shape)
    r=index.copy()
    x=xmin+(np.arange(1,shape[1]-1)[None,:]-sx//2)/sx
    for start in range(1,shape[0]-1,72):
        end=min(start+72,shape[0]-1)
        y=ymin+(np.arange(start,end)[:,None]-sy//2)/sy
        lat,lon=geo.latlon(y,x)
        g=np.zeros((end-start,shape[1]-2))
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if not (dy or dx):continue
                la,lo=geo.latlon(y+dy/sy,x+dx/sx)
                grad=(f[start:end,1:-1]-f[start+dy:end+dy,1+dx:shape[1]-1+dx])/gc_km(lat,lon,la,lo)
                update=grad>g
                r[start:end,1:-1][update]=index[start+dy:end+dy,1+dx:shape[1]-1+dx][update]
                g[update]=grad[update]
    in_crop=np.zeros(shape,bool); in_crop[sl]=True
    editable=np.zeros(shape,bool); editable[sl]=~fixed
    can_change=maximum_filter(editable,size=3,mode="constant").ravel()
    # Compress raw paths, remembering whether a future change on editable ground
    # could affect any step, including at an adjacent receiver choice.
    dest=r.ravel().copy()
    mutable=can_change.copy()
    for _ in range(int(f.size).bit_length()):
        mutable|=mutable[dest]
        q=dest[dest]
        if np.array_equal(q,dest):break
        dest=q
    traced=dest[index[sl]]
    cells,count=np.unique(traced,return_counts=True)
    ty,tx=np.divmod(cells,shape[1])
    assert ((ty>0)&(tx>0)&(ty<shape[0]-1)&(tx<shape[1]-1)).all(),"Extend exterior envelope"
    assert ((ty%sy==sy//2)&(tx%sx==sx//2)).all(),"Unregistered refined sink"
    native_terms=(ymin+ty//sy)*W+xmin+tx//sx
    assert sanctioned.flat[native_terms].all(),"Unsanctioned C2 terminal"
    def terminal_global(p):
        y,x=divmod(int(p),shape[1])
        return (ymin+y//sy)*W+xmin+x//sx
    with np.load(d/"bind_r1/out/NATIVE.npz") as fd:
        ids=fd["native_ids"]; expected=fd["terminal"]
    centers=index[sl][sy//2::sy,sx//2::sx]
    actual=np.array([terminal_global(p) for p in dest[centers].flat]).reshape(ids.shape)
    mismatch=actual!=expected
    locked=mismatch&~mutable[centers]
    donors=[]
    for row in b["lineage"]:
        y,x=divmod(row["donor"],W)
        a=int(actual[y-y0,x-x0]);e=row["c2_terminal"]
        donors.append(dict(donor=row["donor"],l8_port=row["l8_port"],expected=e,at_input=a,
            agrees=a==e,can_change=bool(mutable[centers[y-y0,x-x0]])))
    # Save exterior continuations including leave/re-entry cycles across scales
    # as explicit 50 m neighbors. No scale switch at the crop boundary.
    outgoing=index[sl][~in_crop.flat[r[sl]]]
    incoming=np.flatnonzero((~in_crop.ravel())&in_crop.flat[r.ravel()])
    visited=set()
    for a in outgoing:
        q=int(r.flat[a])
        while q not in visited and not in_crop.flat[q]:
            visited.add(q)
            nxt=int(r.flat[q])
            if nxt==q:break
            q=nxt
    nodes=np.array(sorted(visited),dtype=np.int32)
    step=r.flat[nodes]
    assert np.all((nodes==step)|(f.flat[nodes]>f.flat[step]))
    path=out/"OUTSIDE.npz"
    np.savez_compressed(path,node=nodes,receiver=step,height_m=f.flat[nodes],receiver_height_m=f.flat[step],
        outgoing=outgoing,outgoing_next=r.flat[outgoing],incoming=incoming,incoming_next=r.flat[incoming],
        native_origin=[ymin,xmin],full_shape=shape,subdivisions=[sy,sx],
        sink_for_crop=traced.astype(np.int32),native_input_fates=actual,can_change_centers=mutable[centers])
    fixed_misses=[dict(start=divmod(int(p),W),required=divmod(int(e),W),input=divmod(int(t),W))
        for p,e,t in zip(ids[locked],expected[locked],actual[locked])]
    results=dict(context_half_open=[ymin,ymax,xmin,xmax],context_shape=shape,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        input_chart_cells=int(h*w),crop_to_sanctioned=sum(map(int,count)),sanctioned_sinks_reached=len(cells),
        open_exits=0,additional_sinks=0,outgoing_arcs=len(outgoing),incoming_arcs=len(incoming),
        outside_nodes=len(nodes),exterior_steps_reentering=int(np.count_nonzero(in_crop.flat[step])),
        native_centers_match=int((~mismatch).sum()),native_centers_total=ids.size,
        fixed_only_mismatches=fixed_misses,donors=donors,
        sinks=[dict(native_yx=divmod(int(p),W),crop_cells=int(n)) for p,n in zip(native_terms,count)])
    (out/"EXTERIOR.json").write_text(json.dumps(results,indent=2)+"\n",encoding="utf8")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for key in ("root","out","work"):
        p.add_argument("--"+key,required=True,type=Path)
    a=p.parse_args()
    a.out.mkdir(exist_ok=True)
    try: summary(a.root,a.out)
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
