"""Find connected size-matched Earth valley stations without target-shape ranking."""

import argparse
from collections import Counter
import math
from pathlib import Path
import sys
import traceback
from zipfile import ZipFile

import numpy as np
import rasterio
from scipy.ndimage import maximum_filter
from scipy.spatial import cKDTree
from rasterio.warp import transform_bounds, transform_geom

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"tv21"))
import reference_r1_source as tv


EVIDENCE = tv.EVIDENCE
TARGET = .16034
AREA_LIMITS = (.08017, .32068)
NATIVE_HALF_WINDOW = 80  # 2 km in all directions at the retained 25 m posting.
TANGENT_HALF_M = 250.
SEARCH_PER_SITE = 4800
KEEP_PER_SITE = 14


class Earth:
    def __init__(self, root, site):
        self.site = site
        self.path = tv.pin(root/site["source"], site["sha256"])
        with rasterio.open(self.path) as ds:
            if ds.res != (25.,25.) or ds.transform.b or ds.transform.d or not ds.crs.to_epsg() == site["projected_epsg"]:
                raise ValueError("Changed north-up 25 m source")
            if max(ds.shape) > 2500 or any(n % 2 for n in ds.shape):
                raise ValueError("Search supports an even bounded source grid")
            raw = ds.read(1)
            self.good_native = np.isfinite(raw)&~np.isin(raw,[-9999.,-32768.,-32767.])&(ds.read_masks(1)>0)
            self.height_native = np.where(self.good_native, raw, np.nan).astype(float)
            self.z = tv.pair_grid(self.height_native).mean((1,3))
            self.good = np.isfinite(self.z)
            self.transform, self.crs, self.shape, self.bounds = ds.transform, ds.crs, ds.shape, tuple(ds.bounds)
            self.source_row, self.source_col = 0, 0
        rr, cc = np.indices(self.z.shape)
        self.x, self.y = self.transform*(2*cc+1., 2*rr+1.)
        self.xy = np.column_stack((self.x.ravel(), self.y.ravel()))

    locate = tv.Grid.locate
    sample = tv.Grid.sample
    contributor_bbox = tv.Grid.contributor_bbox
    raster_hit = tv.Grid.raster_hit
    query_coverage = tv.Grid.query_coverage


