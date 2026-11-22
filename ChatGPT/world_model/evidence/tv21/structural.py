"""Tie the Chéran reference to the documented Pont de l'Abîme structural locus."""

import argparse
from html.parser import HTMLParser
from pathlib import Path
import traceback

import numpy as np
from rasterio.warp import transform_bounds, transform_geom

import reference_r1_source as evidence
from references import inside_ring


PIN = "717700e7649e2464e73b81ed2154ab4292f65ad9900dc804888ff7435679cc5b"


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.parts = []
        self.feed(path.read_text(encoding="utf8"))

    def handle_data(self, data):
        self.parts.append(data)

    def content(self):
        return evidence.typed(" ".join(" ".join(self.parts).split()))


def poly_contains(geometry, point):
    polygons = (geometry["coordinates"] if geometry["type"] == "MultiPolygon" else
                [geometry["coordinates"]] if geometry["type"] == "Polygon" else [])
    return any(inside_ring(point, p[0]) and not any(inside_ring(point, r) for r in p[1:]) for p in polygons)


def nearest_segment(parts, point):
    hits = []
    for part in parts:
        path = np.asarray(part)[:, :2]
        delta = np.diff(path, axis=0)
        squares = np.sum(delta**2, axis=1)
        frac = np.divide(((point-path[:-1])*delta).sum(axis=1), squares,
                          out=np.zeros(len(delta)), where=squares>0.)
        nearest = path[:-1]+np.clip(frac, 0., 1.)[:, None]*delta
        dist = np.linalg.norm(nearest-point, axis=1)
        if len(dist):
            k = int(dist.argmin())
            row = dict(distance_m=float(dist[k]), nearest_en=nearest[k].tolist(),
                       source_segment_en=[path[k].tolist(), path[k+1].tolist()],
                       at_part_endpoint=bool((k == 0 and frac[k] <= 0.) or (k == len(delta)-1 and frac[k] >= 1.)))
            hits.append(row)
    return min(hits, key=lambda row: row["distance_m"]) if hits else None


def named_paths(layer):
    out = []
    for f in layer["features"]:
        if evidence.typed(f["properties"].get("toponyme", "")).strip() not in ("le cheran", "cheran"):
            continue
        for part, points in enumerate(evidence.seq_points(f["geometry"])):
            xy = np.asarray(points)[:, :2]
            distinct = np.r_[True, np.any(np.diff(xy, axis=0) != 0., axis=1)]
            if distinct.sum() >= 3:
                out.append((f["id"], part, xy[distinct]))
    return out


def bridge_crossings(bridge_layer, river, published):
    choices = []
    for f in bridge_layer["features"]:
        attrs = f["properties"]
        names = " ".join(evidence.typed(v) for k,v in attrs.items() if "nom" in k.casefold() and v)
        asset = attrs.get("cleabs") or ""
        if ("pont de l'abime" not in names or str(attrs.get("position_par_rapport_au_sol")) != "1" or
                not asset.endswith(("67805621", "67805608"))):
            continue
        for coords in evidence.seq_points(f["geometry"]):
            road = np.asarray(coords)[:, :2]
            for c, d in zip(road[:-1], road[1:]):
                extension = d-c
                for ident, part, line in river:
                    a, b = line[:-1], line[1:]
                    along = b-a
                    denominator = evidence.signed_cross(along, extension)
                    s = np.divide(evidence.signed_cross(c-a, extension), denominator,
                                  out=np.full(len(a), np.nan), where=np.abs(denominator)>1.e-9)
                    t = np.divide(evidence.signed_cross(c-a, along), denominator,
                                  out=np.full(len(a), np.nan), where=np.abs(denominator)>1.e-9)
                    for i in np.flatnonzero((0.<=s)&(s<=1.)&(0.<=t)&(t<=1.)):
                        point = a[i]+s[i]*along[i]
                        choices.append(dict(
                            distance_to_published_viewpoint_m=float(np.linalg.norm(point-published)),
                            bridge_river_intersection_en=point.tolist(),
                            bridge=dict(id=f["id"], cleabs=asset, segment_en=[c.tolist(),d.tolist()], properties=attrs),
                            river_line=dict(id=ident, part=part, segment_index=int(i), fraction=float(s[i])),
                        ))
    return sorted(choices, key=lambda r: (r["distance_to_published_viewpoint_m"], r["bridge"]["id"]))


