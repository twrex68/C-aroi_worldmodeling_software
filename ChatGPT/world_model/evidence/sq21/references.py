"""Overlay official mapped evidence on the exact D-56 section contributors."""

import argparse
from collections import Counter
import json
from pathlib import Path
import struct
import traceback
import warnings
from zipfile import BadZipFile, ZipFile

import numpy as np
import rasterio
from rasterio.enums import ColorInterp, Resampling
from rasterio.errors import NotGeoreferencedWarning
from rasterio.features import geometry_mask
from rasterio.transform import from_bounds
from rasterio.warp import reproject, transform_bounds, transform_geom
from rasterio.windows import Window

from acquire import EVIDENCE, MEASURES_SHA256, digest, read


LOCAL = {
    "cq_roles": ("cq13/masks_final_r1/out/REPORT_v2.json",
                 "83f4930d3fb3974377d652aed62a70c2141b778c679ba738a946e9f1088a4cd8"),
    "cq_masks": ("cq13/masks_final_r1/out/REVIEW_MASKS.npz",
                 "a05c6a9855fb6a97a5f4dc8ecc3e2230da773b784f6ada3a30cb66788e89872c"),
    "cq_context": ("cq13/context_r1/out/REPORT.json",
                   "cbf47bc1eb409d511de366775ab572b83f66b733f41b300dd69496ab0e4982c0"),
    "cq_geology": ("sa13/nz_sources_r1/out/REPORT.json",
                   "1637261a02b757f5c0ab0404b7a20e62b124cd5e6c5287f2c5e2d6cd2c149fef"),
}
STRATA = {
    "pallars_prepyrenees": dict(
        context="Collegats tectonically controlled gorge in the southern Pyrenean fold-and-thrust belt",
        documented_elements="Lower Cretaceous exposures, structure of the gorge, and travertines",
        source="https://info.igme.es/ielig/LIGInfo.aspx?codigo=CAT11902",
    ),
    "bauges": dict(
        context="Chéran canyon at the western outer thrust of the Bauges",
        documented_elements="Cross-section through a ramp anticline, outer thrust and the boundary of the Albanais molasse basin",
        source="https://geoparc.parcdesbauges.com/geosite/canyon-du-cheran-au-pont-de-labime/",
        role_source="https://geoparc.parcdesbauges.com/geosite/cluse-de-bange/",
        inventory="https://carmen.carmencarto.fr/IHM/metadata/RHA/Publication/GEOLOGIE/RHA-74441.pdf",
    ),
    "canterbury_foothills": dict(
        context="Foothill bedrock gorge and glacial/fluvial terrace complex, Rakaia River",
        documented_elements="Volcanic exposures and river/glacial terraces; a mixed setting for front comparison",
        source="https://www.doc.govt.nz/parks-and-recreation/places-to-go/canterbury/places/mount-hutt-area/things-to-do/rakaia-gorge-walkway/",
        mapped_geoconservation="https://www.ashburtondc.govt.nz/__data/assets/pdf_file/0024/24684/03-Rural-Zones.pdf",
    ),
}


def pin(path, sha):
    if digest(path) != sha:
        raise ValueError(f"Changed reference input: {path}")
    return path


def save(path, body):
    path.write_text(json.dumps(body, indent=2, ensure_ascii=False, allow_nan=False)+"\n", encoding="utf8")


