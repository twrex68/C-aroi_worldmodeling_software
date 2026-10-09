"""builder_RET STEP 3 driver -- builds the 5 control jsons (ET, KE, AU-F1, AU-F2, AU-F3) from the extracted/merged
native-space strokes: tiering (trunk/tributary), orange-to-nearest-trunk attachment (>15 km flagged, not forced),
and the R131 elaboration (organic bends on every authored feature; generated_secondary tributaries filling empty
trunk reaches >40 km). See control_lib.py for every [PROPOSED] method/constant.
"""
import json
import sys
from pathlib import Path

import numpy as np

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))
import control_lib as CL

EXTRACT = RET / "extractions"
MERGED = RET / "merged"
OUT = RET / "controls"
OUT.mkdir(exist_ok=True)


def project_point_to_polyline(point, poly):
    """Nearest point on a polyline to `point`; returns (distance, frac_along_arclength, nearest_xy)."""
    poly = np.asarray(poly, dtype=np.float64)
    best_d, best_frac, best_pt = np.inf, 0.0, poly[0]
    seg_lens = np.hypot(np.diff(poly[:, 0]), np.diff(poly[:, 1]))
    cum = np.concatenate([[0.0], np.cumsum(seg_lens)])
    total = cum[-1] if cum[-1] > 0 else 1.0
    for i in range(len(poly) - 1):
        a, b = poly[i], poly[i + 1]
        ab = b - a
        denom = float(ab @ ab)
        t = 0.0 if denom < 1e-12 else min(max(float((point - a) @ ab) / denom, 0.0), 1.0)
        proj = a + t * ab
        d = float(np.hypot(*(point - proj)))
        if d < best_d:
            best_d = d
            best_frac = (cum[i] + t * seg_lens[i]) / total if len(seg_lens) else 0.0
            best_pt = proj
    return best_d, best_frac, best_pt


def build_trunk(district, sheet, idx, raw_poly, size_px, median_size, z, step_km, source_note):
    poly = CL.smooth_resample(np.asarray(raw_poly))
    poly = CL.orient_trunk_seaward_first(poly, z)
    seed = CL.seed_from_id(district, "trunk", idx)
    bent = CL.organic_bend(poly, z, step_km, seed)
    prominence = float(size_px) / max(median_size, 1.0)
    stations = CL.stations_for("trunk_valley", prominence)
    floor_depth, r_p20 = CL.compute_floor_depth(bent, z, step_km)
    fid = f"{district}_trunk_{idx}"
    feat = dict(id=fid, kind="trunk_valley", process="fjord_glacial", tier="authored_stroke",
                provenance=f"{source_note}; [PROPOSED] smoothed+resampled, oriented seaward-first; "
                           f"[PROPOSED R131] organic terrain-guided bend within +-{CL.BEND_MAX_KM} km (seed {seed}).",
                centreline_native=CL.poly_to_native_dicts(bent),
                stations=stations,
                floor_depth_m_below_local_upland=floor_depth,
                floor_depth_note=f"[PROPOSED] 0.6x p20 local-10km relief ({r_p20:.1f} m) along the feature, floored at 60 m.")
    return feat, bent


def build_tributary(district, idx_tag, raw_poly, size_px, median_size, z, step_km, joins_id, trunk_poly_or_pt,
                     order, tier, source_note, unattached=False, seed_extra=""):
    poly = CL.smooth_resample(np.asarray(raw_poly))
    attach_pt = trunk_poly_or_pt if (trunk_poly_or_pt is not None and np.ndim(trunk_poly_or_pt) == 1) else None
    if attach_pt is None and trunk_poly_or_pt is not None:
        # nearest point ON the trunk polyline to poly's closer endpoint
        d0, _, p0 = project_point_to_polyline(poly[0], trunk_poly_or_pt)
        d1, _, p1 = project_point_to_polyline(poly[-1], trunk_poly_or_pt)
        attach_pt = p0 if d0 <= d1 else p1
    if attach_pt is not None:
        poly = CL.orient_tributary_junction_last(poly, attach_pt)
    seed = CL.seed_from_id(district, "trib", idx_tag, seed_extra)
    bent = CL.organic_bend(poly, z, step_km, seed)
    prominence = float(size_px) / max(median_size, 1.0)
    stations = CL.stations_for("tributary_valley", prominence)
    floor_depth, r_p20 = CL.compute_floor_depth(bent, z, step_km)
    fid = f"{district}_trib_{idx_tag}"
    feat = dict(id=fid, kind="tributary_valley", process="fjord_glacial", tier=tier, order=order,
                joins=joins_id, unattached_for_review=bool(unattached),
                provenance=f"{source_note}; [PROPOSED] smoothed+resampled, oriented junction-last; "
                           f"[PROPOSED R131] organic terrain-guided bend within +-{CL.BEND_MAX_KM} km (seed {seed}).",
                centreline_native=CL.poly_to_native_dicts(bent),
                stations=stations,
                floor_depth_m_below_local_upland=floor_depth,
                floor_depth_note=f"[PROPOSED] 0.6x p20 local-10km relief ({r_p20:.1f} m) along the feature, floored at 60 m.")
    return feat, bent