def routes(height):
    """Projected D8 and upstream cells, with full uncertainty propagation."""
    h, w = height.shape
    good = np.isfinite(height)
    halo = np.pad(height, 1, constant_values=np.nan)
    best = np.zeros(height.shape)
    r, c = np.indices(height.shape)
    receiver = np.full(height.shape, -1, dtype=np.int32)
    for dy, dx in ((dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx):
        z = halo[1+dy:1+dy+h, 1+dx:1+dx+w]
        rate = (height-z)/math.hypot(dy, dx)
        use = rate > best
        best[use] = rate[use]
        receiver[use] = (r[use]+dy)*w+c[use]+dx
    receiver = receiver.ravel()
    area = good.ravel().astype(np.int32)
    truncated = maximum_filter(~good, size=3, mode="constant", cval=True).ravel()
    upstream = np.full(height.size, -1, dtype=np.int32)
    for origin in np.argsort(-height.ravel(), kind="stable"):
        target = receiver[origin]
        if target < 0:
            continue
        area[target] += area[origin]
        truncated[target] |= truncated[origin]
        other = upstream[target]
        if other < 0 or (-area[origin], origin) < (-area[other], other):
            upstream[target] = origin
    return receiver, upstream, area, truncated


def native_witness(grid, row, col):
    y, x = 2*row+1, 2*col+1  # Half-open ownership of the 50 m group center.
    ya, yb = max(0,y-NATIVE_HALF_WINDOW), min(grid.shape[0],y+NATIVE_HALF_WINDOW+1)
    xa, xb = max(0,x-NATIVE_HALF_WINDOW), min(grid.shape[1],x+NATIVE_HALF_WINDOW+1)
    height = grid.height_native[ya:yb,xa:xb]
    receiver, _, area, unknown = routes(height)
    masks = []
    for yp in (y-1,y):
        for xp in (x-1,x):
            origin = (yp-ya)*height.shape[1]+xp-xa
            nxt = receiver[origin]
            r,c = divmod(int(nxt),height.shape[1])
            masks.append(dict(
                raw_25m_yx=[yp,xp], reference_owner=yp==y and xp==x,
                upstream_cells=int(area[origin]), area_km2=float(area[origin])*.000625,
                catchment_has_unknown_donors=bool(unknown[origin]),
                receiver_yx=[r+ya,c+xa] if nxt>=0 else None,
            ))
    canonical = masks[-1]
    return dict(
        window_raw_25m_half_open=[ya,yb,xa,xb], half_open_center_owner=canonical,
        all_four_25m_groups=masks, four_cell_range_km2=[min(v["area_km2"] for v in masks),max(v["area_km2"] for v in masks)],
        owner_within_factor_two=(AREA_LIMITS[0]<=canonical["area_km2"]<=AREA_LIMITS[1] and
                                 not canonical["catchment_has_unknown_donors"]),
    )


def clipped_segments(geometry, box):
    for part in tv.seq_points(geometry):
        p = np.asarray(part)[:, :2]
        for a,b in zip(p[:-1],p[1:]):
            if not (np.array_equal(a,b) or max(a[0],b[0]) < box[0] or min(a[0],b[0]) > box[2] or
                    max(a[1],b[1]) < box[1] or min(a[1],b[1]) > box[3]):
                yield a,b


def structural_shape_layers(path, grid):
    """The regional scan needs mapped structural lines only."""
    with ZipFile(path) as archive:
        names = {name.casefold(): name for name in archive.namelist()}
        for name in names.values():
            if "_L_STRUCT_" not in name.upper() or not name.casefold().endswith(".shp"):
                continue
            prj = names[(name[:-4]+".prj").casefold()]
            crs = rasterio.crs.CRS.from_wkt(archive.read(prj).decode("latin1"))
            bbox = transform_bounds(grid.crs,crs,*grid.bounds,densify_pts=21)
            yield name,[feature for feature,_ in tv.shape_records(archive,name,bbox)],crs


def traces(grid, records, root):
    """Select actual typed structural maps. Mixed fault/thrust codes stay ambiguous."""
    rows, custody = [], []
    for record in records:
        if record["site"] != grid.site["id"] or record["status"] != "RETAINED":
            continue
        if record["format"] == "charm_archive":
            path = tv.pin(root/record["path"],record["sha256"])
            datasets = structural_shape_layers(path,grid)
        elif record["semantic"] == "faults":
            path = tv.pin(root/record["path"],record["sha256"])
            feats,src,_ = tv.vector_response(path,record)
            datasets = [(record["key"],feats,src)]
        else:
            continue
        for named, features, crs in datasets:
            custody.append(dict(archive=record["path"], sha256=record["sha256"], layer=named,
                                clipped_features=len(features), original_source=record.get("url")))
            for feature in features:
                text = tv.typed(" ".join(str(v) for v in feature["properties"].values()))
                if not any(key in text for key in ("chevauch", "thrust", "faille inverse", "reverse")):
                    continue
                label = ("explicit_outer_front" if any(k in text for k in ("chevauchement frontal", "frontal thrust", "outer thrust")) else
                         "ambiguous_fault_or_thrust" if any(k in text for k in ("faille ou chevauch", "fault or thrust")) else
                         "typed_thrust_or_reverse")
                if feature.get("geometry") is None:
                    continue
                geom = transform_geom(crs,grid.crs,feature["geometry"])
                for a,b in clipped_segments(geom, grid.bounds):
                    rows.append(dict(a=a,b=b,label=label, feature_id=str(feature["id"]), layer=named,
                                     properties=feature["properties"]))
    return rows,custody


def trace_bands(lines, locations):
    if not lines:
        return np.full(len(locations),np.inf), np.full(len(locations),-1)
    # Densify for proximity screening only. Final crossing uses raw segments.
    mapped, idx = [], []
    for i, row in enumerate(lines):
        n=int(np.linalg.norm(row["b"]-row["a"])//30.)+2
        mapped.extend(np.linspace(row["a"],row["b"],n))
        idx.extend([i]*n)
    distance, loc = cKDTree(np.asarray(mapped)).query(locations)
    return distance,np.asarray(idx,dtype=int)[loc]


def exact_crossings(grid, path, lines, stations, max_distance_m):
    """Compare physical tributary segments against the unbuffered structural lines."""
    if len(path)<2 or not lines:
        return []
    reg = grid.xy[path]
    near = (reg.min(axis=0)-10,reg.max(axis=0)+10)
    out=[]
    for edge in lines:
        c,d=edge["a"],edge["b"]
        if np.any(np.maximum(c,d)<near[0]) or np.any(np.minimum(c,d)>near[1]):
            continue
        a,b=reg[:-1],reg[1:]
        r,u=b-a,d-c
        den=tv.signed_cross(r,u)
        s=np.divide(tv.signed_cross(c-a,u),den,out=np.full(len(a),np.nan),where=np.abs(den)>1.e-9)
        t=np.divide(tv.signed_cross(c-a,r),den,out=np.full(len(a),np.nan),where=np.abs(den)>1.e-9)
        for k in np.flatnonzero((0<=s)&(s<=1)&(0<=t)&(t<=1)):
            point=a[k]+s[k]*r[k]
            dist=float(np.linalg.norm(point-stations))
            if dist>max_distance_m:
                continue
            strike=u/np.linalg.norm(u)
            out.append(dict(xy=point.tolist(),distance_to_station_m=dist,strike=strike.tolist(),
                            route_segment_index=int(k),route_segment_fraction=float(s[k]),
                            river_segment_en=[a[k].tolist(),b[k].tolist()], trace_segment_en=[c.tolist(),d.tolist()],
                            role=edge["label"], mapped_feature_id=edge["feature_id"],
                            layer=edge["layer"], properties=edge["properties"]))
    order={"explicit_outer_front":0, "typed_thrust_or_reverse":1,"ambiguous_fault_or_thrust":2}
    return sorted(out,key=lambda r:(order[r["role"]],r["distance_to_station_m"],r["mapped_feature_id"]))


def local_path(xy, receiver, start, limit):
    node = int(start)
    selected = [node]
    distance = 0.
    while receiver[node] >= 0 and distance < limit:
        next_node = int(receiver[node])
        distance += float(np.linalg.norm(xy[node]-xy[next_node]))
        selected.append(next_node)
        node = next_node
    return selected


def screened_geometry(grid,node,receiver,upstream,lines,closest,dist,landmark,midpoint_index,max_half_length):
    p = tv.profile(grid,node,receiver,upstream)
    if p is None:
        return None
    forward = local_path(grid.xy,receiver,node,1650.)
    backward = local_path(grid.xy,upstream,node,500.)
    route = backward[::-1][:-1]+forward
    local_lines = (midpoint_index.query_ball_point(p["center"],1450.+max_half_length)
                   if midpoint_index is not None and dist<=1650. else [])
    crossings = exact_crossings(grid,route,[lines[i] for i in local_lines],p["center"],1450.)
    typed_crossing = next((row for row in crossings if row["role"]!="ambiguous_fault_or_thrust"),None)
    typed_angle = None
    if typed_crossing is not None:
        strike=np.asarray(typed_crossing["strike"])
        typed_angle=float(np.degrees(np.arccos(np.clip(abs(strike@p["tangent"]),0.,1.))))
    selected = min(crossings,key=lambda row:(row["route_segment_index"],row["route_segment_fraction"])) if crossings else None
    receiver_crossing = next((row for row in sorted(crossings,key=lambda r:(r["route_segment_index"],r["route_segment_fraction"]))
                              if row["route_segment_index"]>=len(backward)-1),None)
    geographic = float(np.linalg.norm(p["center"]-landmark))
    outer = bool(typed_crossing and typed_crossing["role"]=="explicit_outer_front" and typed_angle>=45.)
    structural = dict(
        role=("MAPPED_OUTER_FRONT_TRANSVERSE" if outer else
              "MAPPED_TYPED_THRUST_TRANSVERSE_OUTER_FRONT_UNRESOLVED" if typed_angle is not None and typed_angle>=45. else
              "MAPPED_STRUCTURAL_CROSSING_TECTONIC_ROLE_HELD" if selected else
              "FRONT_NEIGHBORHOOD_WITHOUT_MAPPED_TRANSVERSE_CROSSING"),
        actual_outer_front_role=outer, independently_mapped_tangent_to_strike_deg=typed_angle,
        distance_to_independent_geosite_landmark_m=geographic,
        nearest_mapped_trace_sample_m=float(dist) if np.isfinite(dist) else None,
        trace_candidate_feature_id=lines[closest]["feature_id"] if closest>=0 else None,
        structural_crossings=crossings,first_mapped_structural_crossing=selected,
        first_downstream_mapped_structural_crossing=receiver_crossing,
        route_witness_from_upper_to_lower_en=grid.xy[route].tolist(),
        upper_tangent_endpoint_en=tv.walk_segment(grid.xy,upstream,node,TANGENT_HALF_M)[0].tolist(),
        lower_tangent_endpoint_en=tv.walk_segment(grid.xy,receiver,node,TANGENT_HALF_M)[0].tolist(),
    )
    return p,structural


def shoulder_bounds(z, contaminated, side):
    good = np.sort(z[side & ~contaminated])
    edits = int((side & contaminated).sum())
    if not len(good):
        return None
    low = np.median(np.r_[np.full(edits, -np.inf),good])
    high = np.median(np.r_[good,np.full(edits, np.inf)])
    return [float(low),float(high)] if np.isfinite([low,high]).all() else None


def engineering_sensitivity(values, work, water, span, floor, banks):
    """Bound shoulder-median influence without assigning unmeasured heights."""
    offsets=tv.OFFSETS
    include=np.abs(offsets)<=span
    floor_zone=include&(np.abs(offsets)<=400.)
    affected=work|water
    between=np.zeros(offsets.size,dtype=bool)
    if banks:
        between[banks[0]:banks[-1]+1]=True
    exact_floor_and_banks=not affected[floor_zone|between].any()
    side_support=[shoulder_bounds(values,affected,include&(sign*offsets>=.75*span)) for sign in (-1,1)]
    depth=None
    if exact_floor_and_banks and all(side_support):
        depth=[float(min(l,r)-values[floor]) for l,r in zip(*side_support)]
    return dict(
        floor_search_intersected_groups=int(affected[floor_zone].sum()),
        floor_to_bank_intersected_groups=int(affected[between].sum()),
        exact_floor_and_original_half_depth_bank_interval_clear=bool(exact_floor_and_banks),
        shoulder_median_interval_m=side_support, incision_interval_m=depth,
        method="Both worst-case order-statistic medians assign masked shoulder footprints -infinity/+infinity. No floor or bank replacement.",
    )


def record_station(grid,p,structural,node,area,receiver,root,cords):
    row,col=divmod(node,grid.z.shape[1])
    native=native_witness(grid,row,col)
    footprint = np.asarray(p["points"])
    low=footprint.min(axis=0)-75.
    high=footprint.max(axis=0)+75.
    box=np.r_[low,high].tolist()
    # Exact masks on the same original 25 m footprint. Load only the needed
    # local window (plus a margin preserving contributor ownership).
    nearby=tv.Grid(root,grid.site,box)
    layers,occlusions=tv.load_layers(root,nearby,cords)
    masks=tv.evidence_planes(nearby,layers,tv.local_review(root,nearby))
    local=dict(p,up_path=[],down_path=[])
    values,rr,cc,inside=nearby.sample(footprint)
    if not np.array_equal(values,p["values"],equal_nan=True):
        raise ValueError("Local overlay crop changed FQ21 contributor elevations")
    local.update(values=values,row=rr,col=cc,inside=inside)
    verdicts=tv.evaluate(nearby,local,masks,False)
    path=np.asarray(structural["route_witness_from_upper_to_lower_en"])
    ar,ac,_=grid.locate(path)
    arm=set((ar*grid.z.shape[1]+ac).tolist())
    work=masks["works"][rr,cc]&inside
    wet=masks["water"][rr,cc]&inside
    for span in verdicts:
        floor=span["floor_sample_index"]
        if floor is None:
            continue
        fy,fx=p["row"][floor],p["col"][floor]
        floor_id=int(fy)*grid.z.shape[1]+int(fx)
        on_station=(floor_id==node)
        same_arm=floor_id in arm
        area_at_floor=float(area[floor_id])*.0025
        span["physical_statistic_floor"] = dict(
            source_raw25_origin_yx=[2*int(fy),2*int(fx)], same_50m_group_as_catchment_station=on_station,
            on_exact_station_arm=same_arm, contributing_50m_cells=int(area[floor_id]),catchment_area_km2=area_at_floor,
            within_factor_two=AREA_LIMITS[0]<=area_at_floor<=AREA_LIMITS[1],
        )
        banks=span["width_bracketing_sample_indices"]
        span["mapped_works_and_water_sensitivity"]=engineering_sensitivity(
            values,work,wet,span["half_span_m"],floor,banks)
        trace=next((r for r in structural["structural_crossings"] if r["role"]!="ambiguous_fault_or_thrust"),None)
        if trace:
            center=np.asarray(trace["xy"])
            strike=np.asarray(trace["strike"])
            span["mapped_bank_side"]=dict(
                station_signed_distance_m=float(tv.signed_cross(strike,p["center"]-center)),
                bracket_signed_distances_m=[float(tv.signed_cross(strike,footprint[i]-center)) for i in banks],
                convention="Relative to local mapped line at true tributary crossing. Actual mapped lithologies are retained in the source feature hits.",
            )
    # File evidence includes exact contributor geometry, not just sample centers.
    witness=tv.report_profile(nearby,local,layers,"AREA_MATCHED_TRANSVERSE_SEARCH",verdicts,
                              anchors=dict(geometry_rank_used_measured_values=False))
    witness["upstream_tangent_node_en"]=grid.xy[p["up_path"]].tolist()
    witness["downstream_tangent_node_en"]=grid.xy[p["down_path"]].tolist()
    next_id=int(receiver[node])
    area_km2=float(area[node])*.0025
    floor_ok=all(s.get("physical_statistic_floor",{}).get("on_exact_station_arm") and
                 s["physical_statistic_floor"]["within_factor_two"] for s in verdicts)
    matched=bool(native["owner_within_factor_two"] and floor_ok)
    complete=bool(structural["actual_outer_front_role"] and matched and
                  all(s["dry_structural_qualified"] for s in verdicts))
    witness.update(
        candidate_id=f"{grid.site['id']}:{2*row}:{2*col}", source_dem=grid.path.relative_to(root).as_posix(),
        source_dem_sha256=grid.site["sha256"], projected_epsg=grid.crs.to_epsg(),
        raw_source_25m_yx=[2*row,2*col], projected_50m_yx=[row,col],
        projected_50m_cells=int(area[node]), projected_50m_catchment_km2=area_km2,
        catchment_has_unknown_donors=False, working_raw_25m_half_open=[0,grid.shape[0],0,grid.shape[1]],
        projected_50m_receiver_source_raw25_origin_yx=[2*(next_id//grid.z.shape[1]),2*(next_id%grid.z.shape[1])] if next_id>=0 else None,
        native_25m_sensitivity=native, statistics_on_size_matched_floor=matched,
        structural_role_evidence=structural, consultation=occlusions, qualified_both_spans=complete,
        missing_support=dict(
            physical_outer_front_role=not structural["actual_outer_front_role"],
            matched_native_and_statistic_floor=not matched, missing_clean_dry_spans=[
                row["full_span_m"] for row in verdicts if not row["dry_structural_qualified"]],
        ),
    )
    request_bbox=np.r_[footprint.min(axis=0)-100.,footprint.max(axis=0)+100.].tolist()
    witness["targeted_missing_data_bbox"]=dict(projected_epsg=grid.crs.to_epsg(),bbox=request_bbox)
    return witness


def source_inputs(root):
    base=root/EVIDENCE
    fq=tv.pin(base/"fq21/measure_r1/out/MEASURES.json",tv.MEASURES_SHA256)
    old=[]
    for name,sha in tv.SHA.items():
        if "ACQUISITION" in name:
            old.extend(tv.read(tv.pin(base/name,sha))["responses"])
    tv_manifests=sorted((base/"tv21").glob("acquire_*/out/ACQUISITION.json"))
    cv_manifests=sorted(HERE.glob("acquire_*/out/ACQUISITION.json"))
    for path in tv_manifests+cv_manifests:
        old.extend(tv.read(path)["responses"])
    # An actual immutable SQ21 GNS contextual trace is a legitimate older lead.
    rel,sha=tv.LOCAL["cq_context"]
    context=tv.read(tv.pin(base/rel,sha))
    for row in context["responses"]:
        if row["id"]=="faults":
            old.append(dict(row,site="canterbury_foothills",key="retained_gns_faults",semantic="faults",
                            epsg=4326,format="wfs_json",
                            edition="Retained GNS 1:250,000 mapped faults; WFS edition unassigned"))
    structural=tv.pin(base/"tv21/reference_r2/out/STRUCTURAL.json",
                      "23737b869e48c6e682d22171ebf9c251103998d1f53f989fca2517f3eee7054a")
    locus=tv.read(structural)["structural_anchor"]["bridge_river_intersection_en"]
    return tv.read(fq)["reference"],old,np.array(locus),[
        dict(path=p.relative_to(root).as_posix(),sha256=tv.digest(p)) for p in [fq,structural]+tv_manifests+cv_manifests]


def search_site(root,site,records,bauges_landmark):
    grid=Earth(root,site)
    receiver,upstream,area,unknown=routes(grid.z)
    good=(AREA_LIMITS[0]<=area*.0025)&(area*.0025<=AREA_LIMITS[1])
    eligible=np.flatnonzero(good&~unknown&(receiver>=0)&(upstream>=0))
    landmark=bauges_landmark if site["id"]=="bauges" else np.asarray(site["origin_en"])
    lines, trace_inputs=traces(grid,records,root)
    dist,closest=trace_bands(lines,grid.xy[eligible])
    if lines:
        endpoints_a=np.array([row["a"] for row in lines])
        endpoints_b=np.array([row["b"] for row in lines])
        midpoint_index=cKDTree((endpoints_a+endpoints_b)/2.)
        max_half_length=float(np.linalg.norm(endpoints_a-endpoints_b,axis=1).max()/2.)
    else:
        midpoint_index,max_half_length=None,0.
    geosite=np.linalg.norm(grid.xy[eligible]-landmark,axis=1)
    # Direct map proximity/independent landmark define a reproducible bounded
    # screen on the full source grid. Closest-area rank never uses morphology.
    near=(dist<=700.)|(geosite<=4200.)
    relevant=np.flatnonzero(near)
    priority=sorted(relevant.tolist(),key=lambda i:(abs(float(area[eligible[i]])*.0025-TARGET),int(eligible[i])))
    counters=Counter(
        size_matching_cells_on_full_grid=int(good.sum()), size_matching_cells_with_input_edge_or_void=int((good&unknown).sum()),
        size_matching_routes_with_complete_upslope_support=len(eligible), size_matching_routes_in_map_or_geosite_screen=len(priority),
        retained_dtm_50m_cells=grid.z.size, mapped_structural_segments=len(lines),
    )
    provisional=[]
    for i in priority[:SEARCH_PER_SITE]:
        node=int(eligible[i])
        counters["size_matching_stations_tested"]+=1
        item=screened_geometry(grid,node,receiver,upstream,lines,closest[i],dist[i],landmark,midpoint_index,max_half_length)
        if item is None:
            counters["insufficient_route_tangent_support"]+=1
            continue
        p,structure=item
        rows=[tv.section(p["values"],span) for span in (1000,2000)]
        measured=sum(row["status"]=="measured" for row in rows)
        on_floor=all(row.get("floor_offset_m")==0. for row in rows)
        counters["full_route_profiles"]+=1
        counters["measured_both_spans"]+=int(measured==2)
        counters["measured_both_on_station_floor"]+=int(measured==2 and on_floor)
        counters[structure["role"]]+=1
        if not measured:
            continue
        role_rank={"MAPPED_OUTER_FRONT_TRANSVERSE":0,"MAPPED_TYPED_THRUST_TRANSVERSE_OUTER_FRONT_UNRESOLVED":1,
                   "MAPPED_STRUCTURAL_CROSSING_TECTONIC_ROLE_HELD":2,
                   "FRONT_NEIGHBORHOOD_WITHOUT_MAPPED_TRANSVERSE_CROSSING":3}[structure["role"]]
        rank=(role_rank,int(not on_floor),-measured,abs(float(area[node])*.0025-TARGET),node)
        provisional.append((rank,node,p,structure))
    kept=[]
    for rank,node,p,structure in sorted(provisional,key=lambda r:r[0]):
        if any(np.linalg.norm(np.asarray(w["station_en"])-p["center"])<200. for w in kept):
            continue
        kept.append(record_station(grid,p,structure,node,area,receiver,root,records))
        kept[-1]["ranking"]=list(rank)
        if len(kept)>=KEEP_PER_SITE:
            break
    return dict(site=site["id"],dem=site["source"],dem_sha256=site["sha256"],source_crs=grid.crs.to_string(),
                structural_inputs=trace_inputs,landmark_en=landmark.tolist(),counts=dict(counters),
                tested_candidates_limited=len(priority)>SEARCH_PER_SITE,kept_candidates=[w["candidate_id"] for w in kept]),kept


def run(root,out):
    sites,records,locus,basis=source_inputs(root)
    summaries,all_witnesses=[],[]
    for site in sorted(sites,key=lambda s:s["id"]!="bauges"):
        summary,kept=search_site(root,site,records,locus)
        summaries.append(summary)
        all_witnesses.extend(kept)
    full=[w for w in all_witnesses if w["qualified_both_spans"]]
    eligible_leads=[w for w in all_witnesses if
                    w["statistics_on_size_matched_floor"] and
                    all(s["measurement"]["status"]=="measured" for s in w["span_reports"])]
    # Qualified role and observed metric availability are gates. The area
    # distance ranks otherwise comparable leads, without target-shape fitting.
    priority=sorted(eligible_leads,key=lambda w:(w["ranking"][0],w["ranking"][3],w["candidate_id"]))
    best=sorted(full,key=lambda w:(w["ranking"][3],w["candidate_id"]))[0] if full else None
    p=out/"WITNESSES.json"
    tv.save(p,dict(witnesses=all_witnesses))
    tv.save(out/"SEARCH.json",dict(
        status="QUALIFIED_MATCHED_REFERENCE" if best else "HELD_QUALIFIED_REFERENCE",
        candidate_attempts_started=0, qualifier=best["candidate_id"] if best else None,
        projected_50m_area_target_km2=TARGET, projected_50m_area_limits_km2=list(AREA_LIMITS),
        rule="Use complete projected D8 drainage areas, exclude any unknown border or NoData donor, require independently mapped transverse structural geometry and exact dry measurement support. Rank by area distance, not width/incision.",
        native_25m_definition="Independent 25 m D8. The half-open owner of each 50 m group center is the declared 25 m routing origin. The other three neighboring 25 m origins expose support sensitivity.",
        sites=summaries,qualified_reference_count=len(full),
        kept_station_priority=[dict(candidate_id=w["candidate_id"],site=w["site"],source_crs=w["source_crs"],
                                    projected_epsg=w["projected_epsg"],station_en=w["station_en"],
                                    projected_50m_catchment_km2=w["projected_50m_catchment_km2"],
                                    area_25m_km2=w["native_25m_sensitivity"]["half_open_center_owner"]["area_km2"],
                                    role=w["structural_role_evidence"]["role"],missing_support=w["missing_support"],
                                    requested_bbox=w["targeted_missing_data_bbox"]) for w in priority],
        one_site_acquisition_candidate=priority[0]["candidate_id"] if priority and best is None else None,
        one_site_acquisition_needed_only_if_released=(
            "Exact projected station contributor rectangle with dated mapped hydrography, works and actual FQ grid source date; "
            "an authoritative local outer-front role only where unresolved. No procurement is executed here."
        ),
        witness_file_sha256=tv.digest(p),basis=basis,scientific_acceptance=False,
    ))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for key in ("root","work","out"):
        parser.add_argument("--"+key,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args.root.resolve(),args.out.resolve())
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
