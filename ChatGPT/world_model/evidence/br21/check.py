"""Read independently saved sections, both complete catchments and every required route."""
import argparse
from pathlib import Path
import traceback

import numpy as np

from world_model.evidence.sb21.check import member_sets, measured_edges
from world_model.evidence.sq21.axis import load_join, saved
from world_model.evidence.sq21.correct import write
from world_model.evidence.tv21.verify import local_drainage_area, routes, score, section_values

D = Path(__file__).resolve().parent


def run(root,out):
    pilot = D.parent/"tv21/fixtures_r1/out"
    archive = saved.read(D.parent/"tv21/checkpoint/RETENTION.json")
    spec = pilot/"FIXTURES.json"
    identity, = [r["sha256"] for r in archive["files"] if r["path"]==spec.relative_to(root).as_posix()]
    old = saved.read(saved.pinned(spec,identity))
    station = old["selected"]
    definition = saved.read(D/"fixture_r1/out/FIXTURES.json")
    reader,terrain,proof = load_join(root)
    full = (0,reader.h,0,reader.w)
    cells = reader.chart_indices(full)
    halo = reader.base.copy()
    halo[1:-1,1:-1] = terrain
    graph = reader.baseline.copy()
    reader.set_local(graph,halo,full)
    before_sinks = saved.resolve_terminals(graph)[cells]
    outlets = dict(floor=station["station_chart_yx"],seam=station["crossing_chart_yx"][0])
    baseline_sets = member_sets(reader,graph,cells,outlets)
    areas = {name:local_drainage_area(reader,graph,yx)["d02_area_km2"] for name,yx in outlets.items()}
    starts = {reader.fine_center(reader.native_id(row["origin_yx"]))
              for group in ("current_seam","historical_seam","immutable_exceptions","witnesses") for row in proof[group]}
    starts.update(int(cells[tuple(point)]) for point in outlets.values())
    required = np.array(sorted({node for start in starts for node in saved.walk(graph,start)}))
    hist = saved.read(D.parent/"sb21/checkpoint/RETENTION.json")
    old_hashes = {r["path"]:r["sha256"] for r in hist["files"]}
    overlap,results = {},[]
    for trial,case in zip(definition["cases"],old["cases"],strict=True):
        y0,y1,x0,x1 = bounds = case["bounds"]
        assert trial["bounds"]==bounds
        roi = np.s_[y0:y1,x0:x1]
        base,parent = terrain[roi],reader.base[1:-1,1:-1][roi]
        fixed = reader.chart["fixed"][roi].copy()
        fixed[[0,-1],:]=True
        fixed[:,[0,-1]]=True
        baseline_path = D.parent/f"sb21/fixture_r1/out/full_{case['name']}.npy"
        control = np.load(saved.pinned(baseline_path,old_hashes[baseline_path.relative_to(root).as_posix()]))
        expected_ramps = [200,*definition["active_ramps_m"]]
        assert [int(v) for v in trial["settings"]]==expected_ramps
        for ramp_s,record in trial["settings"].items():
            ramp = int(ramp_s)
            path = saved.pinned(D/"fixture_r1/out"/record["file"],record["sha256"])
            field = np.load(path,allow_pickle=False)
            assert field.shape==base.shape and field.dtype==base.dtype==np.float64
            assert field[fixed].tobytes()==base[fixed].tobytes()
            assert np.all(field>=base) and np.all(field<=np.maximum(base,parent+110.))
            assert (field.tobytes()==control.tobytes())==(ramp==200)
            if ramp in overlap:
                (a,b,c,d),small = overlap[ramp]
                region = np.s_[a-y0:b-y0,c-x0:d-x0]
                assert field[region].tobytes()==small.tobytes()
                different = field!=base
                different[region] = False
                assert not different.any()
            overlap[ramp] = bounds,field
            values,supports = section_values(field,reader,station["profile_chart_yx"],bounds)
            floor_y,floor_x = outlets["floor"]
            assert field[floor_y-y0,floor_x-x0]==base[floor_y-y0,floor_x-x0]
            sections = {}
            for half in (1000,2000):
                m = score(values,half)
                assert m["floor_offset_m"]==0
                for k in ("width_m","incision_m","floor_offset_m"):
                    assert abs(m[k]-record["dimensions"][str(half)][k])<1.e-7
                sections[str(2*half)] = m
            halo[1+y0:1+y1,1+x0:1+x1] = field
            candidate = graph.copy()
            reader.set_local(candidate,halo,(y0-1,y1+1,x0-1,x1+1))
            edges = measured_edges(reader,halo[y0:y1+2,x0:x1+2],(y0-1,y1+1,x0-1,x1+1))
            halo[1+y0:1+y1,1+x0:1+x1] = base
            assert edges["steepest"]["degrees"]<=30.+1.e-7
            routes_ok = routes(reader,candidate,proof,station,set(supports[40]),cells)
            assert np.array_equal(candidate[required],graph[required])
            assert np.array_equal(saved.resolve_terminals(candidate)[cells],before_sinks)
            current = member_sets(reader,candidate,cells,outlets)
            memberships = {}
            for k,(basin,chart_starts) in current.items():
                assert np.array_equal(basin,baseline_sets[k][0])
                assert np.array_equal(chart_starts,baseline_sets[k][1])
                memberships[k]=dict(d02_cells=int(basin.size),all_chart_starts=int(chart_starts.size),area_km2=areas[k])
            goals = dict(width_2km=181.<=sections["2000"]["width_m"]<=183.,
                        width_4km=181.<=sections["4000"]["width_m"]<=183.,
                        incision_2km=sections["2000"]["incision_m"]>=65.2)
            results.append(dict(size=case["name"],ramp_m=ramp,sections=sections,dimensional_aims=goals,
                reached_all_aims=all(goals.values()),edges=edges,routes=routes_ok,catchments=memberships,
                exact_required_route_nodes=int(required.size),fixed_and_rim_exact_count=int(fixed.sum()),
                all_chart_sinks_identical=True,receivers_changed=int(np.count_nonzero(candidate[cells]!=graph[cells])),
                near_axis_m={str((i-40)*50):values[i] for i in range(36,45)}))
    write(out/"CHECK.json",dict(passed_invariants=True,control_bit_exact=True,overlap_bit_exact=True,
          cases=results,active_ramps_m=definition["active_ramps_m"],attempt_27_held=True))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for key in ("root","work","out"):
        parser.add_argument("--"+key,type=Path,required=True)
    a=parser.parse_args()
    a.out.mkdir(exist_ok=True)
    try:
        run(a.root,a.out)
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
