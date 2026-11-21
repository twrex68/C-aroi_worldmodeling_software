"""Independent readback of the two committed-to-disk analytical surfaces."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy import ndimage
import cearoi_metric_v1 as metric
import l3_plains_stage_v153 as producer
from world_model.district_descriptors_v5 import generated_metric_summary
from world_model.district_carver import NETWORK_FIELD_DTYPES, assess_generated_morphology


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def measured_fall(base, frame):
    # Long central differences on retained float32 heights suppress storage
    # quantization. Use independent arcs on the native parallel and meridian.
    n = base.shape[0]
    rows = np.unique(np.linspace(16,n-17,31,dtype=int))
    cols = np.unique(np.linspace(16,n-17,31,dtype=int))
    ii,jj = np.ix_(rows,cols)
    lat = np.radians(frame["lat_n"]-(ii+.5)*frame["dlat_deg"])
    dy = 32*frame["dlat_deg"]*metric.KM_PER_DEG
    dx = 32*frame["dlon_deg"]*metric.KM_PER_DEG*np.cos(lat)
    south = (base[ii+16,jj].astype(float)-base[ii-16,jj])/dy
    east = (base[ii,jj+16].astype(float)-base[ii,jj-16])/dx
    falls = np.hypot(south,east)
    return dict(samples=falls.size, min=float(falls.min()), median=float(np.median(falls)),
                max=float(falls.max()), decreases_southeast=bool((south<0).all() and (east<0).all()),
                tolerance_m_per_km=.00005)


def audit(here, root, job, n):
    folder = here/job/"out"
    state = read(folder/"RESULT.json")
    config = read(folder/"SCOPE.json")
    scope = config["scope"]
    frame = scope["metric_frame"]
    gate_path = root/"ChatGPT/world_model/profiles/level_plain_registered_ranges_v1.json"
    assert sha(gate_path) == config["registered_sha256"] == "7166563779e6c1dfed7b663fd48127803d60415ef87582a04e87bec8e9990568"
    assert sha(folder/"FIELDS.npz") == state["archive_sha256"]
    assert frame["H"] == frame["W"] == n and scope["main_shape"] == [n,n]
    with np.load(folder/"FIELDS.npz",allow_pickle=False) as fields:
        assert set(fields.files)==set(NETWORK_FIELD_DTYPES)
        for k,dtype in NETWORK_FIELD_DTYPES.items():
            arr = fields[k]
            assert arr.shape==(n,n) and str(arr.dtype)==dtype
        z,base,low,high,mask,receiver = (fields[k] for k in ("height_m","baseline_m","lower_m","upper_m","measurement_mask","receiver"))
        context=np.zeros(z.shape,bool)
        context[[0,-1],:]=True
        context[:,[0,-1]]=True
        ports=np.zeros(z.shape,bool)
        ports[-1,:]=True
        assert not fields["authored_fixed"].any() and np.array_equal(context,fields["context_fixed"])
        assert np.array_equal(ports,fields["outlets"])
    fall=measured_fall(base,frame)
    assert fall["decreases_southeast"] and max(abs(fall[k]-.060) for k in ("min","max"))<=fall["tolerance_m_per_km"]
    # In a finite grid, if every nonport has a strictly lower D8 neighbour
    # every descending path terminates at a port. Also trace every saved D8
    # receiver to a terminal independently by pointer doubling.
    minimum=ndimage.minimum_filter(z,size=3,mode="constant",cval=np.inf)
    sinks=(minimum>=z)&~ports
    nodes=np.arange(z.size,dtype=np.int32)
    nxt=receiver.ravel().copy()
    nonport=~ports.ravel()
    assert (nxt[nonport]>=0).all() and (nxt[nonport]<z.size).all()
    source=nodes[nonport]
    dst=nxt[nonport]
    adjacent=bool((np.abs(source//n-dst//n)<=1).all() and (np.abs(source%n-dst%n)<=1).all())
    strict=bool((z.ravel()[dst]<z.ravel()[source]).all())
    nxt[ports.ravel()]=nodes[ports.ravel()]
    for _ in range(z.size.bit_length()):
        nxt=nxt[nxt]
    unreached=int((~ports.ravel()[nxt]).sum())
    distance=producer.district_control_distance(np.zeros(z.shape,bool),context,frame)
    assert np.array_equal(mask,distance>=1000.) and np.isfinite(z).all()
    summary=generated_metric_summary(z,mask,frame,execution_scope=scope)
    gate=assess_generated_morphology(summary["metrics"],read(gate_path)["referee_ranges"],
                                     complete_support=summary["complete_contributor_support"])
    delta=z.astype(float)-base
    limit=config["targets"]["relief_1km_mw_m"]*2.
    lower=config["construction"]["max_lower_m"]
    checks=dict(gate_reproduces=gate==state["gate"],all_ranges=gate["passed"],full_support=summary["complete_contributor_support"],
          all_measurements_reproduce=summary["metrics"]==state["summary"]["metrics"],
          terrain_custody=np.array_equal(z[context],base[context]),
          limits=bool((low<=z).all() and (z<=high).all() and delta.max()<=limit+.0001 and delta.min()>=-lower-.0001),
          raw_d8_no_nonport_sink=not bool(sinks.any()),saved_edges_adjacent=adjacent,saved_edges_strict=strict,all_reach_port=unreached==0)
    metrics={k:v["value"] for k,v in gate["comparisons"].items()}
    return dict(passed=all(checks.values()),checks=checks,referee=metrics,fall_m_per_km=fall,
        cells=z.size,ports=int(ports.sum()),fixed=int(context.sum()),eligible=int(mask.sum()),cells_unserved=unreached,
        maximum_distance_to_fixed_km=float(distance.max()/1000),distance_to_fixed_p10_p50_p90_km=(np.quantile(distance[~context],[.1,.5,.9])/1000).tolist(),
        mean_rise_eligible_m=float(delta[mask].mean()),physical_centre_spans_km=config["centre_spans_km"],
        channel_repairs={k:state["generation"][k] for k in ("lifted_pits","breached_cells")})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("root","work","out"):
        p.add_argument("--"+name,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    here=Path(__file__).resolve().parent
    cases={j:audit(here,args.root,j,n) for j,n in (("plane50",1001),("plane100",2001))}
    result=dict(passed=all(c["passed"] for c in cases.values()),cases=cases,real_frame_executed=False)
    (args.out/"VERIFY.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    if not result["passed"]:
        raise SystemExit(1)
