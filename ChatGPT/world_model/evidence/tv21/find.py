"""Find a two-bank transverse section upstream of an assigned physical contact."""
import argparse
from collections import Counter
import json
from pathlib import Path
import traceback

import numpy as np
from cearoi_metric_v1 import gc_km, unit_xyz, RADIUS_KM
from world_model.evidence.sq21 import axis

OFFSETS, saved, prior = axis.OFFSETS, axis.saved, axis.prior


def position(reader, y, x):
    return reader.geom.latlon(reader.y0+(y-reader.sy//2)/reader.sy, reader.x0+(x-reader.sx//2)/reader.sx)


def sample_grid(reader, points):
    lat=np.rad2deg(np.arctan2(points[:,2], np.hypot(points[:,0],points[:,1])))
    lon=np.rad2deg(np.arctan2(points[:,1],points[:,0]))
    y,x=reader.geom.inverse(lat,lon)
    grid=np.column_stack(((y-reader.y0)*reader.sy+reader.sy//2,(x-reader.x0)*reader.sx+reader.sx//2))
    return np.where(abs(grid-np.rint(grid))<=1e-7,np.rint(grid),grid)


def contributors(yx):
    y,x=yx
    return [(yy,xx) for yy in {int(np.floor(y)),int(np.ceil(y))} for xx in {int(np.floor(x)),int(np.ceil(x))}]


def section(reader, z, at, spine, distance, xyz, upstream):
    y,x=spine[at]
    center=xyz[at]
    low,high=(axis.vector_at(xyz,distance,distance[at]+d) for d in (-250.,250.))
    normal=np.cross(low,high)
    normal-=center*np.dot(normal,center)
    normal/=np.linalg.norm(normal)
    along=np.cross(normal,center)
    # The seam runs along chart rows. Project its local tangent into the physical tangent plane.
    strike=unit_xyz(*position(reader,y+1,x))-unit_xyz(*position(reader,y-1,x))
    strike-=center*np.dot(strike,center)
    strike/=np.linalg.norm(strike)
    strike_angle=float(np.rad2deg(np.arccos(np.clip(abs(np.dot(along,strike)),0.,1.))))
    t=OFFSETS/(1000.*RADIUS_KM)
    pts=np.cos(t)[:,None]*center+np.sin(t)[:,None]*normal
    heights,base,support,_=prior.sample_cross_section(z,reader.base[1:-1,1:-1],reader.chart["fixed"],
        reader.chart["owner"],reader.geom,reader.bound,pts)
    grid=sample_grid(reader,pts)
    data=prior.add_row(heights)
    reasons=[]
    if strike_angle<45:
        reasons.append("tangent_closer_to_front_strike_than_normal")
    if not all(item["complete"] for item in support.values()):
        reasons.append("section_contributors_outside_D02")
    if any(row["status"]!="measured" for row in data["measure"].values()):
        reasons.append("both_width_and_incision_not_observable_at_both_spans")
    connected={}
    banks={}
    for half,metric in data["measure"].items():
        if metric["status"]!="measured":
            continue
        at_floor=int(np.flatnonzero(OFFSETS==metric["floor_offset_m"])[0])
        floor_points=contributors(grid[at_floor])
        connected[half]=all((r+reader.cy)*reader.context_w+c+reader.cx in upstream for r,c in floor_points)
        include=np.flatnonzero(abs(OFFSETS)<=int(half))
        floor=metric["half_height_m"]
        left=max(i for i in include if i<at_floor and heights[i]>=floor)
        right=min(i for i in include if i>at_floor and heights[i]>=floor)
        interp=lambda a,b: float(OFFSETS[a]+(floor-heights[a])*(OFFSETS[b]-OFFSETS[a])/(heights[b]-heights[a]))
        banks[half]=[interp(left,left+1),interp(right-1,right)]
        assert np.isclose(banks[half][1]-banks[half][0],metric["width_m"])
    if not all(connected.values()):
        reasons.append("measured_floor_has_contributor_outside_assigned_catchment")
    return reasons, dict(station_chart_yx=[int(y),int(x)],distance_upstream_m=float(distance[at]),
        angle_to_front_strike_deg=strike_angle,support=support,measure=data["measure"],
        parent_measure=prior.add_row(base)["measure"],bank_offsets_m=banks,
        floor_contributors_connected=connected,profile_chart_yx=grid.tolist(),profile_elev_m=data["elev_m"])


def search(root):
    reader,z,proof=axis.load_join(root)
    halo=reader.base.copy()
    halo[1:-1,1:-1]=z
    receivers=reader.baseline.copy()
    reader.set_local(receivers,halo,(0,reader.h,0,reader.w))
    groups={}
    for name in ("current_seam","historical_seam","witnesses"):
        for donor in proof[name]:
            a,b=donor["candidate_crossing_chart_yx"]
            if a[1]!=reader.split-1 or b[1]!=reader.split:
                continue
            key=(tuple(a),tuple(b))
            group=groups.setdefault(key,dict(roster=[],sink=donor["candidate_terminal_yx"]))
            assert group["sink"]==donor["candidate_terminal_yx"]
            group["roster"].append(dict(group=name,origin=donor["origin_yx"],l8_port=donor.get("l8_port")))
    winner=None
    rank_best=None
    scans=[]
    for (a,b),g in sorted(groups.items()):
        root_cell=(a[0]+reader.cy)*reader.context_w+a[1]+reader.cx
        tree,branch=axis.upstream_front(reader,receivers,root_cell)
        upstream=set(map(int,tree))
        spine=axis.chart_coords(reader,branch)
        yy,xx=spine.T
        lat,lon=position(reader,yy,xx)
        distance=np.r_[0.,np.cumsum(1000.*gc_km(lat[:-1],lon[:-1],lat[1:],lon[1:]))]
        xyz=unit_xyz(lat,lon)
        # Choose main-branch lattice points closest to regular 250 m stations, then use their exact grid centers.
        sites=sorted({int(np.argmin(abs(distance-d))) for d in np.arange(250.,distance[-1],250.)})
        misses=Counter()
        eligible=[]
        witness=any(r["group"]=="witnesses" for r in g["roster"])
        for i in sites:
            if not (250<=distance[i]<=distance[-1]-250):
                misses["incomplete_tangent"]+=1
                continue
            reject, rec=section(reader,z,i,spine,distance,xyz,upstream)
            if reject:
                misses.update(reject)
                continue
            is_centered=all(row["floor_offset_m"]==0 for row in rec["measure"].values())
            # Preference is fixed independently of reference widths, incision and target closeness.
            rank=(is_centered,witness,len(tree),rec["angle_to_front_strike_deg"],distance[i],-a[0])
            eligible.append(dict(station_chart_yx=rec["station_chart_yx"],angle_to_front_strike_deg=rec["angle_to_front_strike_deg"],
                                 floors_at_center=is_centered,station_m=rec["distance_upstream_m"]))
            if rank_best is None or rank>rank_best:
                path=saved.walk(receivers,int(branch[i]))
                actual=reader.describe_arc(reader.crossing(path))
                assert [p["chart_yx"] for p in actual]==[list(a),list(b)]
                assert reader.sink_info(path[-1])["native_footprint_yx"]==g["sink"]
                winner=dict(rec,crossing_chart_yx=[list(a),list(b)],assigned_sink_yx=g["sink"],assigned_donors=g["roster"],
                    crossing_catchment_d02_cells=len(tree),spine_chart_yx=spine.tolist(),route_cells=len(path),
                    station_to_crossing_steps=i,spine_index=i,spine_length_m=float(distance[-1]))
                rank_best=rank
        scans.append(dict(crossing=[list(a),list(b)],assigned_donors=g["roster"],catchment_cells=len(tree),
                          branch_length_m=float(distance[-1]),lattice_stations=len(sites),rejections=dict(misses),eligible=eligible))
    return dict(terrain_sha256=proof["terrain"]["file_sha256"],passed=winner is not None,selected=winner,
        searched_crossings=len(scans),stations=sum(r["lattice_stations"] for r in scans),eligible=sum(len(r["eligible"]) for r in scans),
        rule="D02-only largest upstream branch at each saved registered front-to-plain crossing. Nearest real cell every 250 m, perpendicular to its +/-250 m tangent. Both complete 2/4 km profiles must close, both floors feed this crossing, and the tangent is at least 45 degrees to local front strike. Prefer centered floor, named witness, larger catchment, then angle and station distance. Width and depth magnitudes never rank sections.",
        scans=scans)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("root","work","out"):
        p.add_argument("--"+k,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(exist_ok=True)
    try:
        result=search(args.root)
        (args.out/"VALLEY.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf8")
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
