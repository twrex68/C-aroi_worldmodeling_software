"""R7 height pass: turn the authored range partition into an elevation field, all eleven sheets.

Relations are derivation 11's, with R7 supplying what used to be guessed:

  plains   h = 90 + 240 (1 - exp(-D2coast / 450 km))                        [derivation 11]
  range    per-range ceiling from WIDTH IN STAMPS (R7-3: "ranges two stamps wide are smaller
           than those 6 stamps wide"), then derivation 11's crest form inside it:
               Hmax  = CEIL * clip(width/6, 0.12, 1)^0.55
               crest = plain + (Hmax - plain) * dens^0.9 * min(1.25 * shape^0.55, 1)
           dens is the local stamp density (R7-3: dense stamps mean closer ridges, fewer
           valleys); shape is distance-to-edge within the range, so a range thins at its ends.
  lone     h = plain + (peak - plain) * (d_edge/d_max)^e                    [derivation 11]
               peak = (1680 + 2960 sqrt(area/A_ref)) * (1 + 0.45 * far)
               e    = 0.80 - 0.25 * far
           `far` is normalised distance to the nearest range. R7-2: "the farther they are from
           the range the more dramatically they rise from the surrounding plains" -- taken as
           BOTH more prominent and steeper-sided, hence height and exponent both move.
  pass     saddle across the gap: crest = approach_p40 + 0.35 (flank_p90 - approach_p40)
           [derivation 11 R-B1-2]. R7-4 distinguishes wide saddle passes from narrow ones; the
           wider the measured separation the deeper and broader the saddle.
  valley   enclosed gap (R7-4), lowered toward the range's own plain.
  hills    R7-6: roughness is ONE continuum set by hill-stamp size and density, not a set of
           climate classes. Lift and roughness amplitude both scale with local hill density;
           the labels foothills / rough country / badlands are reported as bands of that scale,
           not computed separately.
  ceiling  8,424 m (author-locked). Polnaria then takes x0.80 for ice-cap erosion (R6-1).

NOT APPLIED, same as derivation 17 records for Polnaria: fluvial stream-power, ridged
dissection, hillslope diffusion, droplet texture, cliffs, apron grassfire. These fields are
pre-erosion and are NOT comparable to the post-erosion v6 statistics.
"""
import argparse, json
from pathlib import Path
import numpy as np
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
RANGES = PROJECT / "v3_new_world/modeling/intermediates/rf1/ranges_20260918_v3"
S8 = np.ones((3, 3), bool)

CEIL_M = 8424.0
KM_PER_DEG = 183.42
PLAIN_SHORE_M, PLAIN_RISE_M, PLAIN_SCALE_KM = 90.0, 240.0, 450.0
WIDTH_REF_STAMPS = 6.0      # R7-3's stated large end
WIDTH_FLOOR = 0.12
WIDTH_EXP = 0.55
LONE_BASE_M, LONE_SPAN_M = 1680.0, 2960.0
LONE_FAR_GAIN = 0.45
LONE_FAR_KM = 900.0
HILL_TOP_M = 1680.0
SADDLE_FRAC = 0.35          # derivation 11 R-B1-2
ICE_FACTOR = {"polnaria": 0.80}
# R8 (author, 2026-09-18): progressive polar flattening replaces the old R-B1-7 hard cap of
# 2,950 m north of 55N.
#
# NORTH: the 15% -> 0% decay is anchored at the HIGHEST LATITUDE LAND ACTUALLY REACHES, not at
# the pole. That is Kal Torith's northern tip, measured at 84.9N over its land mask (its
# placement transform spans to 85.1). Flattening is 15% there and is removed at 1 percentage
# point per degree equatorward, so it vanishes near 70N. Anchoring at 90 instead -- a first
# reading of the rule -- put the band at 90->75 and touched only 15% of even the northernmost
# sheet, which is not what was intended.
#
# SOUTH: Polnaria takes a UNIFORM 20% (R6-1, the ice-cap reduction) across the whole continent.
# It does NOT also take the progressive decay; the two would compound.
#
# Non-Polnaria southern land reaches -74.9 (Ela Tarem) and -71.7 (Arisca-Ulthwain) and is
# covered by NEITHER rule as stated. Left untouched and flagged rather than assumed symmetric.
#
# DECAY RATE (author, option 1): 1 point per degree put zero at ~70N and so reached only 7.3% of
# LP's land, leaving the bulk of its fjordland -- 27.6% of the continent, between 55N and 70N,
# still carrying the 8,424 m ceiling peak -- completely unflattened. R-B1-7, which this rule
# replaces, governed everything north of 55N. The decay is therefore stretched to vanish at 55N,
# which keeps the author's 15% figure and the measured anchor while covering the ground the old
# ruling was actually about. Rate works out at 0.502 points per degree.
FLATTEN_MAX_PCT = 15.0
NORTH_ANCHOR_LAT = 84.9      # measured northernmost land, Kal Torith
FLATTEN_ZERO_LAT = 55.0      # R-B1-7's fjordland boundary
FLATTEN_PER_DEG = FLATTEN_MAX_PCT / (NORTH_ANCHOR_LAT - FLATTEN_ZERO_LAT)
POLNARIA_UNIFORM = True

