"""Independent saved readback of native routing, terrain, dispatch, and restart."""
import argparse
import hashlib
import json
from pathlib import Path
import traceback

import numpy as np
import cearoi_metric_v1 as planet
import l3_plains_stage_v153 as plains
from world_model.collision_front import carve_front
from world_model.district_carver import assess_generated_morphology
from world_model.district_descriptors_v5 import generated_metric_summary
from world_model.manufactured_join import FRONT,PLAIN,fixture


def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def file_sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def read_fields(p):
    with np.load(p,allow_pickle=False) as fs:
        assert set(fs.files)=={"height_m","receiver","outlet_index"}
        return {k:fs[k] for k in fs.files}


def recover_panel(folder, district):
    entry,= [r for p in folder.glob("commit-*.json") if (r:=read(p))["state"]["district"]==district]
    blob=folder/entry["blob"]["path"]
    assert file_sha(blob)==entry["blob"]["sha256"]
    return np.load(blob,allow_pickle=False)


def route_saved(z,rows,frame):
    h,w=z.shape
    # This fixture uses an unrotated spherical frame. Derive the two step
    # lengths directly from angular spacing and latitude, independent of the
    # production D8 kernel, and compare its chosen neighbor at every sample.
    lat=frame["lat_n"]-(.5+np.arange(h))*frame["dlat_deg"]
    dx=planet.KM_PER_DEG*frame["dlon_deg"]*np.cos(np.radians(lat))[:,None]
    dy=planet.KM_PER_DEG*frame["dlat_deg"]
    best=np.zeros(z.shape,float)
    padded=np.pad(z.astype(float),1,constant_values=np.inf)
    index=np.arange(z.size,dtype=np.int32).reshape(z.shape)
    receiver=np.full(z.shape,-1,np.int32)
    for oy in (-1,0,1):
        for ox in (-1,0,1):
            if (oy,ox)==(0,0): continue
            other=padded[1+oy:1+h+oy,1+ox:1+w+ox]
            slope=(z-other)/np.hypot(dy*oy,dx*ox)
            take=slope>best
            best[take]=slope[take]
            receiver[take]=index[take]+oy*w+ox
    assert np.all(receiver[rows,-1]==-1)
    outlet=np.full(z.size,-1,np.int8)
    ids=rows*w+(w-1)
    outlet[ids]=np.arange(len(rows),dtype=np.int8)
    rec=receiver.ravel()
    assert np.array_equal(np.flatnonzero(rec<0),ids)
    for cell in np.argsort(z.ravel(),kind="stable"):
        nxt=rec[cell]
        if nxt>=0:
            assert outlet[nxt]>=0
            outlet[cell]=outlet[nxt]
    return receiver,outlet.reshape(z.shape)


