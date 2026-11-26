"""Test what the input chart itself drains to, separately from prescribed control lines."""
import argparse
from collections import Counter
import json
from pathlib import Path
import traceback
import numpy as np
from cearoi_metric_v1 import gc_km
from cearoi_s12_sheet_geom_v3 import sheet_geom


def check(out):
    d=Path(__file__).resolve().parent
    read=lambda path:json.loads(path.read_text(encoding="utf8"))
    b=read(d/"bind_r1/out/C2.json")
    with np.load(d/"chart_r2/out/CHART.npz") as f:
        z=f["parent_halo_m"]
        fixed=f["fixed"]
        sanctioned=f["sanctioned"]
        starts=f["route_starts"]
        required=f["route_next_halo"]
    h,w=fixed.shape
    sy,sx=b["subdivisions"]
    y0,y1,x0,x1=b["window"]
    H,W=b["shape"]
    geo=sheet_geom("lp",H,W)
    ig=np.arange((h+2)*(w+2),dtype=np.int32).reshape(h+2,w+2)
    successor=ig.copy()
    ds=[(i,j) for i in (-1,0,1) for j in (-1,0,1) if i or j]
    nc=x0+(np.arange(w)[None,:]-sx//2)/sx
    for first in range(0,h,96):
        end=min(first+96,h)
        nr=y0+(np.arange(first,end)[:,None]-sy//2)/sy
        lat,lon=geo.latlon(nr,nc)
        center=z[first+1:end+1,1:-1]
        sel=successor[first+1:end+1,1:-1]
        best=np.zeros_like(center)
        for dy,dx in ds:
            other_lat,other_lon=geo.latlon(nr+dy/sy,nc+dx/sx)
            distance=gc_km(lat,lon,other_lat,other_lon)
            grad=(center-z[first+1+dy:end+1+dy,1+dx:1+dx+w])/distance
            take=grad>best
            sel[take]=ig[first+1+dy:end+1+dy,1+dx:1+dx+w][take]
            best[take]=grad[take]
    local=ig[1:-1,1:-1]
    stop=successor[1:-1,1:-1]==local
    unexpected=stop&~sanctioned
    missing=sanctioned&~stop
    labels=successor.ravel()
    for _ in range(int(z.size).bit_length()):
        dest=labels[labels]
        if np.array_equal(dest,labels): break
        labels=dest
    assert np.array_equal(labels[labels],labels)
    # Identify deterministic failures inside the frozen region. A flow step
    # with an editable neighbor can potentially change in the actual run.
    held=np.pad(fixed,1,constant_values=True)
    interior=fixed.copy()
    for dy,dx in ds:
        interior&=held[1+dy:1+dy+h,1+dx:1+dx+w]
    native_graph=dict(b["graph"])
    def native_terminal(p):
        while native_graph[p]>=0:
            p=native_graph[p]
        return p
    def decode(fine):
        y,x=divmod(int(fine),w+2)
        return (y0+(y-1)//sy)*W+x0+(x-1)//sx
    native=np.load(d/"bind_r1/out/NATIVE.npz")
    origins=native["native_ids"]
    expected=native["terminal"]
    # A fine boundary exit still needs an external, native C2 continuation.
    # An exterior neighbor without an archived path is explicitly unbound.
    def fate(fine):
        p=decode(fine)
        return native_terminal(p) if p in native_graph else None
    actual_centers=labels[local[sy//2::sy,sx//2::sx]]
    actual=np.array([fate(v) or -1 for v in actual_centers.flat]).reshape(expected.shape)
    direct=labels[local]
    edge=(direct//(w+2)==0)|(direct//(w+2)==h+1)|(direct%(w+2)==0)|(direct%(w+2)==w+1)
    counts=Counter(map(int,direct[edge]))
    bysink=Counter()
    for p,count in counts.items():
        bysink[fate(p)]+=count
    errors=[]
    for item in b["witnesses"]:
        p=item["c2_trace"][0]
        y,x=divmod(p,W)
        end=int(actual_centers[y-y0,x-x0])
        errors.append(dict(l8=item["label"],native_expected=divmod(int(expected[y-y0,x-x0]),W),
            input_chart_terminus_yx=divmod(end,w+2),input_chart_c2_destination=divmod(fate(end),W) if fate(end) is not None else None))
    bad=fixed&unexpected&interior
    fine_origin=np.ravel_multi_index(np.divmod(starts,w),fixed.shape)
    recv=successor[1:-1,1:-1].ravel()[fine_origin]
    results=dict(interpolated_input_only=True,chart_cells=int(h*w),natural_internal_minima=int(stop.sum()),
        sanctioned_centers_without_raw_minimum=int(missing.sum()),additional_raw_minima=int(unexpected.sum()),
        additional_minima_with_all_neighbors_fixed=int(bad.sum()),fixed_traps_halo_yx=(np.argwhere(bad)+1).tolist(),
        native_centers_reaching_target_on_input=int((actual==expected).sum()),native_centers_total=origins.size,
        input_witnesses=errors,first_exits_fine=int(edge.sum()),exit_cells_without_bound_native_continuation=int(bysink[None]),
        designated_steps_also_raw_steepest=int((recv==required).sum()),designated_steps_total=len(starts),
        output="Only input elevations were routed. If raw input routes differ, the real operator must demonstrate actual control destinations on saved candidate heights.")
    (out/"INPUT_D8.json").write_text(json.dumps(results,indent=2)+"\n",encoding="utf8")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for k in ("root","out","work"):
        parser.add_argument("--"+k,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True)
    try:
        check(args.out)
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
