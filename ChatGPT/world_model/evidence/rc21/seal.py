"""Rebuild the refined routing across the boundary and seal the proposed attempt inputs."""
import argparse
import hashlib
import json
from pathlib import Path
import traceback
import numpy as np
from cearoi_metric_v1 import gc_km
from cearoi_s12_sheet_geom_v3 import sheet_geom


def read(p):
    return json.loads(p.read_text(encoding="utf8"))

def digest(p):
    with p.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()

def pack(p):
    with np.load(p,allow_pickle=False) as f:
        return {k:f[k] for k in f.files}


def seal(root,out):
    d=Path(__file__).resolve().parent
    b=read(d/"bind_r1/out/C2.json")
    ch=read(d/"chart_r2/out/CHART.json")
    ext=read(d/"verify_r3/out/EXTERIOR.json")
    e=pack(d/"verify_r3/out/OUTSIDE.npz")
    assert digest(d/"verify_r3/out/OUTSIDE.npz")==ext["sha256"]
    chart=pack(d/"chart_r2/out/CHART.npz")
    n=pack(d/"bind_r1/out/NATIVE.npz")
    parent=np.load(root/b["sources"]["parent"]["path"],mmap_mode="r")
    sinks=np.load(root/b["sources"]["sinks"]["path"],mmap_mode="r")
    H,W=parent.shape
    geom=sheet_geom("lp",H,W)
    graph=dict(b["graph"])
    y0,y1,x0,x1=b["window"]
    ymin,ymax,xmin,xmax=ext["context_half_open"]
    sy,sx=b["subdivisions"]
    h,w=ch["shape"]
    height,width=ext["context_shape"]
    start_y,start_x=(y0-ymin)*sy,(x0-xmin)*sx
    ys,xs=np.arange(start_y,start_y+h),np.arange(start_x,start_x+w)
    def coordinates(y,x):
        return ymin+(y-sy//2)/sy,xmin+(x-sx//2)/sx
    def inside(y,x):
        return (y>=start_y)&(y<start_y+h)&(x>=start_x)&(x<start_x+w)
    # Recompute directions above from original native elevations in the exterior
    # buffer, solely to choose the C2-guided subdivision diagonal.
    yy,xx=np.mgrid[ymin-2:ymax+2,xmin-2:xmax+2]
    nb=[(i,j) for i in (-1,0,1) for j in (-1,0,1) if i or j]
    lat,lon=geom.latlon(yy,xx)
    rates=np.stack([(parent[yy,xx].astype(float)-parent[yy+i,xx+j])/gc_km(lat,lon,*geom.latlon(yy+i,xx+j)) for i,j in nb])
    sel=np.argmax(rates,axis=0)
    opt=np.array(nb)[sel]
    ids=yy*W+xx
    outside_native=~sinks[yy,xx]&(np.max(rates,axis=0)>0)
    diagonals={}
    def add(p,q,external):
        y,x=divmod(int(p),W);v,u=divmod(int(q),W)
        if q<0 or y==v or x==u: return
        a,c=min(y,v),min(x,u)
        if external and y0-1<=a<y1 and x0-1<=c<x1:return
        direction=(y-v)*(x-u)>0
        if (a,c) in diagonals: assert direction==diagonals[a,c]
        diagonals[a,c]=direction
    for p,q in graph.items(): add(p,q,False)
    for p,q in zip(ids[outside_native],(ids+opt[:,:,0]*W+opt[:,:,1])[outside_native]):
        add(p,q,True)
    lut=np.zeros((ymax-ymin+4,xmax-xmin+4),np.int8)
    for (a,c),v in diagonals.items():
        lut[a-ymin+2,c-xmin+2]=1 if v else -1
    def values(y,x):
        a,k=np.divmod(y-sy//2,sy);c,j=np.divmod(x-sx//2,sx)
        vy,vx=a+ymin,c+xmin
        A=parent[vy,vx].astype(float);B=parent[vy,vx+1].astype(float)
        C=parent[vy+1,vx].astype(float);D=parent[vy+1,vx+1].astype(float)
        rule=lut[a+2,c+2]
        diag=np.where(rule==0,A+D<=B+C,rule>0)
        t=k/sy
        left=A+t*(C-A);right=B+t*(D-B)
        spine=np.where(diag,A+t*(D-A),B+t*(C-B))
        cut=np.where(diag,np.rint(t*sx),sx-np.rint(t*sx))
        return np.where(j==cut,spine,np.where(j<cut,left+(spine-left)*j/np.maximum(cut,1),
                         spine+(right-spine)*(j-cut)/np.maximum(sx-cut,1)))
    # Independently solve sparse exterior neighbors and the complete perimeter ring.
    shell_y,shell_x=np.mgrid[start_y-1:start_y+h+1,start_x-1:start_x+w+1]
    ring=(~inside(shell_y,shell_x))
    test=np.unique(np.r_[e["node"],(shell_y[ring]*width+shell_x[ring])])
    y,x=np.divmod(test,width)
    ry,rx=coordinates(y,x)
    la,lo=geom.latlon(ry,rx)
    z=values(y,x)
    score=np.stack([(z-values(y+i,x+j))/gc_km(la,lo,*geom.latlon(ry+i/sy,rx+j/sx)) for i,j in nb])
    moves=np.array(nb)[score.argmax(axis=0)]
    nxt=test+moves[:,0]*width+moves[:,1]
    nxt[np.max(score,axis=0)<=0]=test[np.max(score,axis=0)<=0]
    np.testing.assert_array_equal(nxt[np.searchsorted(test,e["node"])],e["receiver"])
    np.testing.assert_array_equal(z[np.searchsorted(test,e["node"])],e["height_m"])
    ty,tx=np.divmod(nxt,width)
    enters=inside(ty,tx)
    np.testing.assert_array_equal(test[enters],e["incoming"])
    np.testing.assert_array_equal(nxt[enters],e["incoming_next"])
    # Trace the uncarved input, never terminating at a crop exit. The rest of
    # the temporary index array is unreachable and carries no sanctioned outlets.
    index=np.arange(height*width,dtype=np.int32)
    receiver=index.copy()
    receiver[test]=nxt
    zh=chart["parent_halo_m"]
    rx=coordinates(0,xs[None,:])[1]
    for first in range(0,h,70):
        end=min(h,first+70)
        ry=coordinates(ys[first:end,None],0)[0]
        lat,lon=geom.latlon(ry,rx)
        center=zh[first+1:end+1,1:-1]
        best=np.zeros_like(center)
        origins=ys[first:end,None]*width+xs[None,:]
        targets=origins.copy()
        for i,j in nb:
            dist=gc_km(lat,lon,*geom.latlon(ry+i/sy,rx+j/sx))
            slope=(center-zh[first+1+i:end+1+i,1+j:1+j+w])/dist
            take=slope>best
            targets[take]=origins[take]+i*width+j
            best[take]=slope[take]
        receiver[origins]=targets
    starts=ys[:,None]*width+xs[None,:]
    exits=~inside(*np.divmod(receiver[starts],width))
    np.testing.assert_array_equal(starts[exits],e["outgoing"])
    np.testing.assert_array_equal(receiver[starts[exits]],e["outgoing_next"])
    dest=receiver
    for _ in range(int(index.size).bit_length()):
        nx=dest[dest]
        if np.array_equal(nx,dest):break
        dest=nx
    np.testing.assert_array_equal(dest[starts],e["sink_for_crop"])
    keys=np.unique(dest[starts])
    ky,kx=np.divmod(keys,width)
    assert ((ky%sy==sy//2)&(kx%sx==sx//2)&sinks[ymin+ky//sy,xmin+kx//sx]).all()
    ny,nx=np.divmod(dest[starts[sy//2::sy,sx//2::sx]],width)
    fates=(ymin+ny//sy)*W+xmin+nx//sx
    np.testing.assert_array_equal(fates,e["native_input_fates"])
    conflicts=[]
    byid=dict(zip(n["native_ids"].ravel(),fates.ravel()))
    for row in b["lineage"]:
        assert byid[row["donor"]]==row["c2_terminal"] and row["c2_sanctioned"]
    c2_seam_mismatches=[r["from_id"] for r in b["seam"] if byid[r["from_id"]]!=n["terminal"].flat[np.flatnonzero(n["native_ids"]==r["from_id"])[0]]]
    for p,tgt,actual,can in zip(n["native_ids"].flat,n["terminal"].flat,fates.flat,e["can_change_centers"].flat):
        if tgt!=actual:
            conflicts.append(dict(origin_yx=divmod(int(p),W),native_terminal_yx=divmod(int(tgt),W),
                refined_terminal_yx=divmod(int(actual),W),route_can_touch_editable=bool(can)))
    assert sum(not r["route_can_touch_editable"] for r in conflicts)==len(ext["fixed_only_mismatches"])
    tests=read(d/"prepare_r1/out/TRANSPORT.json")
    recovery=read(d/"prepare_r3/out/RECOVERY.json")
    assert tests["real_input_null_exact"]==3422250 and recovery["built"]==["LP-E024"]
    assert recovery["hashes"]==tests["cases"]["257"][0]["hashes"]
    fq=d.parent/"fq21"
    former=read(fq/"APPROVAL_SCOPE.json")["real_join"]
    files=[d/"pilot_input.py",d/"bind_r1/out/C2.json",d/"bind_r1/out/NATIVE.npz",d/"chart_r2/out/CHART.json",
        d/"chart_r2/out/CHART.npz",d/"verify_r1/out/VERIFY.json",d/"verify_r3/out/EXTERIOR.json",d/"verify_r3/out/OUTSIDE.npz",
        d/"prepare_r1/out/TRANSPORT.json",d/"prepare_r3/out/RECOVERY.json",fq/"measure_r1/out/MEASURES.json",
        root/"ChatGPT/world_model/collision_front.py",root/"v3_new_world/modeling/scripts/l3_plains_stage_v153.py"]
    report=dict(decision="D-57",status="AWAITING_AUTHOR_APPROVAL",attempt_release=False,attempt_started=False,
        approved_authority="C2 elevations and sanctioned sinks. L8 identities are lineage.",
        pilot=former,precision="Absolute float64 control, checkpoint, final terrain and independent raw drainage. Apply the float32 producers' metre deltas to the float64 reference.",
        inputs={p.relative_to(root).as_posix():digest(p) for p in files},native_groups=b["groups"],resolved_lineage_donors=len(b["lineage"]),
        actual_c2_native_seam_donors=len(b["seam"]),c2_seam_input_mismatches=c2_seam_mismatches,
        verified=dict(chart_cells=int(starts.size),all_to_sanctioned=True,sanctioned_destinations=len(keys),
            native_c2_unsanctioned=0,unbound_exits=0,checked_exterior_nodes=len(e["node"]),incoming=len(e["incoming"]),outgoing=len(e["outgoing"]),
            fixed_chart_cells=int(chart["fixed"].sum()),protected_chart_cells=int(chart["protected"].sum()),
            native_centers_matching=int((fates==n["terminal"]).sum()),native_centers_total=n["terminal"].size),
        scale_differences=conflicts,immutable_differences=ext["fixed_only_mismatches"],
        requested_ruling="Approve one diagnostic attempt using the frozen D02 prototype and the verified fine C2 baseline for refinement-sensitive control fates, with all named seam donor destinations and all fixed heights preserved. Two off-seam perimeter origins cannot reproduce their coarse fates within the fixed pilot. If exact native fate at every center is required, hold this footprint.",
        d02_gaps=["Zero qualified structural front cores. Complete mapped front/back/foreland polygons and dated water, road/works and other exclusion support are missing.",
            "Three screening landscapes out of eight preferred leads, short of the normal 7 to 15 qualified examples and 10000 square kilometres of eligible area.",
            "Prototype remains wide and shallow on matched sections. The measurements do not set new conditioning targets."],
        candidate_checks=["Independent all-cell strict physical D8 to authorized C2 sinks, including exterior continuation and re-entry. Zero new sinks or unbound exits.",
            "All 62 historical donor C2 destinations, both witnesses and the revised native C2 seam donor destinations retained at the agreed scale. Compare refinements against the saved fine C2 chart.",
            "Preserve the 481008 fixed chart heights byte-exact, produce both class reports, check D09 gates and D02 width/incision on complete support; save the single review sheet.",
            "Refuse before starting if release, source or chart identities, precision, available memory/storage, or the real runner preflight differ. Retain and charge a started failure. No automatic retry."],
        diagnostic_only=True,scientific_acceptance=False)
    (out/"REQUEST.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf8")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("root","work","out"):p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args();a.out.mkdir(exist_ok=True)
    try:seal(a.root,a.out)
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
