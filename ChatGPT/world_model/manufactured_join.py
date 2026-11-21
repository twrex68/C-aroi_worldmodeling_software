"""Manufactured D02/D09 dispatch. Run with python -m world_model.manufactured_join.

Each district consumes one immutable boundary and its own controls. Regional
outputs are joined by sample ownership, then routed on the assembled heights.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path

import numpy as np
import cearoi_erosion_v4 as routing
import l3_plains_stage_v153 as plains
from .checkpoint import CheckpointStore
from .collision_front import carve_front
from .completion import canonical_bytes
from .district_carver import NETWORK_FORM_CODE_PATHS
from .refinement_feedback import _writer_lock
from .safe_io import file_identity


FRONT, PLAIN = "LP-E008", "LP-E024"
FORM = "plains_feathered_graded_follow_level_v1"
EVIDENCE = Path("ChatGPT/world_model/evidence")
BINDINGS = {
    "contact": (EVIDENCE/"mj21/bind_r1/out/BINDING.json","98cc8a7c453fa18ea7083d114c6b2b7c8ae64bc221e4881dddcecc34ebfa7a5c"),
    "ports": (EVIDENCE/"mj21/bind_r2/out/PORTS.json","bd4c2f411dc96d550f626614ef60ea67f1e7a2e08ca5b553611330a057b21d17"),
    "plain": (EVIDENCE/"bf14/baseline_r1/out/CONFIG.json","b5cb4e3ffbf169c94a9df84668fa863bb4938b34aeb8f358cfb87b5346278433"),
}


def inputs(root):
    records = {}
    for key,(path,expected) in BINDINGS.items():
        raw = (root/path).read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError("Changed join input: " + key)
        records[key] = json.loads(raw)
    p = records["ports"]
    if (p["binding_sha256"] != BINDINGS["contact"][1] or p["phase4_shared_authored_ports"]
            or p["phase4_shared_courses"] or records["contact"]["subtypes"][PLAIN] != "A1_rolling_dendritic"):
        raise ValueError("Unexpected native contact or hydrograph binding")
    return records


def fixture(root, n):
    if type(n) != int or n not in (193,257):
        raise ValueError("Unreleased manufactured fixture size")
    rec = inputs(root)
    frame = dict(rec["plain"]["frame"], H=n, W=2*n-1)
    # The bf14 frame can widen further south. Cap both cardinal spacings
    # using its existing conservative longitude step.
    frame["dlon_deg"] *= .99
    frame["dlat_deg"] *= .999999
    _, m = plains.district_latlon_geometry(frame, (n,2*n-1))
    dx = np.hypot(m["gyx"][:,0],m["gxx"][:,0]).astype(float)[:,None] * 1000.
    dy = float(np.hypot(m["gyy"][0,0],m["gxy"][0,0])) * 1000.
    selected = rec["ports"]["selected"]
    # Model the two stations in their relative positions along the face.
    # The fixture horizontal distances and elevations are manufactured.
    rows = np.array([round((p["donor_yx"][0]%96+.5)*(n-1)/96.) for p in selected])
    if len(set(rows)) != 2 or len({p["terminal_id"] for p in selected}) != 2:
        raise ValueError("Two distinct receiving controls required")
    valley = np.min(np.abs(np.arange(n)[:,None]-rows[None,:]),axis=1)[:,None]*dy
    along = (np.arange(2*n-1)[None,:]-(n-1))*dx
    # Gently sloping collectors at the toe drain the approaching terrain
    # along strike to each crossing, then descend across the receiving plain.
    base = (300. + .002*valley - .0004*along).astype(np.float32)
    toe = np.maximum(-along[:,:n],0.)
    front_fixed = toe == 0
    ctx = np.zeros((n,n),bool)
    ctx[:, :2] = ctx[:, -1:] = True
    ctx[[0,-1],:] = True
    guides = np.zeros_like(ctx)
    guides[rows,:] = True
    ports = np.zeros_like(ctx)
    ports[rows,-1] = True
    plain_frame = dict(frame,W=n,lon_w=frame["lon_w"]+(n-1)*frame["dlon_deg"])
    return dict(n=n, rec=rec, frame=frame, plain_frame=plain_frame, base=base,
                toe=toe, valley=np.broadcast_to(valley,toe.shape), front_fixed=front_fixed,
                ctx=ctx, guides=guides, ports=ports, rows=rows)


def dispatch(f, district):
    n, rec = f["n"], f["rec"]
    if district == FRONT:
        front = rec["contact"]["front"]
        return carve_front(f["base"][:,:n],f["toe"],f["valley"],f["front_fixed"],
            width_m=1000.*rec["contact"]["width_km"][0],
            wavelength_m=1000.*front["fabric_wavelength_km"],relief_m=front["fabric_amp_m"],enabled=True)
    if district != PLAIN:
        raise ValueError("Unbound district")
    config = rec["plain"]
    targets = config["targets"]
    z, _, report = plains.carve_reference_district_network_first_form(
        f["base"][:,n-1:],f["guides"],f["ctx"],f["ports"],dict(targets),
        seed=config["seed"],taper_m=config["taper_m"],enabled=True,metric_frame=f["plain_frame"],
        construction=dict(form=FORM,raise_relief_factor=2.,max_lower_m=1.55*targets["relief_1km_mw_m"]))
    if not report["component_drainage_pass"]:
        raise ValueError("Plain failed local drainage")
    return z


def assemble(f, panels):
    n = f["n"]
    west,east = panels[FRONT],panels[PLAIN]
    if any(z.shape!=(n,n) or z.dtype!=np.float32 or not np.isfinite(z).all() for z in panels.values()):
        raise ValueError("Invalid checkpoint terrain")
    seam=f["base"][:,n-1]
    if not (np.array_equal(west[:,-1],seam) and np.array_equal(east[:,0],seam)):
        raise ValueError("Shared toe mismatch")
    z=np.concatenate((west[:,:-1],east),axis=1)
    terminals=np.zeros(z.shape,bool)
    terminals[f["rows"],-1]=True
    _,metric=plains.district_latlon_geometry(f["frame"],z.shape)
    g=[metric[k].astype(np.float32).ravel() for k in ("gyy","gxy","gyx","gxx")]
    receiver,_=routing.steepest_receivers(z.astype(float).ravel(),terminals.ravel(),*g,*z.shape,False)
    receiver=receiver.astype(np.int32)
    nonport=~terminals.ravel()
    if np.any(receiver[nonport]<0) or np.any(z.ravel()[receiver[nonport]]>=z.ravel()[nonport]):
        raise ValueError("Joined raw surface has an unserved cell")
    end=receiver.copy()
    end[~nonport]=np.flatnonzero(~nonport)
    for _ in range(int(z.size).bit_length()):
        end=end[end]
    if not terminals.ravel()[end].all():
        raise ValueError("Unserved joined outlet")
    labels=np.full(z.size,-1,np.int8)
    labels[np.flatnonzero(terminals)]=np.arange(len(f["rows"]),dtype=np.int8)
    labels=labels[end].reshape(z.shape)
    w=z.shape[1]
    left=np.arange(z.size)%w<n-1
    linked=np.flatnonzero(nonport)
    crosses=linked[left[linked]!=left[receiver[linked]]]
    expected=f["rows"]*w+n-2
    if not (np.array_equal(crosses,expected) and np.array_equal(receiver[crosses],expected+1)):
        raise ValueError(f"Unexpected D8 seam crossings ({len(crosses)}), expected {expected.tolist()}, observed {crosses[:10].tolist()}")
    for i,row in enumerate(f["rows"]):
        if labels[row,n-2]!=i:
            raise ValueError("Native transfer reached a different terminal")
    return dict(height_m=z,receiver=receiver.reshape(z.shape),outlet_index=labels)


def run_join(root, journal, n, order=(FRONT,PLAIN), *, on_phase=None):
    root,journal=Path(root),Path(journal)
    if tuple(order) not in ((FRONT,PLAIN),(PLAIN,FRONT)):
        raise ValueError("Each bound district must be dispatched once")
    f=fixture(root,n)
    code=(*NETWORK_FORM_CODE_PATHS,"ChatGPT/world_model/collision_front.py","ChatGPT/world_model/manufactured_join.py")
    signature=hashlib.sha256(canonical_bytes(dict(n=n, inputs={k:h for k,(_,h) in BINDINGS.items()},
                code={p:file_identity(root/p)["sha256"] for p in code}))).hexdigest()
    store=CheckpointStore(journal,signature,max_blob_bytes=n*n*4+512,max_entries=2)
    built=[]
    with _writer_lock(journal/"join.lock"):
        panels={}
        for record in store.recover():
            district=record["state"].get("district")
            if district not in (PLAIN,FRONT) or district in panels:
                raise ValueError("Invalid district in journal")
            panels[district]=np.load(journal/record["blob"]["path"],allow_pickle=False)
        for district in order:
            if district in panels:
                continue
            z=dispatch(f,district)
            raw=io.BytesIO()
            np.save(raw,z,allow_pickle=False)
            hook=(lambda phase: on_phase(district,phase)) if on_phase else None
            store.commit(raw.getvalue(),dict(district=district),on_phase=hook)
            panels[district]=z
            built.append(district)
        fields=assemble(f,panels)
    selected=f["rec"]["ports"]["selected"]
    outlets=[dict(transfer=p["id"],terminal=p["terminal_id"],reservoir=p["terminal_reservoir"],
                  fixture_crossing=[[int(y),n-2],[int(y),n-1]],fixture_outlet=[int(y),2*n-2]) for y,p in zip(f["rows"],selected)]
    return fields,dict(signature=signature,outlets=outlets,built=built)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path,required=True)
    parser.add_argument("--journal", type=Path,required=True)
    parser.add_argument("--size",type=int,choices=(193,257),required=True)
    parser.add_argument("--first",choices=(FRONT,PLAIN),default=FRONT)
    args=parser.parse_args()
    order=(args.first,PLAIN if args.first==FRONT else FRONT)
    fields,report=run_join(args.root,args.journal,args.size,order)
    report["terrain_sha256"]=hashlib.sha256(fields["height_m"].tobytes()).hexdigest()
    print(json.dumps(report,indent=2))