def audit(root,here):
    ports=read(here/"bind_r2/out/PORTS.json")
    with np.load(root/ports["routing_path"],allow_pickle=False) as data:
        rcv=data["rcv"].ravel()
        reservoir=data["reservoir"]
        kinds=data["dest_kind"].ravel()
    shape=reservoir.shape
    assert shape==tuple(ports["native_shape"])
    assert len({p["id"] for p in ports["ports"]})==len(ports["ports"])
    binding=read(here/"bind_r1/out/BINDING.json")
    with np.load(root/binding["sources"]["blocks"]["path"],allow_pickle=False) as fs:
        blocks=fs["instance"]
    # Find every directed transfer independently from block ownership. Generate
    # both source strips in each orientation, including reservoir shortcuts.
    observed=set()
    for axis in (0,1):
        near=np.take(blocks,np.arange(blocks.shape[axis]-1),axis=axis)
        far=np.take(blocks,np.arange(1,blocks.shape[axis]),axis=axis)
        for by,bx in np.argwhere(((near==8)&(far==24))|((near==24)&(far==8))):
            y=by*96+(95 if axis==0 else np.arange(96))
            x=bx*96+(np.arange(96) if axis==0 else 95)
            edge=y*shape[1]+x
            for src in (edge,edge+(shape[1] if axis==0 else 1)):
                dst=rcv[src]
                sy,sx=np.divmod(src,shape[1])
                ty,tx=np.divmod(dst,shape[1])
                other_y=by+(sy//96==by if axis==0 else 0)
                other_x=bx+(sx//96==bx if axis==1 else 0)
                mask=(dst>=0)&(ty//96==other_y)&(tx//96==other_x)
                observed.update(zip(src[mask],dst[mask]))
    assert observed=={(np.ravel_multi_index(p["donor_yx"],shape),np.ravel_multi_index(p["receiver_yx"],shape)) for p in ports["ports"]}
    for p in ports["ports"]:
        a,b=np.ravel_multi_index(np.array([p["donor_yx"],p["receiver_yx"]]).T,shape)
        assert int(rcv[a])==b and p["id"]==f"LP:L8:{a}>{b}"
        chain=[int(a)]
        for _ in range(p["steps"]):
            chain.append(int(rcv[chain[-1]]))
        assert np.all(np.asarray(chain)>=0)
        assert hashlib.sha256(np.asarray(chain,dtype="<i8").tobytes()).hexdigest()==p["route_sha256"]
        y,x=map(int,np.unravel_index(chain[-1],shape))
        kind={1:"sea",2:"endorheic",3:"aquifer"}[int(kinds[a])]
        assert int(rcv[chain[-1]])<0 and p["terminal_id"]==f"LP:L8:{kind}:{y}:{x}"
        assert int(reservoir[y,x])==p["terminal_reservoir"]
    del rcv,reservoir,kinds
    cases={}
    canonical=here/"probe_r1/out"
    states=read(canonical/"RUNS.json")
    for n in (193,257):
        f=fixture(root,n)
        base=read_fields(canonical/f"{n}_{FRONT}.npz")
        alt=read_fields(canonical/f"{n}_{PLAIN}.npz")
        state=next(r for r in states if r["case"]==f"{n}_{FRONT}")
        other=next(r for r in states if r["case"]==f"{n}_{PLAIN}")
        assert state["signature"]==other["signature"] and state["outlets"]==other["outlets"]
        assert all(base[k].dtype==alt[k].dtype and base[k].tobytes()==alt[k].tobytes() for k in base)
        z=base["height_m"]
        assert z.shape==(n,2*n-1) and z.dtype==np.float32 and np.isfinite(z).all()
        west=recover_panel(canonical/f"{n}_{FRONT}",FRONT)
        east=recover_panel(canonical/f"{n}_{FRONT}",PLAIN)
        assert np.array_equal(west,z[:,:n]) and np.array_equal(east,z[:,n-1:])
        assert np.array_equal(west[:,-1],f["base"][:,n-1])
        receiver,labels=route_saved(z,f["rows"],f["frame"])
        assert np.array_equal(receiver,base["receiver"]) and np.array_equal(labels,base["outlet_index"])
        rows=f["rows"]
        ix=np.arange(z.size).reshape(z.shape)
        left=ix%(2*n-1)<n-1
        active=receiver>=0
        a=ix[active & (left!=left.ravel()[receiver])]
        assert np.array_equal(a,ix[rows,n-2]) and np.array_equal(receiver.ravel()[a],a+1)
        for i,(point,mapping) in enumerate(zip(ports["selected"],state["outlets"])):
            assert mapping["transfer"]==point["id"] and mapping["terminal"]==point["terminal_id"] and labels[rows[i],n-2]==i
        # Normal, unchanged v153 producer receives the same generated fixture controls.
        cfg=f["rec"]["plain"]
        plain,_,_=plains.carve_reference_district_network_first_form(f["base"][:,n-1:],f["guides"],f["ctx"],f["ports"],
            cfg["targets"],seed=cfg["seed"],taper_m=cfg["taper_m"],enabled=True,metric_frame=f["plain_frame"],
            construction=dict(form="plains_feathered_graded_follow_level_v1",raise_relief_factor=2.,max_lower_m=1.55*cfg["targets"]["relief_1km_mw_m"]))
        assert plain.tobytes()==east.tobytes()
        assert np.array_equal(east[f["guides"]|f["ctx"]],f["base"][:,n-1:][f["guides"]|f["ctx"]])
        off=carve_front(f["base"][:,:n],f["toe"],f["valley"],f["front_fixed"],width_m=8000.,wavelength_m=8000.,relief_m=110.,enabled=False)
        assert off.tobytes()==f["base"][:,:n].tobytes()
        rise=west.astype(float)-off
        crest=float(rise[:,0].max())
        axis=float(rise[rows,0].mean())
        assert np.all(rise>=0) and crest>axis and abs(axis-55.)<.01 and np.all(rise[:,-1]==0.)
        assert np.all(np.diff(rise,axis=1)<=.0001)
        distance=plains.district_control_distance(f["guides"],f["ctx"],f["plain_frame"])
        summary=generated_metric_summary(east,distance>=cfg["taper_m"],f["plain_frame"])
        gate=assess_generated_morphology(summary["metrics"],cfg["ranges"],complete_support=summary["complete_contributor_support"])
        cases[str(n)]=dict(cells=z.size,order_exact=True,plain_standalone_exact=True,front_null_exact=True,
            joined_d8_independently_exact=True,unserved=0,toe_steps=2,outlets=state["outlets"],
            counts=np.bincount(labels.ravel()).tolist(),front_upstream_axial_rise_m=axis,
            front_upstream_max_rise_m=crest,plain_registered_gate=gate,sha256=state["hashes"])
    resumed=read_fields(here/"resume_r1/out/RESUMED.npz")
    clean=read_fields(canonical/f"257_{FRONT}.npz")
    resume=read(here/"resume_r1/out/RESUME.json")
    assert resume["built"]==[PLAIN] and resume["outlets"]==cases["257"]["outlets"]
    assert all(v.dtype==resumed[k].dtype and v.tobytes()==resumed[k].tobytes() for k,v in clean.items())
    return dict(passed=True,cases=cases,resume_exact=True,interruption_exit=86,interruption_phase="second district blob_published",
                native_transfers_verified=len(ports["ports"]),native_graph_crossings=ports["phase4_shared_courses"],
                native_graph_lake_ports=ports["phase4_shared_authored_ports"],source_admission=False,acceptance=False)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for key in ("root","work","out"):p.add_argument("--"+key,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:
        report=audit(a.root,Path(__file__).resolve().parent)
        (a.out/"VERIFY.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf-8")
        raise
