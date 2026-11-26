"""Read saved bounded fields in their original surroundings and independently test each section."""
import argparse
import hashlib
import json
import math
import statistics
import traceback
from pathlib import Path

import numpy as np
from cearoi_metric_v1 import gc_km, unit_xyz, RADIUS_KM
from world_model.evidence.sq21.axis import load_join, saved, upstream_front

D = Path(__file__).resolve().parent
OFFSETS = np.arange(-2000, 2001, 50)


def verify_geometry(reader, station):
    def coords(yx):
        y, x = np.asarray(yx).T
        return reader.geom.latlon(reader.y0+(y-reader.sy//2)/reader.sy, reader.x0+(x-reader.sx//2)/reader.sx)
    spine = station["spine_chart_yx"]
    i = spine.index(station["station_chart_yx"])
    lat, lon = coords(spine)
    length = np.r_[0., np.cumsum(1000*gc_km(lat[:-1], lon[:-1], lat[1:], lon[1:]))]
    assert abs(length[i]-station["distance_upstream_m"]) < 1e-7
    sphere = unit_xyz(lat, lon)
    bounds = np.stack([np.interp(length[i]+np.array([-250., 250.]), length, v) for v in sphere.T], axis=1)
    center = sphere[i]
    def tangent(v):
        direction = v-center*np.dot(v,center)
        return direction/np.linalg.norm(direction)
    expected = tangent(np.cross(*bounds))
    positions = station["profile_chart_yx"]
    plat, plon = coords(positions)
    assert np.allclose(1000*gc_km(lat[i], lon[i], plat, plon), abs(OFFSETS), rtol=0., atol=2e-6)
    ends = unit_xyz(plat[[0,-1]], plon[[0,-1]])
    np.testing.assert_allclose(tangent(ends[1]-ends[0]), expected, atol=1e-8, rtol=0.)
    y,x=spine[i]
    strike=np.diff(unit_xyz(*coords([(y-1,x),(y+1,x)])),axis=0)[0]
    alignment = float(tangent(strike) @ np.cross(expected,center))
    angle = math.degrees(math.acos(min(1., abs(alignment))))
    assert angle >= 45 and abs(angle-station["angle_to_front_strike_deg"]) < 1e-6
    assert np.array_equal(positions[40],spine[i])
    return float(length[i]), angle


def section_values(z, reader, points, bounds):
    y0,y1,x0,x1 = bounds
    values, stencils = [], []
    for row,col in points:
        contributors = []
        parts = []
        for yy in sorted({math.ceil(row), math.floor(row)}):
            for xx in sorted({math.ceil(col), math.floor(col)}):
                assert y0<=yy<y1 and x0<=xx<x1 and reader.chart["owner"][yy,xx]==8
                weight = (1-abs(yy-row))*(1-abs(xx-col))
                assert weight > 0
                parts.append(float(z[yy-y0,xx-x0])*weight)
                contributors.append((yy,xx))
        values.append(math.fsum(parts))
        stencils.append(contributors)
    return values, stencils


def score(values, half):
    band = [(int(x),h) for x,h in zip(OFFSETS,values) if abs(x)<=half]
    floor_x, floor = min((p for p in band if abs(p[0])<=400), key=lambda p:p[1])
    shoulders = [statistics.median(h for x,h in band if direction*x>=.75*half) for direction in (-1,1)]
    depth = min(shoulders)-floor
    assert depth>0 and abs(floor_x)<400
    target = floor+depth/2
    banks = []
    for sign in (-1,1):
        inner_x,inner_z = floor_x, floor
        for x,h in sorted((p for p in band if sign*(p[0]-floor_x)>0),key=lambda p:abs(p[0]-floor_x)):
            if h>=target:
                banks.append(inner_x+(x-inner_x)*(target-inner_z)/(h-inner_z))
                break
            inner_x,inner_z=x,h
    assert len(banks)==2 and banks[0]<floor_x<banks[1]
    return dict(width_m=banks[1]-banks[0], incision_m=depth, banks_m=banks, floor_offset_m=floor_x)


def local_drainage_area(reader,graph,yx):
    y,x = yx
    cells,_ = upstream_front(reader,graph,(reader.cy+y)*reader.context_w+reader.cx+x)
    row,col = np.divmod(cells,reader.context_w)
    points=[]
    for dy,dx in ((-.5,-.5),(-.5,.5),(.5,.5),(.5,-.5)):
        lat,lon=reader.geom.latlon(reader.ymin+(row+dy-reader.sy//2)/reader.sy,
                                   reader.xmin+(col+dx-reader.sx//2)/reader.sx)
        points.append(unit_xyz(lat,lon))
    area=0.
    for a,b,c in ((points[0],points[1],points[2]),(points[0],points[2],points[3])):
        area+=float(np.sum(2*RADIUS_KM**2*np.arctan2(abs((a*np.cross(b,c)).sum(axis=1)),
                       1+(a*b+b*c+c*a).sum(axis=1))))
    return dict(d02_cells=len(cells),d02_area_km2=area)


def routes(reader, graph, proof, station, origins, chart_ids):
    fates=saved.resolve_terminals(graph)[chart_ids]
    sinks=set(np.unique(fates).tolist())
    expected={r["context_yx"][0]*reader.context_w+r["context_yx"][1] for r in proof["routing"]["terminals"]}
    assert sinks==expected and all(reader.sink_info(k)["status"]=="sanctioned_sink" for k in sinks)
    groups={}
    for name in ("current_seam","historical_seam","immutable_exceptions","witnesses"):
        for row in proof[name]:
            route=saved.walk(graph,reader.fine_center(reader.native_id(row["origin_yx"])))
            assert reader.sink_info(route[-1])["native_footprint_yx"]==row["candidate_terminal_yx"]
            assert reader.describe_arc(reader.crossing(route))==row["candidate_first_contact_arc"]
        groups[name]=len(proof[name])
    for y,x in origins:
        path=saved.walk(graph,(reader.cy+y)*reader.context_w+reader.cx+x)
        arc=reader.crossing(path)
        assert [reader.point(v)["chart_yx"] for v in arc]==station["crossing_chart_yx"]
        assert all(reader.point(v)["district"]=="D02" for v in path[:path.index(arc[0])+1])
        assert reader.sink_info(path[-1])["native_footprint_yx"]==station["assigned_sink_yx"]
        if [y,x]==station["station_chart_yx"]:
            i=station["spine_index"]
            assert [reader.point(v)["chart_yx"] for v in path[:i+1]]==station["spine_chart_yx"][:i+1][::-1]
            assert len(path)==station["route_cells"]
    return dict(sanctioned_sinks=len(sinks), chart_cells=fates.size, assigned_first_arcs_and_outlets=groups,
                verified_floor_contributors=[list(p) for p in sorted(origins)])


def compare_reference(root, fixtures):
    """Bound weaker-shoulder incision even when mapped water and works heights are unknown."""
    scope=saved.read(D/"FIXTURE_SCOPE.json")
    reference_file=saved.pinned(root/scope["structural_file"],scope["structural_sha256"])
    reference=saved.read(reference_file)
    profiles=saved.read(saved.pinned(reference_file.with_name("STRUCTURAL_PROFILES.json"),reference["audited_profiles_sha256"]))
    holds={r.get("mapped_layer",r["key"]) for r in reference["search_receipts"] if r["semantic"] in ("water","works")}
    result=[]
    for profile in profiles["profiles"]:
        if profile["site"]!="bauges" or profile["section"] not in ("PRESPECIFIED_LP_DISTANCE_UPSTREAM","NEAREST_EVIDENCE_ELIGIBLE_ALTERNATIVE"):
            continue
        obs=profile["observations"]
        heights=np.array([r["elevation_m"] for r in obs],dtype=float)
        assert np.isfinite(heights).all() and [r["offset_m"] for r in obs]==OFFSETS.tolist()
        marked=np.array([any(r["overlays"][key]["touches"] for key in holds if key in r["overlays"]) for r in obs])
        center=(abs(OFFSETS)<=400)&~marked
        for rep in profile["span_reports"]:
            if rep["measurement"]["status"]!="measured":
                continue
            half=rep["half_span_m"]
            observed=score(heights,half)
            recorded=rep["measurement"]
            assert abs(observed["incision_m"]-recorded["incision_m"])<1e-7
            assert abs(observed["width_m"]-recorded["width_m"])<1e-7
            shoulders=[(s*OFFSETS>=.75*half)&(s*OFFSETS<=half) for s in (-1,1)]
            lower=min(float(np.median(np.where(marked[b],-np.inf,heights[b]))) for b in shoulders)
            floor_cap=float(np.min(heights[center])) if center.any() else None
            lower_depth=lower-floor_cap if floor_cap is not None and np.isfinite(lower) else None
            assert lower_depth is None or lower_depth<=observed["incision_m"]+1e-7
            cap=fixtures["cases"][0]["optimistic_incision_headroom"][str(half)]
            result.append(dict(station=profile["section"],half_span_m=half,visible=observed,
                reference_visible_qualified=rep["mapped_active_gorge_surface_qualified"],
                structural_clean=rep["dry_structural_qualified"],
                terrestrial_core_groups=int(center.sum()), unmapped_shoulder_groups=[int((b&~marked).sum()) for b in shoulders],
                total_shoulder_groups=[int(b.sum()) for b in shoulders], incision_lower_bound_m=lower_depth,
                optimistic_fixture_ceiling_m=cap["structural_envelope_optimistic_max_incision_m"],
                ceiling_below_mask_sensitivity_bound=(None if lower_depth is None else
                    cap["structural_envelope_optimistic_max_incision_m"]<lower_depth)))
    return result


def verify(root):
    mode=D/"fixtures_r1/out"
    definition=saved.read(mode/"FIXTURES.json")
    station=definition["selected"]
    for rel,digest in definition["inputs"].items():
        saved.pinned(root/rel,digest)
    reader,terrain,proof=load_join(root)
    distance,angle=verify_geometry(reader,station)
    halo=reader.base.copy()
    halo[1:-1,1:-1]=terrain
    graph=reader.baseline.copy()
    full=(0,reader.h,0,reader.w)
    reader.set_local(graph,halo,full)
    chart_ids=reader.chart_indices(full)
    cases=[]
    overlap={}
    route_cache={}
    for case in definition["cases"]:
        y0,y1,x0,x1=bounds=case["bounds"]
        roi=np.s_[y0:y1,x0:x1]
        orig=terrain[roi]
        ring=np.zeros(orig.shape,dtype=bool)
        ring[[0,-1],:]=True
        ring[:,[0,-1]]=True
        locks=ring|reader.chart["fixed"][roi]
        with np.load(saved.pinned(mode/case["input_file"],case["input_sha256"]),allow_pickle=False) as inp:
            for k in inp.files:
                assert hashlib.sha256(np.ascontiguousarray(inp[k]).tobytes()).hexdigest()==case["input_array_sha256"][k]
            assert orig.tobytes()==inp["baseline"].tobytes()
            assert np.array_equal(inp["parent"], reader.base[1:-1,1:-1][roi])
            assert np.array_equal(inp["fixed"],locks) and np.array_equal(inp["crop_ring"],ring)
            assert np.array_equal(inp["halo"],halo[y0:y1+2,x0:x1+2])
            assert np.array_equal(station["profile_chart_yx"],inp["profile_chart_yx"])
        for setting,rec in {"null":case["null"], **case["settings"]}.items():
            field=np.load(saved.pinned(mode/rec["file"], rec["sha256"]),allow_pickle=False)
            assert field.dtype==orig.dtype and field.shape==orig.shape and field.size<=262144
            assert field[locks].tobytes()==orig[locks].tobytes()
            assert np.all((field>=reader.base[1:-1,1:-1][roi]) & (field<=orig))
            equal=field.tobytes()==orig.tobytes()
            assert setting!="null" or equal
            if setting in overlap:
                (a,b,c,d),smaller=overlap[setting]
                assert smaller.tobytes()==field[a-y0:b-y0,c-x0:d-x0].tobytes()
            overlap[setting]=bounds,field
            values,stencils=section_values(field,reader,station["profile_chart_yx"],bounds)
            profile=case["baseline_profile"] if setting=="null" else rec["profile"]
            assert np.max(abs(np.array(values)-profile["elev_m"]))<1e-8
            parent_values,_=section_values(reader.base[1:-1,1:-1][roi],reader,station["profile_chart_yx"],bounds)
            results,parent_results,origins={},{},set()
            for half in (1000,2000):
                row=score(values,half)
                record=profile["measure"][str(half)]
                for k in ("width_m","incision_m","floor_offset_m"):
                    assert abs(record[k]-row[k])<1e-7
                if equal:
                    np.testing.assert_allclose(row["banks_m"],station["bank_offsets_m"][str(half)],rtol=0,atol=1e-6)
                origins.update(stencils[(row["floor_offset_m"]+2000)//50])
                results[str(half)]=row
                parent_score=score(parent_values,half)
                for k in ("width_m","incision_m","floor_offset_m"):
                    assert abs(parent_score[k]-case["original_c2_profile"]["measure"][str(half)][k])<1e-7
                parent_results[str(half)]=parent_score
            key=tuple(sorted(origins))
            if equal and key in route_cache:
                route_info=route_cache[key]
            else:
                test_graph=graph
                if not equal:
                    test_halo=halo.copy()
                    test_halo[1+y0:1+y1,1+x0:1+x1]=field
                    test_graph=graph.copy()
                    reader.set_local(test_graph,test_halo,(max(0,y0-1),min(reader.h,y1+1),max(0,x0-1),min(reader.w,x1+1)))
                route_info=routes(reader,test_graph,proof,station,origins,chart_ids)
                if equal:
                    route_cache[key]=route_info
            cases.append(dict(case=case["name"],setting=setting,cells=field.size,locked=int(locks.sum()),null_equal=equal,
                              profiles=results,unmodified_c2_profiles=parent_results,route_check=route_info))
    assert len(definition["cases"])==2 and len(cases)>=2
    return dict(verified_source=proof["terrain"]["file_sha256"],passed=True,cases=cases,
                checked_distance_m=distance,checked_strike_angle_deg=angle,attempt_27_held=True,
                contributing_at_station=local_drainage_area(reader,graph,station["station_chart_yx"]),
                contributing_at_seam=local_drainage_area(reader,graph,station["crossing_chart_yx"][0]),
                reference_comparison=compare_reference(root,definition))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("root","work","out"):
        p.add_argument("--"+k,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(exist_ok=True)
    try:
        (args.out/"VERIFY.json").write_text(json.dumps(verify(args.root),indent=2,allow_nan=False)+"\n",encoding="utf8")
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