class Footprints:
    def __init__(self, site, offsets, root):
        origin = np.asarray(site["origin_en"])
        along, cross = (np.asarray(site[key]) for key in ("along_unit", "cross_unit"))
        stations = np.asarray([row["station_m"] for row in site["profiles"]])
        points = (origin + stations[:, None, None]*along +
                  np.asarray(offsets)[None, :, None]*cross)
        path = pin(root/site["source"], site["sha256"])
        with rasterio.open(path) as ds:
            if ds.res != (25., 25.) or ds.transform.b != 0. or ds.transform.d != 0.:
                raise ValueError("Section support is no longer the frozen 25 m north-up grid")
            col, row = ~ds.transform*(points[..., 0], points[..., 1])
            self.dem_rows = 2*np.floor(row/2.).astype(int)
            self.dem_cols = 2*np.floor(col/2.).astype(int)
            x0, y0 = int(self.dem_cols.min()), int(self.dem_rows.min())
            x1, y1 = int(self.dem_cols.max()+2), int(self.dem_rows.max()+2)
            if x0 < 0 or y0 < 0 or x1 > ds.width or y1 > ds.height:
                raise ValueError("Section contributors exceed the retained elevation grid")
            window = Window(x0, y0, x1-x0, y1-y0)
            self.shape = (y1-y0, x1-x0)
            self.transform = ds.window_transform(window)
            self.full_transform = ds.transform
            self.crs = ds.crs
            if self.crs.to_epsg() != site["projected_epsg"]:
                raise ValueError("Frozen profile CRS differs from the elevation raster")
            raw = ds.read(1, window=window)
            self.rr, self.cc = self.dem_rows-y0, self.dem_cols-x0
            values = self.blocks(raw).astype(float)
            reference = np.array([row["elev_m"] for row in site["profiles"]])
            if (not self.blocks(ds.read_masks(1, window=window)).all() or
                    not np.array_equal(values.mean(axis=2), reference)):
                raise ValueError("Independent elevation readback differs from the frozen sections")
            self.values = reference
        self.points = points
        self.offsets = np.asarray(offsets)

    def blocks(self, a):
        return np.stack([a[self.rr+dy, self.cc+dx] for dy, dx in ((0,0), (0,1), (1,0), (1,1))], axis=2)

    def footprint_bounds(self, station, offset):
        rr, cc = self.dem_rows[station, offset], self.dem_cols[station, offset]
        x0, y1 = self.full_transform*(cc, rr)
        x1, y0 = self.full_transform*(cc+2, rr+2)
        return [float(x0), float(y0), float(x1), float(y1)]


def ring_area(ring):
    a = np.asarray(ring, dtype=float)[:, :2]
    a = a-a[0]
    return float(np.sum(a[:-1, 0]*a[1:, 1]-a[1:, 0]*a[:-1, 1])/2.)


def inside_ring(point, ring):
    x, y = point[:2]
    xy = np.asarray(ring, dtype=float)[:, :2]
    x0, x1 = xy[:-1, 0], xy[1:, 0]
    y0, y1 = xy[:-1, 1], xy[1:, 1]
    hit = (y0 > y) != (y1 > y)
    return bool(np.count_nonzero(x < x0[hit]+(x1[hit]-x0[hit])*(y-y0[hit])/(y1[hit]-y0[hit])) % 2)


def esri_geometry(raw):
    if "x" in raw and "y" in raw:
        return dict(type="Point", coordinates=[raw["x"], raw["y"]])
    if "paths" in raw:
        return dict(type="MultiLineString", coordinates=raw["paths"])
    if "points" in raw:
        return dict(type="MultiPoint", coordinates=raw["points"])
    rings = raw["rings"]
    outer = [[r] for r in rings if ring_area(r) < 0.]
    hole = [r for r in rings if ring_area(r) > 0.]
    for ring in hole:
        parents = [p for p in outer if inside_ring(ring[0], p[0])]
        if not parents:
            raise ValueError("Unpaired ArcGIS polygon hole")
        min(parents, key=lambda p: abs(ring_area(p[0]))).append(ring)
    return dict(type="MultiPolygon", coordinates=outer)


