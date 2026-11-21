"""Test native ownership, protection, fixed elevations and both outlet routes."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from cearoi_s12_sheet_geom_v3 import sheet_geom


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def run(root, out):
    evidence = root / "ChatGPT/world_model/evidence"
    rf = root / "v3_new_world/modeling/intermediates/rf1"
    binding = read(evidence / "mj21/bind_r1/out/BINDING.json")
    ports = read(evidence / "mj21/bind_r2/out/PORTS.json")
    sources = {}

    def source(key, path, expected=None):
        if not path.is_file():
            path = Path("F:/Cearoi_archive/rf1_cold") / path.parent.name / path.name
        actual = digest(path)
        if expected and actual != expected:
            raise ValueError(f"Input identity mismatch for {key}")
        sources[key] = dict(path=path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path), sha256=actual)
        return path

    def bound(key):
        item = binding["sources"][key]
        return source(key, root / item["path"], item["sha256"])

    parent = np.load(bound("parent"), mmap_mode="r", allow_pickle=False)
    H, W = parent.shape
    with np.load(bound("blocks")) as data:
        owners = data["instance"]
    with np.load(bound("partition")) as data:
        cls, lake = data["cls"], data["lake_id"]
    source("C2_manifest", rf/"drainage_integrity_20261001_c2_lp/PROVENANCE.json")
    source("lock_rule",root/"v3_new_world/modeling/scripts/l3_drainage_integrity_v4.py","b7e10de1fb1b59040afea200a9b17f616dad41abca151c1418cfea764d8ea969")
    heights = source("v13_aux", rf/"heights_v13_20260920_v3/lp_elev_v13_aux.npz")
    with np.load(heights) as data:
        bits = data["protect"]
    with np.load(source("uplift",rf/"uplift_field_20260927_v2_lp/lp_uplift_field.npz","e056cb2f39581ef7ebf73806836558e829b36164dddd58f8bb2baaa47196cffb")) as data:
        field = data["protect"]
    assert parent.dtype == np.float32 and field.dtype == bool and cls.shape == lake.shape == field.shape == bits.shape == parent.shape
    water = (cls <= 2) | (lake > 0)
    ring = ((bits & 1) != 0) & ~water & (cls != 3)
    locked = water | (cls == 3) | (field & ~ring & ~water)

    whole = {}
    for district in (8,24):
        mapped = np.repeat(np.repeat(owners == district,96,axis=0),96,axis=1)
        owner = np.zeros((H,W),bool)
        owner[:mapped.shape[0],:mapped.shape[1]] = mapped
        assert owner.shape == parent.shape
        whole[str(district)] = dict(cells=int(owner.sum()), strict_locked=int(locked[owner].sum()),
            seal_ring=int(ring[owner].sum()), min_max_m=[float(parent[owner].min()),float(parent[owner].max())])
    del owner
    y0,y1,x0,x1 = 4048,4113,3734,3764
    win = np.s_[y0:y1,x0:x1]
    yy,xx = np.mgrid[y0:y1,x0:x1]
    own = owners[yy//96,xx//96]
    assert set(np.unique(own)) == {8,24}
    geo = sheet_geom("lp",H,W)
    lat,lon = geo.latlon(yy,xx)
    old_path=source("prior_inland_frame",evidence/"hp17/prepare_r1/out/REQUEST.json")
    old=read(old_path)["metric_frame"]
    edge_y,edge_x = np.mgrid[y0-.5:y1+.5,x0-.5:x1+.5]
    cy,cx = geo.latlon(edge_y,edge_x)
    south = old["lat_n"]-old["H"]*old["dlat_deg"]
    east = old["lon_w"]+old["W"]*old["dlon_deg"]
    disjoint = bool(cy.max()<south or cy.min()>old["lat_n"] or cx.max()<old["lon_w"] or cx.min()>east)
    steps = np.array([geo.step_at(y,x) for y,x in zip(edge_y.ravel(),edge_x.ravel())])
    subdiv = np.ceil(steps.max(axis=0)*1000/50).astype(int)
    shape = (subdiv * [y1-y0,x1-x0]).tolist()

    with np.load(source("l8",root/ports["routing_path"],ports["routing_sha256"])) as data:
        rec=data["rcv"].reshape(H,W)
        filled=data["F_filled"][win].copy()
        reservoir=data["reservoir"][win].copy()
    cropped = dict(parent_m=parent[win], instance=own, cls=cls[win],lake_id=lake[win],record_protection_bits=bits[win],
        stage_c_protect=field[win],water=water[win],seal_ring=ring[win],strict_locked=locked[win],
        receiver_flat=rec[win],routing_filled_m=filled,reservoir=reservoir)
    paths=[]
    path_mask=np.zeros(own.shape,bool)
    for port in ports["selected"]:
        ids=np.asarray(port["path_flat"])
        y,x=np.divmod(ids,W)
        assert ((y>=y0)&(y<y1)&(x>=x0)&(x<x1)).all()
        assert np.array_equal(rec[y[:-1],x[:-1]],ids[1:]) and rec[y[-1],x[-1]]<0
        z=parent[y,x].astype(float)
        fy,fx=y-y0,x-x0
        path_mask[fy,fx]=True
        paths.append(dict(reservoir=port["terminal_reservoir"],native_yx=np.c_[y,x].tolist(),
            elevations_m=z.tolist(),routing_filled_m=filled[fy,fx].tolist(),locked=locked[y,x].tolist(),
            terminal_native_m=float(z[-1]),donor_m=float(z[0]),receiver_m=float(z[1]),uphill_steps=int((np.diff(z)>0).sum()),
            flat_steps=int((np.diff(z)==0).sum()),max_uphill_step_m=float(max(0,np.diff(z).max()))))
    # All outgoing and incoming graph arcs including nonlocal reservoir shortcuts.
    local_ids=yy*W+xx
    q=rec[win].astype(np.int64)
    ry,rx=np.divmod(q,W)
    inside=(q>=0)&(ry>=y0)&(ry<y1)&(rx>=x0)&(rx<x1)
    outgoing=(q>=0)&~inside
    incoming=[]
    for ystart in range(0,H,128):
        slab=rec[ystart:ystart+128]
        # Integer bounds remove most nonlocal candidates before modulus.
        i,j=np.nonzero((slab>=y0*W+x0)&(slab<=(y1-1)*W+x1-1))
        t=slab[i,j].astype(np.int64)
        cross=((t%W>=x0)&(t%W<x1)&~((i+ystart>=y0)&(i+ystart<y1)&(j>=x0)&(j<x1)))
        incoming.extend(zip(((i[cross]+ystart)*W+j[cross]).tolist(),t[cross].tolist()))
    seam=inside.copy()
    seam[inside]=own[inside]!=owners[ry[inside]//96,rx[inside]//96]
    cropped.update(bound_paths=path_mask,latitude=lat,longitude=lon)
    np.savez_compressed(out/"NATIVE.npz",**cropped)
    terminals=local_ids[q<0]
    def hist(a):
        vals,counts=np.unique(a,return_counts=True)
        return {str(v):int(n) for v,n in zip(vals,counts)}
    summary=dict(sources=sources,contact=binding["contact"],whole_districts=whole,window_y0_y1_x0_x1=[y0,y1,x0,x1],
        coordinate_rule="Native pixel centers are integers. Window bounds are half open. Origin is LP native sheet.",
        owner_cells=hist(own),class_cells=hist(cls[win]),protection_bit_values=hist(bits[win]),stage_c_protected=int(field[win].sum()),
        strict_locked=int(locked[win].sum()),seal_ring=int(ring[win].sum()),water=int(water[win].sum()),
        parent_range_m=[float(parent[win].min()),float(parent[win].max())],native_cells=int(own.size),routing_paths=paths,
        native_crossings=int(seam.sum()),outgoing_arcs=np.c_[local_ids[outgoing],q[outgoing]].tolist(),incoming_arcs=incoming,
        in_window_native_terminals=terminals.tolist(),prior_inland_frame_disjoint=disjoint,
        lat_range=[float(cy.min()),float(cy.max())],lon_range=[float(cx.min()),float(cx.max())],
        subdivisions_yx=subdiv.tolist(),pilot_shape=shape,maximum_step_m=(steps.max(axis=0)*1000/subdiv).tolist(),
        bundle_sha256=digest(out/"NATIVE.npz"),real_terrain_generated=False)
    (out/"BINDING.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n",encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for name in ("root","out","work"):
        parser.add_argument("--"+name,type=Path,required=True)
    a=parser.parse_args()
    a.out.mkdir(exist_ok=True)
    try:
        run(a.root,a.out)
    except Exception:
        import traceback
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
