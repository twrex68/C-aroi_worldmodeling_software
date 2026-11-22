"""Read back strict physical receivers, contributing sets and measured sections."""
import argparse
from pathlib import Path
import traceback

import numpy as np

from world_model.evidence.br21.fixture import retained_record
from world_model.evidence.sb21.check import measured_edges,member_sets
from world_model.evidence.sq21.axis import load_join,saved
from world_model.evidence.sq21.correct import write
from world_model.evidence.tv21.verify import local_drainage_area,routes,score,section_values

D=Path(__file__).resolve().parent


def run(root,out):
    spec=retained_record(root,"tv21","fixtures_r1/out/FIXTURES.json")
    br=retained_record(root,"br21","fixture_r1/out/FIXTURES.json")
    dirname=saved.read(D/"CONTROL.json").get("verify_trial","fixture_r2")
    second=saved.read(D/dirname/"out/TRIAL.json")
    first=saved.read(D/"fixture_r1/out/TRIAL.json")
    assert all(c["solver"]["status"]==2 and "file" not in c for c in first["cases"])
    station=spec["selected"]
    reader,terrain,proof=load_join(root)
    halo=reader.base.copy()
    halo[1:-1,1:-1]=terrain
    full=(0,reader.h,0,reader.w)
    chart=reader.chart_indices(full)
    graph=reader.baseline.copy()
    reader.set_local(graph,halo,full)
    sinks=saved.resolve_terminals(graph)[chart]
    outlets=dict(floor=station["station_chart_yx"],seam=station["crossing_chart_yx"][0])
    before=member_sets(reader,graph,chart,outlets)
    original_areas={k:local_drainage_area(reader,graph,p)["d02_area_km2"] for k,p in outlets.items()}
    starts={reader.fine_center(reader.native_id(row["origin_yx"])) for group in
            ("current_seam","historical_seam","immutable_exceptions","witnesses") for row in proof[group]}
    starts.update(int(chart[tuple(p)]) for p in outlets.values())
    protected=np.array(sorted({n for s in starts for n in saved.walk(graph,s)}))
    prior=None
    records=[]
    for case,src,trial in zip(spec["cases"],br["cases"],second["cases"],strict=True):
        y0,y1,x0,x1=bounds=case["bounds"]
        assert bounds==trial["bounds"]==src["bounds"]
        roi=np.s_[y0:y1,x0:x1]
        control=src["settings"]["50"]
        old=np.load(saved.pinned(D.parent/"br21/fixture_r1/out"/control["file"],control["sha256"]))
        null=np.load(saved.pinned(D/dirname/"out"/trial["null_file"],control["sha256"]))
        assert null.tobytes()==old.tobytes()
        field=np.load(saved.pinned(D/dirname/"out"/trial["file"],trial["sha256"]))
        assert old.dtype==field.dtype==np.float64 and field.shape==old.shape
        fixed=reader.chart["fixed"][roi].copy()
        fixed[[0,-1],:]=True
        fixed[:,[0,-1]]=True
        assert field[fixed].tobytes()==terrain[roi][fixed].tobytes()
        assert np.all(field>=terrain[roi]) and np.all(field<=np.maximum(terrain[roi],reader.base[1:-1,1:-1][roi]+110.))
        sy,sx=station["station_chart_yx"]
        assert field[sy-y0,sx-x0]==terrain[sy,sx]
        if prior is not None:
            (a,b,c,d),small=prior
            inner=np.s_[a-y0:b-y0,c-x0:d-x0]
            assert field[inner].tobytes()==small.tobytes()
            changed=field!=terrain[roi]
            changed[inner]=False
            assert not changed.any()
        prior=bounds,field
        values,stencils=section_values(field,reader,station["profile_chart_yx"],bounds)
        measures={str(2*h):score(values,h) for h in (1000,2000)}
        assert all(m["floor_offset_m"]==0 for m in measures.values())
        halo[1+y0:1+y1,1+x0:1+x1]=field
        new=graph.copy()
        reader.set_local(new,halo,(y0-1,y1+1,x0-1,x1+1))
        edges=measured_edges(reader,halo[y0:y1+2,x0:x1+2],(y0-1,y1+1,x0-1,x1+1))
        halo[1+y0:1+y1,1+x0:1+x1]=terrain[roi]
        cert=routes(reader,new,proof,station,set(stencils[40]),chart)
        assert np.array_equal(new[protected],graph[protected])
        assert np.array_equal(saved.resolve_terminals(new)[chart],sinks)
        current=member_sets(reader,new,chart,outlets)
        membership={}
        for k,(ds,cs) in current.items():
            assert np.array_equal(ds,before[k][0]) and np.array_equal(cs,before[k][1])
            membership[k]=dict(d02_members=len(ds),chart_members=len(cs),area_km2=original_areas[k])
        def point(n):
            row,col=divmod(int(n),reader.context_w)
            return [row-reader.cy,col-reader.cx]
        divide=[]
        for py,px in ((sy-1,sx),(sy+1,sx),(sy+2,sx),(sy+2,sx-1)):
            n=int(chart[py,px])
            divide.append(dict(donor=[py,px],prior_receiver=point(graph[n]),saved_receiver=point(new[n])))
        goals=dict(width_2km=181<=measures["2000"]["width_m"]<=183,
                   width_4km=181<=measures["4000"]["width_m"]<=183,depth_2km=measures["2000"]["incision_m"]>=65.2,
                   slope_cap=edges["steepest"]["degrees"]<=30.)
        records.append(dict(name=case["name"],dimensions=measures,edges=edges,targets=goals,
            fixed_and_rim_count=int(fixed.sum()),saved_height_sha256=trial["sha256"],
            exact_required_nodes=len(protected),all_terminal_assignments_exact=True,routes=cert,memberships=membership,
            null_bit_exact=True,divide_witnesses=divide,section_elevations_m=values,changed_from_attempt26=int(np.count_nonzero(field!=terrain[roi])),
            changed_from_prior_bank=int(np.count_nonzero(field!=old)),solver_status=trial["solver"]["status"]))
    write(out/"CHECK.json",dict(verified=True,all_targets_met=all(all(r["targets"].values()) for r in records),
        overlap_bit_exact=True,trial=dirname,cases=records,attempt_27_held=True))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("root","work","out"):
        p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(exist_ok=True)
    try:
        run(a.root,a.out)
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