def vector_response(path, record):
    data = read(path)
    if data.get("error") or "features" not in data:
        raise ValueError(f"Data service did not return a feature collection: {data.get('error')}")
    if record["format"] == "arcgis_json":
        sr = data.get("spatialReference", {})
        epsg = sr.get("latestWkid", sr.get("wkid", record["epsg"]))
        if int(epsg) != record["epsg"]:
            raise ValueError("ArcGIS response coordinate system differs from the request")
        object_id = data.get("objectIdFieldName") or next(
            (field["name"] for field in data.get("fields", []) if field["type"] == "esriFieldTypeOID"), "OBJECTID")
        features = [dict(id=str(row.get("attributes", {}).get(object_id, i)),
                         properties=row.get("attributes", {}),
                         geometry=esri_geometry(row["geometry"]) if row.get("geometry") else None)
                    for i, row in enumerate(data["features"])]
        complete = not data.get("exceededTransferLimit", False)
        return features, f"EPSG:{epsg}", complete
    crs = (data.get("crs") or {}).get("properties", {}).get("name")
    if not crs:
        if record.get("epsg") == 4326 or not data["features"]:
            crs = f"EPSG:{record['epsg']}"
        else:
            raise ValueError("Projected WFS response omitted its CRS")
    features = data["features"]
    number = data.get("numberMatched", data.get("totalFeatures"))
    if isinstance(number, str) and number.isdecimal():
        number = int(number)
    complete = isinstance(number, int) and len(features) == number
    return features, crs, complete


def dbf_attributes(data, length, start, record):
    position = start+length*(record-1)
    if data[position:position+1] == b"*":
        return {}
    row = data[position+1:position+length]
    attributes, offset = {}, 0
    for field in range(32, start-1, 32):
        col = data[field:field+32]
        name = col[:11].split(b"\0", 1)[0].decode("latin1")
        size = col[16]
        value = row[offset:offset+size].decode("latin1").strip()
        attributes[name] = value or None
        offset += size
    return attributes


def shape_records(archive, name, bounds):
    files = {member.lower(): member for member in archive.namelist()}
    stem = name[:-4]
    shp = archive.read(name)
    dbf = archive.read(files[(stem+".dbf").lower()])
    source = archive.read(files[(stem+".prj").lower()]).decode("latin1")
    count, header_size, record_size = struct.unpack_from("<IHH", dbf, 4)
    pos = 100
    while pos < len(shp):
        rec, words = struct.unpack_from(">II", shp, pos)
        start, pos = pos+8, pos+8+2*words
        shape_type = struct.unpack_from("<I", shp, start)[0]
        if not shape_type:
            continue
        if shape_type not in (3, 5, 13, 15, 23, 25):
            raise ValueError("Unexpected record type in an identified BRGM polygon/line layer")
        x0, y0, x1, y1, parts_n, points_n = struct.unpack_from("<ddddII", shp, start+4)
        if x1 < bounds[0] or x0 > bounds[2] or y1 < bounds[1] or y0 > bounds[3]:
            continue
        offset = start+44
        parts = list(struct.unpack_from("<"+"I"*parts_n, shp, offset))+[points_n]
        points = np.frombuffer(shp, dtype="<f8", offset=offset+4*parts_n, count=2*points_n).reshape(-1, 2)
        rings = [points[x:y].tolist() for x, y in zip(parts, parts[1:])]
        geometry = esri_geometry({"rings": rings}) if shape_type in (5, 15, 25) else esri_geometry({"paths": rings})
        if rec < 1 or rec > count:
            raise ValueError("BRGM shape and attribute record indices disagree")
        yield dict(id=f"{Path(stem).name}:{rec}", properties=dbf_attributes(dbf, record_size, header_size, rec),
                   geometry=geometry), source


def charm_response(path, footprints):
    window_bbox = rasterio.transform.array_bounds(*footprints.shape, footprints.transform)
    with ZipFile(path) as archive:
        files = {member.lower(): member for member in archive.namelist()}
        layers = []
        for name in archive.namelist():
            stem = Path(name).stem.upper()
            if not name.lower().endswith(".shp") or not any(code in stem for code in ("FGEOL", "FORMATION", "STRUCT")):
                continue
            if not ((name[:-4]+".prj").lower() in files and (name[:-4]+".dbf").lower() in files):
                continue
            prj = archive.read(files[(name[:-4]+".prj").lower()]).decode("latin1")
            crs = rasterio.crs.CRS.from_wkt(prj)
            bounds = transform_bounds(footprints.crs, crs, *window_bbox, densify_pts=21)
            features = [f for f, _ in shape_records(archive, name, bounds)]
            role = "faults" if "STRUCT" in stem else "geology_units"
            layers.append((name, features, crs, role))
    if not layers:
        raise ValueError("No identifiable BRGM formation or structural shape layers in the archive")
    return layers


