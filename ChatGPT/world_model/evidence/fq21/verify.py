"""Independent reference profile readback and complete native interface preflight."""
import argparse
import hashlib
import json
from pathlib import Path
import traceback

import numpy as np
import rasterio

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def write(path, record):
    path.write_text(json.dumps(record,indent=2,allow_nan=False)+"\n",encoding="utf8")

def independent_measure(values, span):
    xx=np.arange(-2000,2001,50)
    pairs=[(float(x),float(z)) for x,z in zip(xx,values) if abs(x)<=span]
    floor_x,floor=min(((x,z) for x,z in pairs if abs(x)<=400),key=lambda p:p[1])
    if abs(floor_x)==400:
        return "uncertain_axis_at_search_limit",None,None
    shoulders=[np.median([z for x,z in pairs if .75*span<=sign*x]) for sign in (-1,1)]
    depth=min(shoulders)-floor
    if depth<=0:
        return "no_bilateral_relief",None,None
    target=floor+depth/2
    hits=[]
    for sign in (-1,1):
        side=sorted(((sign*(x-floor_x),z) for x,z in pairs if sign*(x-floor_x)>=0))
        for (a,za),(b,zb) in zip(side,side[1:]):
            if zb>=target:
                hits.append(a+(b-a)*(target-za)/(zb-za))
                break
    if len(hits)<2:
        return "open_section",None,None
    return "measured",sum(hits),depth

def check_reference(root,meta):
    count=0
    for site in meta["reference"]:
        p=root/site["source"]
        assert sha(p)==site["sha256"]
        with rasterio.open(p) as ds:
            z=ds.read(1,masked=True)
            for row in site["profiles"]:
                for offset,val in zip(meta["offsets_m"],row["elev_m"]):
                    xy=np.asarray(site["origin_en"])+row["station_m"]*np.asarray(site["along_unit"])+offset*np.asarray(site["cross_unit"])
                    rr,cc=ds.index(*xy)
                    tile=z[2*(rr//2):2*(rr//2)+2,2*(cc//2):2*(cc//2)+2]
                    assert tile.shape==(2,2) and not np.ma.getmaskarray(tile).any()
                    assert float(tile.astype(float).sum()/4)==val
                    count+=1
    for site in (meta["reference"]+list(meta["manufactured"].values())):
        for row in site["profiles"]:
            for support in (1000,2000):
                status,width,depth=independent_measure(row["elev_m"],support)
                reported=row["measure"][str(support)]
                assert reported["status"]==status
                if status=="measured":
                    assert abs(reported["width_m"]-width)<1e-6 and abs(reported["incision_m"]-depth)<1e-8
    return count

def verify(root,out):
    ev=root/"ChatGPT/world_model/evidence"
    here=ev/"fq21"
    native=here/"native_r2/out"
    b=read(native/"BINDING.json")
    profiles=check_reference(root,read(here/"measure_r1/out/MEASURES.json"))
    assert sha(native/"NATIVE.npz")==b["bundle_sha256"]
    for src in b["sources"].values():
        assert sha(root/src["path"])==src["sha256"]
    cat=read(ev/"mj21/bind_r2/out/PORTS.json")
    contact_meta=read(ev/"mj21/bind_r1/out/BINDING.json")["sources"]["boundaries"]
    boundary=root/contact_meta["path"]
    assert sha(boundary)==contact_meta["sha256"]
    contract=next(r for r in read(boundary)["contracts"] if r["contract_id"]==b["contact"])
    def codes(key):
        return [int(s.split("(")[-1].rstrip(")")) for s in contract["support_mask"][key]]
    allowed=codes("modifiable")
    banned=codes("untouchable")
    assert not set(allowed)&set(banned) and sorted(allowed+banned)==list(range(13))
    with np.load(native/"NATIVE.npz") as f:
        grid={k:f[k] for k in f.files}
    paths=b["routing_paths"]
    y0,y1,x0,x1=b["window_y0_y1_x0_x1"]
    z=np.load(root/b["sources"]["parent"]["path"],mmap_mode="r")
    H,W=z.shape
    yy,xx=np.mgrid[y0:y1,x0:x1]
    with np.load(root/b["sources"]["partition"]["path"]) as f:
        cls=f["cls"][y0:y1,x0:x1].copy()
        lake=f["lake_id"][y0:y1,x0:x1].copy()
    with np.load(root/b["sources"]["v13_aux"]["path"]) as f:
        bits=f["protect"][y0:y1,x0:x1].copy()
    with np.load(root/b["sources"]["uplift"]["path"]) as f:
        source_protect=f["protect"][y0:y1,x0:x1].copy()
    wet=np.isin(cls,[0,1,2])|(lake>0)
    ring=np.bitwise_and(bits,1).astype(bool)&~wet&(cls!=3)
    locked=wet|(cls==3)|(source_protect&~ring)
    assert np.array_equal(z[yy,xx],grid["parent_m"]) and np.array_equal(locked,grid["strict_locked"])
    assert np.array_equal(ring,grid["seal_ring"]) and np.array_equal(cls,grid["cls"])
    interface=np.isin(cls,banned)
    protected=locked|interface|ring
    collar=(yy==y0)|(yy==y1-1)|(xx==x0)|(xx==x1-1)
    with np.load(root/b["sources"]["l8"]["path"]) as f:
        rec=f["rcv"].reshape(H,W)
        kinds=f["dest_kind"].reshape(H,W)[y0:y1,x0:x1].copy()
    q=rec[yy,xx]
    assert np.array_equal(q,grid["receiver_flat"])
    terminal=q<0
    hard=protected|collar|terminal
    for row in paths:
        for y,x in row["native_yx"][:2]:
            hard[y-y0,x-x0]=True
    np.savez_compressed(out/"BOUND_CONTROLS.npz",parent_m=grid["parent_m"],owner=grid["instance"],contact_exclusions=interface,
        c2_locked=locked,lake_seal=ring,protected=protected,pilot_collar=collar,historical_terminal=terminal,
        required_fixed=hard,editable=~hard,receiver_flat=q)
    # Enumerate the pilot edges independently using scalar native indices. Survivors
    # in the retained local cut must agree with D-55's full-contact catalogue.
    outgoing=set()
    seam=[]
    results={}
    fixed_conflicts=[]
    missing=set()
    for pos in (yy*W+xx).ravel():
        p=int(pos)
        y,x=divmod(p,W)
        t=int(rec[y,x])
        if t>=0:
            ty,tx=divmod(t,W)
            if not (y0<=ty<y1 and x0<=tx<x1):
                outgoing.add((p,t))
            elif (x<3744)!=(tx<3744):
                seam.append((p,t))
                if f"LP:L8:{p}>{t}" not in {r["id"] for r in cat["ports"]}:
                    missing.add((p,t))
        # Follow until leaving the patch or reaching a historical terminal.
        # Compare every successive fixed stage, even if editable samples intervene.
        visited=set()
        last=None
        while True:
            if p in visited:
                raise ValueError("Cycle in native pilot")
            visited.add(p)
            y,x=divmod(p,W)
            interior=y0<=y<y1 and x0<=x<x1
            if not interior or hard[y-y0,x-x0]:
                if last is not None and z[y,x]>=z[last//W,last%W]:
                    fixed_conflicts.append((last,p))
                last=p
            if not interior or rec[y,x]<0:
                results[int(pos)]=p
                break
            p=int(rec[y,x])
    assert outgoing=={tuple(a) for a in b["outgoing_arcs"]}
    assert len(seam)==b["native_crossings"]
    outside_in=set()
    for y,x in b["incoming_arcs"]:
        assert rec.flat[y]==x
        assert not(y0<=y//W<y1 and x0<=y%W<x1) and y0<=x//W<y1 and x0<=x%W<x1
        outside_in.add((y,x))
    assert len(outside_in)==len(b["incoming_arcs"])
    # Cataloguing every arc exposes the difference between the two D-55 witnesses
    # and the full real routing obligations. List the actual stages on both ends.
    def arc(p,t):
        return dict(donor_yx=list(divmod(int(p),W)),receiver_yx=list(divmod(int(t),W)),
                    donor_m=float(z.flat[p]),receiver_m=float(z.flat[t]))
    for item,ref in zip(paths,cat["selected"]):
        assert item["reservoir"]==ref["terminal_reservoir"]
        ids=list(map(int,ref["path_flat"]))
        assert all(rec.flat[a]==t for a,t in zip(ids,ids[1:]))
        assert [float(z.flat[p]) for p in ids]==item["elevations_m"]
    record=dict(boundary_sha256=sha(boundary),native_inputs_sha256=sha(native/"BINDING.json"),
        controls_sha256=sha(out/"BOUND_CONTROLS.npz"),class_modifiable=allowed,class_excluded=banned,
        contract_protected=int(interface.sum()),strict_c2_locked=int(locked.sum()),protected_union=int(protected.sum()),
        fixed_union=int(hard.sum()),pilot_collar=int(collar.sum()),editable=int((~hard).sum()),
        protected_by_instance={str(i):int((protected&(grid["instance"]==i)).sum()) for i in (8,24)},
        native_seam=[arc(p,t) for p,t in sorted(seam)],seam_outside_edge_strip_catalogue=[arc(p,t) for p,t in sorted(missing)],
        exterior_in=[arc(p,t) for p,t in sorted(outside_in)],exterior_out=[arc(p,t) for p,t in sorted(outgoing)],
        within_patch_terminals=[dict(yx=list(divmod(int(p),W)),native_elevation_m=float(z.flat[p]),
            dest_kind=int(kinds[p//W-y0,p%W-x0]),reservoir=int(grid["reservoir"][p//W-y0,p%W-x0])) for p in (yy*W+xx)[terminal]],
        distinct_fixed_stage_obstructions=[arc(p,t) for p,t in sorted(set(fixed_conflicts))],
        routed_native_cells=len(results),unique_sheet_exits_or_terminal_destinations=len(set(results.values())),
        raw_reference_values_verified=profiles,morphology_supports_checked=44,passed=True,
        hard_stage_rule="Proposed one native sample perimeter collar, protected cells, internal numerical terminals, both selected donor and receiver pairs. Outside continuation unchanged. Obstructions test exact native flow paths at fixed stages.")
    write(out/"VERIFY.json",record)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for key in ("root","work","out"):
        p.add_argument("--"+key,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(exist_ok=True)
    try:
        verify(a.root,a.out)
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
