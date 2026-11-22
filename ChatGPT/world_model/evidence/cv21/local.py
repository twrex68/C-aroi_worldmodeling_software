"""Screen the named western subalpine front along complete Bauges drainage arms."""

import argparse
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
import traceback

import numpy as np
from scipy.spatial import cKDTree

import search as broad


TARGET = broad.TARGET
LO, HI = broad.AREA_LIMITS
tv = broad.tv
RETAINED_PER_CLASS = 4
ROUTE_LENGTH_M = 2400.
TRACE_DISTANCE_M = 1800.


def followed_path(links, origin, shape, pitch, limit):
    path = [int(origin)]
    distance = 0.
    width = shape[1]
    while links[path[-1]] >= 0 and distance < limit:
        previous, child = path[-1], int(links[path[-1]])
        y,x = divmod(previous,width)
        yy,xx = divmod(child,width)
        distance += pitch*(2.**.5 if yy!=y and xx!=x else 1.)
        path.append(child)
    return np.array(path,dtype=np.int32)


def native_points(grid, path):
    y,x=np.divmod(path,grid.shape[1])
    a,b=grid.transform*(x+.5,y+.5)
    return np.column_stack((a,b))


def downstream_crossings(points, lines, station, limit):
    subset=SimpleNamespace(xy=points)
    records=broad.exact_crossings(subset,list(range(len(points))),lines,station,limit)
    return sorted(records,key=lambda r:(r["route_segment_index"],r["route_segment_fraction"],r["mapped_feature_id"]))


def native_paths(grid, node, chosen_coarse_arm, chosen_crossing, lines, links, counts, edge):
    """Select the dominant physical native path, before checking area range."""
    r,c=divmod(node,grid.z.shape[1])
    groups=[]
    coarse_ids=set(int(i) for i in chosen_coarse_arm[1:8])
    cross_source=chosen_crossing["mapped_feature_id"]
    source_lines=[row for row in lines if row["feature_id"]==cross_source]
    for y in (2*r,2*r+1):
        for x in (2*c,2*c+1):
            origin=y*grid.shape[1]+x
            rec=int(links[origin])
            coords=divmod(rec,grid.shape[1]) if rec>=0 else None
            row=dict(raw_25m_yx=[y,x],upstream_cells=int(counts[origin]),area_km2=float(counts[origin])*.000625,
                     catchment_has_unknown_donors=bool(edge[origin]),receiver_yx=list(coords) if coords else None,
                     reference_owner=y==2*r+1 and x==2*c+1, reaches_coarse_outgoing_arm=False,
                     crosses_same_named_front=False, mapped_crossing=None)
            if rec>=0 and not edge[origin]:
                p=followed_path(links,origin,grid.shape,25.,ROUTE_LENGTH_M)
                ys,xs=np.divmod(p,grid.shape[1])
                targets=(ys//2)*grid.z.shape[1]+xs//2
                row["reaches_coarse_outgoing_arm"]=bool(coarse_ids.intersection(targets.tolist()))
                if row["reaches_coarse_outgoing_arm"]:
                    xy=native_points(grid,p)
                    hits=downstream_crossings(xy,source_lines,xy[0],TRACE_DISTANCE_M)
                    row.update(crosses_same_named_front=bool(hits), mapped_crossing=hits[0] if hits else None,
                               route_witness_en=xy.tolist())
            groups.append(row)
    honoring=[row for row in groups if row["reaches_coarse_outgoing_arm"] and row["crosses_same_named_front"]]
    dominant=min(honoring,key=lambda row:(-row["upstream_cells"],row["raw_25m_yx"])) if honoring else None
    return dict(
        window_raw_25m_half_open=[0,grid.shape[0],0,grid.shape[1]], all_four_25m_groups=groups,
        half_open_center_owner=groups[-1], dominant_mapped_arm_origin=dominant,
        four_cell_range_km2=[min(row["area_km2"] for row in groups),max(row["area_km2"] for row in groups)],
        owner_within_factor_two=bool(not groups[-1]["catchment_has_unknown_donors"] and LO<=groups[-1]["area_km2"]<=HI),
        dominant_within_factor_two=bool(dominant and LO<=dominant["area_km2"]<=HI),
        selector="Highest contributing native 25m origin that lies under the 50m footprint, reaches the first seven coarse outgoing groups and crosses the same official frontal thrust. Stable native flat coordinate breaks ties.",
    )


def role_and_banks(p, crossing, measures):
    strike=np.asarray(crossing["strike"])
    origin=np.asarray(crossing["xy"])
    angle=float(np.degrees(np.arccos(np.clip(abs(strike@p["tangent"]),0.,1.))))
    station_sign=float(tv.signed_cross(strike,p["center"]-origin))
    bank_reports=[]
    for span, (measurement, banks, _) in zip((1000,2000),measures):
        if banks is None:
            bank_reports.append(None)
            continue
        floor, brackets=banks
        offsets=tv.signed_cross(strike,p["points"][brackets]-origin)
        bank_reports.append(dict(
            span_m=2*span, floor_sample_index=floor, width_bracketing_sample_indices=brackets,
            same_side_as_station=bool(np.all(station_sign*offsets>0.)),
            station_signed_distance_m=station_sign, bracket_signed_distances_m=offsets.tolist(),
            side_convention="Sign is relative to the local provider segment at the actual downstream crossing. The station side is the observed upstream arm; any far-side bank remains a veto for this grade.",
        ))
    return angle, bank_reports


def screen(root,out):
    sites,records,landmark,basis=broad.source_inputs(root)
    site=next(s for s in sites if s["id"]=="bauges")
    grid=broad.Earth(root,site)
    links,upstream,areas,excluded=broad.routes(grid.z)
    raw_links,_,raw_areas,raw_excluded=broad.routes(grid.height_native)
    targets=np.flatnonzero((areas*.0025>=LO)&(areas*.0025<=HI)&~excluded&(links>=0)&(upstream>=0))
    all_lines,source_maps=broad.traces(grid,records,root)
    lines=[]
    for row in all_lines:
        exact=tv.typed(row["properties"].get("DESCR",""))
        if "chevauchement au front des chaines subalpines" in exact:
            lines.append(dict(row,label="explicit_outer_front"))
    if not lines:
        raise ValueError("The exact official BRGM frontal feature label was not found")
    a,b=np.array([r["a"] for r in lines]),np.array([r["b"] for r in lines])
    midpoint_index=cKDTree((a+b)/2.)
    safety=float(np.linalg.norm(b-a,axis=1).max()/2.)
    distance,_=broad.trace_bands(lines,grid.xy[targets])
    focused=targets[distance<=TRACE_DISTANCE_M]
    census=Counter(full_grid_size_matching_cells=len(targets), near_explicit_front_size_matching_cells=len(focused),
                   explicit_front_segments=len(lines), named_front_features=len({r["feature_id"] for r in lines}))
    best=[]
    held=[]
    for node in focused:
        center=grid.xy[node]
        path=followed_path(links,node,grid.z.shape,50.,ROUTE_LENGTH_M)
        selected_lines=[lines[i] for i in midpoint_index.query_ball_point(center,TRACE_DISTANCE_M+safety)]
        hit=downstream_crossings(grid.xy[path],selected_lines,center,TRACE_DISTANCE_M)
        if not hit:
            census["no_downstream_named_front_crossing"]+=1
            continue
        census["actual_downstream_named_front_crossing"]+=1
        p=tv.profile(grid,int(node),links,upstream)
        if p is None:
            census["insufficient_tangent"]+=1
            continue
        pair=[tv.bank_support(p["values"],span) for span in (1000,2000)]
        angle,banks=role_and_banks(p,hit[0],pair)
        if angle<45.:
            census["oblique_or_longitudinal"]+=1
            continue
        if any(x[0]["status"]!="measured" for x in pair):
            census["unmeasurable_both_spans"]+=1
            continue
        if any(x[0]["floor_offset_m"]!=0. for x in pair):
            census["displaced_statistic_floor"]+=1
            continue
        if any(not b["same_side_as_station"] for b in banks):
            census["one_or_more_banks_on_other_side_of_local_trace"]+=1
            continue
        census["same_arm_centered_floor_both_bank_sides"]+=1
        native=native_paths(grid,int(node),path,hit[0],selected_lines,raw_links,raw_areas,raw_excluded)
        role=dict(
            role="MAPPED_OUTER_FRONT_TRANSVERSE",actual_outer_front_role=True,
            independently_mapped_tangent_to_strike_deg=angle,
            first_mapped_structural_crossing=hit[0],first_downstream_mapped_structural_crossing=hit[0],structural_crossings=hit,
            route_witness_from_upper_to_lower_en=grid.xy[path].tolist(),
            upper_tangent_endpoint_en=tv.walk_segment(grid.xy,upstream,int(node),250.)[0].tolist(),
            lower_tangent_endpoint_en=tv.walk_segment(grid.xy,links,int(node),250.)[0].tolist(),
            distance_to_independent_geosite_landmark_m=float(np.linalg.norm(center-landmark)),
            same_side_banks_by_span=banks, explicit_description="Chevauchement au front des chaînes subalpines",
        )
        rank=(abs(float(areas[node])*.0025-TARGET),int(node))
        item=(rank,int(node),p,role,native)
        if native["dominant_within_factor_two"]:
            census["native_same_arm_size_matched"]+=1
            best.append(item)
        else:
            census["native_same_arm_or_area_veto"]+=1
            held.append(item)
    kept=[]
    for eligible, pool in ((True,best),(False,held)):
        if not pool:
            continue
        if not eligible and best:
            continue
        for rank,node,p,role,native in sorted(pool,key=lambda row:row[0]):
            if any(np.linalg.norm(np.asarray(w["station_en"])-p["center"])<250. for w in kept):
                continue
            witness=broad.record_station(grid,p,role,node,areas,links,root,records)
            witness.update(native_25m_sensitivity=native,statistics_on_size_matched_floor=eligible,
                           ranking=[0,0,-2,rank[0],node])
            witness["missing_support"]["matched_native_and_statistic_floor"]=not eligible
            witness["qualified_both_spans"]=bool(eligible and all(r["dry_structural_qualified"] for r in witness["span_reports"]))
            kept.append(witness)
            if len(kept)>=RETAINED_PER_CLASS:
                break
    ranked = [dict(candidate_id=w["candidate_id"],site=w["site"],source_crs=w["source_crs"],
                   projected_epsg=w["projected_epsg"],station_en=w["station_en"],
                   projected_50m_catchment_km2=w["projected_50m_catchment_km2"],
                   area_25m_km2=(w["native_25m_sensitivity"]["dominant_mapped_arm_origin"] or {}).get("area_km2"),
                   role=w["structural_role_evidence"]["role"],missing_support=w["missing_support"],
                   requested_bbox=w["targeted_missing_data_bbox"]) for w in kept]
    full=[w for w in kept if w["qualified_both_spans"]]
    result=out/"WITNESSES.json"
    tv.save(result,dict(witnesses=kept))
    tv.save(out/"SEARCH.json",dict(
        status="QUALIFIED_MATCHED_REFERENCE" if full else
        "OUTER_FRONT_GEOMETRY_AND_AREA_CONFIRMED_EXCLUSIONS_HELD" if best else "HELD_SIZE_AND_PROFILE_ALONG_MAPPED_FRONT",
        sites=[dict(site="bauges",counts=dict(census),structural_inputs=source_maps,dem=site["source"],
                    dem_sha256=site["sha256"])],
        qualifier=full[0]["candidate_id"] if full else None,qualified_reference_count=len(full),
        candidate_attempts_started=0,one_site_acquisition_candidate=ranked[0]["candidate_id"] if best and ranked and not full else None,
        kept_station_priority=ranked,projected_50m_area_target_km2=TARGET,projected_50m_area_limits_km2=[LO,HI],
        rule="Enumerate all untruncated size-matched 50m cells near the explicit BRGM frontal description; check the exact first downstream crossing, both centered floors and both upstream half-depth brackets at both spans, and the dominant connected native 25m catchment. Rank eligible heads by absolute 50m area distance only.",
        witness_file_sha256=tv.digest(result),basis=basis,scientific_acceptance=False,
    ))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for key in ("root","work","out"):
        parser.add_argument("--"+key,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        screen(args.root.resolve(),args.out.resolve())
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