def vector_overlay(features, src, complete, footprints):
    touched = np.zeros(footprints.values.shape, dtype=bool)
    counts = np.zeros(footprints.values.shape, dtype=np.int16)
    labels = [[[] for _ in footprints.offsets] for _ in footprints.values]
    used = []
    for index, feature in enumerate(features):
        geometry = feature.get("geometry")
        if geometry is None:
            continue
        g = transform_geom(src, footprints.crs, geometry)
        mask = geometry_mask([g], out_shape=footprints.shape, transform=footprints.transform,
                             invert=True, all_touched=True)
        by_sample = footprints.blocks(mask).any(axis=2)
        if not by_sample.any():
            continue
        ident = str(feature.get("id", index))
        attrs = feature.get("properties", {})
        dates = {k: v for k, v in attrs.items() if any(a in k.casefold() for a in ("date", "time", "annee")) and v is not None}
        used.append(dict(id=ident, geometry_type=geometry["type"], properties=attrs, date_attributes=dates,
                         samples_touched=int(by_sample.sum())))
        for i, j in np.argwhere(by_sample):
            labels[i][j].append(ident)
        touched |= by_sample
        counts += by_sample
    return dict(support="vector_intersection", arrays=touched, multiplicity=counts, ids=labels,
                feature_count=len(features), response_complete=complete, intersecting_features=used)


def wms_overlay(path, record, footprints):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", NotGeoreferencedWarning)
        with rasterio.open(path) as image:
            if (image.width, image.height) != tuple(record["dimensions"]) or image.driver != "PNG":
                raise ValueError("WMS raster dimensions or format differ from the request")
            alpha_i = next((i for i, mode in enumerate(image.colorinterp) if mode == ColorInterp.alpha), None)
            style_mask = image.read(alpha_i+1) if alpha_i is not None else image.dataset_mask()
            raster = image.read()
    thematic = record["semantic"] != "geology_map"
    opaque = bool((style_mask != 0).all())
    if opaque and thematic:
        raise ValueError("Thematic WMS map has no isolatable transparent background")
    mark = (style_mask > 0).astype(np.uint8)
    on_profile_grid = np.zeros(footprints.shape, dtype=np.uint8)
    reproject(mark, on_profile_grid,
              src_transform=from_bounds(*record["bbox"], *record["dimensions"]), src_crs=f"EPSG:{record['epsg']}",
              dst_transform=footprints.transform, dst_crs=footprints.crs, resampling=Resampling.max)
    by_sample = footprints.blocks(on_profile_grid).astype(bool)
    return dict(support="WMS cartographic display intersection", arrays=by_sample.any(axis=2),
                coverage=by_sample.all(axis=2), response_complete=True,
                map_channel_ranges=[[int(b.min()), int(b.max())] for b in raster],
                note="Visible symbols only; overlap is evidence of a mapped mark, and absence does not clear a footprint.")


