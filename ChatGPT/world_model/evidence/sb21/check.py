"""Verify the persisted fixture elevations against the original LP join and graph."""
import argparse
import hashlib
import traceback
from pathlib import Path

import numpy as np

from cearoi_metric_v1 import gc_km
from world_model.evidence.sq21.axis import load_join, saved, upstream_front
from world_model.evidence.sq21.correct import write
from world_model.evidence.tv21.find import position
from world_model.evidence.tv21.verify import local_drainage_area, routes, score, section_values

D = Path(__file__).resolve().parent


def member_sets(reader, graph, cells, outlets):
    membership = {}
    for name, chart_point in outlets.items():
        origin = int(cells[tuple(chart_point)])
        local = np.sort(upstream_front(reader,graph,origin)[0])
        # Make the named outlet absorbing, and resolve every saved chart start
        # in the full context so paths entering from other districts count too.
        absorbing = graph.copy()
        absorbing[origin] = origin
        reaches = saved.resolve_terminals(absorbing)[cells] == origin
        membership[name] = (local, np.flatnonzero(reaches))
    return membership


def measured_edges(reader, field, bounds):
    y0,y1,x0,x1 = bounds
    yy,xx = np.indices(field.shape)
    lat,lon = position(reader,yy+y0,xx+x0)
    steepest = None
    largest = None
    for dy,dx in ((1,0),(0,1),(1,1),(1,-1)):
        valid = (yy+dy<field.shape[0]) & (xx+dx>=0) & (xx+dx<field.shape[1])
        y,x = yy[valid],xx[valid]
        a,b = (y,x),(y+dy,x+dx)
        distance = 1000.*gc_km(lat[a],lon[a],lat[b],lon[b])
        difference = abs(field[a]-field[b])
        angle = np.rad2deg(np.arctan2(difference,distance))
        def result(i):
            return dict(degrees=float(angle[i]), height_change_m=float(difference[i]),
                        distance_m=float(distance[i]), chart_yx=[
                        [int(y[i]+y0),int(x[i]+x0)],[int(y[i]+dy+y0),int(x[i]+dx+x0)]])
        by_angle,by_height = result(angle.argmax()),result(difference.argmax())
        if steepest is None or steepest["degrees"]<by_angle["degrees"]:
            steepest = by_angle
        if largest is None or largest["height_change_m"]<by_height["height_change_m"]:
            largest = by_height
    return dict(steepest=steepest, largest_vertical_step=largest)