def map_custody(layers, origin, tangent):
    """Expose the exact BRGM codes, geometry gaps and river-side map supports."""
    nearest, formations = {}, {}
    for name, layer in layers.items():
        if not name.startswith("charm_"):
            continue
        if layer["role"] in ("faults", "geologic_contacts"):
            rows = []
            for f in layer["features"]:
                near = nearest_segment(evidence.seq_points(f["geometry"]), origin)
                if near is not None:
                    rows.append(dict(near, feature_id=f["id"], properties=f["properties"]))
            nearest[name] = sorted(rows, key=lambda r:r["distance_m"])[:8]
        if layer["role"] == "geology_units":
            profiles = []
            cross = np.array([tangent[1], -tangent[0]])
            for off in (-250,-100,-50,-25,0,25,50,100,250):
                point = origin+off*cross
                ids = [dict(id=f["id"], properties=f["properties"]) for f in layer["features"]
                       if poly_contains(f["geometry"], point)]
                profiles.append(dict(river_cross_offset_m=off, en=point.tolist(), exact_polygon_hits=ids))
            formations[name] = profiles
    return dict(nearest_brgm_structure_and_contact_records=nearest, map_partition_witness=formations,
                limitation="Department layers have separate spatial support. A line endpoint or gap at the watercourse does not establish a geological discontinuity nor an exact trace beneath the bridge.")