def retained_canterbury(root, footprints):
    paths = {key: pin(root/EVIDENCE/rel, wanted) for key, (rel, wanted) in LOCAL.items()}
    mask_receipt = read(paths["cq_roles"])
    shapes = (footprints.full_transform.a*2, footprints.full_transform.b, footprints.full_transform.c,
              footprints.full_transform.d, footprints.full_transform.e*2, footprints.full_transform.f)
    if list(shapes) != mask_receipt["transform"] or footprints.crs.to_string() != mask_receipt["crs"]:
        raise ValueError("Retained Canterbury masks use a different contributor grid")
    row, col = footprints.dem_rows//2, footprints.dem_cols//2
    fields = ("study", "role", "mapped_edge", "reverse_thrust_lines", "fold_lines", "geology_lines",
              "complete_overview", "mapped_process_hold", "visible_works_hold", "occluded_review_hold",
              "unresolved_parent_hold", "survey_count", "survey_flags", "qualified_measurement_support")
    with np.load(paths["cq_masks"], allow_pickle=False) as data:
        surfaces = {key: data[key][row, col] for key in fields}
    retained_vectors = []
    old_geology = read(paths["cq_geology"])["responses"][0]
    sources = [(old_geology, "retained_gns_units", "geology_units")]
    sources.extend((r, "retained_gns_"+r["id"], "faults" if r["id"] == "faults" else "geologic_contacts")
                   for r in read(paths["cq_context"])["responses"] if r["id"] in ("faults", "folds", "boundaries"))
    for source, ident, category in sources:
        retained_vectors.append(dict(source, key=ident, semantic=category, epsg=4326, format="wfs_json",
                                     edition="Retained GNS 1:250,000 mapping; exact WFS edition unassigned"))
    role_names = {r["code"]: r["name"] for r in mask_receipt["roles"]}
    local = dict(mask_paths={k: dict(path=v.relative_to(root).as_posix(), sha256=LOCAL[k][1]) for k, v in paths.items()},
                 imagery_path=mask_receipt["image_path"], imagery_sha256=mask_receipt["image_sha256"],
                 imagery_screening_complete=mask_receipt["imagery_screening_complete"],
                 imagery_epoch="LINZ Canterbury 2024 mosaic",
                 survey_names=[r["survey"] for r in mask_receipt["surveys"]],
                 role_names=role_names)
    return surfaces, retained_vectors, local


def supports(span, row, offsets, layers, retained):
    selected = np.abs(offsets) <= span
    floor = selected & (np.abs(offsets) <= 400.)
    counts = {}
    for key, (record, overlay) in layers.items():
        a = overlay["arrays"][row]
        features = Counter(feature_id for j in np.flatnonzero(selected)
                           for feature_id in (overlay["ids"][row][j] if "ids" in overlay else []))
        dated = [entry["id"] for entry in overlay.get("intersecting_features", [])
                 if entry["id"] in features and entry["date_attributes"]]
        counts[key] = dict(
            semantic=record["semantic"], samples_intersected=int(a[selected].sum()), floor_search_samples=int(a[floor].sum()),
            left_shoulder_samples=int(a[selected & (offsets <= -.75*span)].sum()),
            right_shoulder_samples=int(a[selected & (offsets >= .75*span)].sum()),
            evidence=overlay["support"], response_complete=overlay["response_complete"],
            source_edition=record.get("edition"), matched_feature_counts=dict(features), dated_feature_ids=dated,
        )
    known_water = [key for key, row in counts.items() if row["semantic"] == "water" and row["samples_intersected"]]
    known_works = [key for key, row in counts.items() if row["semantic"] == "works" and row["samples_intersected"]]
    reasons = []
    if known_water:
        reasons.append("Mapped water polygon or water-axis intersection inside a contributing DEM footprint")
    if known_works:
        reasons.append("Mapped transport, structure, or construction intersecting a contributing DEM footprint")
    local_counts = {}
    if retained:
        local_counts = {key: int(values[row, selected].sum()) for key, values in retained.items()
                        if values.dtype == bool}
        roles = Counter(int(v) for v in retained["role"][row, selected])
        local_counts.update(roles=dict(roles), source_survey_count_min=int(retained["survey_count"][row, selected].min()),
                            source_survey_count_max=int(retained["survey_count"][row, selected].max()))
        if roles.get(6):
            reasons.append("Retained Canterbury geology-derived water hold intersects the section")
        for field in ("mapped_process_hold", "visible_works_hold", "occluded_review_hold", "unresolved_parent_hold"):
            if local_counts.get(field):
                reasons.append(f"Retained Canterbury {field} intersects the section")
    return counts, local_counts, reasons