# R9 (author, 2026-09-18): the Riftlands mask is a drawn circle and rendered as one -- a perfect
# disc at a uniform floor, which reads as artificial. Its rim is given a fractal edge, and the
# canon rim lift (derivation 11: floor -250 m, rim +300 m over plain) is applied.
RIFT_FLOOR_M = -250.0
RIFT_RIM_M = 300.0
RIFT_EDGE_FRAC = 0.09       # boundary displacement as a fraction of the basin's mean radius
RIFT_OCTAVES = 5
SEED = 20260918

# R9: lone peaks met the plain at a hard collar, reading as rings. Their skirts are blended into
# the surrounding hill and plain country so the transition is natural.
LONE_SKIRT_STAMPS = 1.6     # skirt reach, in characteristic stamp widths

# R12 (author, 2026-09-18) - lake levels and the drainage staircase.
#   * Every body in the reviewed contacts is INTERIOR FRESHWATER. None opens to the sea, so a
#     land sill is restored wherever the freshwater annotation ran to the shoreline.
#   * A lake's shore sits SLIGHTLY BELOW THE AVERAGE of the land it resides in - not at the
#     lowest shore, which an earlier version used and which drops an upland lake to coastal
#     height. LP had all seven bodies land on the same 66.2 m for exactly that reason.
#   * Elevation starts falling AT THE DRAIN POINT, not across the lake.
#   * For the Carrand system the author drew the flow explicitly, but Inkarnate cannot draw at
#     a fine enough scale and the channels arrive fragmentary. Lakes therefore sit at roughly
#     their local land elevation and the chain steps PROGRESSIVELY LOWER toward the falls.
LAKE_BELOW_MEAN_M = 35.0    # "slightly below the average of the land the lake resides in"
LAKE_SILL_PX = 3            # land sill restored between a lake and the sea
CHANNEL_INCISION_M = 30.0   # a drawn channel is a valley floor this far below its plain

# R12 (author, 2026-09-18) — lake levels and the drainage staircase.
#   * Every body in the reviewed contacts is INTERIOR FRESHWATER. None opens to the sea, so a
#     land sill is restored wherever the freshwater annotation ran to the shoreline.
#   * A lake's shore sits SLIGHTLY BELOW THE AVERAGE of the land it resides in -- not at the
#     lowest shore, which is what an earlier version used and which drops an upland lake to
#     coastal-plain height.
#   * Elevation starts falling AT THE DRAIN POINT, not across the lake.
#   * For the Carrand system the author drew the flow explicitly, but Inkarnate cannot draw at
#     a fine enough scale, so the channels arrive fragmentary. Lakes therefore sit at roughly
#     their local land elevation and the chain steps PROGRESSIVELY LOWER toward the falls.
LAKE_BELOW_MEAN_M = 35.0    # "slightly below the average of the land the lake resides in"
LAKE_SILL_PX = 3            # land sill restored between a lake and the sea
STAIR_STEP_M = 40.0         # minimum drop between consecutive lakes down a drainage chain

# R10 (author, 2026-09-18): components in the unruled 40-60% band were getting NO height at all --
# not crest, not lone peak, and excluded from hills -- so 4,896 px of drawn mountain ink rendered
# as flat plain (Maris held 3,804 of it, 92% left at plain height). Ruling: treat them as lone
# mountains CONNECTED to the nearest range by roughland/highland. They are mountain either way,
# and lone treatment asserts no range membership the author did not grant.
CONNECT_FRAC = 0.45         # corridor height as a fraction of the plain->hill-top span
CONNECT_WIDTH_STAMPS = 0.7


