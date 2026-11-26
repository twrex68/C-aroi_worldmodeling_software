"""Output checks for current LP registry rows on a saved, registered terrain tile."""
from dataclasses import dataclass, field
import math

import numpy as np
from cearoi_metric_v1 import ew_km_per_deg
from cearoi_s12_sheet_geom_v3 import sheet_geom

from .obligations.registry_lib import SHAPE


def untested(reason):
    return {"status": "untested", "reason": reason}


def combined(results):
    statuses = [r["status"] for r in results]
    if "fail" in statuses:
        return "fail"
    if not statuses or "untested" in statuses:
        return "untested"
    return "pass"


@dataclass(frozen=True)
class RangeSection:
    """A preselected west/east profile with identified toes and crest in tile indices."""
    row: int
    west_col: int
    crest_col: int
    east_col: int


@dataclass(frozen=True)
class FrontContact:
    """Location of an applied front, established by its producer and artifact identities."""
    owner: np.ndarray
    mountain: int
    plain: int
    toe_col: int
    edited_cells: int


@dataclass(frozen=True)
class WaterBody:
    mask: np.ndarray
    complete_body: bool


@dataclass
class TileEvidence:
    """Aligned fields. Missing controls or unsupported sections remain untested."""
    height_m: np.ndarray
    frame: dict
    sections: dict = field(default_factory=dict)          # range ID -> list of RangeSection
    contacts: dict = field(default_factory=dict)          # range ID -> FrontContact
    water_surface_m: np.ndarray | None = None             # water stage, independent of bed
    water_bodies: dict = field(default_factory=dict)      # body ID -> WaterBody


def _frame_problem(tile):
    shape = np.shape(tile.height_m)
    f = tile.frame
    if not isinstance(f, dict):
        return "A geographic tile frame is required"
    if len(shape) != 2 or min(shape) < 1 or shape != (f.get("H"), f.get("W")):
        return "Terrain shape and frame disagree"
    values = [f.get(k) for k in ("lat_n", "lon_w", "dlat_deg", "dlon_deg")]
    if not all(isinstance(v, (float, int, np.floating, np.integer)) and not isinstance(v, bool) for v in values):
        return "Frame must locate the north and west edges and give angular spacing"
    lat, lon, dy, dx = values
    if not all(map(math.isfinite, (lat, lon, dy, dx))) or dy <= 0 or dx <= 0:
        return "A north-up frame with finite positive angular spacing is required"
    if not -90 <= lat - shape[0] * dy < lat <= 90 or shape[1] * dx >= 180:
        return "Frame latitude or longitude span is unsupported"
    return None


def cross_range_profile(tile, section, bearing):
    """Mean crest-to-toe grades on the registered geographic parallel."""
    problem = _frame_problem(tile)
    if problem:
        return untested(problem)
    if bearing not in (90, 270):
        return untested("These sections resolve east and west fronts only")
    row = section.row
    west, crest, east = section.west_col, section.crest_col, section.east_col
    if not all(type(i) is int for i in (row, west, crest, east)):
        return untested("Section indices must be integer tile coordinates")
    if not (0 <= row < tile.frame["H"] and 0 <= west < crest < east < tile.frame["W"]):
        return untested("The section must include the designated crest and both range toes")
    heights = np.ma.asarray(tile.height_m)[row, west:east + 1]
    if np.ma.getmaskarray(heights).any() or not np.isfinite(heights).all():
        return untested("There is a gap in the crest-to-toe profile")
    heights = np.asarray(heights, dtype=float)
    top = float(heights[crest - west])
    if top < float(heights.max()):
        return untested("The designated crest is below another sample on the section")
    lat = tile.frame["lat_n"] - (row + 0.5) * tile.frame["dlat_deg"]
    spacing = float(1000 * ew_km_per_deg(lat) * tile.frame["dlon_deg"])
    west_run, east_run = (crest - west) * spacing, (east - crest) * spacing
    west_grade = (top - float(heights[0])) / west_run
    east_grade = (top - float(heights[-1])) / east_run
    observed = None if west_grade == east_grade else (270 if west_grade > east_grade else 90)
    return dict(status="pass" if observed == bearing else "fail", row=row, crest_col=crest,
                west_col=west, east_col=east, west_run_m=west_run, east_run_m=east_run,
                west_grade=west_grade, east_grade=east_grade, observed_bearing_deg=observed)