def qualified_section(metrics, counts, reasons, sample_count):
    measured = metrics["status"] == "measured"
    mapped_context = [k for k, entry in counts.items()
                      if entry["semantic"] in ("geology_map", "geology_units", "geologic_contacts", "faults", "fault_map")
                      and entry["samples_intersected"]]
    geosite_context = {key: entry["samples_intersected"] for key, entry in counts.items()
                       if entry["semantic"] == "geosite_extent"}
    roles = [entry for entry in counts.values() if entry["semantic"] == "mapped_structural_roles"]
    all_roles = any(entry["response_complete"] and entry["samples_intersected"] == sample_count for entry in roles)
    dated_water = any(entry["semantic"] == "complete_dated_water_exclusion" and entry["response_complete"]
                      for entry in counts.values())
    dated_works = any(entry["semantic"] == "complete_dated_works_exclusion" and entry["response_complete"]
                      for entry in counts.values())
    spatial_exclusions = list(reasons)
    if not measured:
        reasons.insert(0, "Frozen section measurement refusal: "+metrics["status"])
    if not all_roles:
        reasons.append("Complete front, hinterland and foreland roles are not mapped over this section's support")
    if not (dated_water and dated_works):
        reasons.append("Available mapped water and works provide positive intersections or contextual coverage; complete dated exclusions were not demonstrated")
    qualified = bool(measured and all_roles and dated_water and dated_works and not spatial_exclusions)
    limited = measured and not qualified
    grade = ("STRUCTURAL_SECTION_QUALIFIED" if qualified else
             "HELD_NUMERIC_GEOMETRY" if not measured else
             "VISIBLE_PROFILE_WITH_MAPPED_EXCLUSIONS" if spatial_exclusions else "VISIBLE_PROFILE_CONTEXT")
    return dict(
        grade=grade, eligible_for_referee=qualified, eligible_visible_cross_section_comparison=limited or qualified,
        exclusions_observed=spatial_exclusions, structurally_mapped_context_layers=mapped_context,
        mapped_geosite_footprint_intersections=geosite_context,
        complete_structural_roles_mapped=all_roles, complete_dated_water_exclusions=dated_water,
        complete_dated_works_exclusions=dated_works, reasons=reasons,
    )