def build_generated_secondary(district, trunk_id, trunk_poly, gap_idx, frac_mid, z, step_km, size_median):
    H, W = z.shape
    n = len(trunk_poly)
    i = CL.to_idx(frac_mid * (n - 1), n - 2)
    i = max(i, 1)
    base = trunk_poly[i]
    tan = trunk_poly[min(i + 1, n - 1)] - trunk_poly[max(i - 1, 0)]
    norm = np.hypot(*tan)
    perp = np.array([-tan[1], tan[0]]) / (norm + 1e-9)
    def zat(y, x):
        iy = CL.to_idx(y, H - 1); ix = CL.to_idx(x, W - 1)
        return float(z[iy, ix])
    probe = 2.0 / step_km
    p_plus = base + perp * probe
    p_minus = base - perp * probe
    direction = perp if zat(*p_plus) >= zat(*p_minus) else -perp  # [PROPOSED] extend toward higher/upland ground
    seed = CL.seed_from_id(district, "gen_sec", trunk_id, gap_idx)
    rng = np.random.default_rng(seed)
    length_km = min(max(float(rng.uniform(12.0, 28.0)), 10.0), 30.0)  # [PROPOSED] short generated spur
    length_cells = length_km / step_km
    n_pts = 8
    raw = np.stack([base + direction * length_cells * (t / (n_pts - 1)) for t in range(n_pts)], axis=0)
    # head (far end) = index0, junction (near trunk) = index -1: raw already starts at the trunk and extends away,
    # so reverse it for the tributary head-first/junction-last convention.
    raw = raw[::-1].copy()
    bent = CL.organic_bend(raw, z, step_km, seed + 1, max_km=CL.BEND_MAX_KM * 0.5, endpoints_fixed=True)
    stations = CL.stations_for("tributary_valley", 0.8)
    floor_depth, r_p20 = CL.compute_floor_depth(bent, z, step_km)
    fid = f"{district}_gensec_{trunk_id}_{gap_idx}"
    feat = dict(id=fid, kind="tributary_valley", process="fjord_glacial", tier="generated_secondary", order="secondary",
                joins=trunk_id, unattached_for_review=False,
                provenance=f"[PROPOSED R131] generated: fills an empty trunk reach (no drawn branch within "
                           f"{CL.EMPTY_REACH_KM} km) at frac={frac_mid:.2f} of {trunk_id}; length {length_km:.1f} km, "
                           f"extended toward the higher-ground side (seed {seed}); deterministic, not authored.",
                centreline_native=CL.poly_to_native_dicts(bent),
                stations=stations,
                floor_depth_m_below_local_upland=floor_depth,
                floor_depth_note=f"[PROPOSED] 0.6x p20 local-10km relief ({r_p20:.1f} m) along the feature, floored at 60 m.")
    return feat


def _ckpt_path(district):
    return OUT / f"_checkpoint_{district}.json"


def _save_ckpt(district, phase, features, trunk_polys, unattached_log, next_orange_idx):
    ck = dict(phase=phase, features=features,
              trunk_polys={k: v.tolist() for k, v in trunk_polys.items()},
              unattached_log=unattached_log, next_orange_idx=next_orange_idx)
    tmp = _ckpt_path(district).with_suffix(".json.tmp")
    tmp.write_text(json.dumps(ck), encoding="utf-8")
    tmp.replace(_ckpt_path(district))


def _load_ckpt(district):
    p = _ckpt_path(district)
    if not p.exists():
        return None
    ck = json.loads(p.read_text(encoding="utf-8"))
    ck["trunk_polys"] = {k: np.array(v) for k, v in ck["trunk_polys"].items()}
    return ck


