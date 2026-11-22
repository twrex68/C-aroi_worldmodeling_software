"""Independent offline audit of D-64 elevation, geometry, mapping and grade."""
import argparse
from collections import Counter
from html import unescape
from pathlib import Path
import re
import sys
from types import SimpleNamespace
import traceback
import unicodedata
import warnings
from zipfile import ZipFile

import numpy as np
from pyproj import Transformer
import rasterio
from rasterio.enums import ColorInterp, Resampling
from rasterio.errors import NotGeoreferencedWarning
from rasterio.features import bounds as geometry_bounds, geometry_mask
from rasterio.transform import from_bounds
from rasterio.warp import reproject, transform_bounds, transform_geom
from rasterio.windows import Window

from world_model.evidence.fq21.verify import independent_measure, read, sha, write


EVIDENCE = Path("ChatGPT/world_model/evidence")
D = Path(__file__).resolve().parent
OFFSETS = np.arange(-2000., 2001., 50.)
NODATA = (-9999., -32768., -32767.)
D8 = tuple((dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)


def pin(path, expected, inventory):
    assert sha(path) == expected, path
    inventory[path] = expected
    return path


def pairs(z):
    return z.reshape(z.shape[0]//2, 2, z.shape[1]//2, 2)


def raw_dem(path, profile, samples):
    """Re-read exact original 2x2 contributors by their independent affine index."""
    declared = np.asarray([row["exact_projected_xy"] for row in samples])
    assert np.array_equal(OFFSETS, np.array([row["offset_m"] for row in samples]))
    center, across = np.asarray(profile["station_en"]), np.asarray(profile["section_cross_en"])
    tangent = np.asarray(profile["tangent_downstream_en"])
    np.testing.assert_allclose(declared, center+OFFSETS[:, None]*across, rtol=0, atol=1e-8)
    np.testing.assert_allclose([np.linalg.norm(tangent), np.linalg.norm(across), tangent@across],
                               [1., 1., 0.], rtol=0, atol=1e-10)
    origins = []
    elevations = np.full(len(samples), np.nan)
    with rasterio.open(path) as dem:
        crs = dem.crs
        assert crs.to_string() == profile["source_crs"] and dem.res == (25., 25.)
        for i, (point, row) in enumerate(zip(declared, samples)):
            origin = row["dem_25m_origin_row_col"]
            if origin is None:
                assert row["contributing_25m_cell_bbox"] is None and row["elevation_m"] is None
                origins.append(None)
                continue
            r, c = dem.index(*point)
            r, c = 2*(r//2), 2*(c//2)
            assert origin == [r, c]
            window = Window(c, r, 2, 2)
            np.testing.assert_allclose(dem.window_bounds(window), row["contributing_25m_cell_bbox"], rtol=0, atol=1e-8)
            z = dem.read(1, window=window, masked=True)
            assert z.shape == (2, 2)
            valid = not np.ma.getmaskarray(z).any() and np.isfinite(z.data).all() and not np.isin(z.data, NODATA).any()
            if valid:
                elevations[i] = float(np.sum(z.data, dtype=float)/4.)
                assert elevations[i] == row["elevation_m"]
            else:
                assert row["elevation_m"] is None
            origins.append((r, c))
        valid_origins = np.array([cell for cell in origins if cell is not None])
        assert valid_origins.size
        r0, c0 = valid_origins.min(axis=0)-2
        r1, c1 = valid_origins.max(axis=0)+4
        window = Window(int(c0), int(r0), int(c1-c0), int(r1-r0))
        compact = SimpleNamespace(
            crs=crs, transform=dem.window_transform(window), shape=(int(r1-r0), int(c1-c0)),
            r0=int(r0), c0=int(c0), cells=origins, dem_transform=dem.transform,
        )
    return elevations, compact


def at_sample(mask, grid):
    """Reduce each flagged original 25 m cell mask on the exact four-cell support."""
    grouped = pairs(mask).any((1, 3))
    return np.array([False if cell is None else grouped[(cell[0]-grid.r0)//2, (cell[1]-grid.c0)//2]
                     for cell in grid.cells], dtype=bool)


def complete_coverage(grid, rows, record):
    if not record.get("bbox") or not record.get("epsg"):
        return np.zeros(len(rows), dtype=bool)
    tx = Transformer.from_crs(grid.crs, record["epsg"], always_xy=True)
    limits = record["bbox"]
    coverage = []
    for row in rows:
        box = row["contributing_25m_cell_bbox"]
        if box is None:
            coverage.append(False)
            continue
        xs, ys = tx.transform([box[0], box[0], box[2], box[2]], [box[1], box[3], box[1], box[3]])
        coverage.append(all(limits[0] <= x <= limits[2] and limits[1] <= y <= limits[3] for x, y in zip(xs, ys)))
    return np.array(coverage, dtype=bool)


def vector_marks(features, crs, grid):
    touches = np.zeros(len(grid.cells), dtype=bool)
    ids = [set() for _ in grid.cells]
    attrs = {}
    min_x, min_y, max_x, max_y = rasterio.transform.array_bounds(*grid.shape, grid.transform)
    for i, element in enumerate(features):
        geom = element.get("geometry")
        if geom is None:
            continue
        measured = transform_geom(crs, grid.crs, geom)
        x0, y0, x1, y1 = geometry_bounds(measured)
        if x1 < min_x or x0 > max_x or y1 < min_y or y0 > max_y:
            continue
        mask = geometry_mask([measured], grid.shape, grid.transform, invert=True, all_touched=True)
        marked = at_sample(mask, grid)
        if marked.any():
            ident = str(element.get("id", i))
            attrs[ident] = element.get("properties", {})
            for sample in np.flatnonzero(marked):
                ids[sample].add(ident)
            touches |= marked
    return touches, ids, attrs


def image_marks(path, record, grid):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", NotGeoreferencedWarning)
        with rasterio.open(path) as source:
            assert (source.width, source.height) == tuple(record["dimensions"])
            alpha = next((i+1 for i, role in enumerate(source.colorinterp) if role == ColorInterp.alpha), None)
            mask = (source.read(alpha) if alpha is not None else source.dataset_mask()) > 0
    thematic = record["format"] == "wms_png" and record["semantic"] != "geology_map"
    assert not (thematic and mask.all())
    native = np.zeros(grid.shape, dtype=np.uint8)
    reproject(mask.astype(np.uint8), native, src_transform=from_bounds(*record["bbox"], *record["dimensions"]),
              src_crs=f"EPSG:{record['epsg']}", dst_transform=grid.transform, dst_crs=grid.crs,
              resampling=Resampling.max if thematic else Resampling.min)
    if thematic:
        return at_sample(native.astype(bool), grid)
    # Imagery is valid only where all four original contributors have data.
    return ~at_sample(~native.astype(bool), grid) & np.array([cell is not None for cell in grid.cells])


def archive_layer(path, record, grid):
    name = record["mapped_layer"].split("/", 1)[1]
    role = ("faults" if "_L_STRUCT_" in name.upper() else
            "geologic_contacts" if "_L_FGEOL_" in name.upper() else "geology_units")
    with ZipFile(path) as archive:
        projection = next(p for p in archive.namelist() if p.casefold() == name[:-4].casefold()+".prj")
        crs = rasterio.crs.CRS.from_wkt(archive.read(projection).decode("latin1"))
        limits = rasterio.transform.array_bounds(*grid.shape, grid.transform)
        box = transform_bounds(grid.crs, crs, *limits, densify_pts=21)
        features = [feature for feature, _ in shape_records(archive, name, box)]
    return features, crs, role


def date_attributes(properties):
    return {key: value for key, value in properties.items()
            if value is not None and any(term in key.casefold() for term in ("date", "annee", "time", "mill"))}


def raw_layer(path, record, grid, rows):
    kind = record["result"]
    roles = record["semantic"]
    if kind == "MAPPED_IMAGE":
        touches = image_marks(path, record, grid)
        return dict(role=roles, coverage=complete_coverage(grid, rows, record), touches=touches, vector=False,
                    ids=[set() for _ in rows], attrs={})
    if kind == "REGIONAL_FLIGHT_DATE_WINDOW":
        table = read(path)
        dates = [date_attributes(feature.get("properties", {})) for feature in table.get("features", [])]
        assert dates == record["retained_dates"] and record["local_capture_date_geometry"] is False
        complete = bool(dates and all(dates) and int(table["numberMatched"]) == len(dates))
        coverage = complete_coverage(grid, rows, record) if complete else np.zeros(len(rows), dtype=bool)
        return dict(role="imagery_date_window", coverage=coverage, touches=coverage.copy(), vector=False,
                    ids=[set() for _ in rows], attrs={})
    assert kind == "MAPPED_VECTOR"
    if record["format"] == "charm_archive":
        features, crs, roles = archive_layer(path, record, grid)
        complete = True
    else:
        features, crs, complete = vector_response(path, record)
    assert complete == record["response_complete"]
    touches, ids, attrs = vector_marks(features, crs, grid)
    if roles == "imagery_flight_footprints":
        dated = [transform_geom(crs, grid.crs, f["geometry"]) for f in features
                 if f["geometry"] and date_attributes(f.get("properties", {}))]
        centers = geometry_mask(dated, grid.shape, grid.transform, invert=True) if dated else np.zeros(grid.shape, dtype=bool)
        touches = ~at_sample(~centers, grid) & np.array([cell is not None for cell in grid.cells])
    coverage = complete_coverage(grid, rows, record) if complete else np.zeros(len(rows), dtype=bool)
    return dict(role=roles, coverage=coverage, touches=touches, vector=True, ids=ids, attrs=attrs)


def audit_layers(root, profile, site_sources, grid, inventory):
    rows = profile["observations"]
    expected = set(rows[0]["overlays"])
    layers = {}
    for record in site_sources:
        if record.get("path") and record.get("sha256"):
            path = pin(root/record["path"], record["sha256"], inventory)
        if record.get("result") not in ("MAPPED_VECTOR", "MAPPED_IMAGE", "REGIONAL_FLIGHT_DATE_WINDOW"):
            continue
        name = record.get("mapped_layer", record["key"])
        if name not in expected:
            continue
        layers[name] = raw_layer(path, record, grid, rows)
    assert set(layers) == expected
    for name, layer in layers.items():
        for i, record in enumerate(rows):
            saved = record["overlays"][name]
            assert saved["touches"] == layer["touches"][i], (profile["site"], name, i, "intersection")
            assert saved["in_complete_query_footprint"] == layer["coverage"][i], (profile["site"], name, i, "coverage")
            assert set(saved["feature_ids"]) == layer["ids"][i], (profile["site"], name, i, "features")
    return layers


def expand_local(root, profile, grid, inventory):
    if profile["site"] != "canterbury_foothills":
        return np.zeros(len(grid.cells), dtype=bool), np.zeros(len(grid.cells), dtype=bool)
    basename, identity = LOCAL["cq_masks"]
    file = pin(root/EVIDENCE/basename, identity, inventory)
    keys = ("mapped_process_hold", "occluded_review_hold", "unresolved_parent_hold", "visible_works_hold")
    with np.load(file, allow_pickle=False) as raw:
        masks = {k: raw[k] for k in ("role", *keys)}
    row = np.zeros(len(grid.cells), dtype=bool)
    hold = np.zeros_like(row)
    for i, cell in enumerate(grid.cells):
        if cell is None:
            continue
        y, x = cell[0]//2, cell[1]//2
        row[i] = masks["role"][y, x] == 6
        hold[i] = any(masks[key][y, x] for key in keys)
    return row, hold


def combine(layers, role, key, *, vector=False):
    n = len(OFFSETS)
    union = np.zeros(n, dtype=bool)
    for layer in layers.values():
        if layer["role"] == role and (not vector or layer["vector"]):
            union |= layer[key]
    return union


def grouped_coverage(layers, required):
    if not required:
        return np.zeros(len(OFFSETS), dtype=bool)
    full = np.ones(len(OFFSETS), dtype=bool)
    for alternatives in required:
        covered = np.zeros(len(OFFSETS), dtype=bool)
        for name in alternatives:
            if name in layers:
                covered |= layers[name]["coverage"]
        full &= covered
    return full


def audit_metrics(elev, profile, layers, water_local, holds):
    spans = []
    water = combine(layers, "water", "touches") | water_local
    works = combine(layers, "works", "touches")
    hydro, engineering = (), ()
    if profile["site"] == "bauges":
        hydro = (("ign_water", "water_areas"), ("ign_water_lines", "water_axes"))
        engineering = (("ign_road_recovered", "roads"), ("ign_buildings", "buildings"),
                       ("ign_linear_works", "linear_works"), ("ign_surface_works", "surface_works"))
    elif profile["site"] == "canterbury_foothills":
        hydro = (("ecan_water", "linz_water_pilot"), ("ecan_water_lines",))
    water_covered = grouped_coverage(layers, hydro)
    works_covered = grouped_coverage(layers, engineering)
    roles = combine(layers, "mapped_structural_roles", "coverage", vector=True)
    formation = combine(layers, "geology_units", "touches", vector=True)
    image = combine(layers, "dated_imagery", "touches")
    date = image & combine(layers, "imagery_flight_footprints", "touches")
    imagery_window = date | (image & combine(layers, "imagery_date_window", "touches"))
    flight_date = np.zeros(len(OFFSETS), dtype=bool)
    for layer in layers.values():
        if layer["role"] != "imagery_flight_footprints":
            continue
        dates = {
            identifier for identifier, attributes in layer["attrs"].items()
            if any(
                value is not None and any(tag in key.casefold() for tag in ("date", "annee", "year", "mill"))
                and re.search(r"\b(?:19|20)\d{2}\b", str(value))
                for key, value in attributes.items()
            )
        }
        flight_date |= np.array([bool(identifiers & dates) for identifiers in layer["ids"]])
    dated_attribute_support = date & flight_date
    for row in profile["span_reports"]:
        span = row["half_span_m"]
        band = abs(OFFSETS) <= span
        vals = [None if not np.isfinite(v) else float(v) for v in elev]
        if np.isfinite(elev[band]).all():
            status, width, depth = independent_measure(vals, span)
        else:
            status, width, depth = "incomplete_numeric_support", None, None
        expected = row["measurement"]
        assert expected["status"] == status, (profile["site"], span, status, expected)
        if status == "measured":
            assert abs(expected["width_m"]-width) < 1e-6 and abs(expected["incision_m"]-depth) < 1e-8
        for key, mask in (("mapped_water_groups", water), ("mapped_works_groups", works),
                          ("water_query_coverage_groups", water_covered), ("works_query_coverage_groups", works_covered),
                          ("dated_image_coverage_groups", date), ("mapped_structural_role_groups", roles)):
            assert int(mask[band].sum()) == row[key], (profile["site"], key, span)
        clean = (status == "measured" and not (water[band].any() or works[band].any() or holds[band].any()) and
                 water_covered[band].all() and works_covered[band].all() and roles[band].all() and date[band].all())
        assert row["dry_structural_qualified"] == bool(clean)
        limited = False
        shoulders_mapped = [int(formation[band & (sign*OFFSETS >= .75*span)].sum()) for sign in (-1, 1)]
        assert shoulders_mapped == row["mapped_formation_groups_at_shoulders"]
        if status == "measured":
            floor = int(np.flatnonzero(OFFSETS == expected["floor_offset_m"])[0])
            half = expected["floor_m"]+depth/2.
            lo = int(np.flatnonzero(band & (OFFSETS < OFFSETS[floor]) & (elev >= half))[-1])
            hi = int(np.flatnonzero(band & (OFFSETS > OFFSETS[floor]) & (elev >= half))[0])
            indices = [lo, lo+1, hi-1, hi]
            assert floor == row["floor_sample_index"] and indices == row["width_bracketing_sample_indices"]
            assert bool(water[floor]) == row["mapped_wet_floor"]
            critical = band & (abs(OFFSETS) >= .75*span)
            critical[lo:hi+1] = True
            assert int(critical.sum()) == row["critical_metric_support_groups"]
            assert int(works[critical].sum()) == row["critical_works_groups"]
            assert int(date[critical].sum()) == row["critical_dated_imagery_groups"]
            assert int(imagery_window[critical].sum()) == row.get("critical_bounded_imagery_date_window_groups",
                                                                row["critical_dated_imagery_groups"])
            bilateral = bool(formation[indices].all() and min(shoulders_mapped) > 0)
            assert row["mapped_bilateral_formation_evidence"] == bilateral
            limited = (row["mapped_outer_thrust_role_for_station"] and bilateral and water[floor] and not water[indices].any()
                       and not works[critical].any() and not holds[critical].any() and water_covered[band].all()
                       and works_covered[band].all() and imagery_window[critical].all())
        assert row["mapped_active_gorge_surface_qualified"] == bool(limited)
        assert not clean or dated_attribute_support[band].all(), "A mapped flight footprint has no actual dated attribute"
        spans.append(dict(full_span_m=span*2, status=status, width_m=width, incision_m=depth,
                          dry_structural_qualified=bool(clean), mapped_active_gorge_surface_qualified=bool(limited),
                          explicit_flight_date_contributors=int(dated_attribute_support[band].sum()),
                          bounded_regional_imagery_window_contributors=int(imagery_window[band].sum()),
                          vetoes=row["vetoes"]))
    return spans


def tangent_readback(path, profile, site):
    """Check the route used for the tangent, then reconstruct both 250 m endpoints."""
    if (profile.get("selection_anchors") or {}).get("mapped_cheran_line_used"):
        return dict(method="direct mapped Chéran line; verified against official vertices below")
    upstream = np.asarray(profile["upstream_tangent_node_en"], dtype=float)
    downstream = np.asarray(profile["downstream_tangent_node_en"], dtype=float)
    assert np.array_equal(upstream[0], downstream[0])
    with rasterio.open(path) as ds:
        west, south, east, north = site["working_bounds"]
        c0, r0 = map(round, ~ds.transform*(west, north))
        c1, r1 = map(round, ~ds.transform*(east, south))
        def height(row, col):
            if not (r0 <= row and row+2 <= r1 and c0 <= col and col+2 <= c1):
                return np.nan
            block = ds.read(1, window=Window(col, row, 2, 2), masked=True)
            if np.ma.getmaskarray(block).any() or np.isin(block.data, NODATA).any():
                return np.nan
            return float(np.sum(block.data, dtype=float)/4.)

        def descending(a, b):
            r, c = ds.index(*a)
            yr, xc = ds.index(*b)
            r, c, yr, xc = 2*(r//2), 2*(c//2), 2*(yr//2), 2*(xc//2)
            z = height(r, c)
            best_rate, best = 0., None
            for dy, dx in D8:
                drop = z-height(r+2*dy, c+2*dx)
                grade = drop/np.hypot(dy, dx)
                if grade > best_rate:
                    best_rate, best = grade, (r+2*dy, c+2*dx)
            assert best == (yr, xc), (profile["site"], a, b, best)

        for a, b in zip(upstream[1:], upstream):
            descending(a, b)
        for a, b in zip(downstream, downstream[1:]):
            descending(a, b)
        anchors = profile.get("selection_anchors") or {}
        route = anchors.get("reference_downstream_route_to_crossing_en", [])
        for a, b in zip(route, route[1:]):
            descending(a, b)

    def endpoint(route):
        distance = np.r_[0., np.cumsum(np.linalg.norm(np.diff(route, axis=0), axis=1))]
        assert 250. <= distance[-1] and distance[-2] < 250.
        return np.array([np.interp(250., distance, route[:, i]) for i in range(2)])

    p0, p1 = endpoint(upstream), endpoint(downstream)
    direction = (p1-p0)/np.linalg.norm(p1-p0)
    np.testing.assert_allclose(direction, profile["tangent_downstream_en"], rtol=0., atol=1e-10)
    return dict(upstream_steps=len(upstream)-1, downstream_steps=len(downstream)-1,
                checked_steps_to_mapped_contact=max(0, len(route)-1),
                exact_strict_d8_path_confirmed=True, both_physical_tangent_endpoints_reproduced=True)


def indexed_footprints(path, points):
    with rasterio.open(path) as src:
        cells = [(2*(r//2),2*(c//2)) for r,c in (src.index(*p) for p in points)]
        coords = np.array(cells)
        r0, c0 = coords.min(axis=0)-2
        r1, c1 = coords.max(axis=0)+4
        window = Window(int(c0), int(r0), int(c1-c0), int(r1-r0))
        return SimpleNamespace(crs=src.crs, transform=src.window_transform(window),
                               shape=(int(r1-r0), int(c1-c0)), cells=cells, r0=int(r0), c0=int(c0))


def lines(geometry):
    if geometry["type"] == "LineString":
        return [np.asarray(geometry["coordinates"])[:, :2]]
    if geometry["type"] == "MultiLineString":
        return [np.asarray(part)[:, :2] for part in geometry["coordinates"]]
    return []


def line_position(line, point):
    delta = np.diff(line, axis=0)
    length = np.linalg.norm(delta, axis=1)
    ratio = np.divide((delta*(point-line[:-1])).sum(axis=1), length**2,
                      out=np.zeros(len(delta)), where=length > 0).clip(0., 1.)
    error = np.linalg.norm(line[:-1]+ratio[:, None]*delta-point, axis=1)
    at = int(np.argmin(error))
    arc = np.r_[0., np.cumsum(length)]
    return float(error[at]), float(arc[at]+ratio[at]*length[at]), delta[at], arc


def plain_word(text):
    return unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode().casefold()


def bridge_readback(root, contact, grid, inventory):
    """Check the two official accounts and their independently mapped crossing."""
    manifest_file = D/"acquire_r5/out/ACQUISITION.json"
    inventory[manifest_file] = sha(manifest_file)
    registry = {r["key"]: r for r in read(manifest_file)["responses"]}
    pages = {}
    for key in ("park_cluse", "park_canyon"):
        record = registry[key]
        document = pin(root/record["path"], record["sha256"], inventory)
        all_text = unescape(re.sub(r"<[^>]*>", " ", document.read_text(encoding="utf8", errors="replace")))
        normalized = " ".join(plain_word(all_text.replace("’", "'").replace("‘", "'")).split())
        expected = "chevauchement frontal des bauges" if key == "park_cluse" else "faille de chevauchement"
        pages[key] = dict(url=record["url"], has_named_bridge="pont de l'abime" in normalized,
                          has_frontal_structural_account=expected in normalized)
        assert all(pages[key][field] for field in ("has_named_bridge", "has_frontal_structural_account")), key
    roads = registry["pont_roads"]
    features, crs, complete = vector_response(pin(root/roads["path"], roads["sha256"], inventory), roads)
    assert complete
    center = np.asarray(contact.get("bridge_river_intersection_en", contact.get("center_en")))
    evidence = []
    for i, feature in enumerate(features):
        properties = feature.get("properties", {})
        name = plain_word(" ".join(str(v) for k,v in properties.items() if "nom" in k))
        if "pont de l'abime" not in name or str(properties.get("position_par_rapport_au_sol")) != "1":
            continue
        for path in lines(transform_geom(crs, grid.crs, feature["geometry"])):
            separation, _, direction, _ = line_position(path, center)
            if separation <= 2e-7:
                unit = direction/np.linalg.norm(direction)
                evidence.append(dict(provider_feature_id=str(feature.get("id", i)), named_aboveground_route=True,
                                     locus_en=center.tolist(), separation_m=separation, unit_en=unit.tolist()))
    assert evidence
    if "bridge" in contact:
        assert contact["bridge"]["id"] in {entry["provider_feature_id"] for entry in evidence}
    return dict(
        independently_named_aboveground_bridge_line=evidence,
        government_park_context=pages,
        exact_brgm_fault_intersection_asserted=False,
        estimand="Documented frontal-gorge context at a bridge/river planimetric intersection. "
                 "This does not place a mapped fault at that pixel or establish a bed elevation below water.",
    )


def mapped_readback(root, dem, site, matched, inventory):
    """Reopen the named polyline and the typed thrust, separately from terrain D8."""
    contact = site["mapped_crossing"]
    contact_xy = np.array(contact.get("bridge_river_intersection_en", contact.get("center_en")))
    station = np.array(matched["station_en"])
    anchors = matched["selection_anchors"]
    local = indexed_footprints(dem, [contact_xy, station])
    candidates = [r for r in site["source_records"] if r.get("mapped_layer") == "water_axes" and r["result"] == "MAPPED_VECTOR"]
    if not candidates:
        candidates = [r for r in site["source_records"] if r.get("mapped_layer") == "ign_water_lines" and r["result"] == "MAPPED_VECTOR"]
    assert candidates
    layer = candidates[-1]
    features, crs, _ = vector_response(pin(root/layer["path"], layer["sha256"], inventory), layer)
    [river] = [f for i, f in enumerate(features) if str(f.get("id", i)) == str(contact["river_feature_id"])]
    assert plain_word(river["properties"].get("toponyme", "")).strip() in ("le cheran", "cheran")
    geometry = transform_geom(crs, local.crs, river["geometry"])
    line = lines(geometry)[contact["river_part_index"]]
    line = line[np.r_[True, np.any(np.diff(line, axis=0) != 0., axis=1)]]
    tolerance = 2e-7
    offset, crossing_arc, river_direction, arc = line_position(line, contact_xy)
    assert offset <= tolerance

    def coordinates(distance):
        return np.stack([np.interp(distance, arc, line[:, i]) for i in range(2)], axis=-1)

    distances = crossing_arc+np.array([-1., 1.])[:, None]*np.arange(500., 1101., 100.)
    observed = coordinates(distances)
    with rasterio.open(dem) as raster:
        elevations = []
        for samples in observed:
            z = []
            for x, y in samples:
                iy, ix = raster.index(x, y)
                values = raster.read(1, window=Window(2*(ix//2), 2*(iy//2), 2, 2), masked=True)
                assert values.shape == (2, 2) and not np.ma.getmaskarray(values).any()
                z.append(float(np.sum(values.data, dtype=float)/4.))
            elevations.append(z)
    med = np.median(elevations, axis=1)
    np.testing.assert_array_equal(med, anchors["terrain_upstream_direction_witness_m"])
    side = -1 if med[0] > med[1] else 1
    assert med[0] != med[1] and side == anchors["upstream_direction_sign"]
    distance = float(anchors["distance_along_mapped_reach_approx_m"])
    position = crossing_arc+side*distance
    np.testing.assert_allclose(station, coordinates(position), rtol=0., atol=tolerance)
    tangent_ends = coordinates(position+side*np.array([-250., 250.]))
    np.testing.assert_allclose(tangent_ends, anchors["exact_tangent_endpoint_en"], rtol=0., atol=tolerance)
    tangent = tangent_ends[0]-tangent_ends[1]
    tangent /= np.linalg.norm(tangent)
    np.testing.assert_allclose(tangent, matched["tangent_downstream_en"], rtol=0., atol=1e-9)
    path = np.asarray(anchors["reference_downstream_route_to_crossing_en"])
    assert np.linalg.norm(path[0]-station) < tolerance and np.linalg.norm(path[-1]-contact_xy) < tolerance
    assert abs(np.linalg.norm(np.diff(path, axis=0), axis=1).sum()-distance) < tolerance
    for point in np.vstack((path, (path[:-1]+path[1:])/2)):
        assert line_position(line, point)[0] < tolerance
    structural = contact["status"] == "MAPPED_NAMED_CHERAN_CROSSES_BRGM_THRUST"
    angle = None
    geosite_fallback = None
    bridge = None
    if structural:
        trace = contact["structural_trace"]
        [record] = [r for r in site["source_records"] if r.get("mapped_layer") == trace["layer"] and r["result"] == "MAPPED_VECTOR"]
        typed = pin(root/record["path"], record["sha256"], inventory)
        fault, crs, semantics = archive_layer(typed, record, local)
        assert semantics == "faults"
        [provider] = [f for f in fault if f["id"] == trace["feature_id"]]
        assert provider["properties"] == trace["properties"]
        text = plain_word(" ".join(str(value) for value in provider["properties"].values()))
        assert any(term in text for term in ("chevauch", "faille inverse", "thrust"))
        branches = lines(transform_geom(crs, local.crs, provider["geometry"]))
        separation, _, direction, _ = min((line_position(branch, contact_xy) for branch in branches), key=lambda v: v[0])
        assert separation < tolerance
        direction /= np.linalg.norm(direction)
        fraction = abs(float(direction@tangent))
        angle = float(np.degrees(np.arccos(np.clip(fraction, 0., 1.))))
        np.testing.assert_allclose(angle, anchors["orientation"]["angle_to_mapped_structural_strike_deg"], rtol=0., atol=1e-8)
        strike = np.asarray(trace["local_strike_unit_en"])
        assert min(np.linalg.norm(direction-strike), np.linalg.norm(direction+strike)) < 1e-8
        def signed(point):
            delta = np.asarray(point)-contact_xy
            return float(strike[0]*delta[1]-strike[1]*delta[0])
        for row in matched["span_reports"]:
            roles = row.get("mapped_contact_role")
            if roles is None:
                continue
            profile_points = [obs["exact_projected_xy"] for obs in matched["observations"]]
            indices = row["width_bracketing_sample_indices"]
            points = [station, profile_points[row["floor_sample_index"]], *[profile_points[i] for i in indices]]
            marks = [roles["station"], roles["floor"], *roles["left_bank_brackets"], *roles["right_bank_brackets"]]
            for point, mark in zip(points, marks):
                np.testing.assert_allclose(point, mark["projected_xy"], rtol=0., atol=1e-8)
                np.testing.assert_allclose(signed(point), mark["signed_distance_to_contact_strike_m"], rtol=0., atol=1e-8)
    elif contact["status"] == "DOCUMENTED_BRIDGE_LOCUS":
        bridge = bridge_readback(root, contact, local, inventory)
        river_direction /= np.linalg.norm(river_direction)
        line_units = [np.asarray(row["unit_en"]) for row in bridge["independently_named_aboveground_bridge_line"]]
        angles = [float(np.degrees(np.arccos(np.clip(abs(u@river_direction), 0., 1.)))) for u in line_units]
        assert max(angles) > 1.
        bridge["bridge_river_planimetric_crossing_angle_deg"] = max(angles)
    elif "node" in contact:
        row, col = divmod(contact["node"], site["working_50m_shape"][1])
        west, _, _, north = site["working_bounds"]
        center = np.array([west+25.+50.*col, north-25.-50.*row])
        footprint = indexed_footprints(dem, [center])
        river_in_footprint = bool(vector_marks([river], crs, footprint)[0][0])
        geosite_in_footprint = False
        for record in site["source_records"]:
            if record.get("semantic") == "geosite_extent" and record.get("result") == "MAPPED_VECTOR":
                geosites, map_crs, _ = vector_response(pin(root/record["path"], record["sha256"], inventory), record)
                geosite_in_footprint |= bool(vector_marks(geosites, map_crs, footprint)[0][0])
        assert geosite_in_footprint
        geosite_fallback = dict(official_geosite_intersects_anchor_footprint=True,
                                selected_river_part_intersects_anchor_footprint=river_in_footprint,
                                center_en=center.tolist(),
                                snapped_line_anchor_offset_m=float(np.linalg.norm(contact_xy-center)))
    if bridge is None:
        assert all(row["mapped_outer_thrust_role_for_station"] == bool(structural and angle >= 45.)
                   for row in matched["span_reports"])
    return dict(named_river_same_retained_part=True, upstream_elevation_medians_m=med.tolist(),
                mapped_station_distance_m=distance, exact_250m_tangent_endpoints_verified=True,
                provider_thrust_intersects_named_river=structural, angle_to_mapped_thrust_strike_deg=angle,
                fallback_geosite_footprint=geosite_fallback,
                documented_bridge_locus=bridge,
                mapped_profile_role_scope="Local mapped river and thrust geometry only. Complete structural roles require separate support.")


def contact_readback(root, dem, site, matched, inventory):
    contact = site.get("mapped_crossing")
    if not contact or "center_en" not in contact:
        return dict(mapped_contact_resolved=False, upstream_placed_profile=False,
                    published_contact_status=(contact or {}).get("status"))
    if matched and matched["selection_anchors"].get("mapped_cheran_line_used"):
        return mapped_readback(root, dem, site, matched, inventory)
    if "river_feature_id" in contact and "named_river_feature_ids" not in contact:
        return dict(mapped_contact_status=contact["status"], upstream_placed_profile=False,
                    unresolved=contact.get("station_refusal", "No retained section for independent structural-role comparison"))
    position = np.asarray(contact["center_en"])
    if matched is not None:
        anchors = matched["selection_anchors"]
        path = np.asarray(anchors["reference_downstream_route_to_crossing_en"])
        assert np.array_equal(path[-1], position)
        from_contact = path[::-1]
        steps = np.linalg.norm(np.diff(from_contact, axis=0), axis=1)
        assert all(np.isclose(step, 50) or np.isclose(step, 50*np.sqrt(2.)) for step in steps)
        distance = np.r_[0., np.cumsum(steps)]
        assert distance[-2] < 741. <= distance[-1]
        xy = np.array([np.interp(741., distance, from_contact[:, dim]) for dim in range(2)])
        np.testing.assert_allclose(xy, matched["station_en"], rtol=0., atol=1e-8)
    else:
        path = position[None, :]
    grid = indexed_footprints(dem, path)
    hydro = np.zeros(len(path), dtype=bool)
    geosite = False
    mapped_thrust = False
    thrust_witness = contact.get("structural_trace")
    river_ids = {(row["layer"], str(row["id"])) for row in contact["named_river_feature_ids"]}
    for record in site["source_records"]:
        if record.get("result") != "MAPPED_VECTOR":
            continue
        name = record["mapped_layer"]
        kind = record["semantic"]
        expected_ids = {identifier for key, identifier in river_ids if key == name}
        if not expected_ids and kind != "geosite_extent" and (not thrust_witness or name != thrust_witness["layer"]):
            continue
        raw = pin(root/record["path"], record["sha256"], inventory)
        if record["format"] == "charm_archive":
            features, crs, _ = archive_layer(raw, record, grid)
        else:
            features, crs, _ = vector_response(raw, record)
        if expected_ids:
            named = []
            for i, feature in enumerate(features):
                if str(feature.get("id", i)) not in expected_ids:
                    continue
                words = " ".join(str(v) for v in feature.get("properties", {}).values())
                plain = unicodedata.normalize("NFKD", words).encode("ascii", "ignore").decode().casefold()
                assert "cheran" in plain and feature["geometry"]["type"] in ("LineString", "MultiLineString")
                named.append(feature)
            hydro |= vector_marks(named, crs, grid)[0]
        elif kind == "geosite_extent":
            geosite |= bool(vector_marks(features, crs, grid)[0][-1])
        else:
            chosen = [feature for i, feature in enumerate(features)
                      if str(feature.get("id", i)) == str(thrust_witness["feature_id"])]
            if chosen:
                mapped_thrust |= bool(vector_marks(chosen, crs, grid)[0][-1])
    assert hydro[-1] and geosite
    if matched is not None:
        assert bool(hydro.all()) == matched["selection_anchors"]["topographic_branch_consistent_with_named_cheran"]
        assert all(row["mapped_outer_thrust_role_for_station"] == bool(hydro.all()) for row in matched["span_reports"])
    return dict(
        mapped_contact_status=contact["status"], named_river_touches_contact=True, inventory_geosite_touches_contact=True,
        mapped_thrust_trace_touches_same_sample=mapped_thrust, upstream_placed_profile=matched is not None,
        matched_sample_distance_m=741. if matched is not None else None,
        route_cells_with_independent_named_hydro_overlap=int(hydro.sum()), route_cells=len(path),
        unresolved=("The mapped footprint overlap and line geometry identify local context. "
                    "They cannot establish mapped structural roles across every profile contributor."),
    )


def audit_structural(root, path, sites, inventory):
    record = read(path)
    inventory[path] = sha(path)
    ref = pin(path.parent/"STRUCTURAL_PROFILES.json", record["audited_profiles_sha256"], inventory)
    profiles = read(ref)["profiles"]
    study = dict(sites["bauges"], source_records=record["search_receipts"])
    assert record["status"] == "DOCUMENTED_BRIDGE_LOCUS" and record["no_new_reach"]
    anchor = record["structural_anchor"]
    study["mapped_crossing"] = dict(
        anchor, status="DOCUMENTED_BRIDGE_LOCUS", river_feature_id=anchor["river_line"]["id"],
        river_part_index=anchor["river_line"]["part"],
    )
    dem = pin(root/study["source"], study["sha256"], inventory)
    proofs = []
    for actual in profiles:
        assert actual["site"] == "bauges"
        elev, grid = raw_dem(dem, actual, actual["observations"])
        layers = audit_layers(root, actual, study["source_records"], grid, inventory)
        no_local_hold = np.zeros(len(OFFSETS), dtype=bool)
        spans = audit_metrics(elev, actual, layers, no_local_hold, no_local_hold)
        med = record["uphill_direction_dem_m"]
        side = 1 if med[1] > med[0] else -1
        anchors = dict(actual["selection_anchors"], upstream_direction_sign=side,
                       terrain_upstream_direction_witness_m=med, mapped_cheran_line_used=True)
        line = mapped_readback(root, dem, study, dict(actual, selection_anchors=anchors), inventory)
        for span, saved in zip(spans, actual["span_reports"]):
            local_grade = ("MAPPED_UPSTREAM_TRANSVERSE_GORGE_WITH_BILATERAL_FORMATION_SUPPORT"
                           if saved["mapped_bilateral_formation_evidence"] else "DOCUMENTED_MAPPED_REACH_ONLY")
            assert local_grade == saved["local_structural_location_grade"]
            span["documented_structural_location_grade"] = local_grade
            span["typed_fault_angle_or_bed_calibration"] = False
        proofs.append(dict(section=actual["section"], station_en=actual["station_en"], mapped_geometry=line,
                           original_dem_sample_elevations_reproduced=int(np.isfinite(elev).sum()), span_results=spans))
    clean = sum(row["dry_structural_qualified"] for profile in proofs for row in profile["span_results"])
    limited = sum(row["mapped_active_gorge_surface_qualified"] for profile in proofs for row in profile["span_results"])
    assert clean == record["qualified_clean_spans"] and limited == record["qualified_exposed_gorge_spans"]
    assert [p["selection_anchors"]["distance_along_mapped_reach_approx_m"] for p in profiles] == record["selected_distances_m"]
    return dict(
        typed_map_trace_at_landmark_not_established=True, site="bauges", source_sha256=sha(path),
        profile_results=proofs, clean_structural_spans=clean, limited_mapped_surface_spans=limited,
        grade_scope="Documented transverse frontal-gorge locus and native projected surface measurements. "
                    "This supplies neither a subsurface bed elevation nor validated dry, regional structural calibration.",
    )


def audit(root, out):
    run_scope = D/"FIXTURE_SCOPE.json"
    scope = read(run_scope) if run_scope.exists() else {}
    structural_file = None
    if scope.get("reference_file"):
        ref_path = (root/scope["reference_file"]).resolve()
        if not ref_path.is_file():
            ref_path = (D/scope["reference_file"]).resolve()
        assert sha(ref_path) == scope["reference_sha256"]
        if ref_path.name == "STRUCTURAL.json":
            structural_file, ref_path = ref_path, D/"reference_r1/out/REFERENCE.json"
        if scope.get("structural_file"):
            structural_file = (root/scope["structural_file"]).resolve()
            if not structural_file.is_file():
                structural_file = (D/scope["structural_file"]).resolve()
            assert sha(structural_file) == scope["structural_sha256"]
    else:
        available = []
        for file in D.glob("reference_r*/out/REFERENCE.json"):
            job = file.parent.parent.name
            owner = D/(job+"_owner.result.json")
            if owner.exists() and read(owner)["state"] == "WORKER_EXITED" and (file.parent/"PROFILES.json").exists():
                available.append((int(job.rsplit("_r", 1)[1]), file))
        assert available, "No successful reference worker with archived profile observations"
        ref_path = max(available)[1]
        structural = list(D.glob("reference_r*/out/STRUCTURAL.json"))
        if len(structural) == 1 and (structural[0].parent/"STRUCTURAL_PROFILES.json").exists():
            structural_file = structural[0]
    reference = read(ref_path)
    inventory = {ref_path: sha(ref_path)}
    observations = pin(ref_path.parent/"PROFILES.json", reference["profiles_sha256"], inventory)
    profiles = read(observations)["profiles"]
    for path, digest in reference["provenance"].items():
        pin(root/EVIDENCE/path, digest, inventory)
    for receipt in reference["new_acquisitions"]:
        manifest = read(pin(root/receipt["path"], receipt["sha256"], inventory))
        assert manifest["site"] == "bauges" and manifest["decision"] == "D-64"
        for row in manifest["responses"]:
            if row.get("path"):
                body = pin(root/row["path"], row["sha256"], inventory)
                assert body.stat().st_size == row["bytes"]
    reports, clean, limited, numeric = [], 0, 0, 0
    for site in reference["sites"]:
        region = site["id"]
        dem = pin(root/site["source"], site["sha256"], inventory)
        group = [profile for profile in profiles if profile["site"] == region]
        assert len(group) == site["kept_profiles"]
        kept = []
        for profile in group:
            elev, grid = raw_dem(dem, profile, profile["observations"])
            layers = audit_layers(root, profile, site["source_records"], grid, inventory)
            water_local, held = expand_local(root, profile, grid, inventory)
            metric = audit_metrics(elev, profile, layers, water_local, held)
            tangent = tangent_readback(dem, profile, site)
            kept.append(dict(section=profile["section"], station_en=profile["station_en"], span_results=metric,
                             original_dem_sample_elevations_reproduced=int(np.isfinite(elev).sum()),
                             raw_recomputed_layers=len(layers), tangent=tangent))
            numeric += sum(row["status"] == "measured" for row in metric)
        clean_site = sum(row["dry_structural_qualified"] for p in kept for row in p["span_results"])
        limited_site = sum(row["mapped_active_gorge_surface_qualified"] for p in kept for row in p["span_results"])
        assert clean_site == site["clean_structural_matches"] and limited_site == site["limited_visible_matches"]
        clean += clean_site
        limited += limited_site
        placed = [p for p in group if p["section"] in ("PRESPECIFIED_LP_DISTANCE_UPSTREAM", "NEAREST_EVIDENCE_ELIGIBLE_ALTERNATIVE")]
        structure = ({p["section"]: contact_readback(root, dem, site, p, inventory) for p in placed}
                     if placed else contact_readback(root, dem, site, None, inventory))
        limits = [
            {k: r.get(k) for k in ("key", "status", "result", "reason", "failure")}
            for r in site["source_records"]
            if r.get("status") != "RETAINED" or r.get("result") == "HELD_SOURCE"
        ]
        reports.append(dict(site=region, retained_profile_checks=kept, mapped_contact=structure,
                            acquired_source_status_counts=dict(Counter(r.get("result", r.get("status", "unknown"))
                                                                        for r in site["source_records"])),
                            clean_structural_spans=clean_site, limited_visible_spans=limited_site,
                            unresolved_source_records=limits))
    assert clean == reference["qualified_clean_structural_spans"]
    assert limited == reference["qualified_limited_visible_spans"]
    structural = (audit_structural(root, structural_file, {site["id"]:site for site in reference["sites"]}, inventory)
                  if structural_file else None)
    write(out/"SOURCE_CHECK.json", dict(
        schema="tv21-independent-dem-profile-overlay-audit-v1",
        passed=True, retained_profiles=len(profiles), numeric_measured_spans=numeric,
        clean_structural_reference_spans=clean, locally_mapped_active_gorge_surface_spans=limited,
        sites=reports, separate_documented_bridge_reach=structural,
        source_sha256={p.relative_to(root).as_posix(): h for p,h in inventory.items()},
        support_scope=("Independent offline readback of up to eight retained representatives per site, "
                       "plus the preselected Chéran match when present. It does not rerun the larger search census."),
        qualification_limit=("Mapped water records identify visible DEM surface and cannot establish bed incision. "
                             "Missing lines and incomplete query, image or structural mapping are unresolved evidence."),
        source_admission=False, registered_terrain_target=False, terrain_acceptance=False, attempt_27_held=True,
    ))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for key in ("root", "work", "out"):
        p.add_argument("--"+key, type=Path, required=True)
    a = p.parse_args()
    a.out.mkdir(exist_ok=True)
    try:
        # The retained D-63 decoder imports its neighboring acquire module by
        # name. Prefer that directory over this round's unrelated worker.
        sys.path.insert(0, str(D.parent/"sq21"))
        from references import LOCAL, shape_records, vector_response

        audit(a.root.resolve(), a.out)
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise
