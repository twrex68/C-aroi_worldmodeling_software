"""builder_RET round 2 (R135) -- control-building for LP and KT. Differences from round 1 (build_controls.py):
- Authored tiers are FLATTENED: red main_poly -> trunk; red's own skeleton branches AND orange's main_poly AND
  orange's own skeleton branches are ALL tier=authored_stroke, order="branch", attached to the nearest trunk --
  there is no authored 'tertiary' this round (the author drew trunks + main branches only, R135-2).
- Generation is SPACING-BASED using the measured Norway statistics (norway_branching_stats.json), not round 1's
  fixed-band empty-reach filler: walk each trunk's arc length and drop a generated_secondary every
  SEC_SPACING_KM (density-multiplied); walk each secondary (authored branch OR generated) and drop a
  generated_tertiary every TERT_SPACING_KM (same multiplier). Density multiplier keyed by the feature's
  source_plate: LP-F2/F3/F4 and the KT trunk nearest a dense stretch = 1.0 (R135's 'highest on LP-F2,3,4');
  LP-F1/F5 = 0.4; KT = 0.3 [PROPOSED values, reported].
"""
import json
import sys
import time

import numpy as np

from pathlib import Path
RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))
import control_lib as CL

EXTRACT = RET / "extractions"
MERGED = RET / "merged"
OUT = RET / "controls"
OUT.mkdir(exist_ok=True)

NORWAY = json.loads((RET / "code" / "norway_branching_stats.json").read_text(encoding="utf-8"))
SEC_LEN_MED, SEC_LEN_P25, SEC_LEN_P75 = NORWAY["secondary_length_km"]["median"], NORWAY["secondary_length_km"]["p25"], NORWAY["secondary_length_km"]["p75"]
TERT_LEN_MED, TERT_LEN_P25, TERT_LEN_P75 = NORWAY["tertiary_length_km"]["median"], NORWAY["tertiary_length_km"]["p25"], NORWAY["tertiary_length_km"]["p75"]
SEC_SPACING_BASE_KM = 4.5   # [PROPOSED] from the measured median secondary-spacing-along-trunk (~4.1 km)
TERT_SPACING_BASE_KM = 5.5  # [PROPOSED] from the measured median tertiary length (~6.1 km) as a spacing proxy

DENSITY_MULT = {  # [PROPOSED] R135-2 density gradient; multiplies SPACING (bigger = sparser)
    "LP-F1": 2.5, "LP-F2": 1.0, "LP-F3": 1.0, "LP-F4": 1.0, "LP-F5": 2.5,
    "KT-F1": 3.3,
}


def project_point_to_polyline(point, poly):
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
            best_d = d; best_frac = (cum[i] + t * seg_lens[i]) / total if len(seg_lens) else 0.0; best_pt = proj
    return best_d, best_frac, best_pt


def build_trunk(district, idx, raw_poly, size_px, median_size, z, step_km, source_note, seed_tag):
    poly = CL.smooth_resample(np.asarray(raw_poly))
    poly = CL.orient_trunk_seaward_first(poly, z)
    seed = CL.seed_from_id(district, "trunk", seed_tag)
    bent = CL.organic_bend(poly, z, step_km, seed)
    prominence = float(size_px) / max(median_size, 1.0)
    stations = CL.stations_for("trunk_valley", prominence)
    floor_depth, r_p20 = CL.compute_floor_depth(bent, z, step_km)
    fid = f"{district}_trunk_{idx}"
    feat = dict(id=fid, kind="trunk_valley", process="fjord_glacial", tier="authored_stroke", order="trunk",
                provenance=f"{source_note}; [PROPOSED] smoothed+resampled, oriented seaward-first; organic bend seed {seed}.",
                centreline_native=CL.poly_to_native_dicts(bent), stations=stations,
                floor_depth_m_below_local_upland=floor_depth,
                floor_depth_note=f"[PROPOSED] 0.6x p20 local-10km relief ({r_p20:.1f} m) along the feature, floored at 60 m.")
    return feat, bent


def build_branch(district, idx_tag, raw_poly, size_px, median_size, z, step_km, joins_id, trunk_poly_or_pt,
                  tier, order, source_note, seed_extra=""):
    poly = CL.smooth_resample(np.asarray(raw_poly))
    attach_pt = None
    if trunk_poly_or_pt is not None:
        if np.ndim(trunk_poly_or_pt) == 1:
            attach_pt = trunk_poly_or_pt
        else:
            d0, _, p0 = project_point_to_polyline(poly[0], trunk_poly_or_pt)
            d1, _, p1 = project_point_to_polyline(poly[-1], trunk_poly_or_pt)
            attach_pt = p0 if d0 <= d1 else p1
    if attach_pt is not None:
        poly = CL.orient_tributary_junction_last(poly, attach_pt)
    seed = CL.seed_from_id(district, "branch", idx_tag, seed_extra)
    bent = CL.organic_bend(poly, z, step_km, seed)
    prominence = float(size_px) / max(median_size, 1.0)
    stations = CL.stations_for("tributary_valley", prominence)
    floor_depth, r_p20 = CL.compute_floor_depth(bent, z, step_km)
    fid = f"{district}_branch_{idx_tag}"
    feat = dict(id=fid, kind="tributary_valley", process="fjord_glacial", tier=tier, order=order, joins=joins_id,
                provenance=f"{source_note}; organic bend seed {seed}.",
                centreline_native=CL.poly_to_native_dicts(bent), stations=stations,
                floor_depth_m_below_local_upland=floor_depth,
                floor_depth_note=f"[PROPOSED] 0.6x p20 local-10km relief ({r_p20:.1f} m) along the feature, floored at 60 m.")
    return feat, bent


def sample_len(rng, med, p25, p75):
    lo = max(p25 * 0.6, 1.0); hi = p75 * 1.4
    v = rng.triangular(lo, med, hi)
    return float(v)


def generate_along(parent_poly, parent_id, district, z, step_km, spacing_km, len_med, len_p25, len_p75,
                    kind_label, counter_start, tier_name):
    """Walks parent_poly's arc length, dropping a generated feature roughly every spacing_km (jittered),
    perpendicular to the local tangent, extended toward higher ground (away from the parent, into the
    hinterland) -- same convention as round 1's generated_secondary."""
    H, W = z.shape
    cum = CL.arc_length_km(parent_poly, step_km)
    total_km = cum[-1]
    if total_km < spacing_km * 0.5:
        return []
    rng = np.random.default_rng(CL.seed_from_id(district, "genwalk", parent_id))
    out = []
    pos_km = spacing_km * rng.uniform(0.4, 1.0)  # don't start right at the mouth/head
    idx = counter_start
    n = len(parent_poly)
    while pos_km < total_km - spacing_km * 0.2:
        frac = pos_km / total_km
        i = int(np.clip(round(frac * (n - 1)), 1, n - 2))
        base = parent_poly[i]
        tan = parent_poly[min(i + 1, n - 1)] - parent_poly[max(i - 1, 0)]
        norm = np.hypot(*tan)
        if norm < 1e-6:
            pos_km += spacing_km
            continue
        perp = np.array([-tan[1], tan[0]]) / norm

        def zat(p):
            iy = CL.to_idx(p[0], H - 1); ix = CL.to_idx(p[1], W - 1)
            return float(z[iy, ix])
        probe = 2.0 / step_km
        direction = perp if zat(base + perp * probe) >= zat(base - perp * probe) else -perp
        seed = CL.seed_from_id(district, "gen", parent_id, idx)
        rng2 = np.random.default_rng(seed)
        length_km = sample_len(rng2, len_med, len_p25, len_p75)
        length_cells = length_km / step_km
        n_pts = 7
        raw = np.stack([base + direction * length_cells * (t / (n_pts - 1)) for t in range(n_pts)], axis=0)
        raw = raw[::-1].copy()  # head-first, junction(=base)-last
        bent = CL.organic_bend(raw, z, step_km, seed + 1, max_km=CL.BEND_MAX_KM * 0.6)
        stations = CL.stations_for("tributary_valley", 0.8)
        floor_depth, r_p20 = CL.compute_floor_depth(bent, z, step_km)
        fid = f"{district}_{kind_label}_{parent_id}_{idx}"
        feat = dict(id=fid, kind="tributary_valley", process="fjord_glacial", tier=tier_name, order=kind_label,
                    joins=parent_id,
                    provenance=f"[PROPOSED R135-2] generated {kind_label} off {parent_id} at frac={frac:.2f} "
                               f"(spacing {spacing_km:.1f} km, length {length_km:.1f} km sampled from measured "
                               f"Norway {kind_label} length stats, extended toward higher ground); seed {seed}.",
                    centreline_native=CL.poly_to_native_dicts(bent), stations=stations,
                    floor_depth_m_below_local_upland=floor_depth,
                    floor_depth_note=f"[PROPOSED] 0.6x p20 local-10km relief ({r_p20:.1f} m) along the feature, floored at 60 m.")
        out.append((feat, bent))
        idx += 1
        pos_km += spacing_km * rng.uniform(0.75, 1.3)
    return out


