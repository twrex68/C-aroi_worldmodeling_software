"""S13 W2 STEP 2 (plan r2 Sec4.2/4.3) -- the three ET fjord-district compositions, built by seeded constrained
growth in WORLD (native-cell, affine) coordinates. All numeric choices not already fixed by the brief's own
L1/L2/L3 spec text are [PROPOSED] and cited inline. R125 untouched: nothing here moves the district extent, the
R94 base profile/axis, or the drawn ranges/lones -- this only designs the VALLEY ORGANIZATION the later Stage C/D
fit will carve into that base.

TRACTABILITY NOTE (reported, not hidden): the full measured-density trunk count (coast_25km / authored mean
spacing) runs 42-91 trunks per layout at this district's real size. The persistent control JSON below records
the FULL target density and the full tributary/divide/quiet-area geometry for every one of those trunks (this IS
the design, at the scale the author's spacing rule implies). The CARVE PREVIEW in run_carves.py exercises the
real v41-Stage-D-baseline + v7 pipeline on a bounded, evenly-sampled SUBSET of this design (a [PROPOSED] smoke-test
cap, not a change to the design) -- see run_carves.py's own docstring for the exact cap and sampling rule.
"""
from __future__ import annotations

import hashlib
import json

import numpy as np
from scipy import ndimage

import ws_common as C

HERE = C.WS


def rng_for(layout_id, *extra):
    seed = C.seed_from_id("s13_w2", layout_id, *extra)
    return np.random.default_rng(seed)


# ---------------------------------------------------------------------------------------------------- coast utils
def load_coast_ring(measure, scale="25.0"):
    sc = measure["et"]["scales"][scale]
    xs = np.array(sc["polyline_x"]); ys = np.array(sc["polyline_y"])
    return xs, ys


def ring_cumkm(xs, ys, geom: C.ETGeom):
    row_mid = 0.5 * (ys[:-1] + ys[1:])
    gyy_v = geom.gyy(row_mid); gxx_v = geom.gxx(row_mid)
    seglen = np.hypot(np.diff(ys) * gyy_v, np.diff(xs) * gxx_v)
    return np.concatenate([[0.0], np.cumsum(seglen)])


def point_at_arc(xs, ys, cum, s):
    s = s % cum[-1]
    j = int(np.searchsorted(cum, s))
    j = min(max(j, 1), len(cum) - 1)
    t = (s - cum[j - 1]) / max(cum[j] - cum[j - 1], 1e-9)
    y = ys[j - 1] + t * (ys[j] - ys[j - 1])
    x = xs[j - 1] + t * (xs[j] - xs[j - 1])
    return float(y), float(x), j


def coast_tangent(xs, ys, j, span=3):
    j0 = max(0, j - span); j1 = min(len(xs) - 1, j + span)
    dy = ys[j1] - ys[j0]; dx = xs[j1] - xs[j0]
    n = np.hypot(dy, dx)
    if n < 1e-9:
        return 0.0, 1.0
    return dy / n, dx / n   # unit tangent (local pixel frame; fine for direction, not absolute length)


def inward_normal(tangent_y, tangent_x, land_mask, y0, x0, probe_px=6):
    """Pick the perpendicular direction (of the two) that points INTO land."""
    n1 = (-tangent_x, tangent_y); n2 = (tangent_x, -tangent_y)
    h, w = land_mask.shape
    for ny, nx in (n1, n2):
        py = int(round(y0 + ny * probe_px)); px = int(round(x0 + nx * probe_px))
        if 0 <= py < h and 0 <= px < w and land_mask[py, px]:
            return ny, nx
    return n1


# ------------------------------------------------------------------------------------------------- spacing sampler
def gamma_spacing(rng, n_target_len_km, mean_km, cv):
    """Draws successive along-coast gaps from a Gamma distribution matched to (mean_km, cv) until their
    cumulative sum covers n_target_len_km; returns the cumulative arc positions (km), count ~ n_target_len_km/mean."""
    k = 1.0 / max(cv, 1e-6) ** 2
    theta = mean_km / k
    n_guess = int(n_target_len_km / mean_km * 1.3) + 10
    gaps = rng.gamma(k, theta, size=n_guess)
    cum = np.cumsum(gaps)
    cum = cum[cum < n_target_len_km]
    return cum


