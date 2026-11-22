"""Independent saved-height, outlet and source readback for the bank hypothesis."""
import argparse
from pathlib import Path

import numpy as np

from world_model.evidence.sq21.axis import load_join, saved, upstream_front
from world_model.evidence.sq21.correct import write
from world_model.evidence.tv21.verify import routes, section_values, score, local_drainage_area
from world_model.evidence.tv21.find import position
from cearoi_metric_v1 import gc_km

D = Path(__file__).resolve().parent


def source_readback(root):
    grade = saved.read(D/"qualify_r2/out/GRADE.json")
    acq = saved.read(D/"acquire_r1/out/ACQUISITION.json")
    metadata = saved.read(D.parent/"cv21/NATIVE_SCOPE.json")
    witness = saved.read(saved.pinned(root/metadata["witness_file"], metadata["witness_sha256"]))
    profile, = [w for w in witness["witnesses"] if w["candidate_id"] == metadata["candidate_id"]]
    z = np.array([v["elevation_m"] for v in profile["observations"]])
    offsets = np.array([v["offset_m"] for v in profile["observations"]])
    dates = {}
    for row in acq["responses"]:
        assert row["status"] == "RETAINED"
        path = saved.pinned(root/row["path"], row["sha256"])
        if row["semantic"] == "flight_dates":
            dates[row["key"]] = sorted({f["properties"]["date_vol"] for f in saved.read(path)["features"]})
    affected = set()
    for row in acq["responses"]:
        if row["semantic"] in ("water","works"):
            coverage = grade["records"][row["key"]]
            assert coverage["sha256"] == row["sha256"] and all(coverage["coverage"])
            affected.update(coverage["marks"])
    unknown = np.isin(np.arange(z.size), sorted(affected))
    assert unknown[40] and not unknown[[37,38,41,42]].any()
    spans = []
    for half, report in zip((1000,2000), grade["spans"]):
        assert report["water_on_floor"] and not report["works_on_floor"] and report["banks_mapped_ground_clear"]
        # The observed minimum among clean core samples is an upper bound on
        # the true central minimum even if every marked bed elevation is unknown.
        floor_upper = z[(abs(offsets)<=400) & ~unknown].min()
        shoulder_lower = min(np.median(np.where(unknown, -np.inf, z)[(s*offsets>=.75*half)&(s*offsets<=half)])
                             for s in (-1, 1))
        depth_lower = shoulder_lower-floor_upper
        spans.append(dict(span_m=2*half, conservative_incision_lower_m=float(depth_lower) if np.isfinite(depth_lower) else None,
                          surveyed_core_minimum_upper_m=float(floor_upper), banks_clear=True, intermittent_stream_on_floor=True))
    return dict(responses_verified=len(acq["responses"]), orthophoto_flight_dates=dates, spans=spans)


def max_slope(field, reader, bounds):
    y0,y1,x0,x1=bounds
    yy,xx=np.indices(field.shape)
    lat,lon=position(reader, yy+y0, xx+x0)
    worst = 0.
    for u,v in ((np.s_[:-1,:],np.s_[1:,:]),(np.s_[:,:-1],np.s_[:,1:]),
                (np.s_[:-1,:-1],np.s_[1:,1:]),(np.s_[1:,:-1],np.s_[:-1,1:])):
        step=1000.*gc_km(lat[u],lon[u],lat[v],lon[v])
        worst=max(worst,float(np.max(np.degrees(np.arctan(abs(field[u]-field[v])/step)))))
    return worst


def run(root, out):
    pilot = D.parent/"tv21/fixtures_r1/out"
    source = saved.read(pilot/"FIXTURES.json")
    station = source["selected"]
    reader, terrain, proof = load_join(root)
    halo = reader.base.copy()
    halo[1:-1,1:-1] = terrain
    full = (0,reader.h,0,reader.w)
    graph = reader.baseline.copy()
    reader.set_local(graph,halo,full)
    cells = reader.chart_indices(full)
    original_sinks = saved.resolve_terminals(graph)[cells]
    origin = int(cells[tuple(station["station_chart_yx"])])
    original_basin = np.sort(upstream_front(reader,graph,origin)[0])
    assert original_basin.size == 65
    comparison = saved.read(D/"fixture_r1/out/FIXTURES.json")
    cases = []
    overlap = {}
    for case, prior in zip(comparison["cases"], source["cases"], strict=True):
        y0,y1,x0,x1 = bounds = case["bounds"]
        assert prior["bounds"] == bounds
        roi=np.s_[y0:y1,x0:x1]
        base = terrain[roi]
        parent = reader.base[1:-1,1:-1][roi]
        locks = reader.chart["fixed"][roi].copy()
        locks[[0,-1],:] = True
        locks[:,[0,-1]] = True
        for setting, entry in case["settings"].items():
            path = saved.pinned(D/"fixture_r1/out"/entry["file"], entry["sha256"])
            field = np.load(path,allow_pickle=False)
            assert field.shape == base.shape and field.dtype == base.dtype == np.float64
            assert np.all(field >= base) and np.all(field <= np.maximum(base,parent+110.))
            assert field[locks].tobytes() == base[locks].tobytes()
            assert (field.tobytes() == base.tobytes()) == (setting == "null")
            if setting in overlap:
                (a,b,c,d), small = overlap[setting]
                assert small.tobytes() == field[a-y0:b-y0,c-x0:d-x0].tobytes()
                outer = (field != base)
                outer[a-y0:b-y0,c-x0:d-x0] = False
                assert not outer.any()
            overlap[setting] = bounds,field
            z,stencils = section_values(field,reader,station["profile_chart_yx"],bounds)
            measurements = {}
            for half in (1000,2000):
                m = score(z,half)
                assert m["floor_offset_m"] == 0.
                for k in ("width_m","incision_m","floor_offset_m"):
                    assert abs(m[k]-entry["measure"][str(half)][k]) < 1.e-7
                measurements[str(2*half)] = m
            candidate = graph.copy()
            halo[1+y0:1+y1,1+x0:1+x1] = field
            reader.set_local(candidate,halo,(y0-1,y1+1,x0-1,x1+1))
            halo[1+y0:1+y1,1+x0:1+x1] = base
            certified = routes(reader,candidate,proof,station,set(stencils[40]),cells)
            basin = np.sort(upstream_front(reader,candidate,origin)[0])
            assert np.array_equal(basin, original_basin)
            new_sinks = saved.resolve_terminals(candidate)[cells]
            change = (new_sinks != original_sinks)
            result = dict(size=case["name"],setting=setting,dimensions=measurements,route_proof=certified,
                          fixed_and_rim_exact=True,catchment_membership_identical_cells=basin.size,
                          catchment_at_seam=local_drainage_area(reader,candidate,station["crossing_chart_yx"][0]),
                          chart_sink_reassignments=int(change.sum()),
                          native_centers_reassigned=int(change[reader.sy//2::reader.sy,reader.sx//2::reader.sx].sum()),
                          chart_receivers_changed=int(np.count_nonzero(candidate[cells]!=graph[cells])),
                          steepest_neighbor_deg=max_slope(field, reader, bounds))
            cases.append(result)
    assert len(cases)==6
    write(out/"CHECK.json", dict(passed=True,real_attempt_started=False,verified_source_sha=proof["terrain"]["file_sha256"],
        cases=cases,overlap_bit_exact_for_all_settings=True,source=source_readback(root)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key in ("root","work","out"):
        parser.add_argument("--"+key, required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True)
    run(args.root, args.out)
