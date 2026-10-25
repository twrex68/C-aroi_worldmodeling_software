#!/usr/bin/env python3
"""Read-only physical morphology measurements on the parent H7 saved-file report.

REUSE CHECK (25 October 2026): code inventory, registry, H7 v1, v50 lone_checks,
lib_moat_v1 and the 24 October source-control register were reviewed. This is
the next H7 assessor version: v1 still validates source identity, all lones,
depth screen and evidence; v50 still supplies the fill and footprint masks;
lib_moat_v2 supplies the unchanged H13 radial/octant calculation. No new
terrain or depression solver is introduced. Measurements are diagnostic, not
a physical H7 pass, and use the sheet's local per-axis cell length.
"""
import argparse
import hashlib
import json
import time
from pathlib import Path

import numpy as np
from scipy import ndimage

import c1_s13_lone_h7_v1 as PARENT
import cearoi_sheet_geom_v2 as SHEET
import l3_mountain_lem_v50 as LEM
import lib_moat_v2 as MOAT
from s13_complete_v1 import _atomic_write_json, sha256_file

PARENT_SHA256 = "a5b58765cbe0d57313f37882b3c50ad7ea78616cc13e9dddf6917a0aff7ce530"
PARENT_V2_SHA256 = "ad816fb1b53f3d5daa66448765211ce84495dacb8d00b92f0f4302bb25ef1c67"
PARENT_V3_SHA256 = "8fc842c4f18102e4dc5338fee62ce1b38fb64e1d15627a7efabbb7b0cd06156f"
SCHEMA = "cearoi_h7_saved_shape_v4"


def _local_geometry(slug, y, x, override):
    if override is not None:
        dy, dx = (float(v) for v in override)
        source = "explicit_override"
    else:
        g = SHEET.sheet_geom(slug)
        if hasattr(g, "nt"):
            lat, _ = g.latlon(y, x)
            dy, dx = (float(v) for v in g.nt.step_km(float(lat)))
            source = "native_transform_at_summit_latitude"
        else:
            dy, dx = (float(v) for v in g.pa.step_km(y, x))
            source = "polar_transform_at_summit"
    if not np.isfinite([dy, dx]).all() or min(dy, dx) <= 0:
        raise ValueError("invalid physical cell geometry")
    return dy, dx, source


def _depressions(z, cls, dom, lab, component, sll, origin, cell_area_km2):
    s2, footprint, _ = LEM.lone_ring(lab, component, sll, cls, 2)
    ring2 = ndimage.binary_dilation(footprint, LEM.S8_, 2) & ~footprint
    region = ndimage.binary_dilation(footprint, LEM.S8_, 2)
    zz = np.asarray(z[s2], np.float64)
    dep = LEM._fill_from_edge(zz, region) - zz
    active = np.asarray(dom[s2], bool)
    result = {}
    for name, mask in (("footprint", footprint & active), ("two_cell_ring", ring2 & active)):
        wet = mask & (dep > 0.0)
        cc, n = ndimage.label(wet, LEM.S8_)
        if wet.any():
            yy, xx = np.unravel_index(np.argmax(np.where(wet, dep, -np.inf)), dep.shape)
            deepest = [int(origin[0] + s2[0].start + yy), int(origin[1] + s2[1].start + xx)]
            deepest_depth = float(dep[yy, xx])
            largest = int(np.bincount(cc[wet]).max())
        else:
            deepest, deepest_depth, largest = None, 0.0, 0
        result[name] = {"closed_cells": int(wet.sum()), "connected_patches": int(n),
                        "largest_patch_cells": largest,
                        "estimated_closed_area_km2": round(float(wet.sum()) * cell_area_km2, 3),
                        "max_depth_m": round(deepest_depth, 3), "deepest_global_yx": deepest}
    result["method"] = "v50 edge-fill positive depth on active Stage D domain; patch count is 8-connected"
    return result


def _exterior_profile(z, cls, lab, component, sll, dy, dx, origin):
    # The H13 collar is a physical 20 km from the component edge. A bounded
    # saved window may have enough cells for a plausible partial profile while
    # omitting another direction entirely; do not return that as measured.
    collar_km = 20.0
    clearance = {"top": float(sll[0].start * dy),
                 "bottom": float((z.shape[0] - sll[0].stop) * dy),
                 "left": float(sll[1].start * dx),
                 "right": float((z.shape[1] - sll[1].stop) * dx)}
    support = {"required_collar_km": collar_km,
               "edge_clearance_km": {k: round(v, 3) for k, v in clearance.items()},
               "minimum_edge_clearance_km": round(min(clearance.values()), 3)}
    if min(clearance.values()) < collar_km:
        return {"status": "window_clipped", "h13_proposed_limits": True,
                "support": support}
    reading = MOAT.ring_metrics_for_component(z, cls, lab, component, dy, dx,
                                               component_slice=sll)
    if not reading.get("ok"):
        return {"status": "insufficient_land_annulus", "h13_proposed_limits": True,
                "support": support}
    octants = {}
    for name, item in reading["octant_profile"].items():
        if item is None:
            octants[name] = None
        else:
            octants[name] = {"near_p05_m": round(item["near_p05_m"], 2),
                             "far_p50_m": round(item["far_p50_m"], 2),
                             "recovery_m": round(float(item["moat"].get("recovery_m", 0.0)), 2),
                             "recovers_30m": bool(item["moat"]["is_moat"]),
                             "near_cells": item["near_px"], "far_cells": item["far_px"]}
    loc = reading.get("ring_min_abs_yx")
    return {"status": "measured", "h13_proposed_limits": True,
            "support": support, "collar_km": 20.0, "annulus_km": [10.0, 20.0],
            "depth_below_upland_m": round(reading["depth_below_upland_m"], 2),
            "ring_min_global_yx": [int(origin[0] + loc[0]), int(origin[1] + loc[1])] if loc else None,
            "azimuthal_mean_recovers_30m": bool(reading["moat_azimuthal_mean"]["is_moat"]),
            "any_octant_recovers_30m": bool(reading["any_octant_true_moat"]),
            "octants": octants}