def verify(root, out, overlay_manifests):
    measures_path = pin(root/EVIDENCE/"fq21/measure_r1/out/MEASURES.json", MEASURES_SHA256)
    measures = read(measures_path)
    acquisitions = []
    for overlay_manifest in overlay_manifests:
        source = read(overlay_manifest)
        if source["measures_sha256"] != MEASURES_SHA256:
            raise ValueError("Acquisition does not cover the frozen FQ21 sections")
        acquisitions.extend(source["responses"])
    summary, support_bundle = [], []
    offsets = measures["offsets_m"]
    for site in measures["reference"]:
        ident = site["id"]
        footprint = Footprints(site, offsets, root)
        retained, retained_sources, local = ({}, [], {})
        if ident == "canterbury_foothills":
            retained, retained_sources, local = retained_canterbury(root, footprint)
        records = retained_sources+[r for r in acquisitions if r["site"] == ident]
        layers, source_report = {}, []
        for record in records:
            key = record["key"]
            if record["status"] != "RETAINED":
                source_report.append(record)
                continue
            try:
                path = pin(root/record["path"], record["sha256"])
                fmt = record["format"]
                if fmt == "official_pdf":
                    if not path.read_bytes().startswith(b"%PDF"):
                        raise ValueError("Inventory response is not a PDF")
                    source_report.append(dict(record, overlay_status="RETAINED_CONTEXT_ONLY",
                                              note="Official mapped geosite document, without a machine-readable role boundary"))
                    continue
                if fmt == "charm_archive":
                    inputs = [(dict(record, key=key+"_"+str(i), layer=name, semantic=theme), vector_overlay(
                        features, crs, True, footprint)) for i, (name, features, crs, theme) in
                              enumerate(charm_response(path, footprint))]
                elif fmt == "wms_png":
                    inputs = [(record, wms_overlay(path, record, footprint))]
                else:
                    features, crs, complete = vector_response(path, record)
                    inputs = [(record, vector_overlay(features, crs, complete, footprint))]
            except (OSError, ValueError, KeyError, TypeError, IndexError, BadZipFile, struct.error,
                    rasterio.errors.RasterioError) as error:
                source_report.append(dict(record, overlay_status="HELD_SOURCE", limit=f"{type(error).__name__}: {error}"))
                continue
            for overlay_record, overlay in inputs:
                layers[overlay_record["key"]] = overlay_record, overlay
                source_report.append(dict(overlay_record, overlay_status="SAMPLED",
                    **{k: v for k, v in overlay.items() if k not in ("arrays", "coverage", "ids", "multiplicity")}))
        sections = []
        for i, source in enumerate(site["profiles"]):
            samples = []
            for j, offset in enumerate(offsets):
                samples.append(dict(
                    offset_m=offset, sample_xy=footprint.points[i, j].tolist(),
                    elevation_m=float(footprint.values[i, j]), contributor_bbox=footprint.footprint_bounds(i, j),
                    overlays={k: {"intersects": bool(v["arrays"][i, j]),
                                  "feature_ids": v["ids"][i][j] if "ids" in v else None}
                              for k, (_, v) in layers.items()},
                    retained_canterbury={k: value[i, j].item() for k, value in retained.items()},
                ))
            support_bundle.append(dict(site=ident, station_m=source["station_m"],
                                       crs=footprint.crs.to_string(), samples=samples))
            for span in (1000, 2000):
                metrics = source["measure"][str(span)]
                counts, local_counts, reasons = supports(span, i, footprint.offsets, layers, retained)
                sample_count = int((np.abs(footprint.offsets) <= span).sum())
                sections.append(dict(
                    station_m=source["station_m"], half_span_m=span, full_span_m=2*span,
                    required_samples=sample_count,
                    measurement=metrics, overlay_counts=counts, retained_canterbury_counts=local_counts,
                    **qualified_section(metrics, counts, reasons, sample_count),
                ))
        eligible_area = sum(r.get("qualified_regional_area_km2", 0.) for r in source_report
                            if r.get("semantic") == "reviewed_regional_structural_core")
        complete_roles = sum(section["complete_structural_roles_mapped"] for section in sections)
        summary.append(dict(id=ident, structural_stratum=STRATA[ident],
                            structural_role_support=dict(complete_role_spans=complete_roles,
                                mapped_geosite_layers=[key for key, (record, overlay) in layers.items()
                                                      if record["semantic"] == "geosite_extent" and overlay["arrays"].any()]),
                            source_grid=site["source"], source_grid_sha256=site["sha256"],
                            retained_masks=local, sources=source_report, sections=sections,
                            regional_structural_core_qualified=eligible_area > 0, qualified_regional_area_km2=eligible_area))
    save(out/"SAMPLE_OVERLAYS.json", dict(frozen_measurements_sha256=MEASURES_SHA256, overlays=support_bundle))
    totals = Counter(section["grade"] for site in summary for section in site["sections"])
    spans = [section for site in summary for section in site["sections"]]
    save(out/"QUALIFICATION.json", dict(
        frozen_measurements_sha256=MEASURES_SHA256, acquisition_manifests=[
            dict(path=p.relative_to(root).as_posix(), sha256=digest(p)) for p in overlay_manifests],
        sample_overlays_sha256=digest(out/"SAMPLE_OVERLAYS.json"),
        exact_sample_readback=sum(len(row["samples"]) for row in support_bundle),
        section_span_rows=sum(totals.values()), grades=dict(totals), sites=summary,
        qualifying_visible_section_spans=sum(section["eligible_visible_cross_section_comparison"] for section in spans),
        qualified_section_spans=sum(section["eligible_for_referee"] for section in spans),
        qualified_regional_cores=sum(site["regional_structural_core_qualified"] for site in summary),
        qualifying_area_km2=sum(site["qualified_regional_area_km2"] for site in summary),
        regional_bank_requirements=dict(min_cores=7, usual_upper_cores=15, min_eligible_km2=10000),
        thresholds_registered=False, terrain_accepted=False,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key in ("root", "work", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    parser.add_argument("--overlay-manifest", type=Path, action="append")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    here = Path(__file__).resolve().parent
    manifests = sorted(here.glob("acquire_*/out/ACQUISITION.json"))+sorted(here.glob("recover_*/out/ACQUISITION.json"))
    selected = [path.resolve() for path in (args.overlay_manifest or manifests)]
    try:
        verify(args.root.resolve(), args.out.resolve(), selected)
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise
