"""Screen new transverse profiles linked to independently traced terrain valleys."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import sys
import struct
import traceback
import unicodedata
import warnings
from zipfile import BadZipFile, ZipFile

import numpy as np
from pyproj import Transformer
import rasterio
from rasterio.enums import ColorInterp, Resampling
from rasterio.errors import NotGeoreferencedWarning
from rasterio.features import geometry_mask
from rasterio.transform import from_bounds
from rasterio.warp import reproject, transform_bounds, transform_geom
from rasterio.windows import Window

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"sq21"))
from references import EVIDENCE, LOCAL, MEASURES_SHA256, STRATA, pin, read, save, shape_records, vector_response
from acquire import digest, extent
from world_model.evidence.fq21.measure import OFFSETS, section


LP_DISTANCE_M = 741.
LP_ANGLE_DEG = 85.61
TANGENT_HALF_LENGTH_M = 250.
REPRESENTATIVES = 8
SHA = {
    "sq21/references_r1/out/QUALIFICATION.json": "9a1dc0551a2860d0f852e08327ca816f70be404405441ec1db952b41a5c751e3",
    "sq21/acquire_r1/out/ACQUISITION.json": "bfa4b618657c68457d46c326ff9254d909c443cc347b3c419d442d22c2924dbd",
    "sq21/acquire_r2/out/ACQUISITION.json": "4d495a99a96464cd147a222090751de182e235e49ce128a75ecb3fe12829e680",
    "sq21/acquire_r3/out/ACQUISITION.json": "bd4f8906b7a59348567886b08e3f386f45a5aa825d798ce9c18408c6b134bc0e",
}


def typed(text):
    return unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode().casefold()


def date_attributes(attributes):
    return {k: v for k, v in attributes.items()
            if v is not None and any(s in k.casefold() for s in ("date", "annee", "time", "mill"))}


def seq_points(geometry):
    if geometry["type"] == "LineString":
        return [geometry["coordinates"]]
    if geometry["type"] == "MultiLineString":
        return geometry["coordinates"]
    return []


def pair_grid(a):
    h, w = a.shape
    return a.reshape(h//2, 2, w//2, 2)


class Grid:
    def __init__(self, root, site, box):
        self.site = site
        self.metadata = dict(id=site["id"], source=site["source"], sha256=site["sha256"])
        path = pin(root/site["source"], site["sha256"])
        with rasterio.open(path) as ds:
            if ds.res != (25., 25.) or ds.transform.b or ds.transform.d or ds.crs.to_epsg() != site["projected_epsg"]:
                raise ValueError("Changed frozen 25 m bare-earth support")
            left, bottom, right, top = box
            c0, r0 = ~ds.transform*(left, top)
            c1, r1 = ~ds.transform*(right, bottom)
            c0, r0 = max(0, 2*math.floor(c0/2)), max(0, 2*math.floor(r0/2))
            c1, r1 = min(ds.width, 2*math.ceil(c1/2)), min(ds.height, 2*math.ceil(r1/2))
            win = Window(c0, r0, c1-c0, r1-r0)
            if (r1-r0)*(c1-c0) > 500_000:
                raise ValueError("Unbounded terrain screening envelope")
            raw = ds.read(1, window=win)
            valid = (ds.read_masks(1, window=win) != 0)&np.isfinite(raw)&~np.isin(raw, [-9999., -32768., -32767.])
            self.z = pair_grid(raw).mean((1, 3), dtype=float)
            self.good = pair_grid(valid).all((1, 3))
            self.z[~self.good] = np.nan
            self.transform = ds.window_transform(win)
            self.crs = ds.crs
            self.source_row, self.source_col = r0, c0
        self.shape = raw.shape
        grid_r, grid_c = np.indices(self.z.shape)
        self.x, self.y = self.transform*(2*grid_c+1., 2*grid_r+1.)
        self.xy = np.column_stack((self.x.ravel(), self.y.ravel()))
        self.bounds = rasterio.transform.array_bounds(*self.shape, self.transform)
        self.metadata.update(crs=self.crs.to_string(), working_bounds=list(self.bounds),
                             working_50m_shape=list(self.z.shape), finite_groups=int(self.good.sum()))

    def locate(self, points):
        c, r = ~self.transform*(points[..., 0], points[..., 1])
        rr, cc = np.floor(r/2).astype(int), np.floor(c/2).astype(int)
        h, w = self.z.shape
        inside = (0 <= rr)&(rr < h)&(0 <= cc)&(cc < w)
        rr, cc = rr.clip(0, h-1), cc.clip(0, w-1)
        return rr, cc, inside

    def sample(self, points):
        rr, cc, inside = self.locate(points)
        return np.where(inside, self.z[rr, cc], np.nan), rr, cc, inside

    def contributor_bbox(self, r, c):
        x0, y1 = self.transform*(2*c, 2*r)
        x1, y0 = self.transform*(2*c+2, 2*r+2)
        return [x0, y0, x1, y1]

    def raster_hit(self, geometries):
        if not geometries:
            return np.zeros(self.z.shape, dtype=bool)
        raw = geometry_mask(geometries, out_shape=self.shape, transform=self.transform,
                            invert=True, all_touched=True)
        return pair_grid(raw).any((1, 3))

    def query_coverage(self, record):
        if not record.get("bbox") or not record.get("epsg"):
            return np.zeros(self.z.shape, dtype=bool)
        xmin, ymin, xmax, ymax = record["bbox"]
        tx = Transformer.from_crs(self.crs, record["epsg"], always_xy=True)
        full = np.ones(self.z.shape, dtype=bool)
        for dx, dy in ((-25., -25.), (-25., 25.), (25., -25.), (25., 25.)):
            x, y = tx.transform(self.x+dx, self.y+dy)
            full &= (xmin <= x)&(x <= xmax)&(ymin <= y)&(y <= ymax)
        return full


def topographic_routes(grid):
    """Strict steepest projected 50 m descent and largest contributing tributary."""
    height = grid.z
    h, w = height.shape
    halo = np.pad(height, 1, constant_values=np.nan)
    best = np.zeros(height.shape)
    row, col = np.indices(height.shape)
    links = np.full(height.shape, -1, dtype=np.int32)
    for dy, dx in ((dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx):
        other = halo[1+dy:1+dy+h, 1+dx:1+dx+w]
        drop = (height-other)/math.hypot(dy, dx)
        take = drop > best
        best[take] = drop[take]
        links[take] = (row[take]+dy)*w+col[take]+dx
    links = links.ravel()
    count = np.ones(height.size, dtype=np.int32)
    for cell in np.argsort(-height.ravel(), kind="stable"):
        if links[cell] >= 0:
            count[links[cell]] += count[cell]
    upstream = np.full(height.size, -1, dtype=np.int32)
    for child, parent in enumerate(links):
        if parent >= 0 and (upstream[parent] < 0 or count[child] > count[upstream[parent]]):
            upstream[parent] = child
    return links, upstream, count


def walk_segment(xy, links, start, length):
    """Return an interpolated point at exact along-axis distance and its witness nodes."""
    node = int(start)
    path = [node]
    distance = 0.
    while links[node] >= 0:
        next_node = int(links[node])
        step = float(np.linalg.norm(xy[node]-xy[next_node]))
        path.append(next_node)
        if distance+step >= length:
            fraction = (length-distance)/step
            return xy[node]+fraction*(xy[next_node]-xy[node]), path
        node = next_node
        distance += step
    return None, path


def profile(grid, source, down, up, point=None):
    p0, down_path = walk_segment(grid.xy, down, source, TANGENT_HALF_LENGTH_M)
    p1, up_path = walk_segment(grid.xy, up, source, TANGENT_HALF_LENGTH_M)
    if p0 is None or p1 is None:
        return None
    tangent = p0-p1
    distance = float(np.linalg.norm(tangent))
    if distance < TANGENT_HALF_LENGTH_M:
        return None
    tangent /= distance
    cross = np.array([tangent[1], -tangent[0]])
    center = grid.xy[source] if point is None else point
    points = center + OFFSETS[:, None]*cross
    values, rr, cc, inside = grid.sample(points)
    return dict(center=center, tangent=tangent, cross=cross, points=points, values=values,
                row=rr, col=cc, inside=inside, up_path=up_path, down_path=down_path)


def dated_raster(path, record, grid, *, thematic):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", NotGeoreferencedWarning)
        with rasterio.open(path) as src:
            if (src.width, src.height) != tuple(record["dimensions"]):
                raise ValueError("Image is not the requested bounded map")
            alpha = next((i+1 for i, mode in enumerate(src.colorinterp) if mode == ColorInterp.alpha), None)
            mark = (src.read(alpha) if alpha is not None else src.dataset_mask()) > 0
    if thematic and mark.all():
        raise ValueError("The WMS map did not isolate its layers on transparent background")
    raw = np.zeros(grid.shape, dtype=np.uint8)
    reproject(mark.astype(np.uint8), raw,
              src_transform=from_bounds(*record["bbox"], *record["dimensions"]), src_crs=f"EPSG:{record['epsg']}",
              dst_transform=grid.transform, dst_crs=grid.crs,
              resampling=Resampling.max if thematic else Resampling.min)
    return pair_grid(raw.astype(bool)).any((1, 3)) if thematic else pair_grid(raw.astype(bool)).all((1, 3))


def charm_layers(path, grid):
    """Read only official formation polygons and geological/structural lines."""
    selected = (("_S_FGEOL_", "geology_units"), ("_L_FGEOL_", "geologic_contacts"), ("_L_STRUCT_", "faults"))
    with ZipFile(path) as archive:
        for name in archive.namelist():
            if not name.lower().endswith(".shp"):
                continue
            role = next((role for token, role in selected if token in name.upper()), None)
            if role is None:
                continue
            prj = next(member for member in archive.namelist() if member.lower() == name[:-4].lower()+".prj")
            crs = rasterio.crs.CRS.from_wkt(archive.read(prj).decode("latin1"))
            box = transform_bounds(grid.crs, crs, *grid.bounds, densify_pts=21)
            yield name, [feature for feature, _ in shape_records(archive, name, box)], crs, role


def load_layers(root, grid, records):
    layers, report = {}, []
    for record in records:
        if record["site"] != grid.site["id"]:
            continue
        if record["status"] != "RETAINED":
            report.append(record)
            continue
        key, role, fmt = (record[k] for k in ("key", "semantic", "format"))
        layer_identity = dict(record)
        try:
            path = pin(root/record["path"], record["sha256"])
            if fmt in ("official_pdf", "xml"):
                signature = path.read_bytes()[:4]
                if fmt == "official_pdf" and signature != b"%PDF":
                    raise ValueError("Provider response is not a PDF")
                report.append(dict(record, result="SOURCE_CONTEXT", format_signature=repr(signature)))
                continue
            if fmt == "acquisition_date_table":
                table = read(path)
                dates = [date_attributes(r.get("properties", {})) for r in table.get("features", [])]
                complete = bool(dates and all(dates) and int(table["numberMatched"]) == len(dates))
                lookup = grid.query_coverage(record) if complete else np.zeros(grid.z.shape, dtype=bool)
                layers[key] = dict(role="imagery_date_window", hits=lookup, coverage=lookup,
                                   representation=fmt, features=[], complete=complete)
                report.append(dict(record, result="REGIONAL_FLIGHT_DATE_WINDOW", retained_dates=dates,
                                   local_capture_date_geometry=False))
                continue
            if fmt == "charm_archive":
                inputs = [(f"{key}/{archive_layer}", theme, features, crs, True)
                          for archive_layer, features, crs, theme in charm_layers(path, grid)]
                if not inputs:
                    raise ValueError("No BRGM formations or mapped structural shape records")
            elif fmt in ("wms_png", "ortho_jpeg"):
                mask = dated_raster(path, record, grid, thematic=fmt == "wms_png" and role != "geology_map")
                layers[key] = dict(role=role, hits=mask, coverage=grid.query_coverage(record),
                                   representation=fmt, features=[], complete=True)
                report.append(dict(record, result="MAPPED_IMAGE", working_groups_intersected=int(mask.sum())))
                continue
            else:
                feats, crs, complete = vector_response(path, record)
                inputs = [(key, role, feats, crs, complete)]
            for name, theme, features, crs, complete in inputs:
                bits = []
                for feature in features:
                    if feature["geometry"] is None:
                        continue
                    attrs = feature.get("properties", {})
                    g = transform_geom(crs, grid.crs, feature["geometry"])
                    bits.append(dict(id=str(feature.get("id", len(bits))), geometry=g, properties=attrs,
                                     date_attributes=date_attributes(attrs)))
                geometries = [f["geometry"] for f in bits]
                if theme == "imagery_flight_footprints":
                    # Only footprint records carrying a recorded date support
                    # the observed imagery, with all four contributor centers.
                    geometries = [f["geometry"] for f in bits if f["date_attributes"]]
                    raw = (geometry_mask(geometries, out_shape=grid.shape, transform=grid.transform, invert=True)
                           if geometries else np.zeros(grid.shape, dtype=bool))
                    mask = pair_grid(raw).all((1, 3))
                else:
                    mask = grid.raster_hit(geometries)
                support = grid.query_coverage(record) if complete else np.zeros(grid.z.shape, dtype=bool)
                layers[name] = dict(role=theme, hits=mask, coverage=support,
                                    representation="vector", features=bits, complete=complete)
                report.append(dict(layer_identity, mapped_layer=name, result="MAPPED_VECTOR",
                                   response_complete=complete, feature_count=len(bits),
                                   working_groups_intersected=int(mask.sum())))
        except (OSError, ValueError, KeyError, TypeError, IndexError, StopIteration, BadZipFile, struct.error,
                rasterio.errors.RasterioError) as error:
            report.append(dict(record, result="HELD_SOURCE", reason=f"{type(error).__name__}: {error}"))
    return layers, report


def union(grid, layers, roles, field="hits", *, vector=False):
    result = np.zeros(grid.z.shape, dtype=bool)
    for layer in layers.values():
        if layer["role"] in roles and (not vector or layer["representation"] == "vector"):
            result |= layer[field]
    return result


def local_review(root, grid):
    if grid.site["id"] != "canterbury_foothills":
        return {}
    p, sha = LOCAL["cq_masks"]
    v, pin_sha = LOCAL["cq_roles"]
    with np.load(pin(root/EVIDENCE/p, sha), allow_pickle=False) as saved:
        previous = read(pin(root/EVIDENCE/v, pin_sha))
        if previous["crs"] != grid.crs.to_string():
            raise ValueError("Canterbury exclusions use a different CRS")
        fields = ("role", "visible_works_hold", "occluded_review_hold",
                  "mapped_process_hold", "unresolved_parent_hold", "complete_overview")
        a, b = grid.source_row//2, grid.source_col//2
        h, w = grid.z.shape
        masks = {name: saved[name][a:a+h, b:b+w] for name in fields}
    return masks


def contact_witness(grid, layers, count):
    """Locate independent Chéran map evidence before inspecting any measurements."""
    if grid.site["id"] != "bauges":
        return None
    river, thrust = [], []
    for key, layer in layers.items():
        for f in layer["features"]:
            props = f["properties"]
            forms = typed(" ".join(str(v) for v in props.values()))
            if layer["role"] == "water" and "cheran" in forms and seq_points(f["geometry"]):
                river.append((key, f))
            if layer["role"] == "faults" and any(s in forms for s in ("chevauch", "faille inverse", "thrust")):
                thrust.append((key, f))
    geosite = union(grid, layers, {"geosite_extent"})
    if not river or not geosite.any():
        return dict(status="OFFICIAL_RIVER_OR_GEOSITE_UNAVAILABLE")
    river_plane = grid.raster_hit([f["geometry"] for _, f in river])
    thrust_plane = grid.raster_hit([f["geometry"] for _, f in thrust])
    intersection = river_plane & geosite & thrust_plane
    candidates = np.flatnonzero(intersection)
    method = "MAPPED_NAMED_RIVER_THRUST_AND_GEOSITE_FOOTPRINT_OVERLAP"
    if not len(candidates):
        candidates = np.flatnonzero(river_plane & geosite)
        method = "MAPPED_NAMED_RIVER_GEOSITE_OVERLAP_THRUST_UNRESOLVED"
    if not len(candidates):
        return dict(status="NO_SHARED_NAMED_RIVER_AND_GEOSITE_FOOTPRINT")
    origin = np.asarray(grid.site["origin_en"])
    # Terrain branch choice uses the nearest stage to the published reach anchor,
    # with contributing area resolving co-located raster ties.
    node = min(candidates.tolist(), key=lambda k: (float(np.linalg.norm(grid.xy[k]-origin)), -int(count[k]), k))
    position = grid.xy[node]
    heading = None
    if intersection.any():
        segments = []
        for key, feature in thrust:
            for part in seq_points(feature["geometry"]):
                path = np.array(part)[:, :2]
                delta = np.diff(path, axis=0)
                square = (delta**2).sum(axis=1)
                direction = np.divide(((position-path[:-1])*delta).sum(axis=1), square,
                                      out=np.zeros_like(square), where=square > 0)
                closest = path[:-1]+np.clip(direction, 0., 1.)[:, None]*delta
                for i in np.flatnonzero(square > 0.):
                    segments.append((float(np.linalg.norm(position-closest[i])), key, feature["id"],
                                     delta[i]/np.sqrt(square[i])))
        if segments:
            distance, layer, ident, strike = min(segments, key=lambda r: r[0])
            heading = dict(distance_to_mapped_line_m=distance, layer=layer, feature_id=ident,
                           local_strike_unit_en=strike.tolist())
    return dict(
        status=method, node=int(node), center_en=position.tolist(),
        candidate_footprints=len(candidates), named_river_feature_ids=[dict(layer=k,id=f["id"]) for k, f in river],
        mapped_thrust_feature_ids=[dict(layer=k,id=f["id"], properties=f["properties"]) for k, f in thrust],
        structural_trace=heading,
        interpretation="This is a 50 m map footprint witness; feature geometry separation within a footprint may remain unresolved.",
    )


def bank_support(values, span):
    measured = section(values, span)
    include = np.abs(OFFSETS) <= span
    if measured["status"] != "measured":
        return measured, None, None
    floor = int(np.flatnonzero(OFFSETS == measured["floor_offset_m"])[0])
    half = measured["half_height_m"]
    left = int(np.flatnonzero(include & (OFFSETS < OFFSETS[floor]) & (values >= half))[-1])
    right = int(np.flatnonzero(include & (OFFSETS > OFFSETS[floor]) & (values >= half))[0])
    banks = [left, left+1, right-1, right]
    critical = include & (np.abs(OFFSETS) >= .75*span)
    critical[left:right+1] = True
    return measured, (floor, banks), critical


def evidence_planes(grid, layers, local):
    def known_coverage(groups):
        if not groups:
            return np.zeros(grid.z.shape, dtype=bool)
        support = np.ones(grid.z.shape, dtype=bool)
        for names in groups:
            combined = np.zeros(grid.z.shape, dtype=bool)
            for n in names:
                if n in layers:
                    combined |= layers[n]["coverage"]
            support &= combined
        return support

    water = union(grid, layers, {"water"})
    works = union(grid, layers, {"works"})
    holds = np.zeros(grid.z.shape, dtype=bool)
    for name in ("mapped_process_hold", "occluded_review_hold", "unresolved_parent_hold", "visible_works_hold"):
        if name in local:
            holds |= local[name]
    if "role" in local:
        water |= local["role"] == 6
    if grid.site["id"] == "bauges":
        hydro = [("ign_water", "water_areas"), ("ign_water_lines", "water_axes")]
        engineering = [("ign_road_recovered", "roads"), ("ign_buildings", "buildings"),
                       ("ign_linear_works", "linear_works"), ("ign_surface_works", "surface_works")]
    elif grid.site["id"] == "canterbury_foothills":
        hydro = [("ecan_water", "linz_water_pilot"), ("ecan_water_lines",)]
        engineering = []  # NZTA is a state-highway subset, rather than all roads and works.
    else:
        hydro, engineering = [], []  # Visibility of a WMS mark cannot clear a water or works footprint.
    image = union(grid, layers, {"dated_imagery"})
    flights = union(grid, layers, {"imagery_flight_footprints"})
    return dict(water=water, works=works, holds=holds, water_coverage=known_coverage(hydro),
                works_coverage=known_coverage(engineering), dated_image=image & flights,
                imagery_window=image & (flights | union(grid, layers, {"imagery_date_window"})),
                formations=union(grid, layers, {"geology_units"}, vector=True),
                roles=union(grid, layers, {"mapped_structural_roles"}, "coverage", vector=True))


def evaluate(grid, measurements, masks, matched):
    spanning = []
    rr, cc = measurements["row"], measurements["col"]
    inside = measurements["inside"]
    fields = ("water", "works", "holds", "water_coverage", "works_coverage", "roles", "dated_image", "imagery_window", "formations")
    water, works, local_holds, water_coverage, works_coverage, structural_roles, date_covered, imagery_window, formations = (
        masks[key][rr, cc] & inside for key in fields
    )
    for span in (1000, 2000):
        use = np.abs(OFFSETS) <= span
        expected = int(use.sum())
        measured, refs, critical = bank_support(measurements["values"], span)
        critical = np.zeros(use.shape, dtype=bool) if critical is None else critical
        floor_ref = refs[0] if refs is not None else None
        reasons = []
        numeric = measured["status"] == "measured"
        roles_complete = bool(structural_roles[use].all())
        complete_water = bool(water_coverage[use].all())
        complete_works = bool(works_coverage[use].all())
        holds = int(local_holds[use].sum())
        dry_candidate = numeric and complete_water and complete_works and not (water[use].any() or works[use].any() or holds)
        if not numeric:
            reasons.append(measured["status"])
        if water[use].any():
            reasons.append("Mapped water intersects the section contributor footprints")
        if works[use].any():
            reasons.append("Mapped road or engineered works intersects the section contributor footprints")
        if holds:
            reasons.append("Retained Canterbury screening holds intersect contributors")
        if not roles_complete:
            reasons.append("No complete verified front, hinterland and foreland role support across the full section")
        if not (complete_water and complete_works):
            reasons.append("Complete vector water and works query coverage was not demonstrated across the support")
        if not date_covered[use].all():
            reasons.append("No verified dated aerial footprint across all contributors")
        # Distinguish the wet-floor estimand. The term "supported" here measures
        # the mapped DEM surface and does not estimate submerged channel bed.
        wet_floor = bool(floor_ref is not None and water[floor_ref])
        bank_points = np.array(refs[1], dtype=int) if refs is not None else np.array([], dtype=int)
        bank_water = int(water[bank_points].sum())
        critical_works = int(works[critical].sum())
        critical_holds = int(local_holds[critical].sum())
        local_role = matched and grid.site["id"] == "bauges"
        mapped_shoulders = [int(formations[use & (sign*OFFSETS >= .75*span)].sum()) for sign in (-1, 1)]
        bilateral_formation = bool(numeric and formations[bank_points].all() and min(mapped_shoulders) > 0)
        limited = (numeric and local_role and bilateral_formation and wet_floor and bank_water == 0 and critical_works == 0 and
                   critical_holds == 0 and complete_water and complete_works and bool(imagery_window[critical].all()))
        clean = bool(dry_candidate and roles_complete and date_covered[use].all())
        limited_vetoes = []
        for passed, reason in (
            (numeric, "No measured two-bank DEM geometry on the frozen statistic"),
            (local_role, "No independently mapped Chéran outer-thrust role on the physical branch"),
            (bilateral_formation, "Mapped geology does not cover both half-depth banks and both shoulders"),
            (wet_floor, "The measured floor contributor lacks a mapped water witness"),
            (bank_water == 0, "Mapped water also touches a half-depth bank interpolation contributor"),
            (critical_works == 0, "Mapped works touch the floor-to-bank or shoulder contributors"),
            (critical_holds == 0, "Retained mapped works, process or occlusion holds touch metric contributors"),
            (complete_water and complete_works, "The relevant water or works query support is incomplete"),
            (bool(imagery_window[critical].all()), "No retained dated imagery or bounded flight window covers all metric contributors"),
        ):
            if not passed:
                limited_vetoes.append(reason)
        spanning.append(dict(
            full_span_m=2*span, half_span_m=span, measurement=measured, samples_required=expected,
            inside_dem_samples=int(inside[use].sum()), exact_finite_50m_groups=int(np.isfinite(measurements["values"][use]).sum()),
            mapped_water_groups=int(water[use].sum()), mapped_works_groups=int(works[use].sum()),
            water_query_coverage_groups=int(water_coverage[use].sum()),
            works_query_coverage_groups=int(works_coverage[use].sum()),
            dated_image_coverage_groups=int(date_covered[use].sum()), mapped_structural_role_groups=int(structural_roles[use].sum()),
            mapped_wet_floor=wet_floor, rough_clean_screen=dry_candidate,
            no_mapped_intersections_in_retained_support=bool(numeric and not (water[use].any() or works[use].any() or holds)),
            floor_sample_index=floor_ref, width_bracketing_sample_indices=bank_points.tolist(),
            critical_metric_support_groups=int(critical.sum()), critical_works_groups=critical_works,
            critical_dated_imagery_groups=int(date_covered[critical].sum()), mapped_water_bank_bracket_groups=bank_water,
            critical_bounded_imagery_date_window_groups=int(imagery_window[critical].sum()),
            mapped_formation_groups_at_shoulders=mapped_shoulders, mapped_bilateral_formation_evidence=bilateral_formation,
            dry_structural_qualified=clean, mapped_active_gorge_surface_qualified=limited,
            mapped_outer_thrust_role_for_station=bool(local_role),
            status=("CLEAN_STRUCTURAL_SECTION" if clean else "LIMITED_MAPPED_ACTIVE_GORGE_SURFACE" if limited else
                    "MAPPED_OR_NUMERIC_CONTEXT_ONLY" if numeric else "HELD_NUMERIC_GEOMETRY"),
            vetoes=reasons, limited_visible_use_vetoes=limited_vetoes,
        ))
    return spanning


def report_profile(grid, p, layer_fields, detail, found, *, anchors=None):
    rows = []
    selected_layers = {}
    # Independently retain the IDs of the actual polygons and lines that touch
    # the kept contributors. Full search uses unioned masks only.
    for key, layer in layer_fields.items():
        ids = [[] for _ in OFFSETS]
        for f in layer["features"]:
            hit = grid.raster_hit([f["geometry"]])[p["row"], p["col"]] & p["inside"]
            if not hit.any():
                continue
            selected_layers.setdefault(key, []).append({k: v for k, v in f.items() if k != "geometry"})
            for i in np.flatnonzero(hit):
                ids[i].append(f["id"])
        layer["kept_ids"] = ids
    for i, offset in enumerate(OFFSETS):
        valid = bool(p["inside"][i])
        r, c = int(p["row"][i]), int(p["col"][i])
        rows.append(dict(
            offset_m=float(offset), exact_projected_xy=p["points"][i].tolist(),
            contributing_25m_cell_bbox=grid.contributor_bbox(r,c) if valid else None,
            dem_25m_origin_row_col=[grid.source_row+2*r, grid.source_col+2*c] if valid else None,
            elevation_m=float(p["values"][i]) if np.isfinite(p["values"][i]) else None,
            overlays={key: dict(touches=bool(valid and layer["hits"][r,c]),
                                in_complete_query_footprint=bool(valid and layer["coverage"][r,c]),
                                feature_ids=layer["kept_ids"][i]) for key, layer in layer_fields.items()},
        ))
    return dict(
        site=grid.site["id"], section=detail, source_crs=grid.crs.to_string(), station_en=p["center"].tolist(),
        tangent_downstream_en=p["tangent"].tolist(), section_cross_en=p["cross"].tolist(),
        upstream_tangent_node_en=grid.xy[p["up_path"]].tolist(), downstream_tangent_node_en=grid.xy[p["down_path"]].tolist(),
        span_reports=found, observations=rows, intersected_provider_features=selected_layers, selection_anchors=anchors,
    )


def signed_cross(a, b):
    return a[..., 0]*b[..., 1]-a[..., 1]*b[..., 0]


def intersected_thrust(grid, layers, river_paths):
    """Find the nearest true polyline crossing of a typed thrust and named river."""
    anchor = np.asarray(grid.site["origin_en"])
    result = []
    for key, layer in layers.items():
        if layer["role"] != "faults":
            continue
        for feature in layer["features"]:
            descr = typed(" ".join(str(v) for v in feature["properties"].values()))
            if not any(name in descr for name in ("chevauch", "faille inverse", "thrust")):
                continue
            for coords in seq_points(feature["geometry"]):
                structure = np.asarray(coords)[:, :2]
                for c, d in zip(structure[:-1], structure[1:]):
                    if np.min(np.abs(np.array([c,d])-anchor), axis=0).max() > 1250:
                        continue
                    extension = d-c
                    for feature_id, part, river in river_paths:
                        a, b = river[:-1], river[1:]
                        along = b-a
                        denominator = signed_cross(along, extension)
                        s = np.divide(signed_cross(c-a, extension), denominator,
                                      out=np.full(len(a), np.nan), where=np.abs(denominator)>1.e-9)
                        t = np.divide(signed_cross(c-a, along), denominator,
                                      out=np.full(len(a), np.nan), where=np.abs(denominator)>1.e-9)
                        for i in np.flatnonzero((0. <= s)&(s <= 1.)&(0. <= t)&(t <= 1.)):
                            at = a[i]+s[i]*along[i]
                            distance = float(np.linalg.norm(at-anchor))
                            if distance <= 1250.:
                                result.append((distance, feature_id, part, int(i), float(s[i]), at, key,
                                               feature, extension/np.linalg.norm(extension)))
    return min(result, key=lambda row: row[0]) if result else None


def river_match(grid, layers, masks, down, up, count):
    if grid.site["id"] != "bauges":
        return None, None
    line_layer = layers.get("water_axes", layers.get("ign_water_lines"))
    river_paths = []
    if line_layer:
        for f in line_layer["features"]:
            if typed(f["properties"].get("toponyme", "")).strip() not in ("le cheran", "cheran"):
                continue
            for number, points in enumerate(seq_points(f["geometry"])):
                xy = np.asarray(points)[:, :2]
                distinct = np.r_[True, np.any(np.diff(xy, axis=0) != 0., axis=1)]
                if distinct.sum() >= 3:
                    river_paths.append((f["id"], number, xy[distinct]))
    if not river_paths:
        return dict(status="OFFICIAL_NAMED_CHERAN_UNAVAILABLE"), None
    hit = intersected_thrust(grid, layers, river_paths)
    if hit:
        distance, river_id, part, index, fraction, anchor, key, fault, strike = hit
        contact = dict(
            status="MAPPED_NAMED_CHERAN_CROSSES_BRGM_THRUST", center_en=anchor.tolist(),
            distance_to_published_anchor_m=distance, river_feature_id=river_id, river_part_index=part,
            structural_trace=dict(layer=key, feature_id=fault["id"], properties=fault["properties"],
                                  local_strike_unit_en=strike.tolist()),
        )
    else:
        contact = contact_witness(grid, layers, count)
        if not contact or "center_en" not in contact:
            return contact, None
        origin = np.asarray(contact["center_en"])
        choices = []
        for feature_id, part, line in river_paths:
            movement = np.diff(line, axis=0)
            square = (movement**2).sum(axis=1)
            fractions = np.clip(((origin-line[:-1])*movement).sum(axis=1)/square, 0., 1.)
            vertices = line[:-1]+fractions[:, None]*movement
            index = int(np.argmin(np.linalg.norm(vertices-origin, axis=1)))
            choices.append((float(np.linalg.norm(vertices[index]-origin)), feature_id, part,
                            index, float(fractions[index]), vertices[index]))
        _, river_id, part, index, fraction, anchor = min(choices, key=lambda r: r[0])
        contact.update(center_en=anchor.tolist(), river_feature_id=river_id, river_part_index=part)
    line, = [line for ident, number, line in river_paths if ident == river_id and number == part]
    distance = np.r_[0., np.linalg.norm(np.diff(line, axis=0), axis=1).cumsum()]
    origin_m = distance[index]+fraction*(distance[index+1]-distance[index])

    def sample_distance(station):
        return np.stack((np.interp(station, distance, line[:, 0]),
                         np.interp(station, distance, line[:, 1])), axis=-1)

    signed = np.array([-1., 1.])
    compare = origin_m+signed[:, None]*np.arange(500., 1101., 100.)
    if compare.min() < 0. or compare.max() > distance[-1]:
        contact["station_refusal"] = "Same mapped river part does not span slope witnesses and the 741 m tangent support"
        return contact, None
    elevations = grid.sample(sample_distance(compare))[0]
    if not np.isfinite(elevations).all() or np.median(elevations[0]) == np.median(elevations[1]):
        contact["station_refusal"] = "Terrain contour witness did not establish a unique upstream side"
        return contact, None
    side = signed[int(np.argmax(np.median(elevations, axis=1)))]
    def matched_at(relative):
        station_m = origin_m+side*relative
        points = station_m+side*np.array([0., -TANGENT_HALF_LENGTH_M, TANGENT_HALF_LENGTH_M])
        if points.min() < 0. or points.max() > distance[-1]:
            return None, None, "The same mapped line part lacks tangent support"
        point, a, b = sample_distance(points)
        tangent_length = float(np.linalg.norm(a-b))
        if tangent_length < TANGENT_HALF_LENGTH_M:
            return None, None, "Mapped river tangent folds over its supported 500 m length"
        tangent = (a-b)/tangent_length
        cross = np.array([tangent[1], -tangent[0]])
        points = point+OFFSETS[:, None]*cross
        values, rr, cc, inside = grid.sample(points)
        p = dict(center=point, tangent=tangent, cross=cross, points=points, values=values,
                 row=rr, col=cc, inside=inside, up_path=[], down_path=[])
        rel = distance[(min(origin_m, station_m) < distance) & (distance < max(origin_m, station_m))]
        witness = sample_distance(np.r_[station_m, rel[::-1] if side > 0 else rel, origin_m])
        row, col, supported = grid.locate(point)
        raw_hit = None
        if bool(supported):
            node = int(row)*grid.z.shape[1]+int(col)
            raw_point, _ = walk_segment(grid.xy, up, node, TANGENT_HALF_LENGTH_M)
            raw_hit = None if raw_point is None else raw_point.tolist()
        anchors = dict(
            reference_location_method=contact["status"], route_origin_en=anchor.tolist(),
            distance_along_mapped_reach_approx_m=relative,
            reference_downstream_route_to_crossing_en=witness.tolist(),
            exact_tangent_endpoint_en=[a.tolist(), b.tolist()], upstream_direction_sign=int(side),
            original_morphology_values_used_for_selection=False, mapped_cheran_line_used=True,
            terrain_upstream_direction_witness_m=np.median(elevations, axis=1).tolist(),
            independent_raw_d8_tangent_endpoint_en=raw_hit,
            lp_matched_upstream_distance_m=LP_DISTANCE_M, lp_angle_to_front_strike_deg=LP_ANGLE_DEG,
            orientation=None,
        )
        structural_match = bool(hit)
        if structural_match:
            strike = np.asarray(contact["structural_trace"]["local_strike_unit_en"])
            angle = float(np.degrees(np.arccos(np.clip(abs(strike@p["tangent"]), 0., 1.))))
            structural_match = angle >= 45.
            anchors["orientation"] = dict(angle_to_mapped_structural_strike_deg=angle,
                                           stratum="BRGM typed thrust line crossed by the IGN named river")
        spans = evaluate(grid, p, masks, structural_match)
        for report in spans:
            floor = report["floor_sample_index"]
            banks = report["width_bracketing_sample_indices"]
            if hit and floor is not None:
                signed = float(signed_cross(strike, point-anchor))

                def side_location(xy):
                    offset = float(signed_cross(strike, xy-anchor))
                    side_name = ("on_local_strike_extension" if abs(offset) <= 1.e-6 else
                                 "same_side_as_upstream_station" if offset*signed > 0. else "opposite_from_upstream_station")
                    return dict(projected_xy=xy.tolist(), signed_distance_to_contact_strike_m=offset,
                                side=side_name)

                report["mapped_contact_role"] = dict(
                    station=side_location(point), floor=side_location(p["points"][floor]),
                    left_bank_brackets=[side_location(p["points"][i]) for i in banks[:2]],
                    right_bank_brackets=[side_location(p["points"][i]) for i in banks[2:]],
                    convention="Relative to the local strike of the typed mapped line at the river intersection; farther offsets are a strike-side diagnostic, not a digitized regional thrust-side polygon.",
                    role="Upstream side of named river crossing; mapped formations are separately listed for exact footprints.",
                )
            else:
                report["mapped_contact_role"] = None
        return p, anchors, spans

    retained = []
    nominal, anchors, spans = matched_at(LP_DISTANCE_M)
    if nominal is not None:
        retained.append(report_profile(grid, nominal, layers, "PRESPECIFIED_LP_DISTANCE_UPSTREAM", spans, anchors=anchors))
    else:
        contact["station_refusal"] = spans
    alternatives, possible = [], []
    for relative in range(500, 1251, 50):
        p, anchors, spans = matched_at(float(relative))
        if p is None:
            alternatives.append(dict(upstream_m=relative, held=spans))
            continue
        alternatives.append(dict(upstream_m=relative, station_en=p["center"].tolist(), orientation=anchors["orientation"],
                                 span_reports=spans))
        if all(row["mapped_active_gorge_surface_qualified"] for row in spans):
            possible.append((abs(relative-LP_DISTANCE_M), relative, p, anchors, spans))
    contact["prespecified_alternative_schedule_m"] = list(range(500, 1251, 50))
    contact["alternatives"] = alternatives
    if possible and (nominal is None or not all(row["mapped_active_gorge_surface_qualified"] for row in retained[0]["span_reports"])):
        _, chosen, p, anchors, spans = min(possible, key=lambda row: row[:2])
        contact["nearest_supported_alternative_m"] = chosen
        retained.append(report_profile(grid, p, layers, "NEAREST_EVIDENCE_ELIGIBLE_ALTERNATIVE", spans, anchors=anchors))
    return contact, retained


def screen_site(root, site, all_records, new_header):
    # Every new span must lie inside the independently reported overlay query
    # footprint for a negative exclusion result. The DEM margin permits
    # measuring and explicitly refusing the overlays on any wider span.
    if site["id"] == "bauges" and new_header:
        box = transform_bounds("EPSG:2154", f"EPSG:{site['projected_epsg']}", *new_header["bbox_2154"])
    else:
        box = extent(site, site["projected_epsg"])
    dem_search = [value+(-400 if i < 2 else 400) for i, value in enumerate(box)]
    grid = Grid(root, site, dem_search)
    records = list(all_records)
    if site["id"] == "canterbury_foothills":
        for key, labels in (("cq_geology", {"canterbury_geology_wfs"}), ("cq_context", {"faults","folds","boundaries"})):
            rel, identity = LOCAL[key]
            record = read(pin(root/EVIDENCE/rel, identity))
            for r in record["responses"]:
                if r["id"] in labels:
                    records.append(dict(r, site=site["id"], key="retained_"+r["id"],
                                        semantic="geology_units" if r["id"] == "canterbury_geology_wfs" else "faults",
                                        format="wfs_json", epsg=4326))
    layers, source_report = load_layers(root, grid, records)
    masks = evidence_planes(grid, layers, local_review(root, grid))
    down, up, count = topographic_routes(grid)
    geologic_context = union(grid, layers, {"geosite_extent", "faults", "fault_map"})
    mapped_contact, matched = river_match(grid, layers, masks, down, up, count)
    census = Counter()
    retained = []
    for node in np.flatnonzero((count >= 4) & (down >= 0) & (up >= 0)):
        x, y = grid.xy[node]
        if not (box[0] <= x <= box[2] and box[1] <= y <= box[3]):
            continue
        census["route_nodes_examined"] += 1
        p = profile(grid, int(node), down, up)
        if p is None:
            census["tangent_refusals"] += 1
            continue
        reports = evaluate(grid, p, masks, False)
        measured = sum(r["measurement"]["status"] == "measured" for r in reports)
        clean_screen = sum(r["rough_clean_screen"] for r in reports)
        no_hits = sum(r["no_mapped_intersections_in_retained_support"] for r in reports)
        census["profiles_evaluated"] += 1
        census["profiles_with_measured_span"] += int(measured > 0)
        census["profiles_with_both_spans_measured"] += int(measured == 2)
        census["profiles_with_any_mapped_clean_screen"] += int(clean_screen > 0)
        census["profiles_with_both_spans_mapped_clean_screen"] += int(clean_screen == 2)
        census["profiles_with_any_no_mapped_intersections"] += int(no_hits > 0)
        census["profiles_with_both_spans_no_mapped_intersections"] += int(no_hits == 2)
        census["dry_structurally_qualified_spans"] += sum(r["dry_structural_qualified"] for r in reports)
        for trial in reports:
            if trial["measurement"]["status"] != "measured":
                census[f"{trial['full_span_m']}m_{trial['measurement']['status']}"] += 1
            if trial["mapped_water_groups"]:
                census[f"{trial['full_span_m']}m_mapped_water"] += 1
            if trial["mapped_works_groups"]:
                census[f"{trial['full_span_m']}m_mapped_works"] += 1
            if trial["mapped_structural_role_groups"] < trial["samples_required"]:
                census[f"{trial['full_span_m']}m_incomplete_structural_roles"] += 1
        if measured:
            evidence = bool(geologic_context.ravel()[node])
            # No measured width, depth, resemblance or target enters the rank.
            rank = (clean_screen, no_hits, evidence, measured, int(count[node]), -int(node))
            retained.append((rank, int(node)))
    selected = matched or []
    stations = [np.array(profile["station_en"]) for profile in selected]
    for rank, node in sorted(retained, reverse=True):
        p = profile(grid, node, down, up)
        if any(np.linalg.norm(location-p["center"]) < 200. for location in stations):
            continue
        stations.append(p["center"])
        span_reports = evaluate(grid, p, masks, False)
        selected.append(report_profile(
            grid, p, layers, "DETERMINISTIC_DRY_SECTION_SCREEN", span_reports,
            anchors=dict(criteria="Both mapped clean spans, no mapped intersections, mapped geologic context, metric availability, contributing cells, stable grid ID.",
                         original_morphology_values_used_for_selection=False, contributing_crop_cells=int(count[node]),
                         geologic_context_at_origin=bool(rank[2]), rank_values=list(rank)),
        ))
        if len(selected) >= REPRESENTATIVES:
            break
    summary = dict(
        **grid.metadata, structural_stratum=STRATA[site["id"]], station_search_bounds=list(box),
        source_records=source_report, search_counts=dict(census), mapped_crossing=mapped_contact,
        kept_profiles=len(selected), limited_visible_matches=sum(
            r["mapped_active_gorge_surface_qualified"] for p in selected for r in p["span_reports"]),
        clean_structural_matches=sum(r["dry_structural_qualified"] for p in selected for r in p["span_reports"]),
    )
    return summary, selected


def run(root, out):
    fq = pin(root/EVIDENCE/"fq21/measure_r1/out/MEASURES.json", MEASURES_SHA256)
    sources = {name: pin(root/EVIDENCE/name, sha) for name, sha in SHA.items()}
    all_records = []
    for label, path in sources.items():
        if "ACQUISITION" in label:
            frozen = read(path)
            if frozen["measures_sha256"] != MEASURES_SHA256:
                raise ValueError("Prior overlay coverage belongs to a different terrain input")
            all_records.extend(frozen["responses"])
    prior_scope = read(sources["sq21/references_r1/out/QUALIFICATION.json"])
    manifests = sorted(HERE.glob("acquire_*/out/ACQUISITION.json"))
    new_acquisitions = [read(path) for path in manifests]
    main_window = new_acquisitions[0]["bbox_2154"] if new_acquisitions else None
    for idx, item in enumerate(new_acquisitions):
        anchor = item.get("frozen_measurements_sha256", MEASURES_SHA256 if idx else None)
        if (item["decision"] != "D-64" or item["site"] != "bauges" or anchor != MEASURES_SHA256 or
                item["bbox_2154"] != main_window):
            raise ValueError("Changed authority or footprint in D-64 acquisitions")
        all_records.extend(item["responses"])
    new = new_acquisitions[0] if new_acquisitions else None
    sites, profiles = [], []
    for site in read(fq)["reference"]:
        summary, kept = screen_site(root, site, all_records, new)
        sites.append(summary)
        profiles.extend(kept)
    retained_path = out/"PROFILES.json"
    save(retained_path, dict(profiles=profiles))
    save(out/"REFERENCE.json", dict(
        status="STRUCTURAL_SECTION_AVAILABLE" if any(site["clean_structural_matches"] for site in sites) else
        "LIMITED_VISIBLE_GORGE_ONLY" if any(site["limited_visible_matches"] for site in sites) else
        "HELD_STRUCTURAL_SECTION",
        selection=dict(
            lp_target=dict(witness="L8 5064", chart_yx=[2542,374], upstream_distance_m=LP_DISTANCE_M,
                           angle_to_front_strike_deg=LP_ANGLE_DEG), half_spans_m=[1000,2000],
            prespecified_rule="Linear-reference 741 m upstream from the nearest verified typed thrust crossing by the IGN mapped Chéran. Retain an explicitly contextual geosite fallback if the thrust line is unresolved. Select no station by measured width or incision.",
            branch_rule="Use the named IGN line for the matched wet reach and terrain levels to identify its upstream direction. Elsewhere use strict 50 m projected D8 with the largest contributing upstream branch and stable local cell ID as tie. Sample perpendicular to a chord formed at ±250 m along the channel.",
            alternatives_rule="Evaluate 500–1250 m at 50 m intervals on that same upstream line and prefer the closest station to 741 m where both limited-use spans qualify. Hold all actual exclusions and numeric refusals. No candidate is ranked by width or depth.",
            dry_screen="All bracketed valley stations in the retained query domains, using mapped water and works as positive holds. Lack of mapped intersection is a lead; complete mapped roles and dated coverage are required to qualify."
        ),
        old_fixed_span_grade=prior_scope["grades"], old_fixed_span_count=prior_scope["section_span_rows"],
        matched_reference_scope="Section-support evidence only; no source bank admission or registered target changes",
        sites=sites, provenance={**SHA, "fq21/measure_r1/out/MEASURES.json":MEASURES_SHA256},
        new_acquisitions=[dict(path=p.relative_to(root).as_posix(), sha256=digest(p)) for p in manifests],
        profiles_sha256=digest(retained_path), qualified_clean_structural_spans=sum(s["clean_structural_matches"] for s in sites),
        qualified_limited_visible_spans=sum(s["limited_visible_matches"] for s in sites),
        regionally_qualified=None, terrain_acceptance=False,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key in ("root", "work", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        run(args.root.resolve(), args.out.resolve())
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise
