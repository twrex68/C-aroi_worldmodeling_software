"""Bind direct native C2 receivers, downstream continuations and historical L8 lineage."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import traceback

import numpy as np
from cearoi_metric_v1 import gc_km
from cearoi_s12_sheet_geom_v3 import sheet_geom


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def write(path,obj):
    path.write_text(json.dumps(obj,indent=2,allow_nan=False)+"\n",encoding="utf8")


def run(root,out):
    ev=root/"ChatGPT/world_model/evidence"
    before=ev/"fq21"
    b=read(before/"native_r2/out/BINDING.json")
    v=read(before/"verify_r1/out/VERIFY.json")
    old=read(before/"native_r4/out/CROSSWALK.json")
    ports=read(ev/"mj21/bind_r2/out/PORTS.json")
    assert digest(before/"native_r2/out/BINDING.json")==v["native_inputs_sha256"]
    source={**b["sources"],**old["c2_sources"]}
    for key in ("parent","sinks","basins","blocks","l8"):
        assert digest(root/source[key]["path"])==source[key]["sha256"]
    parent=np.load(root/source["parent"]["path"],mmap_mode="r")
    sanctioned=np.load(root/source["sinks"]["path"],mmap_mode="r")
    H,W=parent.shape
    geo=sheet_geom("lp",H,W)
    y0,y1,x0,x1=b["window_y0_y1_x0_x1"]
    with np.load(root/source["blocks"]["path"]) as f:
        blocks=f["instance"]
    def owner(cell):
        y,x=divmod(cell,W)
        return int(blocks[y//96,x//96])
    def inside(cell):
        y,x=divmod(cell,W)
        return y0<=y<y1 and x0<=x<x1
    delta=np.array([(i,j) for i in (-1,0,1) for j in (-1,0,1) if i or j])
    @lru_cache(maxsize=None)
    def receiver(cell):
        y,x=divmod(cell,W)
        if sanctioned[y,x]:
            return -1
        ys,xs=y+delta[:,0],x+delta[:,1]
        assert ((ys>=0)&(ys<H)&(xs>=0)&(xs<W)).all()
        lat,lon=geo.latlon(y,x)
        other_lat,other_lon=geo.latlon(ys,xs)
        magnitudes=(float(parent[y,x])-parent[ys,xs].astype(float))/gc_km(lat,lon,other_lat,other_lon)
        best=int(np.argmax(magnitudes))
        return int(ys[best]*W+xs[best]) if magnitudes[best]>0 else -1
    def path(cell):
        result=[cell]
        while (nxt:=receiver(result[-1]))>=0:
            assert parent.flat[nxt]<parent.flat[result[-1]]
            result.append(nxt)
        return result
    def cells(p):
        return int(p[0])*W+int(p[1])
    def arc(p,q):
        return dict(from_id=p,to_id=q,from_m=float(parent.flat[p]),to_m=float(parent.flat[q]))
    yy,xx=np.mgrid[y0:y1,x0:x1]
    native_ids=yy*W+xx
    graph={}
    new_seam=[]
    new_in=[]
    new_out=[]
    def trace(p):
        seq=path(p)
        for c in seq:
            graph[c]=receiver(c)
        return seq
    for y in range(y0-1,y1+1):
        for x in range(x0-1,x1+1):
            p=y*W+x
            q=receiver(p)
            if inside(p):
                trace(p)
                if q>=0:
                    if not inside(q):
                        new_out.append((p,q))
                    elif owner(p)!=owner(q):
                        new_seam.append((p,q))
            elif q>=0 and inside(q):
                new_in.append((p,q))
                trace(p)
    def identity(seq):
        return hashlib.sha256(np.asarray(seq,dtype="<i8").tobytes()).hexdigest()
    def first_exit(seq):
        return next((q for q in seq if not inside(q)),None)
    catalogue={r["id"]:r for r in ports["ports"]}
    rows=[]
    groups=defaultdict(Counter)
    for h in v["native_seam"]:
        donor,old_receiver=cells(h["donor_yx"]),cells(h["receiver_yx"])
        key=f"LP:L8:{donor}>{old_receiver}"
        info=catalogue[key]
        route=trace(donor)
        terminal=route[-1]
        crossing=next(((p,q) for p,q in zip(route,route[1:]) if inside(p) and inside(q) and owner(p)!=owner(q)),None)
        lineage=(info["terminal_reservoir"],cells(info["terminal_yx"]))
        groups[lineage][terminal]+=1
        rows.append(dict(l8_port=key,l8_receiver=old_receiver,l8_reservoir=lineage[0],l8_terminal=lineage[1],
            donor=donor,c2_receiver=receiver(donor),c2_terminal=terminal,c2_terminal_yx=divmod(terminal,W),
            c2_sanctioned=bool(sanctioned.flat[terminal]),same_first_step=receiver(donor)==old_receiver,
            first_c2_seam=crossing,first_exit=first_exit(route),route_sha256=identity(route)))
    assert len(rows)==len({r["donor"] for r in rows})==62
    group_report=[]
    for prev in old["crosswalk"]:
        key=(prev["l8_reservoir"],cells(prev["l8_terminal_yx"]))
        counts=groups[key]
        assert set(counts)==set(map(cells,prev["c2_from_donors_yx"]))
        group_report.append(dict(l8_reservoir=key[0],l8_terminal_yx=divmod(key[1],W),
            formerly_ambiguous=not prev["unambiguous"],donors=sum(counts.values()),
            assignments=[dict(c2_sink_yx=divmod(q,W),donors=n) for q,n in sorted(counts.items())]))
    hard_areas=before/"verify_r1/out/BOUND_CONTROLS.npz"
    assert digest(hard_areas)==v["controls_sha256"]
    with np.load(hard_areas) as f:
        protected=f["protected"]
        collar=f["pilot_collar"]
        owners=f["owner"]
    # Protect whole cell footprints only for authored exclusions and the collar.
    # Pin native stage points for actual two-class crossings, sinks and witnesses.
    points=sanctioned[yy,xx].copy()
    for p,q in new_seam:
        for c in (p,q):
            y,x=divmod(c,W)
            points[y-y0,x-x0]=True
    witnesses=[]
    for port in ports["selected"]:
        p=cells(port["donor_yx"])
        seq=trace(p)
        previous=trace(cells(port["terminal_yx"]))
        assert seq[-1]==previous[-1] and sanctioned.flat[seq[-1]]
        for c in seq[:2]:
            if inside(c):
                y,x=divmod(c,W)
                points[y-y0,x-x0]=True
        witnesses.append(dict(l8_port=port["id"],c2_trace=seq,c2_end_yx=divmod(seq[-1],W),sink_m=float(parent.flat[seq[-1]]),
                              label=port["terminal_reservoir"],crosses_exterior=first_exit(seq) is not None))
    fixed=protected|collar|points
    np.savez_compressed(out/"NATIVE.npz",native_ids=native_ids,parent_m=parent[yy,xx],owner=owners,
        protected=protected,collar=collar,stage_points=points,fixed=fixed,sanctioned=sanctioned[yy,xx],
        receiver=np.array([graph[int(p)] for p in native_ids.flat]).reshape(native_ids.shape),
        terminal=np.array([path(int(p))[-1] for p in native_ids.flat]).reshape(native_ids.shape))
    unresolved=Counter(path(int(p))[-1] for p in native_ids.flat if not sanctioned.flat[path(int(p))[-1]])
    report=dict(authority="D-57 C2 native parent and sanctioned sinks; L8 metadata for lineage",shape=[H,W],
        sources=source,window=b["window_y0_y1_x0_x1"],subdivisions=b["subdivisions_yx"],
        geometry_source=b["contact"],native_sha256=digest(out/"NATIVE.npz"),old_controls_sha256=v["controls_sha256"],
        seam=[arc(*a) for a in new_seam],enter=[arc(*a) for a in new_in],leave=[arc(*a) for a in new_out],
        graph=[[p,q] for p,q in sorted(graph.items())],lineage=rows,groups=group_report,witnesses=witnesses,
        raw_unsanctioned=[dict(yx=divmod(q,W),native_cells=n,elevation_m=float(parent.flat[q])) for q,n in sorted(unresolved.items())],
        counts=dict(native_cells=native_ids.size,protected=int(protected.sum()),collar=int(collar.sum()),
            stage_points=int(points.sum()),fixed_union=int(fixed.sum()),sanctioned_interior=int(sanctioned[yy,xx].sum()),
            sanctioned_destinations=len({p for p,q in graph.items() if q<0 and sanctioned.flat[p]}),
            graph_nodes=len(graph),exterior_nodes=sum(not inside(p) for p in graph),direct_seam=len(new_seam),enter=len(new_in),leave=len(new_out)))
    write(out/"C2.json",report)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for key in ("root","work","out"):
        p.add_argument("--"+key,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(exist_ok=True)
    try:
        run(a.root,a.out)
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