def process_district(district, sheet, baseline_gen, window, red_components, orange_components, name,
                      resumable=False, ckpt_every=100):
    z = CL.load_baseline(sheet, baseline_gen)
    dy, dx, step_km = CL.mean_step_km(sheet)
    import time as _time

    ck = _load_ckpt(district) if resumable else None
    if ck is not None:
        features = ck["features"]; trunk_polys = ck["trunk_polys"]; unattached_log = ck["unattached_log"]
        start_orange_idx = ck["next_orange_idx"]
        print(f"  [{district}] RESUMED from checkpoint: {len(features)} features so far, "
              f"orange resuming at {start_orange_idx}", flush=True)
    else:
        features = []
        trunk_polys = {}  # trunk_id -> bent native polyline (np array)
        unattached_log = []
        start_orange_idx = 0

    red_sizes = [c["size_px"] for c in red_components] or [1]
    median_red = float(np.median(red_sizes))

    # 1. trunks (+ their own red branches, as authored tributaries) -- skipped entirely on resume
    if ck is None:
        _t0 = _time.time()
        for i, c in enumerate(red_components, start=1):
            if i % 25 == 0:
                print(f"  [{district}] trunk {i}/{len(red_components)} elapsed={_time.time()-_t0:.1f}s", flush=True)
            note = f"author stroke (red component {c.get('source_component_id', c['component_id'])}" + \
                   (f", plate {c['source_plate']}" if "source_plate" in c else f", plate {district}") + f"; {c['size_px']} px)"
            trunk_feat, trunk_bent = build_trunk(district, sheet, i, c["main_poly_native"], c["size_px"], median_red, z, step_km, note)
            features.append(trunk_feat)
            trunk_polys[trunk_feat["id"]] = trunk_bent
            for j, b in enumerate(c["branches"], start=1):
                bnote = f"author stroke (red component {c.get('source_component_id', c['component_id'])}'s own branch {j})"
                trib_feat, _ = build_tributary(district, f"{trunk_feat['id']}_rb{j}", b["poly_native"],
                                                size_px=max(len(b["poly_native"]), 15), median_size=median_red,
                                                z=z, step_km=step_km, joins_id=trunk_feat["id"],
                                                trunk_poly_or_pt=trunk_bent, order="secondary(red-branch)",
                                                tier="authored_stroke", source_note=bnote)
                features.append(trib_feat)
        if resumable:
            _save_ckpt(district, "trunks_done", features, trunk_polys, unattached_log, 0)
            print(f"  [{district}] checkpoint saved after trunks ({len(features)} features)", flush=True)

    # 2. orange components -> attach to nearest trunk (>15 km flagged, not forced)
    orange_sizes = [c["size_px"] for c in orange_components] or [1]
    median_orange = float(np.median(orange_sizes))
    _t1 = _time.time()
    for i, c in enumerate(orange_components, start=1):
        if i <= start_orange_idx:
            continue
        if i % 25 == 0:
            print(f"  [{district}] orange {i}/{len(orange_components)} elapsed={_time.time()-_t1:.1f}s", flush=True)
        if resumable and i % ckpt_every == 0:
            _save_ckpt(district, "orange_partial", features, trunk_polys, unattached_log, i)
        pts = np.asarray(c["main_poly_native"], dtype=np.float64)
        best_tid, best_d = None, np.inf
        for tid, tpoly in trunk_polys.items():
            d0, _, _ = project_point_to_polyline(pts[0], tpoly)
            d1, _, _ = project_point_to_polyline(pts[-1], tpoly)
            d = min(d0, d1)
            if d < best_d:
                best_d, best_tid = d, tid
        dist_km = best_d * step_km
        unattached = dist_km > CL.UNATTACHED_KM or best_tid is None
        note = f"author stroke (orange component {c.get('source_component_id', c['component_id'])}" + \
               (f", plate {c['source_plate']}" if "source_plate" in c else f", plate {district}") + \
               f"; {c['size_px']} px; nearest trunk {best_tid} at {dist_km:.2f} km)"
        joins_id = None if unattached else best_tid
        trib_feat, trib_bent = build_tributary(district, f"orange{i}", c["main_poly_native"], c["size_px"],
                                                median_orange, z, step_km, joins_id,
                                                trunk_polys.get(best_tid) if not unattached else None,
                                                order="secondary", tier="authored_stroke", source_note=note,
                                                unattached=unattached)
        features.append(trib_feat)
        if unattached:
            unattached_log.append(dict(id=trib_feat["id"], nearest_trunk=best_tid, distance_km=round(dist_km, 2)))
        for j, b in enumerate(c["branches"], start=1):
            bnote = f"author stroke (orange component {c.get('source_component_id', c['component_id'])}'s own sub-branch {j}, tertiary)"
            parent_poly = trib_bent
            trib2_feat, _ = build_tributary(district, f"orange{i}_sub{j}", b["poly_native"],
                                             max(len(b["poly_native"]), 10), median_orange, z, step_km,
                                             joins_id if joins_id else trib_feat["id"], parent_poly,
                                             order="tertiary", tier="authored_stroke", source_note=bnote,
                                             unattached=unattached, seed_extra=f"sub{j}")
            features.append(trib2_feat)

    # 3. R131 generated_secondary: fill empty trunk reaches > 40 km with no attached tributary
    for tid, tpoly in trunk_polys.items():
        arclen = CL.arc_length_km(tpoly, step_km)
        total_km = arclen[-1]
        attach_fracs = [0.0, 1.0]
        for f in features:
            if f.get("joins") == tid and f["kind"] == "tributary_valley":
                junction_pt = np.array([f["centreline_native"][-1]["y"], f["centreline_native"][-1]["x"]])
                d, frac, _ = project_point_to_polyline(junction_pt, tpoly)
                attach_fracs.append(frac)
        attach_fracs = sorted(attach_fracs)
        gap_idx = 0
        for a, b in zip(attach_fracs[:-1], attach_fracs[1:]):
            gap_km = (b - a) * total_km
            if gap_km > CL.EMPTY_REACH_KM:
                gap_idx += 1
                gen_feat = build_generated_secondary(district, tid, tpoly, gap_idx, 0.5 * (a + b), z, step_km, median_red)
                features.append(gen_feat)

    counts_by_tier = {}
    for f in features:
        tier = f.get("tier", "unknown")
        kind = f["kind"]
        counts_by_tier.setdefault(tier, {}).setdefault(kind, 0)
        counts_by_tier[tier][kind] += 1

    control = dict(schema="cearoi_s13_fjord_control_v1_RET", layout_id=f"{district}-b1", name=name,
                   purpose="S13 R131/R132/R133 author-drawn fjord composition (builder_RET)",
                   sheet=sheet, window=window, baseline_generation_for_control_attrs=baseline_gen,
                   mean_step_km=dict(dy=dy, dx=dx), features=features, counts_by_tier=counts_by_tier,
                   unattached_orange=unattached_log)
    return control