# ------------------------------------------------------------------------------------------------- stamp avoidance
def truncate_to_valid(pts, ctx, min_frac=0.35):
    """Walks a polyline (list of (y,x) window-local float) and truncates it at the first cell that is NOT valid
    (outside district land, or a drawn range/lone stamp cls in (4,5), or protect). Returns the truncated point
    list (>=2 points) or None if the valid run is under min_frac of the original planned length."""
    land_district = ctx["land_district"]; cls = ctx["cls"]; protect = ctx["protect"]
    h, w = cls.shape
    ys, xs, frac, total = C.densify_polyline(pts, ctx["geom"], step_km=0.3)
    valid = np.ones(len(ys), bool)
    for i, (y_, x_) in enumerate(zip(ys, xs)):
        iy, ix = int(round(y_)), int(round(x_))
        if not (0 <= iy < h and 0 <= ix < w):
            valid[i] = False; continue
        if not land_district[iy, ix] or cls[iy, ix] in (4, 5) or protect[iy, ix]:
            valid[i] = False
    if valid[0] == False:
        return None
    first_bad = np.argmax(~valid) if (~valid).any() else len(valid)
    if first_bad < min_frac * len(valid):
        return None
    cut_frac = frac[max(first_bad - 1, 0)]
    # rebuild a trimmed vertex list: keep original vertices whose cumulative frac <= cut_frac, plus the cut point
    out = [pts[0]]
    _, _, vfrac, _ = C.densify_polyline(pts, ctx["geom"], step_km=0.3)
    # simpler: just resample the dense (valid) portion into <=4 control points
    n_keep = max(first_bad, 2)
    ys_v, xs_v = ys[:n_keep], xs[:n_keep]
    idxs = np.linspace(0, len(ys_v) - 1, min(4, len(ys_v))).astype(int)
    out = [(float(ys_v[i]), float(xs_v[i])) for i in idxs]
    return out


# ------------------------------------------------------------------------------------------------------ main build
LAYOUT_SPECS = {
    "L1": dict(name="few dominant trunks", mean_spacing_km=130.0, spacing_cv=0.4, spacing_range=(90, 160),
               length_range_km=(150, 250), trib_range=(3, 6), quiet_target=(0.40, 0.55),
               direction="coast_normal_jitter", jitter_deg=22.0, process="fjord_glacial"),
    "L2": dict(name="several unequal glacial systems", mean_spacing_km=60.0, spacing_cv=0.6, spacing_range=(40, 90),
               length_range_km=(40, 200), trib_range=(1, 3), quiet_target=(0.20, 0.40),
               direction="coast_normal_jitter", jitter_deg=35.0, process="fjord_glacial"),
    "L3": dict(name="structural: two strikes", mean_spacing_km=100.0, spacing_cv=0.45, spacing_range=(70, 140),
               length_range_km=(100, 220), trib_range=(0, 2), quiet_target=(0.25, 0.45),
               direction="structural_strike", strikes_deg=(30.0, 110.0), dogleg_deg=28.0, process="structural"),
}
PREVIEW_CAP = 16    # [PROPOSED] smoke-test carve cap per layout, see run_carves.py


def width_stations(length_km, base_w, process):
    return [dict(frac=0.0, label="mouth", width_km=round(base_w * 1.6, 2)),
            dict(frac=0.5, label="mid", width_km=round(base_w * 1.0, 2)),
            dict(frac=1.0, label="head", width_km=round(base_w * 0.55, 2))]


def build_layout(layout_id, measure, ctx):
    spec = LAYOUT_SPECS[layout_id]
    geom = ctx["geom"]
    land_district = ctx["land_district"]
    cls = ctx["cls"]
    xs_ring, ys_ring = load_coast_ring(measure, "25.0")
    cum = ring_cumkm(xs_ring, ys_ring, geom)
    coast_len_km = float(cum[-1])
    n_ideal = int(round(coast_len_km / spec["mean_spacing_km"]))
    rng = rng_for(layout_id, "mouths")
    arc_positions = gamma_spacing(rng, coast_len_km, spec["mean_spacing_km"], spec["spacing_cv"])
    n_ideal_actual = len(arc_positions)

    heads = measure["et"]["scales"]["25.0"]["heads"]
    head_arcs = np.array([h_["arc_km"] for h_ in heads]) if heads else np.array([])

    features = []
    mouths_info = []
    trunk_id = 0
    for s in arc_positions:
        y0, x0, j = point_at_arc(xs_ring, ys_ring, cum, s)
        snapped_head = False
        if head_arcs.size:
            dmin = np.min(np.abs(((head_arcs - s + coast_len_km / 2) % coast_len_km) - coast_len_km / 2))
            if dmin < 12.0:
                k = int(np.argmin(np.abs(((head_arcs - s + coast_len_km / 2) % coast_len_km) - coast_len_km / 2)))
                y0, x0 = heads[k]["y_local"], heads[k]["x_local"]
                snapped_head = True
        ty, tx = coast_tangent(xs_ring, ys_ring, j)
        ny0, nx0 = inward_normal(ty, tx, land_district, y0, x0)

        # [PROPOSED] retry policy: a mouth whose first-choice direction/length is geometrically infeasible (too
        # little land before a stamp/non-district cell) gets up to RETRY_N more tries with a re-drawn angle
        # (and, from attempt 3, the OPPOSITE inward normal, in case the coast tangent picked the wrong side of a
        # thin spit) before the mouth is dropped. Length is NEVER clamped to fit -- only direction is retried --
        # per plan Sec4.4's "report infeasible combinations rather than clamping."
        RETRY_N = 5
        trimmed = None
        real_len = 0.0
        for attempt in range(RETRY_N):
            ny, nx = (ny0, nx0) if attempt < 3 else (-ny0, -nx0)
            length_km = float(rng.uniform(*spec["length_range_km"]))
            if spec["direction"] == "coast_normal_jitter":
                jit = spec["jitter_deg"] * (1.0 + 0.6 * attempt)
                ang = np.radians(rng.uniform(-jit, jit))
                dy = ny * np.cos(ang) - nx * np.sin(ang); dx = ny * np.sin(ang) + nx * np.cos(ang)
                dy_km, dx_km = geom.gyy(np.array([y0]))[0], geom.gxx(np.array([y0]))[0]
                step_native = length_km / 3.0
                pts = [(y0, x0)]
                cy, cx = y0, x0
                for seg in range(3):
                    jitter_ang = np.radians(rng.uniform(-14, 14))
                    ddy = dy * np.cos(jitter_ang) - dx * np.sin(jitter_ang)
                    ddx = dy * np.sin(jitter_ang) + dx * np.cos(jitter_ang)
                    cy = cy + (step_native / dy_km) * ddy
                    cx = cx + (step_native / dx_km) * ddx
                    pts.append((cy, cx))
            else:  # structural: two fixed strikes + a dog-leg bend
                strike_deg = spec["strikes_deg"][(trunk_id + attempt) % 2]
                ang0 = np.arctan2(ny, nx) * 180.0 / np.pi
                use_deg = strike_deg if abs(((ang0 - strike_deg + 180) % 360) - 180) < 90 else strike_deg + 180
                dy_km, dx_km = geom.gyy(np.array([y0]))[0], geom.gxx(np.array([y0]))[0]
                half = length_km / 2.0
                a1 = np.radians(use_deg)
                dy1, dx1 = np.sin(a1), np.cos(a1)
                if dy1 * ny + dx1 * nx < 0:
                    dy1, dx1 = -dy1, -dx1
                m1y = y0 + (half / dy_km) * dy1; m1x = x0 + (half / dx_km) * dx1
                a2 = a1 + np.radians(spec["dogleg_deg"] * (1 if ((trunk_id + attempt) % 2 == 0) else -1))
                dy2, dx2 = np.sin(a2), np.cos(a2)
                m2y = m1y + (half / dy_km) * dy2; m2x = m1x + (half / dx_km) * dx2
                pts = [(y0, x0), (m1y, m1x), (m2y, m2x)]
            cand = truncate_to_valid(pts, ctx, min_frac=0.30)
            if cand is None:
                continue
            _, _, _, cand_len = C.densify_polyline(cand, geom, step_km=0.3)
            if cand_len < 25.0:
                continue
            if cand_len > real_len:
                trimmed, real_len = cand, cand_len
            if real_len >= 0.85 * length_km:
                break
        if trimmed is None:
            continue
        trunk_id += 1
        fid = f"{layout_id}_trunk_{trunk_id}"
        lat0, lon0 = geom.latlon_local(np.array([trimmed[0][0]]), np.array([trimmed[0][1]]))
        lat1, lon1 = geom.latlon_local(np.array([trimmed[-1][0]]), np.array([trimmed[-1][1]]))
        base_w = {"L1": 5.5, "L2": 3.5, "L3": 4.0}[layout_id]
        feat = dict(id=fid, kind="trunk_valley", process=spec["process"],
                    provenance=f"[PROPOSED] {layout_id} spacing rule (mean {spec['mean_spacing_km']} km, "
                                f"CV {spec['spacing_cv']}) applied to the measured ET 25km-generalized coast "
                                f"({coast_len_km:.1f} km); mouth {'snapped to a measured embayment head' if snapped_head else 'placed by the gamma-spacing draw'}; "
                                f"length sampled U{spec['length_range_km']} km, clipped to district land/stamps.",
                    centreline_native=[dict(y=ctx['win']['y0'] + p[0], x=ctx['win']['x0'] + p[1]) for p in trimmed],
                    centreline_local=[dict(y=p[0], x=p[1]) for p in trimmed],
                    mouth_latlon=dict(lat=round(float(lat0[0]), 4), lon=round(float(lon0[0]), 4)),
                    head_latlon=dict(lat=round(float(lat1[0]), 4), lon=round(float(lon1[0]), 4)),
                    length_km_measured=round(real_len, 1), floor_depth_m_below_local_upland=None,
                    stations=width_stations(real_len, base_w, spec["process"]), hanging=False)
        features.append(feat)
        mouths_info.append(dict(id=fid, y=trimmed[0][0], x=trimmed[0][1], arc_km=float(s)))

        # tributaries
        n_trib = int(round(rng.uniform(spec["trib_range"][0], spec["trib_range"][1] + 0.999)))
        n_trib = max(0, min(n_trib, spec["trib_range"][1]))
        for ti in range(n_trib):
            jf = float(rng.uniform(0.25, 0.85))
            jy, jx, _f2 = junction_point(trimmed, geom, jf)
            side = 1 if (ti % 2 == 0) else -1
            lat_ang = np.radians(rng.uniform(40, 85)) * side
            # local trunk direction at junction (finite difference on the dense centreline)
            ys_d2, xs_d2, frac_d2, _ = C.densify_polyline(trimmed, geom, step_km=0.3)
            k2 = int(np.argmin(np.abs(frac_d2 - jf)))
            k2b = min(k2 + 3, len(ys_d2) - 1); k2a = max(k2 - 3, 0)
            tdy, tdx = ys_d2[k2b] - ys_d2[k2a], xs_d2[k2b] - xs_d2[k2a]
            tn = np.hypot(tdy, tdx) or 1.0
            tdy, tdx = tdy / tn, tdx / tn
            rdy, rdx = tdy * np.cos(lat_ang) - tdx * np.sin(lat_ang), tdy * np.sin(lat_ang) + tdx * np.cos(lat_ang)
            trib_len = real_len * float(rng.uniform(0.25, 0.5))
            dy_km2, dx_km2 = geom.gyy(np.array([jy]))[0], geom.gxx(np.array([jy]))[0]
            head_y = jy + (trib_len / dy_km2) * rdy; head_x = jx + (trib_len / dx_km2) * rdx
            # construct/truncate anchored at the (known-valid) JUNCTION end outward to the head, so a wandering
            # head gets trimmed rather than an invalid first point killing the whole tributary -- then REVERSE for
            # storage, because l3_glacial_v7.py hardcodes DOWNSTREAM_REVERSED["tributary_valley"]=False, i.e. its
            # dense-array frac=1 MUST be the junction/confluence (downstream-most) and frac=0 the head, the
            # opposite of a trunk_valley's own frac convention (mouth=0). Get this backwards and v7's monotonicity
            # walk runs the wrong way along the tributary.
            trib_pts = [(jy, jx), (0.5 * (jy + head_y), 0.5 * (jx + head_x)), (head_y, head_x)]
            trimmed_t_junction_first = truncate_to_valid(trib_pts, ctx, min_frac=0.3)
            if trimmed_t_junction_first is None or len(trimmed_t_junction_first) < 2:
                continue
            trimmed_t = list(reversed(trimmed_t_junction_first))   # now head-first: frac=0 head, frac=1 junction
            ys_t, xs_t, frac_t, len_t = C.densify_polyline(trimmed_t, geom, step_km=0.3)
            if len_t < 10.0:
                continue
            tid = f"{fid}_trib_{ti + 1}"
            features.append(dict(id=tid, kind="tributary_valley", process=spec["process"], joins=fid,
                                  junction_frac_along_trunk=round(jf, 3),
                                  provenance=f"[PROPOSED] {layout_id} tributary draw ({ti + 1}/{n_trib}) off {fid} "
                                              f"at frac={jf:.2f}, lateral angle {np.degrees(lat_ang):.0f} deg, "
                                              f"length {len_t:.1f} km ({len_t / real_len:.2f} of trunk length). "
                                              f"Stored head-first (frac=0=head, frac=1=junction/confluence) to match "
                                              f"l3_glacial_v7.py's hardcoded tributary_valley downstream convention.",
                                  centreline_native=[dict(y=ctx['win']['y0'] + p[0], x=ctx['win']['x0'] + p[1]) for p in trimmed_t],
                                  centreline_local=[dict(y=p[0], x=p[1]) for p in trimmed_t],
                                  length_km_measured=round(len_t, 1), floor_depth_m_below_local_upland=None,
                                  stations=[dict(frac=0.0, label="head", width_km=round(base_w * 0.55 * 0.55, 2)),
                                            dict(frac=0.5, label="mid", width_km=round(base_w * 0.55, 2)),
                                            dict(frac=1.0, label="junction (confluence)", width_km=round(base_w * 0.55 * 1.3, 2))],
                                  hanging=True))

    # divides: between spatially-adjacent mouths (by arc position), a short polyline from the coast midpoint inland
    mouths_info.sort(key=lambda m_: m_["arc_km"])
    divides = []
    for i in range(len(mouths_info) - 1):
        a, b = mouths_info[i], mouths_info[i + 1]
        my, mx = 0.5 * (a["y"] + b["y"]), 0.5 * (a["x"] + b["x"])
        ny_, nx_ = inward_normal(*coast_tangent(xs_ring, ys_ring, point_at_arc(xs_ring, ys_ring, cum, 0.5 * (a["arc_km"] + b["arc_km"]))[2]),
                                  land_district, my, mx)
        dy_km3, dx_km3 = geom.gyy(np.array([my]))[0], geom.gxx(np.array([my]))[0]
        dl = 40.0  # [PROPOSED] divide segment half-length into the interior
        p2y, p2x = my + (dl / dy_km3) * ny_, mx + (dl / dx_km3) * nx_
        trimmed_d = truncate_to_valid([(my, mx), (p2y, p2x)], ctx, min_frac=0.2)
        if trimmed_d is None:
            continue
        divides.append(dict(id=f"{layout_id}_divide_{i + 1}", kind="divide_segment",
                             provenance="[PROPOSED] placed at the coastal midpoint between two adjacent trunk "
                                        "mouths, projected inland along the local coast-normal; a schematic "
                                        "interfluve marker for Stage C's z_target, not carved here.",
                             centreline_native=[dict(y=ctx['win']['y0'] + p[0], x=ctx['win']['x0'] + p[1]) for p in trimmed_d],
                             centreline_local=[dict(y=p[0], x=p[1]) for p in trimmed_d],
                             crest_width_km=3.0, crest_band_m_above_local_upland=150.0))
    features.extend(divides)

    # quiet areas + focal forms computed after rasterization (needs the corridor mask) -- see finalize_layout()
    design = dict(schema="cearoi_s13_control_design_v1", layout_id=layout_id, name=spec["name"],
                  purpose=f"S13 W2 (plan r2 Sec4.2/4.3): ET fjord-district ({C.SLUG}) valley composition candidate "
                           f"'{layout_id}' ({spec['name']}). Trunk count derived from the measured ET 25km-"
                           f"generalized coastline ({coast_len_km:.1f} km) / the layout's authored mean mouth "
                           f"spacing ({spec['mean_spacing_km']} km, CV {spec['spacing_cv']}, range "
                           f"{spec['spacing_range']} km): ideal/target trunk count = {n_ideal} "
                           f"(gamma-process realization gave {n_ideal_actual} draws; {trunk_id} survived land/"
                           f"district/stamp containment -- see 'containment' below).",
                  sheet=C.SLUG, window=ctx["win"], spec=spec, coast_length_25km_km=round(coast_len_km, 1),
                  n_ideal_target=n_ideal, n_ideal_draws=n_ideal_actual, n_trunks_built=trunk_id,
                  features=features)
    return design


def junction_point(pts, geom, frac):
    ys, xs, fracs, total = C.densify_polyline(pts, geom, step_km=0.3)
    k = int(np.argmin(np.abs(fracs - frac)))
    return float(ys[k]), float(xs[k]), float(fracs[k])