def fbm(shape, rng, base_px, octaves):
    """Fractal noise, unit variance, built one octave at a time to bound peak memory."""
    out = np.zeros(shape, np.float32)
    amp, scale = 1.0, float(base_px)
    for _ in range(octaves):
        layer = rng.standard_normal(shape).astype(np.float32)
        ndimage.gaussian_filter(layer, max(scale, 1.0), output=layer)
        sd = float(layer.std()) or 1.0
        out += (amp / sd) * layer
        amp *= 0.55
        scale *= 0.5
    return out / (float(out.std()) or 1.0)


def native_latitude(slug, meta, shape):
    """Latitude of every native pixel.

    For the equirectangular sheets the placement transform includes a rotation, so a native row
    is NOT a line of constant latitude and a row-linear approximation would smear the flattening
    across the wrong ground. Instead push a native INDEX array through the very same geometric
    steps Transform.apply uses -- reflect, rotate, crop, rescale -- read off the world row each
    native pixel lands on, and scatter that latitude back. Reusing the shipped geometry avoids a
    second, divergent implementation of the transform.
    """
    import sys
    sys.path.insert(0, str(PROJECT / "ChatGPT/physical_model/scripts"))
    import c1_registration_review_v1 as geom

    if slug == "polnaria":
        fit = json.loads((PROJECT / "v3_new_world/modeling/intermediates/rf1/"
                          "polnaria_20260918_v4/fit2/polnaria_fit.json").read_text(encoding="utf-8"))["fitted"]
        cx, cy = fit["center_xy"]; ppd = fit["px_per_deg_colat"]
        yy, xx = np.indices(shape, dtype=np.float32)
        colat = np.hypot(yy - cy, xx - cx) / ppd
        return (-(90.0 - colat)).astype(np.float32)

    t = json.loads((PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/"
                    "refit_drymatched_20260918" / slug / "candidate_transform.json"
                    ).read_text(encoding="utf-8"))
    Hr, Wr = t["reduced_shape"]
    idx = np.arange(1, Hr * Wr + 1, dtype=np.int32).reshape(Hr, Wr)   # 1-based; 0 = outside
    a = idx[:, ::-1] if t["reflect"] else idx
    a = geom.rotate_nearest(a, t["rotation_deg"])
    y0, y1, x0, x1 = t["crop_yxyx"]
    a = geom.nearest_resize(a[y0:y1, x0:x1], tuple(t["scaled_shape"]))
    oy, ox = t["offset_yx"]
    NY = t["world_shape"][0]
    rows = np.arange(a.shape[0]) + oy
    lat_rows = 84.375 - (rows + 0.5) * (168.75 / NY)
    LAT = np.repeat(lat_rows[:, None], a.shape[1], 1).astype(np.float32)
    flat = np.full(Hr * Wr + 1, np.nan, np.float32)
    ok = a > 0
    flat[a[ok]] = LAT[ok]
    lat_red = flat[1:].reshape(Hr, Wr)
    miss = np.isnan(lat_red)
    if miss.any():                      # native pixels no world cell sampled
        _, ind = ndimage.distance_transform_edt(miss, return_indices=True)
        lat_red = lat_red[tuple(ind)]
    return geom.nearest_resize(lat_red, shape).astype(np.float32)