def front_placement(tile, contact, bearing):
    problem = _frame_problem(tile)
    if problem:
        return untested(problem)
    if bearing not in (90, 270):
        return untested("Column contacts resolve east and west fronts only")
    owner, col = np.asarray(contact.owner), contact.toe_col
    if (owner.shape != tile.height_m.shape or contact.mountain == contact.plain
            or type(col) is not int or not 0 <= col < owner.shape[1]
            or type(contact.edited_cells) is not int or not 0 < contact.edited_cells <= np.count_nonzero(owner == contact.mountain)):
        return untested("Missing or inconsistent front footprint, edits or owner identities")
    if not np.all(owner[:, col] == contact.mountain):
        return untested("The toe column does not belong entirely to the mountain")
    outward = []
    for offset, direction in ((-1, 270), (1, 90)):
        neighbor, inward = col + offset, col - offset
        if (0 <= neighbor < owner.shape[1] and 0 <= inward < owner.shape[1]
                and np.all(owner[:, neighbor] == contact.plain)
                and np.all(owner[:, inward] == contact.mountain)):
            outward.append(direction)
    if len(outward) != 1:
        return untested("The toe needs a unique adjacent plain and an inward mountain column")
    return dict(status="pass" if outward[0] == bearing else "fail", observed_bearing_deg=outward[0],
                toe_col=col, edited_cells=contact.edited_cells)


def range_front(tile, range_id, bearing, *, native_labels=None, registration=None, label=None):
    profiles = []
    for section in tile.sections.get(range_id, ()):
        profile = cross_range_profile(tile, section, bearing)
        if profile["status"] != "untested" and native_labels is not None:
            f = tile.frame
            lat = f["lat_n"] - (section.row + 0.5) * f["dlat_deg"]
            cols = np.arange(section.west_col, section.east_col + 1)
            longs = f["lon_w"] + (cols + 0.5) * f["dlon_deg"]
            ys, xs = registration.inverse(lat, longs)
            native_y = np.floor(ys + 0.5).astype(int)
            native_x = np.floor(xs + 0.5).astype(int)
            if not np.all(native_labels[native_y, native_x] == label):
                profile = untested("The registered section leaves the subject range")
        profiles.append(profile)
    physical = (dict(status=combined(profiles), profiles=profiles) if profiles else
                untested("No registered west/east sections covering the crest and both range toes"))
    result = dict(range_id=range_id, expected_bearing_deg=bearing, physical_asymmetry=physical)
    checks = [physical]
    if range_id in tile.contacts:
        result["front_placement"] = front_placement(tile, tile.contacts[range_id], bearing)
        checks.append(result["front_placement"])
    result["status"] = combined(checks)
    return result


def water_level(tile, binding):
    """Compare a complete water-stage field, in metres, for the identified body."""
    problem = _frame_problem(tile)
    if problem:
        return untested(problem)
    body = tile.water_bodies.get(binding["body_id"])
    if body is None or body.complete_body is not True:
        return untested("The tile lacks verified complete coverage of this water body")
    mask = body.mask
    stage = tile.water_surface_m
    if (stage is None or mask is None or np.shape(stage) != tile.height_m.shape
            or np.shape(mask) != tile.height_m.shape or np.asarray(mask).dtype != bool
            or np.ma.getmaskarray(mask).any() or not np.any(mask)):
        return untested("A complete body mask and a co-registered water-stage field are required")
    values = np.ma.asarray(stage)[mask]
    if np.ma.getmaskarray(values).any() or not np.isfinite(values).all():
        return untested("Some body cells have no water stage")
    target = binding.get("level_m")
    if type(target) not in (int, float) or not math.isfinite(target):
        return untested("The registry binding needs a finite ruled level in metres")
    low, high = float(values.min()), float(values.max())
    allowance = abs(target) * 0.03
    passed = low == high and target - allowance <= low <= target + allowance
    return dict(status="pass" if passed else "fail", body_id=binding["body_id"], expected_m=target,
                allowance_m=allowance, min_m=low, max_m=high, cells=int(values.size))


