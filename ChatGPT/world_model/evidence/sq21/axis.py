"""Trace the actual northern contact, then sample sections placed by its drainage alone."""
import argparse
import json
from pathlib import Path
import traceback

import numpy as np
from cearoi_metric_v1 import gc_km, unit_xyz, RADIUS_KM
from world_model.evidence.ja21 import verify as saved

prior = saved.prior
D = Path(__file__).resolve().parent
EV = D.parent
OFFSETS = prior.OFFSETS


def load_join(root):
    pre = saved.read(EV/"ja21/PREFLIGHT.json")
    pins = pre["pinned"]
    def frozen(path):
        return saved.pinned(path, pins[path.relative_to(root).as_posix()])
    bound = saved.read(frozen(EV/"rc21/bind_r1/out/C2.json"))
    chart = saved.pack(frozen(EV/"rc21/chart_r2/out/CHART.npz"))
    native = saved.pack(frozen(EV/"rc21/bind_r1/out/NATIVE.npz"))
    exterior = saved.pack(frozen(EV/"rc21/verify_r3/out/OUTSIDE.npz"))
    scope = saved.read(frozen(EV/"rc21/APPROVAL_SCOPE.json"))
    stages = [saved.pinned(root/v["path"], v["sha256"]) for v in (bound["sources"][k] for k in ("parent","sinks"))]
    reader = saved.Readback(bound, native, chart, exterior, *stages, scope)
    terrain_path = EV/"jn21/candidate_r1/out/TERRAIN.npy"
    identity = "e81ee1142873a202361877eb1f3068c376ae78f946bf25a1c07955041d7b503d"
    terrain = np.load(saved.pinned(terrain_path, identity), mmap_mode="r", allow_pickle=False)
    proof_path = EV/"jn21/verify_r1/out/VERIFY.json"
    inv = saved.read(EV/"jn21/checkpoint/RETENTION.json")
    historical = {e["path"]:e["sha256"] for e in inv["files"]}
    proof = saved.read(saved.pinned(proof_path, historical[proof_path.relative_to(root).as_posix()]))
    assert proof["terrain"]["file_sha256"] == identity and proof["passed"]
    return reader, terrain, proof


def upstream_front(reader, receiver, root):
    """Upstream tree ending at the front-side seam cell, restricted to saved D02."""
    stack, children, traversal = [root], {}, []
    while stack:
        cell = stack.pop()
        traversal.append(cell)
        y, x = divmod(cell, reader.context_w)
        donors = []
        for dy, dx in saved.prior.NEIGHBORS:
            row, col = y+dy, x+dx
            node = row*reader.context_w+col
            if reader.cy <= row < reader.cy+reader.h and reader.cx <= col < reader.cx+reader.split and receiver[node] == cell:
                donors.append(node)
        children[cell] = donors
        stack.extend(donors)
    counts = {}
    for cell in reversed(traversal):
        counts[cell] = 1+sum(counts[other] for other in children[cell])
    axis = [root]
    while children[axis[-1]]:
        axis.append(min(children[axis[-1]], key=lambda other: (-counts[other], other)))
    return np.asarray(traversal), np.asarray(axis)


def chart_coords(reader, cells):
    y, x = np.divmod(cells, reader.context_w)
    return np.column_stack((y-reader.cy, x-reader.cx))


def section_diagnostic(row):
    elev = np.asarray(row["elev_m"])
    center = len(elev)//2
    core = np.flatnonzero(abs(OFFSETS) <= 400.)
    minimum = int(core[np.argmin(elev[core])])
    broad = int(np.argmin(elev))
    output = {}
    for span in (1000, 2000):
        left = (OFFSETS >= -span) & (OFFSETS <= -.75*span)
        right = (OFFSETS <= span) & (OFFSETS >= .75*span)
        output[str(2*span)] = dict(left_shoulder_m=float(np.median(elev[left])), right_shoulder_m=float(np.median(elev[right])),
                                  lower_shoulder_minus_axis_m=float(min(np.median(elev[left]), np.median(elev[right]))-elev[center]))
    return dict(axis_m=elev[center], floor_in_search_m=elev[minimum], floor_in_search_offset_m=int(OFFSETS[minimum]),
                full_profile_min_offset_m=int(OFFSETS[broad]), full_profile_min_m=elev[broad], shoulders=output,
                height_at_offsets_minus400_zero_plus400_m=elev[[core[0],center,core[-1]]].tolist(),
                measures=row["measure"])


def vector_at(xyz, distance, station):
    idx=min(np.searchsorted(distance,station,side="right")-1,len(distance)-2)
    frac=(station-distance[idx])/(distance[idx+1]-distance[idx])
    v=(1-frac)*xyz[idx]+frac*xyz[idx+1]
    return v / np.linalg.norm(v)


