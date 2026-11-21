"""Read-only binding of the real contact and hydrologic witnesses for a manufactured test."""
import argparse
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import traceback

import numpy as np
from cearoi_metric_v1 import gc_km
from cearoi_s12_sheet_geom_v3 import sheet_geom


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def bind(root):
    rf = root/"v3_new_world/modeling/intermediates/rf1"
    graph = rf/"drainage_graph_20260923_v3/lp_graph.json"
    if not graph.is_file():
        graph = Path("F:/Cearoi_archive/rf1_cold/drainage_graph_20260923_v3/lp_graph.json")
    sources = {
        "graph": (graph,"5041e1b1f9bd55ca962d2a01941f9df33425c82995803deb1c2a60be45fea254"),
        "boundaries": (rf/"boundary_contracts_20260920_v4.json","97efc1e6ee8cc34882a9cede32cba1649ae4857074fcba8200d00140f4ac1410"),
        "districts": (rf/"districts_20260920_v9/lp_districts.json","e97492eca87a97369afe04cd8412084581ad40014436f4f9c7fdeba4bac29715"),
        "blocks": (rf/"districts_20260920_v9/lp_districts.npz","a3ef29def5404934adf33ef516e9631f12ae1e4bb8c358737ec564a5a4d12bc9"),
        "parent": (rf/"drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy","c2fb88466761896e7c521686e598a067d47c51e1b28c5f2b313685e60b6eb8e3"),
        "partition": (rf/"partition_20260924_v17d_lp/lp_partition.npz","6c1a2c01bce5cd41e06374ed5f52843feb4af416e8b450ce0fa4fa474ad10ab1"),
        "subtype_authority": (root/"ChatGPT/world_model/LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md","e68663da41c1604c4c3f4f03dbfd6dfc3038774668b2371e87648e9ceacd3de5")}
    for path,expected in sources.values():
        assert sha(path)==expected, str(path)
    def doc(key):
        return json.loads(sources[key][0].read_text(encoding="utf-8-sig"))
    instances = {r["district_instance_id"]:r for r in doc("districts")["instances"]}
    c = next(v for v in doc("boundaries")["contracts"] if v["contract_id"]=="1e63a35e7984")
    assert (c["a"],c["b"],c["class_a"],c["class_b"])==("LP-E008","LP-E024","D02","D09")
    block = instances[c["b"]]["geometry"]["block_px"]
    with np.load(sources["blocks"][0],allow_pickle=False) as z:
        owners = z["instance"]
    g = doc("graph")
    def at(p):
        return int(owners[int(p[0]//block),int(p[1]//block)])
    # Cut the actual piecewise-linear graph at every intersected block line,
    # so a reach between sparsely sampled vertices cannot silently cross a face.
    def owners_along(coords):
        seq = []
        for a,b in zip(np.asarray(coords,float)[:-1],np.asarray(coords,float)[1:]):
            cuts={0.,1.}
            for ax in (0,1):
                lo,hi=sorted([a[ax],b[ax]])
                for split in range(int(lo//block)+1,int(np.ceil(hi/block))):
                    cuts.add((split*block-a[ax])/(b[ax]-a[ax]))
            bounds=sorted(cuts)
            for lo,hi in zip(bounds,bounds[1:]):
                cell=at(a+(b-a)*((lo+hi)/2))
                if not seq or seq[-1]!=cell:
                    seq.append(cell)
        return seq
    reach_info=[]
    for edge in g["edges"]:
        seq=owners_along(edge["course_yx"])
        if not ({8,24}&set(seq)):
            continue
        reach_info.append(dict(edge=edge["edge"],src=edge["src"],dst=edge["dst"],owners=seq,
            crosses_contact=any({a,b}=={8,24} for a,b in zip(seq,seq[1:])),
            terminal_yx=edge["course_yx"][-1],terminal_m=edge["dst_level_m"]))
    declared=[p for p in g["ports"] if at(p["yx"]) in (8,24)]
    c2=np.load(sources["parent"][0],mmap_mode="r",allow_pickle=False)
    with np.load(sources["partition"][0],allow_pickle=False) as f:
        classes,lakes=f["cls"],f["lake_id"]
    assert c2.shape==classes.shape==lakes.shape
    geom=sheet_geom("lp",*c2.shape)
    dy,dx=np.array([(y,x) for y in (-1,0,1) for x in (-1,0,1) if y or x]).T
    @lru_cache(maxsize=100000)
    def successor(y,x):
        if int(classes[y,x]) in (0,1,2) or lakes[y,x]>0:
            return None
        yy,xx=y+dy,x+dx
        valid=(yy>=0)&(yy<c2.shape[0])&(xx>=0)&(xx<c2.shape[1])
        yy,xx=yy[valid],xx[valid]
        la,lo=geom.latlon(y,x)
        nlat,nlon=geom.latlon(yy,xx)
        grades=(float(c2[y,x])-c2[yy,xx].astype(float))/gc_km(la,lo,nlat,nlon)
        i=int(np.argmax(grades))
        return (int(yy[i]),int(xx[i])) if grades[i]>0 else None
    faces=[]
    contact_cells=set()
    witnesses=[]
    ridges={tuple(i) for i in c["shared_crossings"]["ridge"]["faces"]}
    for y,x in zip(*np.nonzero(owners==8)):
        for oy,ox in [(-1,0),(1,0),(0,-1),(0,1)]:
            ny,nx=int(y+oy),int(x+ox)
            if not (0<=ny<owners.shape[0] and 0<=nx<owners.shape[1] and owners[ny,nx]==24):
                continue
            face=tuple(map(int,sum(sorted([(int(y),int(x)),(ny,nx)]),())))
            counts=Counter()
            for k in range(block):
                py=int(y*block+(k if ox else block-1 if oy>0 else 0))
                px=int(x*block+(k if oy else block-1 if ox>0 else 0))
                loc=(py,px)
                contact_cells.update((loc,(py+oy,px+ox)))
                dest=successor(*loc)
                if dest is None or at(dest)!=24 or (dest[0]//block,dest[1]//block)!=(ny,nx):
                    continue
                counts["raw_forward"]+=1
                if classes[loc] not in (6,8,12) or classes[dest] not in (6,8,12):
                    continue
                path=[loc,dest]
                while (nxt:=successor(*path[-1])) is not None:
                    path.append(nxt)
                ty,tx=path[-1]
                kind=int(classes[ty,tx]); lake=int(lakes[ty,tx])
                water=f"lake:{lake}" if lake>0 else "sea:0" if kind in (0,1) else None
                counts["to_water" if water else "to_sink"]+=1
                witnesses.append(dict(face=list(face),ridge_face=face in ridges,from_yx=loc,to_yx=dest,
                    from_m=float(c2[loc]),to_m=float(c2[dest]),terminal_yx=[ty,tx],terminal_m=float(c2[ty,tx]),
                    terminal_class=kind,water=water,steps=len(path)-1,path_yx=path))
            faces.append(dict(face=face,ridge_face=face in ridges,**counts))
    assert len(faces)==c["shared_crossings"]["n_faces"] and len(ridges)==5
    viable=sorted((w for w in witnesses if w["water"]),key=lambda w:(w["ridge_face"],w["water"]!="sea:0",w["steps"],w["from_yx"]))
    return dict(schema="lp-manufactured-front-binding-v1",contact=c["contract_id"],
        sources={k:dict(path=str(p.relative_to(root) if p.is_relative_to(root) else p),sha256=h) for k,(p,h) in sources.items()},
        subtypes={"LP-E024":"A1_rolling_dendritic","LP-E008":"D02_collision_front"},
        front=instances["LP-E008"]["physical_parameters"],tectonics=instances["LP-E008"]["note"],
        width_km=c["metric_width_km"]["effective"],faces=faces,registered_contact_crossings=[e for e in reach_info if e["crosses_contact"]],
        phase4_edges_in_districts=reach_info,phase4_ports_in_districts=declared,
        phase4_ports_on_contact=[p for p in declared if tuple(p["yx"]) in contact_cells],
        native_positive_witness_count=len(viable),selected_witness=viable[0] if viable else None,
        authority="Raw C2 steepest descent is a numerical witness only. D-55 binds the A1 category for this manufactured contact. D-40 applies separately to the level interior.")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("root","work","out"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:
        result=bind(a.root)
        (a.out/"BINDING.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf-8")
        raise