def _registered_water(tile, binding, registry, locator, bbox, registration):
    result = water_level(tile, binding)
    if result["status"] == "untested":
        return result
    y0, x0, y1, x1 = bbox
    native = registry.locator_mask(locator)
    within = native[y0:y1, x0:x1]
    if np.count_nonzero(within) != np.count_nonzero(native):
        return untested("The native body extends outside the saved tile")
    f = tile.frame
    if f["H"] < within.shape[0] or f["W"] < within.shape[1]:
        return untested("The stage grid cannot resolve every native body cell")
    mask = tile.water_bodies[binding["body_id"]].mask
    longitude = f["lon_w"] + (np.arange(f["W"]) + 0.5) * f["dlon_deg"]
    for start in range(0, f["H"], 128):
        stop = min(start + 128, f["H"])
        latitude = f["lat_n"] - (np.arange(start, stop)[:, None] + 0.5) * f["dlat_deg"]
        ys, xs = registration.inverse(latitude, longitude)
        expected = native[np.floor(ys + 0.5).astype(int), np.floor(xs + 0.5).astype(int)]
        if not np.array_equal(mask[start:stop], expected):
            return untested("The supplied body mask differs from its registered native footprint")
    return result


def verify_tile(registry, sheet, bbox, tile, *, registration=None):
    """Evaluate current rows on an LP tile after checking its registered native footprint."""
    if sheet != "lp":
        raise ValueError("Only the LP registry has supported spatial coverage")
    h, w = SHAPE
    if (len(bbox) != 4 or any(type(i) is not int for i in bbox)
            or not (0 <= bbox[0] < bbox[2] <= h and 0 <= bbox[1] < bbox[3] <= w)):
        raise ValueError("Invalid LP native bounding box")
    problem = _frame_problem(tile)
    if problem:
        raise ValueError(problem)
    registration = registration if registration is not None else sheet_geom(sheet, h, w)
    f = tile.frame
    north, west = f["lat_n"], f["lon_w"]
    south = north - f["H"] * f["dlat_deg"]
    east = west + f["W"] * f["dlon_deg"]
    ys, xs = registration.inverse([north, north, south, south], [west, east, west, east])
    # Native centres have integer coordinates. Round away only transform roundoff at a cell face.
    edges = np.array([min(ys), min(xs), max(ys), max(xs)]) + 0.5
    edges = np.where(np.isclose(edges, np.round(edges), rtol=0., atol=1e-7), np.round(edges), edges)
    footprint = [math.floor(edges[0]), math.floor(edges[1]), math.ceil(edges[2]), math.ceil(edges[3])]
    if footprint != list(bbox):
        raise ValueError("Saved geographic frame disagrees with its declared native footprint")
    overlap = registry.check({"bbox": list(bbox)})
    rows = {r["obligation_id"]: r for r in registry.rows}
    y, x, end_y, end_x = bbox
    results = []
    for hit in overlap["hits"]:
        row = rows[hit["obligation_id"]]
        binding = row.get("ruling_test") or {}
        kind = binding.get("kind")
        if kind == "range_front":
            loc = row.get("locator") or {}
            section_results = []
            if loc.get("type") == "npz_label" and loc.get("key") == "range_id":
                labels = registry.load(loc["path"])[loc["key"]]
                for label in sorted(set(loc["values"]) & set(np.unique(labels[y:end_y, x:end_x]))):
                    name = f"LP-R{int(label):02d}"
                    bearing = binding.get("front_bearing_deg", {}).get(name)
                    section_results.append(range_front(tile, name, bearing, native_labels=labels,
                                                       registration=registration, label=label))
            result = (dict(status=combined(section_results), ranges=section_results) if section_results
                      else untested("No bound range label in the footprint"))
        elif kind == "water_level" and isinstance(binding.get("body_id"), str):
            result = _registered_water(tile, binding, registry, row["locator"], bbox, registration)
        else:
            result = untested(binding.get("reason") or "No supported ruling test is bound to this row")
        results.append(dict(obligation_id=row["obligation_id"], kind=kind, **result))
    for identity in overlap["untested_ids"]:
        results.append(dict(obligation_id=identity, kind=None, **untested("Current LP row has no locator")))
    # A schematic arrow locates its endpoints. Its eventual valley can also cross this tile.
    unresolved = overlap.get("unresolved_route_corridors", [])
    listed = {result["obligation_id"] for result in results}
    for identity in unresolved:
        if identity not in listed:
            results.append(dict(obligation_id=identity, kind=None,
                                **untested("The route corridor is unresolved; intersection is unknown")))
    status = combined(results)
    return dict(schema="terrain-ruling-checks-v1", sheet=sheet, native_bbox=list(bbox),
                status=status, passed=status == "pass", unresolved_route_corridors=unresolved, results=results)