def physical_axis(reader, receiver, terrain, record):
    root_id=reader.native_id(record["donor_yx"])
    path=saved.walk(receiver,reader.fine_center(root_id))
    crossing=reader.crossing(path)
    assert crossing is not None
    tree, spine=upstream_front(reader,receiver,crossing[0])
    tree_xy, line=chart_coords(reader,tree),chart_coords(reader,spine)
    col, axis_y = record["station_chart_col"],record["axis_chart_row"]
    column=tree_xy[tree_xy[:,1]==col,0]
    iy,ix=line.T
    lat,lon=reader.geom.latlon(reader.y0+(iy-reader.sy//2)/reader.sy,reader.x0+(ix-reader.sx//2)/reader.sx)
    length=np.r_[0.,np.cumsum(1000.*gc_km(lat[:-1],lon[:-1],lat[1:],lon[1:]))]
    xyz=unit_xyz(lat,lon)
    rows=[]
    for station in prior.UPSTREAM_STATIONS_M:
        # Use a 500 m tangent selected on the hydraulic spine prior to examining its banks.
        if station+250>length[-1]:
            rows.append(dict(station_m=station,status="insufficient_upstream_length",available_m=float(length[-1])))
            continue
        center=vector_at(xyz,length,station)
        across=np.cross(vector_at(xyz,length,station-250),vector_at(xyz,length,station+250))
        across-=center*np.dot(across,center)
        across/=np.linalg.norm(across)
        theta=OFFSETS/(1000.*RADIUS_KM)
        points=np.cos(theta)[:,None]*center + np.sin(theta)[:,None]*across
        z,b,support,center_yx=prior.sample_cross_section(terrain,reader.base[1:-1,1:-1],reader.chart["fixed"],
            reader.chart["owner"],reader.geom,reader.bound,points)
        rows.append(dict(station_m=station,center_chart_yx=center_yx,status="sampled",support=support,
                         saved=prior.add_row(z),parent=prior.add_row(b)))
    compare_at_station=tree_xy[np.argmin(np.sum((tree_xy-np.array([axis_y,col]))**2,axis=1))]
    target_latlon=reader.geom.latlon(reader.y0+(axis_y-reader.sy//2)/reader.sy,reader.x0+(col-reader.sx//2)/reader.sx)
    tlat,tlon=reader.geom.latlon(reader.y0+(tree_xy[:,0]-reader.sy//2)/reader.sy,reader.x0+(tree_xy[:,1]-reader.sx//2)/reader.sx)
    sep=1000.*gc_km(*target_latlon,tlat,tlon)
    return dict(crossing_chart_yx=chart_coords(reader,np.array(crossing)).tolist(),section_chart_yx=[axis_y,col],
        in_connected_front_catchment=bool(np.any(np.all(tree_xy==[axis_y,col],axis=1))),upstream_front_cells=len(tree),
        connected_at_station_col=len(column),connected_rows_on_station_col=column.tolist(),nearest_connected_cell_yx=tree_xy[np.argmin(sep)].tolist(),
        minimum_catchment_distance_m=float(sep.min()),physical_spine_m=float(length[-1]),main_spine_chart_yx=line.tolist(),
        stations=rows,selection="Greatest upstream count inside D02 from the actual crossing, lower cell ID breaks ties.")


def main(root):
    reader,z,proof=load_join(root)
    parent=reader.base[1:-1,1:-1]
    # Derive physical D8 from the saved front in its actual D09 context.
    halo=reader.base.copy()
    halo[1:-1,1:-1]=z
    rec=reader.baseline.copy()
    reader.set_local(rec,halo,(0,reader.h,0,reader.split+1))
    sections=proof["d02"]
    results={}
    for idx,label in enumerate(("north","south")):
        row,base=(sections[tag]["profiles"][idx] for tag in ("candidate","pre_carve"))
        # Reproduce the retained 81 heights directly from the pinned arrays and physical row distances.
        col,y=row["station_chart_col"],row["axis_chart_row"]
        grid_y=reader.y0+(np.arange(reader.h)-reader.sy//2)/reader.sy
        x=reader.x0+(col-reader.sx//2)/reader.sx
        offsets=np.sign(grid_y-grid_y[y])*1000.*gc_km(*reader.geom.latlon(grid_y,x),*reader.geom.latlon(grid_y[y],x))
        for field, profile in ((z,row),(parent,base)):
            np.testing.assert_allclose(np.interp(OFFSETS,offsets,field[:,col]),profile["elev_m"],rtol=0,atol=1e-8)
        results[label]=dict(parent=section_diagnostic(base),saved=section_diagnostic(row),fixed_fraction=row["fixed_sample_fraction_by_span"],
            toe_distance_m=row["toe_distance_m"],nominal_width_m=sections["width_m"],original_axis_chart_yx=[y,col],
            saved_routing=physical_axis(reader,rec,z,row),parent_routing=physical_axis(reader,reader.baseline,parent,row),
            native_upstream_length_m=sections["native_upstream_sections"]["witnesses"][idx]["route_length_m"])
    return dict(attempt26_terrain_sha256=proof["terrain"]["file_sha256"],section_samples_reproduced=324,
                search_half_width_m=400,physical_section_full_spans_m=[2000,4000],witnesses=results)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for arg in ("root","out","work"):
        parser.add_argument("--"+arg,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True)
    try:
        report=main(args.root)
        (args.out/"AXIS.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf8")
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