def load(slug):   # noqa: C901
    z = np.load(RANGES / f"{slug}_ranges.npz", allow_pickle=False)
    meta = json.loads(str(z["_meta"]))
    if slug == "polnaria":
        m = np.load(PROJECT / "v3_new_world/modeling/intermediates/rf1/"
                    "polnaria_20260918_v5/polnaria_rf1_masks.npz", allow_pickle=False)
        land, hill = m["land"], m["hill"]
        lakes = np.zeros_like(land)
        drain = None
        rift = np.zeros_like(land)
    else:
        gen = meta["generation"]
        # R3 is explicit that `foot` is a geometric MOUNTAIN-INK FRINGE and must never be given
        # an automatic terrain lift. The authored rough country is `hill`, plus R4's confirmed
        # `inner_foothills`. An earlier version of this script lifted `foot` and so raised a
        # fringe that the author never drew.
        rf = (PROJECT / "ChatGPT/physical_model/outputs" / gen / slug / "resolved_fields.npz")
        m = np.load(rf, allow_pickle=False)
        land, lakes, rift = m["land"], m["lakes"], m["rift"]
        hill = m["hill"] | m["inner_foothills"]
        drain = m["drain"] if "drain" in m else None
        # R13: the author circled two northern water bodies on LP in `l+P fjord circles.png` as
        # FJORDS open to the ocean, not lakes. This is a targeted data override of two identified
        # bodies -- the R12 lake rules themselves are unchanged. Matched by proportional position
        # within the land bounding box: loop 1 -> body 1 (5 px), loop 3 -> body 2 (35 px).
        ov = PROJECT / "v3_new_world/modeling/intermediates/rf1" / f"{slug}_fjord_override.npz"
        if ov.exists():
            with np.load(ov, allow_pickle=False) as o:
                fj = o["fjord"]
            lakes = lakes & ~fj
            land = land & ~fj          # open water: sea, not land
    return z, meta, land, hill, lakes, rift, drain


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--output", required=True, type=Path)
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)

    z, meta, land, hill, lakes, rift, drain = load(a.slug)
    rid = z["range_id"]; range_mnt = z["range_mnt"]; lone_mnt = z["lone_mnt"]; amb = z["amb_mnt"]
    ppd = meta["native_px_per_deg"]
    km_px = KM_PER_DEG / ppd
    stamp_px = meta["characteristic_stamp_px"]
    stamp_w = meta["characteristic_stamp_width_px"]
    widths = {r["range_id"]: r["width_in_stamps"] for r in meta["ranges"]}
    passes_by_range = {r["range_id"]: r["pass_widths_px"] for r in meta["ranges"]}

    # --- plains -----------------------------------------------------------------------------
    d_coast = ndimage.distance_transform_edt(land) * km_px
    plain = (PLAIN_SHORE_M + PLAIN_RISE_M * (1.0 - np.exp(-d_coast / PLAIN_SCALE_KM))).astype(np.float32)
    del d_coast
    h = np.where(land, plain, 0.0).astype(np.float32)

    mnt = range_mnt | lone_mnt | amb

    # --- ranges: per-range ceiling from width in stamps --------------------------------------
    sigma = max(1.0, 0.6 * stamp_w)
    dens = ndimage.gaussian_filter(range_mnt.astype(np.float32), sigma)
    if range_mnt.any():
        p90 = float(np.percentile(dens[range_mnt], 90))
        dens = np.clip(dens / max(p90, 1e-6), 0, 1)
    rows = []
    objs = ndimage.find_objects(rid)
    for r_id in sorted(widths):
        sl = objs[r_id - 1]
        if sl is None:
            continue
        sub_r = rid[sl] == r_id
        ink = sub_r & range_mnt[sl]
        if not ink.any():
            continue
        w = max(widths[r_id] or 0.0, 1e-3)
        hmax = CEIL_M * np.clip(w / WIDTH_REF_STAMPS, WIDTH_FLOOR, 1.0) ** WIDTH_EXP
        de = ndimage.distance_transform_edt(ink)
        shape = de / max(float(de.max()), 1e-6)
        p_sub = plain[sl]
        crest = p_sub + (hmax - p_sub) * (dens[sl] ** 0.9) * np.minimum(1.25 * shape ** 0.55, 1.0)
        cur = h[sl]
        h[sl] = np.where(ink, np.maximum(cur, crest), cur)
        rows.append({"range_id": r_id, "width_in_stamps": round(w, 2),
                     "range_ceiling_m": round(float(hmax), 1),
                     "achieved_max_m": round(float(np.where(ink, h[sl], 0).max()), 1),
                     "passes": len(passes_by_range.get(r_id, []))})

    # R10: ambiguous ink takes the lone-mountain treatment.
    lone_all = lone_mnt | amb

    # --- R10: connect ambiguous peaks to the nearest range with roughland/highland ------------
    # A corridor of elevated rough ground from each ambiguous component to the nearest range, so
    # the peak reads as detached-but-related rather than marooned on bare plain. The corridor is
    # raised to a fraction of the hill band, never to crest height, and is applied with max().
    if amb.any() and (range_mnt.any() or (rid > 0).any()):
        rngmask = range_mnt | (rid > 0)
        _, rind = ndimage.distance_transform_edt(~rngmask, return_indices=True)
        alab, an = ndimage.label(amb, structure=S8)
        corridor = np.zeros(h.shape, bool)
        cw = max(2, int(CONNECT_WIDTH_STAMPS * stamp_w))
        for ci in range(1, an + 1):
            ys, xs = np.where(alab == ci)
            if not len(ys):
                continue
            sy, sx = int(ys.mean()), int(xs.mean())
            ty, tx = int(rind[0, sy, sx]), int(rind[1, sy, sx])
            steps = max(abs(ty - sy), abs(tx - sx)) + 1
            ly = np.linspace(sy, ty, steps).astype(int)
            lx = np.linspace(sx, tx, steps).astype(int)
            corridor[ly, lx] = True
        corridor = ndimage.binary_dilation(corridor, S8, iterations=cw) & land & ~mnt
        if corridor.any():
            target = plain + CONNECT_FRAC * (HILL_TOP_M - plain)
            h = np.where(corridor, np.maximum(h, target), h)
        del alab, rind, corridor, rngmask

    # --- lone peaks: prominence and steepness grow with distance from any range -------------
    if lone_all.any():
        d_range = ndimage.distance_transform_edt(~(range_mnt | (rid > 0))) * km_px
        ll, ln = ndimage.label(lone_all, structure=S8)
        la = np.bincount(ll.ravel(), minlength=ln + 1).astype(np.float64); la[0] = 0
        de = ndimage.distance_transform_edt(lone_all)
        mx = ndimage.maximum(de, ll, index=np.arange(1, ln + 1)) if ln else np.array([])
        mxf = np.concatenate([[1.0], np.maximum(mx, 1e-6)])
        far_c = ndimage.mean(np.clip(d_range / LONE_FAR_KM, 0, 1), ll, index=np.arange(1, ln + 1)) if ln else np.array([])
        farf = np.concatenate([[0.0], np.asarray(far_c, float)])
        peak = (LONE_BASE_M + LONE_SPAN_M * np.sqrt(np.clip(la / max(stamp_px, 1.0), 0, 4))) * (1.0 + LONE_FAR_GAIN * farf)
        expo = 0.80 - 0.25 * farf
        prof = np.power(np.clip(de / mxf[ll], 0, 1), expo[ll], where=lone_all, out=np.zeros_like(de))
        hl = plain + (np.clip(peak[ll], 0, CEIL_M) - plain) * prof
        h = np.where(lone_all, np.maximum(h, hl), h)
        del d_range, ll, de, prof, hl

    # --- hills: one roughness continuum (R7-6) ----------------------------------------------
    hill_only = hill & ~mnt & land
    rough = np.zeros_like(h)
    if hill_only.any():
        hs = max(1.0, 0.35 * stamp_w)
        hd = ndimage.gaussian_filter(hill_only.astype(np.float32), hs)
        hp = float(np.percentile(hd[hill_only], 90))
        hd = np.clip(hd / max(hp, 1e-6), 0, 1)
        rough = hd
        hh = plain + (HILL_TOP_M - plain) * hd
        h = np.where(hill_only, np.maximum(h, hh), h)

    # --- apron (derivation 11): carry high ground outward so plain and mountain are not
    # separated by a cliff. h(x) = max over sources of (h_src - s*d), source clipped to
    # plain + CAP. Done at quarter resolution with an octagonal chamfer -- orthogonal steps cost
    # s*d, diagonal s*d*sqrt(2) -- because a plain 3x3 dilation produces the diamond artifact
    # derivation 11 warns about. Without this LP put only 4.1% of land in 500-1500 m against
    # v6's 22%: the plains formula tops out near 330 m and the mountains start at 2 km.
    APRON_S_M_PER_KM, APRON_CAP_M = 14.0, 800.0
    q = 4
    src = np.where(land, np.minimum(h, plain + APRON_CAP_M), 0.0).astype(np.float32)
    aq = src[::q, ::q].copy()
    lq = land[::q, ::q]
    kmq = km_px * q
    step_o = APRON_S_M_PER_KM * kmq
    step_d = step_o * np.sqrt(2.0)
    plus = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)
    for _ in range(int(APRON_CAP_M / max(step_o, 1e-6)) + 2):
        cand = np.maximum(ndimage.grey_dilation(aq, footprint=plus) - step_o,
                          ndimage.grey_dilation(aq, footprint=S8) - step_d)
        new = np.maximum(aq, np.where(lq, cand, 0.0))
        if not np.any(new > aq + 1e-3):
            aq = new
            break
        aq = new
    # Each iteration drops step_o metres, so the raw result is terraced at that interval --
    # 126 m on LP at quarter resolution, clearly visible as concentric steps in the lowlands.
    # The apron is a smooth decay by construction, so smoothing at the working resolution
    # removes the quantisation without changing what it represents. It can only lower the
    # apron, and the apron is applied with a max() against the real terrain, so peaks are safe.
    aq = ndimage.gaussian_filter(aq, 1.6)
    ap = np.repeat(np.repeat(aq, q, 0), q, 1)[:h.shape[0], :h.shape[1]]
    ap = ndimage.gaussian_filter(ap, q * 0.6)
    if ap.shape != h.shape:
        pad = np.zeros_like(h); pad[:ap.shape[0], :ap.shape[1]] = ap; ap = pad
    h = np.where(land, np.maximum(h, ap), h)
    del src, aq, ap, lq

    # --- Riftlands (canon, derivation 11) with an R9 fractal rim -----------------------------
    if rift.any():
        # Perturb the drawn circle's boundary with fractal noise on its signed distance field,
        # then re-threshold. This moves the coastline of the basin without deforming anything
        # else, and the displacement scales with the basin's own size so small rifts are not
        # shredded. Fixed seed, so the edge is reproducible.
        rng = np.random.default_rng(SEED)
        inside = ndimage.distance_transform_edt(rift)
        outside = ndimage.distance_transform_edt(~rift)
        sdf = outside - inside                       # <0 inside, >0 outside
        r_mean = float(np.sqrt(rift.sum() / np.pi))
        amp = RIFT_EDGE_FRAC * r_mean
        n = fbm(rift.shape, rng, max(r_mean * 0.35, 4.0), RIFT_OCTAVES)
        rift_f = (sdf + n * amp) < 0
        rift_f = ndimage.binary_opening(rift_f, S8, iterations=2)
        rift_f = ndimage.binary_closing(rift_f, S8, iterations=2)
        if not rift_f.any():
            rift_f = rift
        del sdf, inside, outside, n
        # Canon: floor below sea level, and a raised rim standing over the surrounding plain.
        rim = ndimage.binary_dilation(rift_f, S8, iterations=max(3, int(0.12 * r_mean))) & ~rift_f
        h = np.where(rim & land, np.maximum(h, plain + RIFT_RIM_M), h)
        h = np.where(rift_f, RIFT_FLOOR_M, h)
        rift = rift_f
        del rim

    # --- passes and valleys: lower the gaps (R7-4) -------------------------------------------
    gaps = (rid > 0) & ~mnt & land
    n_sad = n_nar = 0
    if gaps.any():
        gl, gn = ndimage.label(gaps, structure=S8)
        ga = np.bincount(gl.ravel(), minlength=gn + 1); ga[0] = 0
        # a gap's own width; wide -> saddle pass (broad transit), narrow -> ordinary pass
        gd = ndimage.distance_transform_edt(gaps)
        gw = ndimage.maximum(gd, gl, index=np.arange(1, gn + 1)) if gn else np.array([])
        wide_px = 1.0 * stamp_w
        for gi in range(1, gn + 1):
            if ga[gi] < 0.10 * stamp_px:
                continue
            gm = gl == gi
            ring = ndimage.binary_dilation(gm, S8, iterations=max(2, int(0.25 * stamp_w))) & ~gm & (h > 0)
            if not ring.any():
                continue
            approach = float(np.percentile(h[ring], 40))
            flank = float(np.percentile(h[ring], 90))
            saddle = approach + SADDLE_FRAC * (flank - approach)
            wide = (2 * float(gw[gi - 1])) >= wide_px
            target = saddle * (0.80 if wide else 1.0)   # a broad transit sits lower than a notch
            h[gm] = np.minimum(h[gm], np.maximum(target, plain[gm]))
            n_sad += int(wide); n_nar += int(not wide)
        del gl, gd

    # --- R8 progressive polar flattening (north only; Polnaria takes its uniform 20%) --------
    if a.slug == "polnaria":
        flat_land = flat_max = 0.0
        south_unflattened = 0.0
    else:
        lat = native_latitude(a.slug, meta, h.shape)
        flat_pct = np.where(lat > 0.0,
                            np.clip(FLATTEN_MAX_PCT * (lat - FLATTEN_ZERO_LAT)
                                    / (NORTH_ANCHOR_LAT - FLATTEN_ZERO_LAT), 0.0, FLATTEN_MAX_PCT),
                            0.0).astype(np.float32)
        h = h * (1.0 - flat_pct / 100.0)
        flat_land = float(flat_pct[land].mean())
        flat_max = float(flat_pct[land].max()) if land.any() else 0.0
        # southern land that neither rule covers, reported not assumed
        south_unflattened = float((lat[land] < -70.0).mean()) if land.any() else 0.0
        del lat, flat_pct

    # --- R9: blend lone-peak skirts into the surrounding hill and plain ----------------------
    # The lone-peak profile meets the plain abruptly, which rendered as a collar or ring around
    # each peak. Smoothing a skirt band -- never the peak itself -- grades the join without
    # touching summit heights.
    if lone_all.any():
        reach = max(3, int(LONE_SKIRT_STAMPS * stamp_w))
        skirt = ndimage.binary_dilation(lone_all, S8, iterations=reach) & ~lone_all & land
        if skirt.any():
            d_out = ndimage.distance_transform_edt(~lone_all)
            w = np.clip(1.0 - np.abs(d_out - reach * 0.45) / (reach * 0.55), 0.0, 1.0)
            w = np.where(skirt, w, 0.0).astype(np.float32)
            hsm = ndimage.gaussian_filter(h, max(2.0, 0.35 * stamp_w))
            h = (1.0 - w) * h + w * hsm
            del d_out, w, hsm
        del skirt

    # --- lakes: level surfaces on a descending staircase (R11 + R12) -------------------------
    lake_rows = []
    lake_removed = 0
    n_chan = 0
    if lakes.any():
        # R12a: restore a land sill. The freshwater annotation runs to the shoreline in places,
        # leaving lake and sea edge-adjacent with ZERO land between (LP: 10,116 edge-sharing
        # cells). Any D8 routing would drain the basin straight to the ocean instead of over its
        # drawn outlet. Pull the lake back until a sill exists; interior geometry is untouched.
        sea_near = ndimage.binary_dilation(~land, S8, iterations=LAKE_SILL_PX)
        sealed = lakes & ~sea_near
        slab, sn = ndimage.label(sealed, structure=S8)
        sar = np.bincount(slab.ravel(), minlength=sn + 1); sar[0] = 0
        sealed &= (sar >= 200)[slab]
        lake_removed = int(lakes.sum() - sealed.sum())
        lakes = sealed
        del sea_near, slab, sealed

    if lakes.any():
        llab, ln = ndimage.label(lakes, structure=S8)
        idx = np.arange(1, ln + 1)
        areas = np.bincount(llab.ravel(), minlength=ln + 1); areas[0] = 0

        # R12b: level = mean plain of the land the lake sits in, minus a little. Measured on a
        # ring of surrounding land, so it reflects the country the lake resides in rather than
        # the lake's own lowest corner.
        rw = max(4, int(0.25 * stamp_w))
        ring = ndimage.binary_dilation(lakes, S8, iterations=rw) & land & ~lakes
        _, ind = ndimage.distance_transform_edt(~lakes, return_indices=True)
        rlab = np.where(ring, llab[tuple(ind)], 0)
        del ind
        means = np.asarray(ndimage.mean(plain, rlab, index=idx), dtype=float) if ln else np.zeros(0)
        means = np.where(np.isfinite(means), means, 0.0)
        level = means - LAKE_BELOW_MEAN_M

        # R12c: EVERY lake sits at its own local land level -- the author: "they should all
        # have shorelines at an elevation roughly the same as the land they sit in". An earlier
        # version forced a global staircase across all bodies and pushed LP body 7 to 317 m
        # with its surrounding land at 109 m: a lake standing 208 m above its own shore. The
        # progressive lowering belongs to the CHANNELS CONNECTING them, not to the lakes.
        lut = np.concatenate([[0.0], np.maximum(level, 0.0)])
        h = np.where(lakes, lut[llab].astype(np.float32), h)

        # The drawn channel system descends from the lake it leaves toward the falls. The
        # channels arrive fragmentary because Inkarnate cannot draw at this scale, so each
        # connected channel run is graded by its own distance to the falls rather than traced.
        fx = fy = None
        try:
            st = json.loads((PROJECT / "ChatGPT/physical_model/outputs" / meta["generation"] /
                             a.slug / f"intermediates/rf1/{a.slug}_rf1_stats.json"
                             ).read_text(encoding="utf-8"))
            f = st.get("falls_xy")
            if f:
                fx, fy = f
        except Exception:
            pass
        n_chan = 0
        if drain is not None and drain.any():
            # A drawn channel is a valley floor a little below the land it crosses, descending
            # toward the falls -- NOT a gorge. An earlier version took each run's head from the
            # local terrain maximum and dropped 90 m below it, cutting a mean 152 m and up to
            # 462 m, with 4,565 cells pushed under 20 m. The channel now sits a fixed modest
            # incision below the local plain, and is then forced to descend toward the falls by
            # a running minimum, so it never flows uphill.
            ch = drain & land & ~lakes
            clab, cn = ndimage.label(ch, structure=S8)
            yy, xx = np.indices(h.shape)
            for ci in range(1, cn + 1):
                seg = clab == ci
                k = int(seg.sum())
                if k < 50:
                    continue
                ys, xs = np.where(seg)
                base = plain[seg] - CHANNEL_INCISION_M
                if fx is not None:
                    dd = np.hypot(ys - fy, xs - fx)
                else:
                    dd = -plain[seg]
                o = np.argsort(-dd)                 # far from falls first
                prof = np.minimum.accumulate(base[o]).astype(np.float32)
                out = np.empty(k, np.float32)
                out[o] = prof
                h[ys, xs] = np.minimum(h[ys, xs], np.maximum(out, 2.0))
                n_chan += 1
            del yy, xx, clab

        for r, i in enumerate(np.argsort(-areas[idx])[:8]):
            lake_rows.append({"body": int(idx[i]), "cells": int(areas[idx[i]]),
                              "land_mean_m": round(float(means[i]), 1),
                              "surface_m": round(float(level[i]), 1)})
        del llab, ring, rlab
    h = np.clip(h, -400.0, CEIL_M)
    h = np.where(land, h, 0.0)
    pre = None
    if a.slug in ICE_FACTOR:
        pre = float(h[land].mean())
        h *= ICE_FACTOR[a.slug]
        h[~land] = 0.0

    lm = h[land]
    rift_px = int(rift.sum())
    stats = {"mean_m": round(float(lm.mean()), 1), "max_m": round(float(h.max()), 1),
             "p99_9_m": round(float(np.percentile(lm, 99.9)), 1),
             "bands_pct": {"<500": round(100 * float((lm < 500).mean()), 2),
                           "500-1500": round(100 * float(((lm >= 500) & (lm < 1500)).mean()), 2),
                           "1500-3000": round(100 * float(((lm >= 1500) & (lm < 3000)).mean()), 2),
                           ">3000": round(100 * float((lm >= 3000).mean()), 2)},
             "ranges": rows, "saddle_passes": n_sad, "narrow_passes": n_nar,
             "ice_factor": ICE_FACTOR.get(a.slug), "mean_before_ice_m": pre,
             "km_per_px": round(km_px, 4), "stamp_px": stamp_px, "rift_px": rift_px,
             "polar_flattening_pct": {"mean_over_land": round(flat_land, 3),
                                      "max_over_land": round(flat_max, 2),
                                      "north_anchor_lat": NORTH_ANCHOR_LAT,
                                      "zero_at_lat": FLATTEN_ZERO_LAT,
                                      "pct_per_deg": round(FLATTEN_PER_DEG, 4),
                                      "land_frac_south_of_70S_unflattened": round(south_unflattened, 4)},
             "hill_mask": "authored hill | inner_foothills (NOT the foot fringe)",
             "ambiguous_px_as_lone": int(amb.sum()),
             "lakes": {"cells": int(lakes.sum()), "sealed_off_px": lake_removed,
                       "sill_px": LAKE_SILL_PX, "below_land_mean_m": LAKE_BELOW_MEAN_M,
                       "channel_incision_m": CHANNEL_INCISION_M, "bodies": lake_rows,
                       "channel_runs_graded": n_chan,
                       "treatment": "R12: every lake level at its surrounding-land mean "
                       "minus 35 m and sealed from the sea; the drawn CHANNELS descend toward "
                       "the falls. "
                       "L3 carries the surface only; L8 sets outflows and beds"},
             "stamp_scale_source": meta["stamp_scale_source"]}
    out = {"producer": Path(__file__).name, "slug": a.slug,
           "authority": "AUTHOR_RULINGS_2026-09-18_R7.md; derivation 11 relations; R6-1 for Polnaria",
           "not_applied": ["fluvial stream-power", "ridged dissection", "hillslope diffusion",
                           "droplet texture", "cliffs"],
           # "apron grassfire" was wrongly listed under not_applied through v11 (S5 audit F14):
           # this script DOES apply the derivation-11 apron. Corrected 2026-09-19.
           "applied_note": "apron grassfire IS applied (derivation 11 relation)",
           "status": "PRE-EROSION proposal; not comparable to post-erosion v6 statistics",
           "stats": stats}
    np.save(a.output / f"{a.slug}_elev_r7.npy", h)
    np.savez_compressed(a.output / f"{a.slug}_elev_r7_aux.npz", rough=rough.astype(np.float32),
                        lakes=lakes, rift=rift, _meta=np.array(json.dumps(out)))
    (a.output / f"{a.slug}_elev_r7.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    b = stats["bands_pct"]
    print(f"{a.slug:16} mean {stats['mean_m']:7.1f}  max {stats['max_m']:7.1f}  "
          f"<500 {b['<500']:5.1f}  .5-1.5k {b['500-1500']:5.1f}  1.5-3k {b['1500-3000']:5.1f}  "
          f">3k {b['>3000']:5.2f}  saddles {n_sad:3d} narrow {n_nar:3d}")


if __name__ == "__main__":
    main()