def evaluate(root, out):
    base = root/evidence.EVIDENCE
    directory = base/"tv21"
    evidence.pin(directory/"reference_r1_source.py", PIN)
    old = evidence.read(directory/"reference_r1/out/REFERENCE.json")
    fq = evidence.read(evidence.pin(base/"fq21/measure_r1/out/MEASURES.json", evidence.MEASURES_SHA256))
    site = next(s for s in fq["reference"] if s["id"] == "bauges")
    records = []
    for label, sha in evidence.SHA.items():
        if "ACQUISITION" in label:
            records.extend(evidence.read(evidence.pin(base/label, sha))["responses"])
    new = [evidence.read(path) for path in sorted(directory.glob("acquire_*/out/ACQUISITION.json"))]
    main = new[0]["bbox_2154"]
    official = {}
    for header in new:
        if header["decision"] != "D-64" or header["site"] != "bauges" or header["bbox_2154"] != main:
            raise ValueError("Changed Chéran study scope")
        for record in header["responses"]:
            if record["status"] == "RETAINED" and record["key"] in ("park_cluse", "park_canyon"):
                official[record["key"]] = record
            else:
                records.append(record)
    documents = [Document(evidence.pin(root/r["path"],r["sha256"])).content() for r in official.values()]
    narrative = bool(len(documents)==2 and all("chevauchement" in d and "abime" in d for d in documents) and
                     any("anticlinal" in d and "bassin molassique" in d for d in documents))
    search = transform_bounds("EPSG:2154", f"EPSG:{site['projected_epsg']}", *main)
    grid = evidence.Grid(root, site, [v+(-400 if i<2 else 400) for i,v in enumerate(search)])
    layers, sources = evidence.load_layers(root, grid, records)
    rivers = named_paths(layers["water_axes"])
    choices = bridge_crossings(layers["pont_roads"], rivers, np.asarray(site["origin_en"]))
    if not choices:
        evidence.save(out/"STRUCTURAL.json",dict(status="HELD_BRIDGE_CROSSING_GEOMETRY", official_context=official,
                                                official_context_independently_located=narrative))
        return
    bridge = choices[0]
    origin = np.asarray(bridge["bridge_river_intersection_en"])
    identifier = bridge["river_line"]
    line, = [xy for ident, part, xy in rivers if ident==identifier["id"] and part==identifier["part"]]
    distances = np.r_[0.,np.linalg.norm(np.diff(line,axis=0),axis=1).cumsum()]
    i = identifier["segment_index"]
    route_origin = distances[i]+identifier["fraction"]*(distances[i+1]-distances[i])
    def locate(s):
        return np.stack([np.interp(s, distances, line[:, k]) for k in (0,1)], axis=-1)
    sides = np.array([-1.,1.])
    witness = route_origin+sides[:,None]*np.arange(500.,1101.,100.)
    if witness.min() < 0 or witness.max() > distances[-1]:
        raise ValueError("Named river part does not support the upstream direction witness")
    shore_z = grid.sample(locate(witness))[0]
    levels = np.median(shore_z,axis=1)
    if not np.isfinite(levels).all() or levels[0]==levels[1]:
        raise ValueError("DEM does not distinguish the upstream side at the documented locus")
    upstream = float(sides[levels.argmax()])
    local = locate(route_origin+upstream*np.array([-150.,150.]))
    tangent = local[0]-local[1]
    tangent /= np.linalg.norm(tangent)
    maps = map_custody(layers, origin, tangent)
    masks = evidence.evidence_planes(grid, layers, {})
    v, cases = [], []
    offsets = [741]+list(range(500,1251,50))
    for offset in offsets:
        station_m = route_origin+upstream*offset
        along = station_m+upstream*np.array([0.,-250.,250.])
        if along.min()<0 or along.max()>distances[-1]:
            cases.append(dict(upstream_m=offset,held="Mapped branch lacks tangent support"))
            continue
        station, a, b = locate(along)
        length = np.linalg.norm(a-b)
        if length<250.:
            cases.append(dict(upstream_m=offset,held="Mapped branch lacks a coherent local 500 m tangent"))
            continue
        direction = (a-b)/length
        cross = np.array([direction[1], -direction[0]])
        points = station+evidence.OFFSETS[:,None]*cross
        values, rr, cc, inside = grid.sample(points)
        p = dict(center=station,tangent=direction,cross=cross,points=points,values=values,row=rr,col=cc,
                 inside=inside,up_path=[],down_path=[])
        spans = evidence.evaluate(grid,p,masks,narrative)
        middles = distances[(min(station_m,route_origin)<distances)&(distances<max(station_m,route_origin))]
        along_route = locate(np.r_[station_m,middles[::-1] if upstream>0 else middles,route_origin])
        anchors = dict(
            reference_location_method="DOCUMENTED_BRIDGE_LOCUS", bridge_river_intersection_en=origin.tolist(),
            distance_along_mapped_reach_approx_m=offset, reference_downstream_route_to_crossing_en=along_route.tolist(),
            exact_tangent_endpoint_en=[a.tolist(),b.tolist()], structural_strike_angle_qualified=False,
            morphological_match_used_for_selection=False,
        )
        for span in spans:
            physical_role = bool(narrative and span["mapped_bilateral_formation_evidence"])
            span["local_structural_location_grade"] = (
                "MAPPED_UPSTREAM_TRANSVERSE_GORGE_WITH_BILATERAL_FORMATION_SUPPORT" if physical_role else
                "DOCUMENTED_MAPPED_REACH_ONLY")
            span["clean_structural_target_qualified"] = span["dry_structural_qualified"]
            span["structural_location_condition_scope"] = (
                "Upstream of the exact mapped bridge-river landmark, tied to the documented outer-thrust locus. "
                "The exact geological trace, independent strike angle, and separate numeric calibration remain distinct."
            )
        cases.append(dict(upstream_m=offset,station_en=station.tolist(),section_cross_en=cross.tolist(),
                          span_reports=spans))
        eligible = all(s["mapped_active_gorge_surface_qualified"] for s in spans)
        if offset==741 or eligible:
            v.append((offset,eligible,p,spans,anchors))
    chosen = [item for item in v if item[0]==741]
    if not (chosen and chosen[0][1]):
        alt = [item for item in v if item[0]!=741 and item[1]]
        if alt:
            chosen.append(min(alt,key=lambda row:(abs(row[0]-741),row[0])))
    final = [evidence.report_profile(grid,p,layers,
             "PRESPECIFIED_LP_DISTANCE_UPSTREAM" if offset==741 else "NEAREST_EVIDENCE_ELIGIBLE_ALTERNATIVE",
             spans,anchors=anchors) for offset,_,p,spans,anchors in chosen]
    path = out/"STRUCTURAL_PROFILES.json"
    evidence.save(path,dict(profiles=final))
    evidence.save(out/"STRUCTURAL.json", dict(
        status="DOCUMENTED_BRIDGE_LOCUS" if narrative else "HELD_PRIMARY_LOCUS_TEXT",
        structural_anchor=dict(bridge, all_map_crossings=choices,
                               viewpoint_coordinates_en=site["origin_en"], official_context=official,
                               mapped_bridge_river_locus_confirmed=narrative,
                               uncertainty="Bridge-river intersection locates the reported outer-thrust vicinity. It is not a subsurface feature coordinate. No cross-bank line extrapolation is used."),
        structural_transverse_role="Cluse across a ramp anticline, field interpretation of the authority; no numerical local strike assigned",
        brgm_map_custody=maps, uphill_direction_dem_m=levels.tolist(), search_receipts=sources,
        prespecified_distance_m=741, same_reach_alternatives=cases, selected_distances_m=[row[0] for row in chosen],
        audited_profiles_sha256=evidence.digest(path), original_reference_r1_status=old["status"],
        qualified_clean_spans=sum(s["dry_structural_qualified"] for p in final for s in p["span_reports"]),
        qualified_exposed_gorge_spans=sum(s["mapped_active_gorge_surface_qualified"] for p in final for s in p["span_reports"]),
        source_code_r1_sha256=PIN, no_new_reach=True,
    ))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for key in ("root","work","out"):
        parser.add_argument("--"+key,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        evaluate(args.root.resolve(),args.out.resolve())
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
