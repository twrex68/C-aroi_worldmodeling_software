"""Separate immovable endpoint conflicts from conflicts on a particular native path."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def scope(root,out):
    d=Path(__file__).resolve().parent
    b=read(d/"native_r2/out/BINDING.json")
    v=read(d/"verify_r1/out/VERIFY.json")
    parent=np.load(root/b["sources"]["parent"]["path"],mmap_mode="r")
    H,W=parent.shape
    y0,y1,x0,x1=b["window_y0_y1_x0_x1"]
    with np.load(d/"verify_r1/out/BOUND_CONTROLS.npz") as pack:
        rec=pack["receiver_flat"]
        fixed=pack["required_fixed"]
        protected=pack["protected"]
    def inside(y,x):
        return y0<=y<y1 and x0<=x<x1
    yy,xx=np.mgrid[y0:y1,x0:x1]
    ids=yy*W+xx
    fixed_starts={int(p):int(p) for p in ids[fixed]}
    for donor,receiver in b["incoming_arcs"]:
        fixed_starts[donor]=receiver
    contradictions=[]
    for start,current in fixed_starts.items():
        y,x=divmod(current,W)
        for _ in range(rec.size+1):
            if not inside(y,x) or rec[y-y0,x-x0]<0:
                break
            y,x=divmod(int(rec[y-y0,x-x0]),W)
        else:
            raise ValueError("Native loop")
        dest=y*W+x
        if start!=dest and parent.flat[dest]>=parent.flat[start]:
            contradictions.append(dict(start_yx=list(divmod(start,W)),exit_or_terminal_yx=[y,x],
                start_m=float(parent.flat[start]),end_m=float(parent.flat[dest]),rise_m=float(parent.flat[dest]-parent.flat[start])))
    for p in b["routing_paths"]:
        assert p["donor_m"]>p["receiver_m"]>p["terminal_native_m"]
    incoming_bad=[a for a in v["exterior_in"] if a["receiver_m"]>=a["donor_m"]]
    outgoing_bad=[a for a in v["exterior_out"] if a["receiver_m"]>=a["donor_m"]]
    # Check exceptions at both D-55 chains. A selected pair may descend overall
    # while forcing an uphill link between other fixed points on its exact route.
    pairs=[]
    for path in b["routing_paths"]:
        refs=[(tuple(yx),z) for yx,z in zip(path["native_yx"],path["elevations_m"]) if fixed[yx[0]-y0,yx[1]-x0]]
        pairs.append(dict(reservoir=path["reservoir"],fixed_points=len(refs),
            fixed_obstructions=[dict(a=a,b=c,rise_m=t-z) for (a,z),(c,t) in zip(refs,refs[1:]) if t>=z]))
    district_locks={}
    with np.load(root/b["sources"]["partition"]["path"]) as layer:
        classes=layer["cls"]
        lakes=layer["lake_id"]
    with np.load(root/b["sources"]["blocks"]["path"]) as layer:
        index=layer["instance"]
    with np.load(root/b["sources"]["uplift"]["path"]) as layer:
        stage=layer["protect"]
    with np.load(root/b["sources"]["v13_aux"]["path"]) as layer:
        lake_bit=(layer["protect"]&1)!=0
    for i in (8,24):
        locked=struct=total=0
        for y,x in zip(*np.where(index==i)):
            block=np.s_[96*y:96*(y+1),96*x:96*(x+1)]
            c=classes[block]
            wet=np.isin(c,[0,1,2])|(lakes[block]>0)
            seal=lake_bit[block]&(~wet)&(c!=3)
            structural=~np.isin(c,[6,8,12])
            fixed_block=structural|wet|(c==3)|stage[block]|seal
            locked+=int(fixed_block.sum())
            struct+=int(structural.sum())
            total+=c.size
        assert total==b["whole_districts"][str(i)]["cells"]
        district_locks[str(i)]=dict(cells=total,contact_ineligible=struct,union_protected_if_contract_applied=locked)
    n=int(np.prod(b["pilot_shape"]))
    report=dict(status="CONDITIONAL_PROPOSAL_HELD",approved=False,attempt_consumed=False,authority="D-56 scope only",
        inputs={k:sha(d/k) for k in ["native_r2/out/BINDING.json","native_r2/out/NATIVE.npz","verify_r1/out/VERIFY.json",
                                     "verify_r1/out/BOUND_CONTROLS.npz","measure_r1/out/MEASURES.json"]},
        contact=b["contact"],half_open_native_window_y0_y1_x0_x1=b["window_y0_y1_x0_x1"],
        projection="Same LP native sheet affine orientation and footprint, odd subdivisions align each native center to one high-resolution sample. D8 uses the physical two-vector metric.",
        districts=["LP-E008 D02 front","LP-E024 D09 A1"],pilot_shape=b["pilot_shape"],main_cells=n,
        sampling_subdivisions_yx=b["subdivisions_yx"],max_steps_m=b["maximum_step_m"],fixed_native_cells=int(fixed.sum()),
        structural_or_stage_protected=int(protected.sum()),district_protection_context=district_locks,
        fixed_sequence_conflicts=len(v["distinct_fixed_stage_obstructions"]),boundary_in_nondescending=incoming_bad,
        boundary_out_nondescending=outgoing_bad,immutable_start_to_assigned_exit_conflicts=contradictions,
        selected_path_fixed_tests=pairs,
        proposed_resources=dict(real_attempts=1,review_layouts=1,automatic_retries=0,owned_round_seconds=900,
            generation_seconds=600,independent_readback_seconds=180,review_seconds=120,ram_bytes_per_worker=8589934592,
            cpu_count=4,numerical_threads=1,min_free_disk_bytes=68719476736,retained_bytes_from_existing_allowance=350000000,
            prior_raw_stage_estimate_52_bytes_per_cell=52*n,full_lp=False),
        preconditions=[
            "Author selects the controlling drainage and elevation contract. Replay every required fixed pair at strictly decreasing height before charging an attempt. Retain original protected heights and named terminal identities.",
            "Resolve all 62 native cross-district transfers, 82 incoming and 42 outgoing arcs and 45 internal terminals on the real chart; protect the resolved exterior continuation. Verify per-cell projected masks independently.",
            "Qualify the D02 front reference response or separately authorize a diagnostic prototype with its screening limitations. D09 A1 stays subject to its existing controls. Decision 7 real dispatch must be addressed for this crop.",
            "Build an identity-pinned real chart adapter and preflight its two tile orders and crash recovery on fixtures. Present the implementable request and exact hashes before release."],
        independent_readback=["Reopen saved terrain, reproduce source controls and protected samples, outside unchanged.",
            "Measure direct neighbor descent and trace all cells to the authorized native ports and terminal identities; preserve fixed water and boundary elevations.",
            "Compare both contributors on the common toe and classify D02 width/incision and D09 registered measures on complete support. Show one native/50 m comparison sheet."],
        recommended_decision="Authorize read-only reconciliation of current parent and provisional L8 fates with protected native stages; withhold attempt 24 until a compatible routing contract exists.")
    assert all([len(v["native_seam"])==62,len(v["exterior_in"])==82,len(v["exterior_out"])==42,len(v["within_patch_terminals"])==45])
    (out/"REQUEST.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf8")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for key in ("root","work","out"):
        p.add_argument("--"+key,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(exist_ok=True)
    try:
        scope(args.root,args.out)
    except Exception:
        import traceback
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