def run(root, out):
    pilot = D.parent/"tv21/fixtures_r1/out"
    inventory = saved.read(D.parent/"tv21/checkpoint/RETENTION.json")
    hashes = {e["path"]:e["sha256"] for e in inventory["files"]}
    p = pilot/"FIXTURES.json"
    source = saved.read(saved.pinned(p,hashes[p.relative_to(root).as_posix()]))
    station = source["selected"]
    reader,terrain,proof = load_join(root)
    halo = reader.base.copy()
    halo[1:-1,1:-1] = terrain
    full = (0,reader.h,0,reader.w)
    graph = reader.baseline.copy()
    reader.set_local(graph,halo,full)
    cells = reader.chart_indices(full)
    before_sinks = saved.resolve_terminals(graph)[cells]
    outlets = dict(floor=station["station_chart_yx"], seam=station["crossing_chart_yx"][0])
    before = member_sets(reader,graph,cells,outlets)
    assert len(before["floor"][0]) == 65 and len(before["seam"][0]) == 264
    baseline_areas = {k:local_drainage_area(reader,graph,yx) for k,yx in outlets.items()}
    subjects = {reader.fine_center(reader.native_id(row["origin_yx"]))
                for group in ("current_seam","historical_seam","immutable_exceptions","witnesses") for row in proof[group]}
    subjects.add(int(cells[tuple(outlets["floor"])]))
    protected_arcs = np.array(sorted({n for start in subjects for n in saved.walk(graph,start)}))
    definition = saved.read(D/"fixture_r1/out/FIXTURES.json")
    cases,overlap = [],{}
    for case,original in zip(definition["cases"],source["cases"],strict=True):
        y0,y1,x0,x1 = bounds = case["bounds"]
        assert original["bounds"]==bounds
        roi = np.s_[y0:y1,x0:x1]
        base = terrain[roi]
        fixed = reader.chart["fixed"][roi].copy()
        fixed[[0,-1],:] = True
        fixed[:,[0,-1]] = True
        parent = reader.base[1:-1,1:-1][roi]
        for label,record in case["settings"].items():
            field = np.load(saved.pinned(D/"fixture_r1/out"/record["file"],record["sha256"]),allow_pickle=False)
            assert field.dtype == base.dtype == np.float64 and field.shape == base.shape
            assert field[fixed].tobytes() == base[fixed].tobytes()
            assert np.all(field>=base) and np.all(field<=np.maximum(base,parent+110.))
            assert (field.tobytes()==base.tobytes()) == (label=="null")
            if label in overlap:
                (a,b,c,d), smaller = overlap[label]
                inner = np.s_[a-y0:b-y0,c-x0:d-x0]
                assert field[inner].tobytes()==smaller.tobytes()
                different = field!=base
                different[inner] = False
                assert not different.any()
            overlap[label] = bounds,field
            values,stencils = section_values(field,reader,station["profile_chart_yx"],bounds)
            measures = {}
            delta = field-base
            sample_rises = {}
            for i in (38,42):
                support = tuple((np.array(stencils[i])-[y0,x0]).T)
                assert not fixed[support].any()
                sample_rises[str(50*i-2000)] = dict(contributor_uplifts_m=delta[support].tolist(),
                    interpolated_rise_m=values[i]-station["profile_elev_m"][i])
            if label != "null":
                assert all(v["interpolated_rise_m"]>0 for v in sample_rises.values())
            for half in (1000,2000):
                m = score(values,half)
                assert m["floor_offset_m"] == 0.
                for k in ("width_m","incision_m","floor_offset_m"):
                    assert abs(m[k]-record["dimensions"][str(half)][k]) < 1.e-7
                measures[str(half*2)] = m
            halo[1+y0:1+y1,1+x0:1+x1] = field
            candidate = graph.copy()
            reader.set_local(candidate,halo,(y0-1,y1+1,x0-1,x1+1))
            # Include every edge across the crop rim, in the original terrain context.
            edges = measured_edges(reader,halo[y0:y1+2,x0:x1+2],(y0-1,y1+1,x0-1,x1+1))
            old_a,old_b = (2508-y0,380-x0),(2508-y0,381-x0)
            old_distance = 1000.*gc_km(*position(reader,2508,380),*position(reader,2508,381))
            difference = float(abs(field[old_a]-field[old_b]))
            halo[1+y0:1+y1,1+x0:1+x1] = base
            assert edges["steepest"]["degrees"]<=30.+1.e-7
            cert = routes(reader,candidate,proof,station,set(stencils[40]),cells)
            assert np.array_equal(candidate[protected_arcs],graph[protected_arcs])
            assert np.array_equal(saved.resolve_terminals(candidate)[cells],before_sinks)
            current = member_sets(reader,candidate,cells,outlets)
            catchments = {}
            for key,(basin,chart_origins) in current.items():
                assert np.array_equal(basin,before[key][0]) and np.array_equal(chart_origins,before[key][1])
                catchments[key] = dict(d02_cells=int(basin.size),all_chart_starts=int(chart_origins.size),
                    d02_area_km2=baseline_areas[key]["d02_area_km2"],
                    chart_members_sha256=hashlib.sha256(chart_origins.astype("<i8").tobytes()).hexdigest())
            cases.append(dict(size=case["name"],setting=label,dimensions=measures,edges=edges,
                original_steep_edge=dict(height_change_m=difference,distance_m=float(old_distance),
                    degrees=float(np.rad2deg(np.arctan2(difference,old_distance)))),
                bank_sample_rises=sample_rises,catchments=catchments,routes=cert,all_chart_sinks_identical=True,
                fixed_and_rim_exact=int(fixed.sum()),audited_required_route_nodes=int(protected_arcs.size),
                changed_receivers=int(np.count_nonzero(candidate[cells]!=graph[cells]))))
    assert len(cases)==6
    write(out/"CHECK.json",dict(passed=True,overlap_bit_exact=True,attempt_27_held=True,cases=cases))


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
