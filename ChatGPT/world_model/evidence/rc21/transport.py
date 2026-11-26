"""Exercise the actual producer calls, immutable float64 checkpoint and restart on D-55 fixtures."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import runpy
import shutil
import traceback

import numpy as np
from world_model.checkpoint import CheckpointStore
from world_model.manufactured_join import FRONT, PLAIN, dispatch, fixture
from world_model.refinement_feedback import _writer_lock
from pilot_input import apply_carver_delta, load_chart


def read(p):
    return json.loads(p.read_text(encoding="utf8"))

def digest(p):
    with p.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()

def write(p,obj):
    p.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf8")

def run_case(root,d,n,order,journal,hook=None):
    f=fixture(root,n)
    old=f["base"]
    # A sub-float32 elevation offset at each position exercises the real
    # join transport while giving both D-55 producers exactly their inputs.
    parent=np.nextafter(old.astype(float),np.inf)
    assert np.array_equal(parent.astype(np.float32),old)
    masks={FRONT:f["front_fixed"],PLAIN:f["ctx"]|f["guides"]}
    code=[d/"pilot_input.py",d/"transport.py",root/"ChatGPT/world_model/manufactured_join.py",
          root/"ChatGPT/world_model/collision_front.py",root/"v3_new_world/modeling/scripts/l3_plains_stage_v153.py"]
    sig=hashlib.sha256(json.dumps([n,[digest(p) for p in code],digest(d/"chart_r2/out/CHART.npz")]).encode()).hexdigest()
    store=CheckpointStore(journal,sig,max_blob_bytes=n*n*8+512,max_entries=2)
    surfs={}
    built=[]
    with _writer_lock(journal/"lock"):
        for record in store.recover():
            surfs[record["state"]["district"]]=np.load(journal/record["blob"]["path"],allow_pickle=False)
        for district in order:
            if district in surfs: continue
            col=slice(None,n) if district==FRONT else slice(n-1,None)
            shaped=dispatch(f,district)
            target=apply_carver_delta(parent[:,col],shaped,masks[district])
            assert target.dtype==np.float64 and target[masks[district]].tobytes()==parent[:,col][masks[district]].tobytes()
            buf=io.BytesIO()
            np.save(buf,target,allow_pickle=False)
            store.commit(buf.getvalue(),dict(district=district),on_phase=(lambda phase:hook(district,phase)) if hook else None)
            surfs[district]=target
            built.append(district)
    assert all(z.dtype==np.float64 for z in surfs.values())
    assert np.array_equal(surfs[FRONT][:,-1],surfs[PLAIN][:,0])
    surface=np.column_stack((surfs[FRONT][:,:-1],surfs[PLAIN]))
    route=runpy.run_path(str(d.parent/"mj21/verify.py"))["route_saved"]
    receivers,fates=route(surface,f["rows"],f["frame"])
    with np.load(d.parent/f"mj21/probe_r1/out/{n}_LP-E008.npz") as saved:
        assert np.array_equal(saved["height_m"],surface.astype(np.float32))
        # Fractional datum offsets can disambiguate exact ties on real input.
        # Compare every fate and report any intermediate receiver differences.
        same_dest=np.array_equal(saved["outlet_index"],fates)
        assert same_dest
        new_receivers=int(np.count_nonzero(saved["receiver"]!=receivers))
    hashes={k:hashlib.sha256(v.tobytes()).hexdigest() for k,v in
            (("surface_f64",surface),("receiver",receivers),("outlet",fates))}
    return dict(hashes=hashes,built=built,raw_fates_match_d55=same_dest,receiver_differences_from_d55=new_receivers)

def main(root,out):
    d=Path(__file__).resolve().parent
    job=out.parent.name
    order=(FRONT,PLAIN)
    if job=="prepare_r2":
        def interrupt(district,phase):
            if district==PLAIN and phase=="blob_published":
                write(out/"INTERRUPTED.json",dict(district=district,phase=phase,exit=86))
                os._exit(86)
        run_case(root,d,257,order,out/"journal",interrupt)
        raise AssertionError("Interrupted checkpoint not reached")
    if job=="prepare_r3":
        prior=read(d/"prepare_r2_owner.result.json")
        assert prior["exit_code"]==86 and prior["accounting"]["active_processes"]==0
        journal=out/"journal"
        shutil.copytree(d/"prepare_r2/out/journal",journal)
        assert len(list(journal.glob("commit-*.json")))==1
        replay=run_case(root,d,257,order[::-1],journal)
        assert replay["built"]==[PLAIN] and replay["hashes"]==read(d/"prepare_r1/out/TRANSPORT.json")["cases"]["257"][0]["hashes"]
        write(out/"RECOVERY.json",replay)
        return
    cases={}
    for n in (193,257):
        results=[run_case(root,d,n,o,out/f"{n}_{o[0]}") for o in (order,order[::-1])]
        assert results[0]["hashes"]==results[1]["hashes"]
        cases[n]=results
    chart=d/"chart_r2/out/CHART.npz"
    identity=read(d/"chart_r2/out/CHART.json")["chart_sha256"]
    base,fixed,own=load_chart(chart,identity)
    result=apply_carver_delta(base,base.astype(np.float32),fixed)
    assert result.tobytes()==base.tobytes()
    for zone in (8,24):
        sel=(own==zone)
        assert result[sel].tobytes()==base[sel].tobytes()
    damaged=base.astype(np.float32)
    i,j=np.argwhere(fixed)[0]
    damaged[i,j]+=1.
    try: apply_carver_delta(base,damaged,fixed)
    except ValueError as exc: assert "fixed control" in str(exc)
    else: raise AssertionError("Lost changed-control refusal")
    write(out/"TRANSPORT.json",dict(cases=cases,real_input_null_exact=int(base.size),changed_control_rejected=True,real_generation=False))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("root","work","out"):
        p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(exist_ok=True)
    try: main(a.root,a.out)
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