def load_components(district):
    if district in ("ET", "KE"):
        merged = json.loads((MERGED / f"{district}_merged.json").read_text(encoding="utf-8"))
        return merged["red"], merged["orange"]
    d = json.loads((EXTRACT / f"{district}_extracted.json").read_text(encoding="utf-8"))
    return d["red"]["components"], d["orange"]["components"]


DISTRICTS = [
    dict(district="ET", sheet="ela_tarem", baseline_gen="drainage_integrity_20261001_c2_ela_tarem",
         window=dict(y0=6540, x0=2346, h=7869 - 6540, w=4352 - 2346), name="Ela Tarëm fjord district (ET-F1+F2 merged)"),
    dict(district="KE", sheet="kethara", baseline_gen="drainage_integrity_20261001_r2_kethara",
         window=dict(y0=72, x0=2549, h=3835 - 72, w=6154 - 2549), name="Kethara fjord district (KE-F1+F2 merged)"),
    dict(district="AU-F1", sheet="arisca_ulthwain", baseline_gen="drainage_integrity_20261001_c2_arisca_ulthwain",
         window=dict(y0=3540, x0=6287, h=210, w=252), name="Arisca-Ulthwain fjord region 1 (AU-F1)"),
    dict(district="AU-F2", sheet="arisca_ulthwain", baseline_gen="drainage_integrity_20261001_c2_arisca_ulthwain",
         window=dict(y0=4212, x0=3503, h=252, w=457), name="Arisca-Ulthwain fjord region 2 (AU-F2)"),
    dict(district="AU-F3", sheet="arisca_ulthwain", baseline_gen="drainage_integrity_20261001_c2_arisca_ulthwain",
         window=dict(y0=4280, x0=4473, h=339, w=796), name="Arisca-Ulthwain fjord region 3 (AU-F3)"),
]

NAME_MAP = {"ET": "ETF-b1", "KE": "KEF-b1", "AU-F1": "AUF1-b1", "AU-F2": "AUF2-b1", "AU-F3": "AUF3-b1"}


def main():
    for d in DISTRICTS:
        print("building control for", d["district"], "...", flush=True)
        red, orange = load_components(d["district"])
        control = process_district(d["district"], d["sheet"], d["baseline_gen"], d["window"], red, orange, d["name"])
        out_name = f"control_{NAME_MAP[d['district']]}_full.json"
        (OUT / out_name).write_text(json.dumps(control, indent=1), encoding="utf-8")
        print("  wrote", out_name, "counts_by_tier:", control["counts_by_tier"],
              "unattached_orange:", len(control["unattached_orange"]), flush=True)
    print("DONE")


if __name__ == "__main__":
    main()
