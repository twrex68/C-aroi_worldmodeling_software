"""Attribute the two tested widths and the steepest new bank step, without another trial."""
import argparse
from pathlib import Path

import numpy as np
from cearoi_metric_v1 import gc_km
from world_model.evidence.sq21.axis import load_join, saved, upstream_front
from world_model.evidence.sq21.correct import write
from world_model.evidence.tv21.find import position
from world_model.evidence.tv21.verify import section_values
from world_model.evidence.cw21.fixture import protected_routes

D = Path(__file__).resolve().parent


def run(root, out):
    pilot = D.parent/"tv21/fixtures_r1/out"
    source = saved.read(pilot/"FIXTURES.json")
    station = source["selected"]
    reader, terrain, proof = load_join(root)
    halo = reader.base.copy()
    halo[1:-1,1:-1] = terrain
    graph = reader.baseline.copy()
    reader.set_local(graph,halo,(0,reader.h,0,reader.w))
    original = source["cases"][0]
    y0,y1,x0,x1 = bounds = original["bounds"]
    ids = reader.chart_indices(bounds)
    origin = int((reader.cy+2542)*reader.context_w+reader.cx+374)
    basin, _ = upstream_front(reader,graph,origin)
    protected = np.isin(ids, protected_routes(reader,graph,proof,station))
    with np.load(saved.pinned(pilot/original["input_file"], original["input_sha256"])) as inp:
        base, fixed = inp["baseline"], inp["fixed"]
    checks = saved.read(D/"check_r1/out/CHECK.json")
    assert checks["passed"]
    fixture = saved.read(D/"fixture_r1/out/FIXTURES.json")["cases"][0]
    yy,xx = np.indices(ids.shape)
    lat,lon = position(reader,yy+y0,xx+x0)
    results = {}
    for label in ("half","full"):
        rec = fixture["settings"][label]
        field = np.load(saved.pinned(D/"fixture_r1/out"/rec["file"],rec["sha256"]))
        values, supports = section_values(field,reader,station["profile_chart_yx"],bounds)
        before, _ = section_values(base,reader,station["profile_chart_yx"],bounds)
        rows = []
        for i in range(36,45):
            cells = np.array(supports[i])
            where = tuple((cells-[y0,x0]).T)
            rows.append(dict(offset_m=(i-40)*50, old_m=before[i], new_m=values[i], uplift_m=values[i]-before[i],
                contributing=int(len(cells)), fixed_or_crop_ring=int(fixed[where].sum()),
                hydraulically_frozen=int(protected[where].sum()), original_floor_basin=int(np.isin(ids[where],basin).sum())))
        steep = None
        for dy,dx in ((1,0),(0,1),(1,1),(1,-1)):
            y,x = yy.ravel(),xx.ravel()
            keep=(y+dy<ids.shape[0]) & (x+dx>=0) & (x+dx<ids.shape[1])
            a=(y[keep],x[keep])
            b=(a[0]+dy,a[1]+dx)
            metres=1000.*gc_km(lat[a],lon[a],lat[b],lon[b])
            angles=np.degrees(np.arctan(abs(field[a]-field[b])/metres))
            j=int(angles.argmax())
            if steep is None or angles[j]>steep["degrees"]:
                keys=[(int(q[0][j]),int(q[1][j])) for q in (a,b)]
                steep=dict(degrees=float(angles[j]),separation_m=float(metres[j]),cells=[
                    dict(chart_yx=[r+y0,c+x0],original_m=float(base[r,c]),candidate_m=float(field[r,c]),
                         primary_or_ring=bool(fixed[r,c]),hydraulically_held=bool(protected[r,c]))
                    for r,c in keys])
        verified=next(r for r in checks["cases"] if r["size"]=="small" and r["setting"]==label)
        assert abs(steep["degrees"]-verified["steepest_neighbor_deg"])<1.e-8
        results[label]=dict(profile=rows,steepest=steep)
    write(out/"BANKS.json", dict(no_new_setting=True,source=proof["terrain"]["file_sha256"],settings=results))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for key in ("root","work","out"):
        parser.add_argument("--"+key,type=Path,required=True)
    a=parser.parse_args()
    a.out.mkdir(exist_ok=True)
    run(a.root,a.out)
