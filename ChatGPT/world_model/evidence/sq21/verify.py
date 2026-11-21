"""Independent readback of each saved D02 fixture against the unchanged attempt 26 surroundings."""
import argparse
import json
from pathlib import Path
import traceback

import numpy as np
from cearoi_metric_v1 import gc_km
from axis import D, OFFSETS, load_join, prior, saved


def bits(a, b):
    return a.dtype == b.dtype and a.shape == b.shape and a.tobytes() == b.tobytes()


def section_offsets(reader, start, stop, row, column):
    sy, sx = reader.sy, reader.sx
    y=reader.y0+(np.arange(start,stop)-sy//2)/sy
    origin=reader.y0+(row-sy//2)/sy
    x=reader.x0+(column-sx//2)/sx
    return np.sign(y-origin)*1000*gc_km(*reader.geom.latlon(y,x),*reader.geom.latlon(origin,x))


def verify(root):
    reader, terrain, old = load_join(root)
    bounds_all=(0,reader.h,0,reader.w)
    original_halo=reader.base.copy()
    original_halo[1:-1,1:-1]=terrain
    original_graph=reader.baseline.copy()
    reader.set_local(original_graph, original_halo, bounds_all)
    ids=reader.chart_indices(bounds_all)
    original_fates=saved.resolve_terminals(original_graph)[ids]
    roster={int(row["context_yx"][0]*reader.context_w+row["context_yx"][1]) for row in old["routing"]["terminals"]}
    assert set(map(int,np.unique(original_fates)))==roster
    groups={k:old[k] for k in ("current_seam","historical_seam","witnesses","immutable_exceptions")}
    mode=D/"correct_r1/out"
    definition=saved.read(mode/"CORRECT.json")
    for rel, sha in definition["source_sha256"].items():
        saved.pinned(root/rel,sha)
    checked=[]
    overlapping={}
    for case in definition["window_cases"]:
        y0,y1,x0,x1 = case["bounds"]
        roi=np.s_[y0:y1,x0:x1]
        orig=terrain[roi]
        raw_parent=reader.base[1:-1,1:-1][roi]
        primary=reader.chart["fixed"][roi]
        ring=np.zeros(orig.shape, bool)
        ring[[0,-1],:]=True
        ring[:,[0,-1]]=True
        control=primary|ring
        with np.load(saved.pinned(mode/case["input_file"],case["input_sha256"]),allow_pickle=False) as data:
            assert bits(orig,data["baseline"]) and bits(raw_parent,data["parent"]) and bits(control,data["fixed"])
            assert bits(original_halo[y0:y1+2,x0:x1+2],data["halo"])
            assert np.array_equal(data["bounds"],case["bounds"])
        assert orig.size<=262144 and case["null_bit_exact"]
        import hashlib
        assert hashlib.sha256(orig.tobytes()).hexdigest()==case["null_sha256"]
        row, column=case["axis_chart_row"], case["station_chart_col"]
        dx=section_offsets(reader,y0,y1,row,column)
        col=column-x0
        baseline_profile=prior.add_row(np.interp(OFFSETS, dx, orig[:,col]))
        assert baseline_profile==case["baseline_profile"]
        for setting, receipt in case["settings"].items():
            z=np.load(saved.pinned(mode/receipt["file"],receipt["sha256"]),allow_pickle=False)
            assert z.shape==orig.shape and z.dtype==np.float64
            profile=prior.add_row(np.interp(OFFSETS,dx,z[:,col]))
            assert profile==receipt["profile"]
            fixed_diff=np.count_nonzero(z[control].view(np.uint64)!=orig[control].view(np.uint64))
            legal=np.isfinite(z)&(z>=raw_parent)&(z<=orig)
            halo=original_halo.copy()
            halo[1+y0:1+y1,1+x0:1+x1]=z
            graph=original_graph.copy()
            reader.set_local(graph,halo,(max(0,y0-1),min(reader.h,y1+1),max(0,x0-1),min(reader.w,x1+1)))
            fates=saved.resolve_terminals(graph)[ids]
            terminals, counts=np.unique(fates,return_counts=True)
            unserved=[(int(k),int(n)) for k,n in zip(terminals,counts) if reader.sink_info(k)["status"]!="sanctioned_sink"]
            failed={}
            same_arcs={}
            for name, donors in groups.items():
                missed=[]
                matched=0
                for rec in donors:
                    start=reader.fine_center(reader.native_id(rec["origin_yx"]))
                    path=saved.walk(graph,start)
                    if reader.sink_info(path[-1])["native_footprint_yx"]!=rec["candidate_terminal_yx"]:
                        missed.append(rec["origin_yx"])
                    arc=reader.describe_arc(reader.crossing(path))
                    if arc==rec["candidate_first_contact_arc"]:
                        matched+=1
                failed[name]=missed
                same_arcs[name]=matched
            special=old["mandatory_donor"]
            path=saved.walk(graph,reader.fine_center(reader.native_id(special["origin_yx"])))
            crossing=[r["chart_yx"] for r in reader.describe_arc(reader.crossing(path))]
            mandatory=crossing==special["required_crossing_chart_yx"]
            different=int(np.count_nonzero(fates!=original_fates))
            key=(case["axis"],setting)
            overlap=None
            if key in overlapping:
                sy,ey,sx,ex,smaller=overlapping[key]
                overlap=bits(z[sy-y0:ey-y0,sx-x0:ex-x0],smaller)
            else:
                overlapping[key]=(y0,y1,x0,x1,z)
            changed=int(np.count_nonzero(z!=orig))
            is_ok=bool(not unserved and not any(failed.values()) and mandatory and legal.all() and not fixed_diff and overlap is not False)
            checked.append(dict(case=case["name"],axis=case["axis"],setting=setting,size=case["size"],cells=z.size,
                file_sha256=receipt["sha256"],changed_cells=changed,protected=int(control.sum()),primary_fixed=int(primary.sum()),
                fixed_violations=int(fixed_diff),height_violations=int(legal.size-legal.sum()),all_chart_unserved_cells=sum(n for _,n in unserved),
                unserved_terminals=unserved,different_destinations_across_chart=different,
                changed_native_center_destinations=int(np.count_nonzero((fates!=original_fates)[reader.sy//2::reader.sy,reader.sx//2::reader.sx])),
                saved_chart_sinks=len(terminals),seam_failures=failed,unchanged_first_crossings=same_arcs,
                mandatory_crossing=mandatory,equal_shared_area=overlap,profile=profile["measure"],passes_physical_and_control_requirements=is_ok))
    assert len(checked)==8 and all(x["changed_cells"]==0 for x in checked if x["axis"]=="north")
    return dict(verified_source=old["terrain"]["file_sha256"],full_generation=False,reference_cells=terrain.size,results=checked,
                all_physical_and_controls_pass=all(x["passes_physical_and_control_requirements"] for x in checked))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for key in ("root","work","out"):
        parser.add_argument("--"+key, type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True)
    try:
        (args.out/"VERIFY.json").write_text(json.dumps(verify(args.root),indent=2,allow_nan=False)+"\n",encoding="utf8")
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