def assess(slug, stage_report, class_source, class_key, domain_path, heights_path,
           evidence_path=None, selected=None, cell_km=None):
    if hashlib.sha256(Path(PARENT.__file__).read_bytes()).hexdigest() != PARENT_SHA256:
        raise ValueError("H7 v1 parent changed; requalify v3")
    if hashlib.sha256(Path(__file__).with_name("c1_s13_lone_h7_v2.py").read_bytes()).hexdigest() != PARENT_V2_SHA256:
        raise ValueError("H7 v2 parent changed; requalify v4")
    if hashlib.sha256(Path(__file__).with_name("c1_s13_lone_h7_v3.py").read_bytes()).hexdigest() != PARENT_V3_SHA256:
        raise ValueError("H7 v3 parent changed; requalify v4")
    base = PARENT.assess(slug, stage_report, class_source, class_key, domain_path,
                         heights_path, evidence_path)
    rows = base["lones"]
    ids = {r["lone"] for r in rows}
    chosen = ids if selected is None else set(selected)
    if not chosen.issubset(ids):
        raise ValueError("selected lone ID not in saved component population")
    z = np.load(heights_path, mmap_mode="r")
    dom = np.load(domain_path, mmap_mode="r")
    cls = PARENT._class_array(class_source, class_key, base["window"])
    lab, n = ndimage.label(cls == 5, LEM.S8_)
    if n != len(rows):
        raise ValueError("component population changed after parent validation")
    objects = ndimage.find_objects(lab)
    origin = base["window"][:2]
    timings = []
    clipped_ids = set()
    for row in rows:
        cid = row["lone"]
        sll = objects[cid - 1]
        touches = [edge for edge, yes in (
            ("top", sll[0].start == 0), ("bottom", sll[0].stop == z.shape[0]),
            ("left", sll[1].start == 0), ("right", sll[1].stop == z.shape[1])) if yes]
        row["footprint_support"] = {
            "status": "window_clipped" if touches else "contained_in_saved_window",
            "touches_window_edges": touches,
            "local_footprint_cells": int(row["px"]),
            "full_component_shape_status": "not_measured" if touches else "bounded_by_saved_class"}
        if touches and row["px"] >= LEM.LONE_SMALL_PX:
            clipped_ids.add(cid)
        if cid not in chosen:
            row["morphology_status"] = "not_measured"
            continue
        started = time.perf_counter()
        sy, sx = row["global_summit_yx"]
        dy, dx, source = _local_geometry(slug, sy, sx, cell_km)
        area = dy * dx
        row["physical_geometry"] = {"dy_km": round(dy, 6), "dx_km": round(dx, 6),
                                     "local_cell_area_km2": round(area, 6), "source": source,
                                     "approximation": "constant summit-latitude axes over this component"}
        row["closed_depressions"] = _depressions(z, cls, dom, lab, cid, sll, origin, area)
        row["exterior_profile"] = _exterior_profile(z, cls, lab, cid, sll, dy, dx, origin)
        row["morphology_status"] = "measured_window_partial" if touches else "measured_not_classified"
        timings.append(time.perf_counter() - started)
    base["schema"] = SCHEMA
    base["parent_schema"] = PARENT.SCHEMA
    base["parent_shape_status"] = base["shape_status"]
    if clipped_ids:
        base["shape_status"] = "hold"
    base["h7_acceptance_status"] = "not_assessed"
    base["scope"] = "v1 local identity/depth screen plus physical diagnostics; edge-touching footprints held; no automatic natural/artificial label"
    base["morphology_coverage"] = {"measured": len(chosen), "total": len(rows),
                                   "footprints_window_clipped": len(clipped_ids),
                                   "exterior_window_clipped": sum(
                                       r.get("exterior_profile", {}).get("status") == "window_clipped" for r in rows),
                                   "selected_lones": sorted(chosen),
                                   "per_site_seconds": [round(v, 3) for v in timings]}
    base["helper_sha256"] = sha256_file(Path(MOAT.__file__))
    return base


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--stage-report", type=Path, required=True)
    ap.add_argument("--class-source", type=Path, required=True)
    ap.add_argument("--class-key", default="cls")
    ap.add_argument("--domain", type=Path, required=True)
    ap.add_argument("--heights", type=Path, required=True)
    ap.add_argument("--evidence", type=Path)
    ap.add_argument("--lones", type=int, nargs="*")
    ap.add_argument("--cell-km", type=float, nargs=2, metavar=("DY", "DX"),
                    help="explicit physical axes for a synthetic or external grid")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    if a.out.exists():
        raise SystemExit(f"REFUSED: output exists: {a.out}")
    result = assess(a.slug, a.stage_report, a.class_source, a.class_key,
                    a.domain, a.heights, a.evidence, a.lones, a.cell_km)
    _atomic_write_json(a.out / "report.json", result)
    print(json.dumps({"shape_status": result["shape_status"],
                      "morphology_coverage": result["morphology_coverage"],
                      "report": str(a.out / "report.json")}, sort_keys=True))


if __name__ == "__main__":
    main()