def process_district(district, sheet, baseline_gen, window, red_components, orange_components, name,
                      density_by_source):
    z = CL.load_baseline(sheet, baseline_gen)
    dy, dx, step_km = CL.mean_step_km(sheet)
    t0 = time.time()

    features = []
    trunk_polys = {}
    trunk_density = {}
    red_sizes = [c["size_px"] for c in red_components] or [1]
    median_red = float(np.median(red_sizes))
    orange_sizes = [c["size_px"] for c in orange_components] or [1]
    median_orange = float(np.median(orange_sizes))

    for i, c in enumerate(red_components, start=1):
        if i % 100 == 0:
            print(f"  [{district}] trunk {i}/{len(red_components)} elapsed={time.time()-t0:.1f}s", flush=True)
        src_plate = c.get("source_plate", district)
        note = f"author stroke (red component {c.get('source_component_id', c['component_id'])}, plate {src_plate}; {c['size_px']} px)"
        seed_tag = f"{src_plate}:{c.get('source_component_id', c['component_id'])}"
        trunk_feat, trunk_bent = build_trunk(district, i, c["main_poly_native"], c["size_px"], median_red, z, step_km, note, seed_tag)
        features.append(trunk_feat)
        trunk_polys[trunk_feat["id"]] = trunk_bent
        trunk_density[trunk_feat["id"]] = density_by_source.get(src_plate, 1.0)
        for j, b in enumerate(c["branches"], start=1):
            bnote = f"author stroke (red component {c.get('source_component_id', c['component_id'])}'s own branch {j}, plate {src_plate})"
            bfeat, _ = build_branch(district, f"{trunk_feat['id']}_r{j}", b["poly_native"],
                                     max(len(b["poly_native"]), 15), median_red, z, step_km, trunk_feat["id"],
                                     trunk_bent, "authored_stroke", "branch", bnote)
            features.append(bfeat)

    unattached_log = []
    t1 = time.time()
    for i, c in enumerate(orange_components, start=1):
        if i % 200 == 0:
            print(f"  [{district}] orange {i}/{len(orange_components)} elapsed={time.time()-t1:.1f}s", flush=True)
        src_plate = c.get("source_plate", district)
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
        note = f"author stroke (orange component {c.get('source_component_id', c['component_id'])}, plate {src_plate}; {c['size_px']} px; nearest trunk {best_tid} at {dist_km:.2f} km)"
        joins_id = None if unattached else best_tid
        ofeat, obent = build_branch(district, f"o{i}", c["main_poly_native"], c["size_px"], median_orange, z,
                                     step_km, joins_id, trunk_polys.get(best_tid) if not unattached else None,
                                     "authored_stroke", "branch", note)
        ofeat["unattached_for_review"] = bool(unattached)
        features.append(ofeat)
        if unattached:
            unattached_log.append(dict(id=ofeat["id"], nearest_trunk=best_tid, distance_km=round(dist_km, 2)))
        for j, b in enumerate(c["branches"], start=1):
            bnote = f"author stroke (orange component {c.get('source_component_id', c['component_id'])}'s own sub-branch {j}, plate {src_plate}; FLATTENED to 'branch' tier per R135-2, no authored tertiary this round)"
            bfeat, _ = build_branch(district, f"o{i}_s{j}", b["poly_native"], max(len(b["poly_native"]), 10),
                                     median_orange, z, step_km, joins_id if joins_id else ofeat["id"],
                                     obent, "authored_stroke", "branch", bnote, seed_extra=f"s{j}")
            bfeat["unattached_for_review"] = bool(unattached)
            features.append(bfeat)

    print(f"  [{district}] authored features: {len(features)} ({time.time()-t0:.1f}s)", flush=True)

    # R135-2 generation: secondaries off every trunk (spacing-based, density-multiplied)
    gen_sec_count = 0
    secondaries_by_parent_trunk = {}
    for tid, tpoly in list(trunk_polys.items()):
        mult = trunk_density.get(tid, 1.0)
        spacing = SEC_SPACING_BASE_KM * mult
        gens = generate_along(tpoly, tid, district, z, step_km, spacing, SEC_LEN_MED, SEC_LEN_P25, SEC_LEN_P75,
                               "gensec", 1, "generated_secondary")
        for feat, bent in gens:
            features.append(feat)
            gen_sec_count += 1
            secondaries_by_parent_trunk.setdefault(tid, []).append((feat["id"], bent, mult))
    print(f"  [{district}] generated_secondary: {gen_sec_count} ({time.time()-t0:.1f}s)", flush=True)

    # R135-2 generation: tertiaries off every secondary-level feature (authored branch OR generated secondary),
    # same density multiplier as the owning trunk (walked up via 'joins' one level for authored branches off trunks;
    # authored branches off OTHER branches inherit a neutral 1.0x -- a [PROPOSED] simplification, reported)
    branch_density = dict(trunk_density)
    gen_tert_count = 0
    all_branch_like = [f for f in features if f["kind"] == "tributary_valley" and f.get("tier") == "authored_stroke"]
    for f in all_branch_like:
        parent = f.get("joins")
        mult = branch_density.get(parent, 1.0)
        poly = np.array([[p["y"], p["x"]] for p in f["centreline_native"]])
        spacing = TERT_SPACING_BASE_KM * mult
        gens = generate_along(poly, f["id"], district, z, step_km, spacing, TERT_LEN_MED, TERT_LEN_P25, TERT_LEN_P75,
                               "gentert", 1, "generated_tertiary")
        for feat, bent in gens:
            features.append(feat)
            gen_tert_count += 1
    for tid, secs in secondaries_by_parent_trunk.items():
        mult0 = trunk_density.get(tid, 1.0)
        for sid, sbent, mult in secs:
            spacing = TERT_SPACING_BASE_KM * mult
            gens = generate_along(sbent, sid, district, z, step_km, spacing, TERT_LEN_MED, TERT_LEN_P25, TERT_LEN_P75,
                                   "gentert", 1, "generated_tertiary")
            for feat, bent in gens:
                features.append(feat)
                gen_tert_count += 1
    print(f"  [{district}] generated_tertiary: {gen_tert_count} ({time.time()-t0:.1f}s)", flush=True)

    counts_by_tier = {}
    for f in features:
        tier = f.get("tier", "unknown"); kind = f["kind"]
        counts_by_tier.setdefault(tier, {}).setdefault(kind, 0)
        counts_by_tier[tier][kind] += 1

    control = dict(schema="cearoi_s13_fjord_control_v2_RET_R135", layout_id=f"{district}-b1", name=name,
                   purpose="S13 R135 author-drawn (trunk+branch only) fjord composition, system-generated secondaries/tertiaries",
                   sheet=sheet, window=window, baseline_generation_for_control_attrs=baseline_gen,
                   mean_step_km=dict(dy=dy, dx=dx), features=features, counts_by_tier=counts_by_tier,
                   unattached_orange=unattached_log,
                   norway_calibration=dict(source=NORWAY["source"], secondary_length_km_stats=NORWAY["secondary_length_km"],
                                            tertiary_length_km_stats=NORWAY["tertiary_length_km"],
                                            sec_spacing_base_km=SEC_SPACING_BASE_KM, tert_spacing_base_km=TERT_SPACING_BASE_KM,
                                            density_multipliers=density_by_source))
    print(f"  [{district}] DONE total={len(features)} elapsed={time.time()-t0:.1f}s", flush=True)
    return control
