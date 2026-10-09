#!/usr/bin/env python3
"""l3_fjord_mouth_v1.py -- R116-4: open LP's two R13 fjords with a natural mouth through the R12 sill (Agent N2,
2026-10-01; PROPOSED for installation in v3_new_world/modeling/scripts/).

    python l3_fjord_mouth_v1.py --slug lp \
        --heights ../intermediates/rf1/drainage_integrity_<base>_lp/lp_elev_integrity.npy \
        --partition partition_<base>_lp --fjord-regions ../intermediates/rf1/fjord_regions_20260926_v2_lp \
        --width-km 4 --expect-bodies 2 \
        --out ../intermediates/rf1/fjord_mouth_<tag>_lp --out-partition ../intermediates/rf1/partition_<tag>_lp \
        [--alt-widths 2,6] [--pub-dir S12_fjord_mouth]

R13 set two LP water bodies "open to the ocean" (the override mask); R12's 3-px land sill, restored wherever a lake
annotation ran to the shore, still closes both (every partition since v3: a 2-3 cell strip; the ledger v2 gate
fjords_connected = false). R116-4 (ADQ-181 a): "each gets a natural mouth cut through the 4.6-6.7 km R12 sill that still
closes it, a narrow channel at the shortest crossing with the land graded down to it; the bathymetry stage gives each
mouth a submerged sill". Built like the clip-coast completion (R114-6): cells turned to water, the shore graded, the
integrity pass windowed (D29), a splice (l3_clip_coast_splice_v2 reads this producer's outputs).

PER FJORD BODY (a cls-1 component whose 4-connected water does not reach the main ocean):
1. THE CROSSING. Physical distance (km; the local cell steps -- LP's cells are ~1.36 km N-S by 0.38-0.49 km E-W at the
   fjords) from every edge cell of the body to the nearest main-ocean cell; the shortest straight crossing whose line
   touches no lake / authored channel (cls 2 / 3) and no locked class (range 4, lone 5, authored pass 7, pass corridor 9,
   rift 10) is taken; ties go to the lower former land on the line. The next candidates are reported.
2. THE CHANNEL [PROPOSED width]. The land cells within W/2 of the crossing segment (extended W/2 + one cell into both
   waters) turn to water with the FJORD identity (cls 1: the mouth is the fjord's own; lake / valley / corridor ids 0;
   height 0.0, the sea value). The body, the channel and the main ocean must then be ONE 4-connected water body.
3. THE GRADE ("the land graded down to it"). On the gradable classes (hill 6, valley 8, margin 11, plain 12) within the
   grade reach D of the new channel (the natural profile's rise distance, clipped to 1-3 x the width), the height is
   lowered toward LP's NATURAL FJORD-COAST PROFILE -- height vs distance to water on the fjord-region land
   (fjord_regions_20260926_v2_lp, the R94 Norway-calibrated fjord upland) within PROFILE_RADIUS_KM of the mouth,
   quantiles QS -- at the cell's distance to the new channel, with the clip-coast grade's form: target = P_q(d) + the
   local high-pass (texture kept), q = clip(0.5 + 0.18 n, 0.25, 0.9) from seeded smooth noise, weight
   1 - smoothstep(d / D); only lowering (ground already at or below the profile, e.g. an existing low coast, is left);
   land stays >= 1 m. The result is a saddle in the sill ridge falling to the channel.
4. THE RECORD FOR THE BATHYMETRY STAGE (R116-4: "the bathymetry stage gives each mouth a submerged sill"; Worker B1
   designs that contract): the centreline (native and lat/lon, fjord end -> sea end), the width, the length through
   land, the THRESHOLD (the cross-section of channel cells through the former sill crest, each with its former land
   height), a fjord point and a sea point (water cells 2 W beyond each end, for the master connectivity check).
GATES (refused if red): the expected number of bodies opened; each body 4-connected to the main ocean afterwards; heights
changed only in the mouth zones; the partition changed only on channel cells; land never raised; no locked-class cell
changed; no new water within LAKE_GUARD cells of a lake or authored channel; no lake-sea contact anywhere (R12 holds);
the new shore <= 1,100 m (R107-7); no new land fragment; the channel at the sea value.
OUTPUTS: <slug>_elev_fjordmouth.npy, _fjordmouth_channel.npy, _fjordmouth_zones.npy (k = mouth k's zone, 255 = the
channel), one window per mouth for l3_drainage_integrity_v4 --origin, the partition generation, report.json, a plate per
mouth (before | after at the proposed width | the alternative widths; the width and the threshold annotated).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

_PARENTS = Path(__file__).resolve().parents
_CAND = _PARENTS[3] if len(_PARENTS) > 3 else Path(__file__).resolve().parent
PROJECT = _CAND if (_CAND / "v3_new_world").exists() else Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
SCRIPTS = PROJECT / "v3_new_world/modeling/scripts"
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PUB_ROOT = PROJECT / "Review/overlays and ai output"
if str(SCRIPTS) not in sys.path:
    sys.path.append(str(SCRIPTS))
import cearoi_seeds_v1 as SS  # noqa: E402
import cearoi_s12_sheet_geom_v3 as G3  # noqa: E402

SEED = 20260918
SCHEMA = "r116_4_fjord_mouth_v1"
WIDTH_KM = 4.0                       # [PROPOSED] the channel width (runbook / report: the Norwegian sill-constriction range)
ALT_WIDTHS = (2.0, 6.0)              # shown on the plates only
LOCKED = (4, 5, 7, 9, 10)            # range, lone, authored pass, pass corridor, rift: never cut, never graded
GRADABLE = (6, 8, 11, 12)            # hill, valley, margin, plain
LAKE_GUARD = 3                       # no new water within this many cells (8-neighbour) of a lake / authored channel
PROFILE_RADIUS_KM = 150.0
PROFILE_BIN_KM = 0.5
PROFILE_DMAX_KM = 30.0
D_GRADE_MIN_W, D_GRADE_MAX_W = 1.0, 3.0   # the grade reach D: the profile's rise distance clipped to [1, 3] x the width
D_GRADE_CLIP = (D_GRADE_MIN_W * 2.0, D_GRADE_MAX_W * 8.0)   # the box margins (km) for any width in 2..8 km
WIN_PAD = 16
ZONE_PAD = 3
SEARCH_PAD = 60
N_CANDIDATES = 5
QS = (0.25, 0.5, 0.75, 0.9)
CLIFF_CAP_M = 1100.0
MIN_FRAGMENT_CELLS = 20
S4 = ndimage.generate_binary_structure(2, 1)
S8 = np.ones((3, 3), bool)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 22), b""):
            h.update(c)
    return h.hexdigest()


def resolve(name):
    p = Path(name)
    return p if p.exists() else RF / name


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def profile(dist, z, sample, dbin, dmax):
    edges = np.arange(0.0, dmax + dbin, dbin)
    rows = []
    for a, b in zip(edges[:-1], edges[1:]):
        m = sample & (dist >= a) & (dist < b)
        if m.sum() >= 5:
            rows.append([0.5 * (a + b)] + [float(np.quantile(z[m], q)) for q in QS] + [int(m.sum())])
    return np.array(rows) if rows else np.zeros((0, len(QS) + 2))


def seg_dist_km(Y, X, a, b, sy, sx):
    """Physical distance (km) of cell centres (Y, X) to the segment a-b (cell coordinates)."""
    py, px = Y * sy, X * sx
    ay, ax, by_, bx = a[0] * sy, a[1] * sx, b[0] * sy, b[1] * sx
    vy, vx = by_ - ay, bx - ax
    L2 = vy * vy + vx * vx
    t = np.clip(((py - ay) * vy + (px - ax) * vx) / max(L2, 1e-12), 0.0, 1.0)
    return np.hypot(py - (ay + t * vy), px - (ax + t * vx)), t


def find_crossings(body, ocean_main, cls, land, z, sy, sx, box):
    """Candidate straight crossings from the body's edge to the main ocean, shortest first (module docstring, step 1)."""
    y0, y1, x0, x1 = box
    bw = body[y0:y1, x0:x1]
    ow = ocean_main[y0:y1, x0:x1]
    d, inds = ndimage.distance_transform_edt(~ow, sampling=(sy, sx), return_indices=True)
    edge = bw & ndimage.binary_dilation(~bw, S4)
    ey, ex = np.nonzero(edge)
    order = np.lexsort((ex, ey, d[ey, ex]))
    out, seen = [], set()
    for i in order:
        fy, fx = int(ey[i]), int(ex[i])
        oy, ox = int(inds[0][fy, fx]), int(inds[1][fy, fx])
        if (fy, fx) in seen:
            continue
        seen.add((fy, fx))
        t = np.linspace(0.0, 1.0, 129)
        ly = np.rint(fy + (oy - fy) * t).astype(int) + y0
        lx = np.rint(fx + (ox - fx) * t).astype(int) + x0
        cc = cls[ly, lx]
        lc = land[ly, lx]
        bad = bool(np.isin(cc, (2, 3)).any() or np.isin(cc[lc], LOCKED).any())
        out.append(dict(d_km=round(float(d[fy, fx]), 4), fjord_cell=[fy + y0, fx + x0], ocean_cell=[oy + y0, ox + x0],
                        max_land_m=round(float(np.asarray(z)[ly, lx][lc].max()), 1) if lc.any() else 0.0,
                        line_classes=sorted({int(c) for c in cc}), usable=not bad))
        if sum(1 for c in out if c["usable"]) >= 4 * N_CANDIDATES:
            break
    use = [c for c in out if c["usable"]]
    use.sort(key=lambda c: (c["d_km"], c["max_land_m"], c["fjord_cell"][0], c["fjord_cell"][1]))
    return use


def build_channel(c, width_km, land, sy, sx, H, W):
    """The channel cells (land within W/2 of the extended crossing) and its geometry."""
    f = np.array(c["fjord_cell"], float)
    o = np.array(c["ocean_cell"], float)
    v = np.array([(o[0] - f[0]) * sy, (o[1] - f[1]) * sx])
    L = float(np.hypot(*v))
    u = v / max(L, 1e-9)
    ext = width_km / 2 + max(sy, sx)
    a = f - np.array([u[0] * ext / sy, u[1] * ext / sx])
    b = o + np.array([u[0] * ext / sy, u[1] * ext / sx])
    ry = int(np.ceil((width_km / 2 + ext) / sy)) + 3
    rx = int(np.ceil((width_km / 2 + ext) / sx)) + 3
    y0, y1 = max(0, int(min(a[0], b[0])) - ry), min(H, int(max(a[0], b[0])) + ry + 1)
    x0, x1 = max(0, int(min(a[1], b[1])) - rx), min(W, int(max(a[1], b[1])) + rx + 1)
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    dist, _ = seg_dist_km(Y, X, a, b, sy, sx)
    ch = np.zeros((H, W), bool)
    ch[y0:y1, x0:x1] = (dist <= width_km / 2) & land[y0:y1, x0:x1]
    return ch, dict(f=f, o=o, u=u, a=a, b=b, length_km=L)


def grade_mouth(slug, mid, z, chan, water_old, land_after, cls, region, sy, sx, box, log, width_km):
    """The grade (module docstring, step 3). Returns the new heights on the box and the record."""
    y0, y1, x0, x1 = box
    zb = np.asarray(z[y0:y1, x0:x1], np.float64)
    ch = chan[y0:y1, x0:x1]
    wo = water_old[y0:y1, x0:x1]
    la = land_after[y0:y1, x0:x1]
    cb = cls[y0:y1, x0:x1]
    d_old = ndimage.distance_transform_edt(~wo, sampling=(sy, sx))
    d_new = ndimage.distance_transform_edt(~ch, sampling=(sy, sx))
    # the natural fjord-coast profile: fjord-region land, distance to the old water, inside PROFILE_RADIUS_KM of the
    # channel, not in the zone being graded
    cy, cx = np.nonzero(ch)
    my, mx = cy.mean(), cx.mean()
    Y, X = np.mgrid[0:zb.shape[0], 0:zb.shape[1]]
    rad = np.hypot((Y - my) * sy, (X - mx) * sx) <= PROFILE_RADIUS_KM
    reg = region[y0:y1, x0:x1] > 0 if region is not None else np.ones(zb.shape, bool)
    sample = la & (cb >= 4) & reg & rad & (d_old <= d_new)
    used_region = True
    if sample.sum() < 2000:
        sample = la & (cb >= 4) & rad & (d_old <= d_new)
        used_region = False
    prof = profile(d_old, zb, sample, PROFILE_BIN_KM, PROFILE_DMAX_KM)
    if prof.shape[0] < 4:
        raise SystemExit(f"REFUSED: {mid}: too few fjord-coast samples for a profile ({prof.shape[0]} bins)")
    p75 = prof[:, 3]
    plateau = float(np.max(p75))
    k = int(np.argmax(p75 >= 0.9 * plateau))
    D_g = float(np.clip(prof[k, 0], D_GRADE_MIN_W * width_km, D_GRADE_MAX_W * width_km))
    rq = SS.rng(SEED, slug, mid, SCHEMA, "grade_quantile")
    noise = ndimage.gaussian_filter(rq.standard_normal(zb.shape), 3.0)
    noise = (noise - noise.mean()) / (noise.std() or 1.0)
    q = np.clip(0.5 + 0.18 * noise, 0.25, 0.9)
    Pq = np.stack([np.interp(d_new, prof[:, 0], prof[:, 1 + i]) for i in range(len(QS))], -1)
    qs = np.array(QS)
    lo_i = np.clip(np.searchsorted(qs, q) - 1, 0, len(QS) - 2)
    t = (q - qs[lo_i]) / (qs[lo_i + 1] - qs[lo_i])
    T = np.take_along_axis(Pq, lo_i[..., None], -1)[..., 0] * (1 - t) + np.take_along_axis(Pq, (lo_i + 1)[..., None], -1)[..., 0] * t
    landb = la | ch
    hp = zb - ndimage.gaussian_filter(np.where(landb, zb, 0.0), 1.5) / np.maximum(ndimage.gaussian_filter(landb.astype(float), 1.5), 1e-6)
    hp = np.where(landb, hp, 0.0)
    w = 1.0 - smoothstep(d_new / D_g)
    # every gradable cell within the reach is graded toward the profile at its distance to the NEW channel: only
    # lowering, so a cell already at or below the natural profile (e.g. an existing coast) is left as it is
    gradable = la & np.isin(cb, GRADABLE) & (d_new < D_g)
    zn = zb - w * np.maximum(0.0, zb - (T + hp))
    zn = np.maximum(zn, np.minimum(zb, 1.0))
    zn = np.where(gradable, zn, zb)
    shore = la & ndimage.binary_dilation(ch, S8)
    prof_before = profile(d_new, zb, la & (d_new < d_old), PROFILE_BIN_KM, min(PROFILE_DMAX_KM, 3 * D_g))
    prof_after = profile(d_new, zn, la & (d_new < d_old), PROFILE_BIN_KM, min(PROFILE_DMAX_KM, 3 * D_g))
    rec = dict(D_grade_km=round(D_g, 2), natural_plateau_p75_m=round(plateau, 1), profile_bin_km=PROFILE_BIN_KM,
               profile_source="fjord-region land (R94 upland, fjord_regions)" if used_region else "all land (the fjord region had < 2,000 samples)",
               profile_samples=int(sample.sum()),
               natural_profile=[[round(float(v), 2) for v in r] for r in prof],
               mouth_profile_before=[[round(float(v), 2) for v in r] for r in prof_before],
               mouth_profile_after=[[round(float(v), 2) for v in r] for r in prof_after],
               cells_lowered=int((zn < zb - 1e-6).sum()), max_lowering_m=round(float((zb - zn).max()), 1),
               shore_cell_height_m=dict(before_max=float(zb[shore].max()) if shore.any() else None,
                                        after_max=float(zn[shore].max()) if shore.any() else None,
                                        after_p50=float(np.median(zn[shore])) if shore.any() else None),
               quantile_noise="q = clip(0.5 + 0.18 n, 0.25, 0.9), n = unit-variance gaussian(3 cells) noise",
               seeds=[SEED, slug, mid, SCHEMA, "grade_quantile"])
    log(f"   grade: D {D_g:.1f} km, profile {prof.shape[0]} bins ({rec['profile_source']}), lowered {rec['cells_lowered']} "
        f"cells (max {rec['max_lowering_m']} m); shore max {rec['shore_cell_height_m']['before_max']} -> {rec['shore_cell_height_m']['after_max']}")
    return zn.astype(np.float32), rec


def latlon(geo, ys, xs):
    la, lo, _ = geo.forward_cells(np.asarray(ys, np.float64), np.asarray(xs, np.float64))
    return la, lo


def mouth_record(mid, c, gm, chan, z0, geo, sy, sx, water_old, H, W, width_km):
    """The geometry the bathymetry stage needs (module docstring, step 4)."""
    f, o, u = gm["f"], gm["o"], gm["u"]
    n = max(2, int(np.ceil(gm["length_km"] / 0.25)) + 1)
    t = np.linspace(0.0, 1.0, n)
    cy_, cx_ = f[0] + (o[0] - f[0]) * t, f[1] + (o[1] - f[1]) * t
    la, lo = latlon(geo, cy_, cx_)
    # the threshold: the cross-section of channel cells through the former crest
    iy, ix = np.rint(cy_).astype(int), np.rint(cx_).astype(int)
    zl = np.where(chan[iy, ix], np.asarray(z0)[iy, ix], -np.inf)
    j = int(np.argmax(zl))
    crest = (cy_[j], cx_[j])
    yy, xx = np.nonzero(chan)
    along = ((yy - crest[0]) * sy) * u[0] + ((xx - crest[1]) * sx) * u[1]
    half = 0.5 * (abs(u[0]) * sy + abs(u[1]) * sx)            # half a cell's extent along the axis
    sel = np.abs(along) <= max(half, 0.5 * min(sy, sx))
    ty, tx = yy[sel], xx[sel]
    tla, tlo = latlon(geo, ty, tx)
    perp = np.array([-u[1], u[0]])
    across = ((ty - crest[0]) * sy) * perp[0] + ((tx - crest[1]) * sx) * perp[1]
    cell_perp = abs(perp[0]) * sy + abs(perp[1]) * sx
    width_real = float(across.max() - across.min() + cell_perp) if ty.size else 0.0

    def water_point(sign):
        """A pre-existing water cell on the axis, at least 2 W beyond the channel's end (fjord side: sign -1)."""
        end = f if sign < 0 else o
        for dist in np.arange(2.0 * width_km, 60.0, 0.5):
            ry = int(round(end[0] + sign * u[0] * dist / sy))
            rx = int(round(end[1] + sign * u[1] * dist / sx))
            if 0 <= ry < H and 0 <= rx < W and water_old[ry, rx]:
                a, b = latlon(geo, [ry], [rx])
                return dict(native=[ry, rx], lat=float(a[0]), lon=float(b[0]), km_beyond_end=round(float(dist), 1))
        return None

    return dict(id=mid, width_km=None, length_through_land_km=round(float(gm["length_km"]), 3),
                centreline_native=[[round(float(a), 3), round(float(b), 3)] for a, b in zip(cy_, cx_)],
                centreline_latlon=[[round(float(a), 6), round(float(b), 6)] for a, b in zip(la, lo)],
                bearing_fjord_to_sea_deg=round(float((np.degrees(np.arctan2(u[1], -u[0])) + 360) % 360), 1),
                axis_unit_km=[round(float(u[0]), 6), round(float(u[1]), 6)],
                threshold=dict(crest_native=[round(float(crest[0]), 3), round(float(crest[1]), 3)],
                               crest_latlon=[round(float(la[j]), 6), round(float(lo[j]), 6)],
                               crest_former_land_m=round(float(zl[j]), 1) if np.isfinite(zl[j]) else None,
                               cells=[dict(native=[int(a), int(b)], lat=round(float(c_), 6), lon=round(float(d_), 6),
                                           former_land_m=round(float(np.asarray(z0)[a, b]), 1))
                                      for a, b, c_, d_ in zip(ty, tx, tla, tlo)],
                               realized_width_km=round(width_real, 2)),
                fjord_point=water_point(-1), sea_point=water_point(+1),
                channel_cells=int(chan.sum()),
                sill_contract_note="R116-4: the bathymetry stage gives this mouth a submerged sill (Worker B1 designs the contract); "
                                   "the threshold cells mark the former land sill crest across the channel")


def plate(path, slug, mid, rec, z0, panels, cls0, box, sy, sx):
    """z0, cls0 and every panel's z / land / chan are CROPS to box (native rows y0:y1, cols x0:x1); the threshold and
    centreline coordinates are native."""
    from PIL import Image, ImageDraw, ImageFont
    import cearoi_render_v1 as RD
    y0, y1, x0, x1 = box
    rep_x = max(1, int(round(sy / sx)))                      # aspect: square physical pixels
    up = max(1, int(round(520 / max((y1 - y0) * rep_x, (x1 - x0)))))
    F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
    FB = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 14)

    FJORD_C, CHAN_C = (120, 165, 205), (40, 95, 200)
    px = lambda y, x: ((x - x0 + 0.5) * up, (y - y0 + 0.5) * rep_x * up)

    def rend(z, land, chan=None):
        zz = np.asarray(z, np.float64)
        lb = land & (cls0 >= 4) if chan is None else land & ((cls0 >= 4) & ~chan)
        gy, gx = np.gradient(np.where(lb, zz, 0.0), sy * 1000 / 3, sx * 1000 / 3)
        az, alt = np.radians(315), np.radians(45)
        s = (np.sin(alt) + np.cos(alt) * (gx * np.cos(az) - gy * np.sin(az))) / np.sqrt(1 + gx ** 2 + gy ** 2)
        s = np.clip((s - np.percentile(s, 1)) / max(np.percentile(s, 99) - np.percentile(s, 1), 1e-9), 0, 1)
        img = RD.hypso_tint(np.where(lb, zz, 0)) * (0.35 + 0.65 * s[..., None])
        img[~lb] = RD.SEA
        img[kind == 1] = FJORD_C
        if chan is not None:
            img[chan] = CHAN_C
        img = np.repeat(np.repeat(np.clip(img, 0, 255).astype(np.uint8), rep_x * up, 0), up, 1)
        return Image.fromarray(img)

    def outline(d, m, col):
        """The boundary of mask m (crop coordinates) as cell-edge segments."""
        H_, W_ = m.shape
        for a, b in zip(*np.nonzero(m)):
            X0_, Y0_ = b * up, a * rep_x * up
            X1_, Y1_ = (b + 1) * up, (a + 1) * rep_x * up
            if a == 0 or not m[a - 1, b]:
                d.line([X0_, Y0_, X1_, Y0_], fill=col, width=2)
            if a == H_ - 1 or not m[a + 1, b]:
                d.line([X0_, Y1_, X1_, Y1_], fill=col, width=2)
            if b == 0 or not m[a, b - 1]:
                d.line([X0_, Y0_, X0_, Y1_], fill=col, width=2)
            if b == W_ - 1 or not m[a, b + 1]:
                d.line([X1_, Y0_, X1_, Y1_], fill=col, width=2)

    def mark(im, chan, thr, centre, before=False):
        d = ImageDraw.Draw(im)
        if before and chan is not None:
            outline(d, chan, (220, 30, 30))
        if centre is not None:
            d.line([px(y, x) for y, x in centre], fill=(255, 255, 0), width=2)
        if thr is not None:
            for t in thr:
                cx_, cy_ = px(*t["native"])
                d.ellipse([cx_ - 4, cy_ - 4, cx_ + 4, cy_ + 4], outline=(0, 0, 0), width=2)
        for key, lab in (("fjord_point", "FJORD"), ("sea_point", "OCEAN")):
            p = rec.get(key)
            if p:
                cx_, cy_ = px(*p["native"])
                if 0 <= cx_ < im.width and 0 <= cy_ < im.height:
                    d.text((cx_ - 18, cy_ - 7), lab, font=FB, fill=(10, 30, 80))
        L = int(10.0 / sx * up)
        d.rectangle([10, im.height - 18, 10 + L, im.height - 12], fill=(0, 0, 0))
        d.text((14 + L, im.height - 24), "10 km", font=F, fill=(0, 0, 0))
        return im

    kind = panels[0]["kind"]
    land0 = (cls0 >= 4)
    ims = [mark(rend(z0, land0), panels[0]["chan"], None, None, before=True)]
    for p in panels:
        ims.append(mark(rend(p["z"], p["land"], p["chan"]), p["chan"], p["threshold"], p["centre"]))
    # the sill-ridge transect: perpendicular to the channel through the former crest, before / after (proposed)
    u = np.array(rec["axis_unit_km"])
    perp = np.array([-u[1], u[0]])
    cy0, cx0 = rec["threshold"]["crest_native"]
    s_km = np.arange(-15.0, 15.01, 0.25)
    ty_ = np.rint(cy0 + perp[0] * s_km / sy).astype(int) - y0
    tx_ = np.rint(cx0 + perp[1] * s_km / sx).astype(int) - x0
    ok_ = (ty_ >= 0) & (ty_ < z0.shape[0]) & (tx_ >= 0) & (tx_ < z0.shape[1])
    cw, chh = 520, ims[0].height
    C_ = Image.new("RGB", (cw, chh), (252, 251, 248))
    dc = ImageDraw.Draw(C_)
    zb = np.where(ok_, np.asarray(z0)[np.clip(ty_, 0, z0.shape[0] - 1), np.clip(tx_, 0, z0.shape[1] - 1)], np.nan)
    pz = panels[0]
    za = np.where(ok_, pz["z"][np.clip(ty_, 0, z0.shape[0] - 1), np.clip(tx_, 0, z0.shape[1] - 1)], np.nan)
    wa = np.where(ok_, ~pz["land"][np.clip(ty_, 0, z0.shape[0] - 1), np.clip(tx_, 0, z0.shape[1] - 1)] | pz["chan"][np.clip(ty_, 0, z0.shape[0] - 1), np.clip(tx_, 0, z0.shape[1] - 1)], True)
    wb = np.where(ok_, ~land0[np.clip(ty_, 0, z0.shape[0] - 1), np.clip(tx_, 0, z0.shape[1] - 1)], True)
    zb = np.where(wb, 0.0, zb)
    za = np.where(wa, 0.0, za)
    ymax = max(float(np.nanmax(zb)) if np.isfinite(zb).any() else 100.0, 100.0) * 1.15
    X = lambda v: 50 + (v + 15.0) / 30.0 * (cw - 70)
    Y = lambda v: chh - 50 - v / ymax * (chh - 110)
    for gv in np.linspace(0, ymax, 5):
        dc.line([50, Y(gv), cw - 20, Y(gv)], fill=(225, 225, 220))
        dc.text((4, Y(gv) - 7), f"{gv:,.0f}", font=F, fill=(90, 90, 90))
    dc.line([(X(a_), Y(b_)) for a_, b_ in zip(s_km, zb) if np.isfinite(b_)], fill=(227, 73, 72), width=2)
    dc.line([(X(a_), Y(b_)) for a_, b_ in zip(s_km, za) if np.isfinite(b_)], fill=(0, 131, 0), width=2)
    dc.line([X(0), Y(0), X(0), Y(ymax)], fill=(120, 120, 120))
    dc.text((50, 6), "the sill ridge across the mouth (m) vs km from the crest", font=F, fill=(0, 0, 0))
    dc.text((50, 22), "red: BEFORE; green: AFTER (proposed width)", font=F, fill=(0, 0, 0))
    dc.text((50, 38), "(0 = water; the channel shows as the gap at 0 km)", font=F, fill=(90, 90, 90))
    dc.text((50, chh - 30), "-15 km  ...  crest  ...  +15 km (perpendicular to the channel)", font=F, fill=(90, 90, 90))
    ims.append(C_)
    labels = ["BEFORE (red outline: the cells the PROPOSED channel takes)"] + \
             [f"AFTER {p['width']:.0f} km{' [PROPOSED]' if p['proposed'] else ' (alternative)'}" for p in panels] + \
             ["the land graded down to it"]
    Wt = sum(i.width for i in ims) + 10 * (len(ims) + 1)
    Ht = max(i.height for i in ims) + 150
    out = Image.new("RGB", (Wt, Ht), (255, 255, 255))
    d = ImageDraw.Draw(out)
    th = rec["threshold"]
    d.text((10, 6), f"{mid} ({slug}) -- R116-4 fjord mouth: the R12 sill cut at the shortest crossing, the land graded down to "
                    f"it; yellow = centreline, black rings = threshold cells (the former sill crest)", font=FB, fill=(0, 0, 0))
    d.text((10, 26), f"fjord body {rec['fjord_body_km2']:,.0f} km2; crossing {rec['length_through_land_km']:.2f} km through land "
                     f"(bearing fjord->sea {rec['bearing_fjord_to_sea_deg']} deg); former sill crest {th['crest_former_land_m']} m at "
                     f"({th['crest_latlon'][0]:.3f}, {th['crest_latlon'][1]:.3f}); threshold width realized {th['realized_width_km']} km "
                     f"({len(th['cells'])} cells)", font=F, fill=(0, 0, 0))
    g = rec["grade"]
    d.text((10, 44), f"[PROPOSED] width {rec['width_km']} km; channel {rec['channel_cells']} cells; grade D {g['D_grade_km']} km, "
                     f"{g['cells_lowered']} cells lowered (max {g['max_lowering_m']} m); new shore max "
                     f"{g['shore_cell_height_m']['after_max']:.0f} m (cap 1,100); LP cells {sy:.2f} km N-S x {sx:.2f} km E-W "
                     f"(rows drawn x{rep_x} for square km)", font=F, fill=(0, 0, 0))
    xo = 10
    for im, lab in zip(ims, labels):
        d.text((xo, 66), lab, font=F, fill=(0, 0, 0))
        out.paste(im, (xo, 86))
        xo += im.width + 10
    d.text((10, Ht - 58), "Darker blue = the fjord body; mid blue = the new channel (fjord identity); light blue = the ocean. Realized "
                          "widths are quantized by LP's cells (one row = 2.25 km N-S).", font=F, fill=(90, 90, 90))
    d.text((10, Ht - 40), "Alternatives are computed the same way (channel + grade) for the author's choice of width; only "
                          "the PROPOSED width is built (integrity, splice, stitch). The bathymetry stage adds the submerged sill.",
           font=F, fill=(90, 90, 90))
    path.parent.mkdir(parents=True, exist_ok=True)
    out.save(path, optimize=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--slug", required=True)
    ap.add_argument("--heights", required=True)
    ap.add_argument("--partition", required=True, help="partition generation name under rf1, or a path")
    ap.add_argument("--fjord-regions", default=None, help="the sheet's fjord-regions generation (the natural profile's domain)")
    ap.add_argument("--width-km", type=float, default=WIDTH_KM)
    ap.add_argument("--alt-widths", default=",".join(str(w) for w in ALT_WIDTHS))
    ap.add_argument("--expect-bodies", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--out-partition", required=True)
    ap.add_argument("--pub-dir", default=None)
    a = ap.parse_args()
    out, outp = Path(a.out), Path(a.out_partition)
    for p in (out, outp):
        if p.exists():
            raise SystemExit(f"REFUSED (S7-06 guard): {p} exists")
    logs = []

    def log(m):
        print(m, flush=True)
        logs.append(m)

    slug = a.slug
    hp = Path(a.heights)
    pdir = resolve(a.partition)
    z0 = np.load(hp).astype(np.float32)
    P = dict(np.load(pdir / f"{slug}_partition.npz"))
    cls, land = P["cls"], P["land_final"].astype(bool)
    H, W = z0.shape
    if cls.shape != (H, W):
        raise SystemExit(f"REFUSED: heights {z0.shape} != partition {cls.shape}")
    region = None
    if a.fjord_regions:
        with np.load(resolve(a.fjord_regions) / f"{slug}_fjord_regions.npz") as R:
            region = R["region"]
    geo = G3.sheet_geom(slug)
    water0 = np.isin(cls, (0, 1)) & ~land
    olab, on = ndimage.label((cls == 0) & ~land, S4)
    osz = np.bincount(olab.ravel())
    osz[0] = 0
    ocean_main = olab == int(np.argmax(osz))
    del olab, osz
    wlab, _ = ndimage.label(water0, S4)
    main_w = int(wlab[ocean_main][0])
    fl, nf = ndimage.label((cls == 1) & ~land, S8)
    bodies = []
    for k in range(1, nf + 1):
        m = fl == k
        if main_w in set(np.unique(wlab[m]).tolist()):
            continue
        yy, xx = np.nonzero(m)
        _, _, ar = geo.forward_cells(yy.astype(np.float64), xx.astype(np.float64))
        bodies.append(dict(mask=m, km2=float(ar.sum()), cells=int(m.sum()), bbox=[int(yy.min()), int(yy.max()) + 1, int(xx.min()), int(xx.max()) + 1]))
    del wlab, fl                                           # (memory: the full-sheet label arrays are int32)
    bodies.sort(key=lambda b: -b["km2"])
    log(f"{slug}: {nf} fjord bodies, {len(bodies)} enclosed (not 4-connected to the main ocean): "
        f"{[round(b['km2']) for b in bodies]} km2")
    if len(bodies) != a.expect_bodies:
        raise SystemExit(f"REFUSED: {len(bodies)} enclosed fjord bodies, expected {a.expect_bodies}")
    alts = [float(v) for v in a.alt_widths.split(",") if v.strip()]
    z = z0.copy()
    chan_all = np.zeros((H, W), bool)
    zones = np.zeros((H, W), np.uint8)
    records, windows, plate_jobs = [], [], []
    for k, b in enumerate(bodies):
        mid = f"{slug.upper()}-FJ{k + 1}-MOUTH"
        y0, y1, x0, x1 = b["bbox"]
        box = (max(0, y0 - SEARCH_PAD), min(H, y1 + SEARCH_PAD), max(0, x0 - SEARCH_PAD), min(W, x1 + SEARCH_PAD))
        sy, sx = geo.step_at(0.5 * (y0 + y1), 0.5 * (x0 + x1))
        cands = find_crossings(b["mask"], ocean_main, cls, land, z0, sy, sx, box)
        if not cands:
            raise SystemExit(f"REFUSED: {mid}: no usable crossing")
        c = cands[0]
        sy, sx = geo.step_at(float(c["fjord_cell"][0]), float(c["fjord_cell"][1]))
        log(f"== {mid}: body {b['km2']:,.0f} km2 ({b['cells']} cells); crossing {c['d_km']} km {c['fjord_cell']} -> "
            f"{c['ocean_cell']}, former land max {c['max_land_m']} m; cells {sy:.3f} x {sx:.3f} km")

        def cut(width):
            ch, gm = build_channel(c, width, land, sy, sx, H, W)
            la_after = land & ~ch
            yy, xx = np.nonzero(ch)
            if yy.size == 0:
                raise SystemExit(f"REFUSED: {mid}: the {width} km channel takes no land cell")
            gy = int(np.ceil(D_GRADE_CLIP[1] / sy)) + 4
            gx = int(np.ceil(D_GRADE_CLIP[1] / sx)) + 4
            prof_ry = int(np.ceil(PROFILE_RADIUS_KM / sy))
            prof_rx = int(np.ceil(PROFILE_RADIUS_KM / sx))
            pbox = (max(0, yy.min() - prof_ry), min(H, yy.max() + prof_ry + 1), max(0, xx.min() - prof_rx), min(W, xx.max() + prof_rx + 1))
            zn_box, grade = grade_mouth(slug, mid, z0, ch, water0, la_after, cls, region, sy, sx, pbox, log, width)
            Y0, Y1, X0, X1 = pbox
            # the grade is applied only within the grade reach of the channel (the profile box is wider)
            reach = np.zeros((Y1 - Y0, X1 - X0), bool)
            reach[max(0, yy.min() - gy - Y0):max(0, yy.max() + gy + 1 - Y0), max(0, xx.min() - gx - X0):max(0, xx.max() + gx + 1 - X0)] = True
            zt_box = np.where(reach, zn_box, z0[Y0:Y1, X0:X1]).astype(np.float32)
            zt_box[ch[Y0:Y1, X0:X1]] = 0.0
            return ch, gm, zt_box, pbox, grade, la_after

        ch, gm, zt_box, gbox, grade, la_after = cut(a.width_km)
        rec = mouth_record(mid, c, gm, ch, z0, geo, sy, sx, water0, H, W, a.width_km)
        rec.update(width_km=a.width_km, width_status="[PROPOSED]", fjord_body_km2=round(b["km2"], 1), fjord_body_cells=b["cells"],
                   fjord_body_bbox=b["bbox"], cell_km=[round(sy, 4), round(sx, 4)], crossing=c, candidates=cands[:N_CANDIDATES],
                   grade=grade)
        GY0, GY1, GX0, GX1 = gbox
        changed_k = np.zeros((H, W), bool)
        changed_k[GY0:GY1, GX0:GX1] = (zt_box != z0[GY0:GY1, GX0:GX1]) & ~ch[GY0:GY1, GX0:GX1]
        zone = ndimage.binary_dilation(changed_k | ch, S8, iterations=ZONE_PAD) & la_after
        if (zones[zone] != 0).any():
            raise SystemExit(f"REFUSED: {mid}: its zone overlaps another mouth's")
        zones[zone] = k + 1
        upd = (changed_k | ch)[GY0:GY1, GX0:GX1]
        z[GY0:GY1, GX0:GX1] = np.where(upd, zt_box, z[GY0:GY1, GX0:GX1])
        chan_all |= ch
        # the integrity window: the zone + channel bounding box + WIN_PAD
        zy, zx = np.nonzero(zone | ch)
        wy0, wy1 = max(0, int(zy.min()) - WIN_PAD), min(H, int(zy.max()) + WIN_PAD + 1)
        wx0, wx1 = max(0, int(zx.min()) - WIN_PAD), min(W, int(zx.max()) + WIN_PAD + 1)
        windows.append(dict(gazetteer_id=mid, label=k + 1, file=f"{slug}_window_{mid}.npy", origin=[wy0, wx0], shape=[wy1 - wy0, wx1 - wx0]))
        rec["zone_cells"] = int(zone.sum())
        rec["window"] = windows[-1]
        records.append(rec)
        # the plate's panels (cropped to the plate box): the proposed width (built) and the alternatives (shown only)
        cy_, cx_ = np.nonzero(ch)
        ry = int(np.ceil(20.0 / sy)); rx = int(np.ceil(20.0 / sx))
        pbox = (max(0, cy_.min() - ry), min(H, cy_.max() + ry + 1), max(0, cx_.min() - rx), min(W, cx_.max() + rx + 1))
        P0, P1, Q0, Q1 = pbox

        def crop_heights(zbox, gb):
            out_ = np.array(z0[P0:P1, Q0:Q1], np.float32)
            a0, a1, b0, b1 = max(P0, gb[0]), min(P1, gb[1]), max(Q0, gb[2]), min(Q1, gb[3])
            out_[a0 - P0:a1 - P0, b0 - Q0:b1 - Q0] = zbox[a0 - gb[0]:a1 - gb[0], b0 - gb[2]:b1 - gb[2]]
            return out_

        kind = np.where(b["mask"][P0:P1, Q0:Q1], 1, np.where(ocean_main[P0:P1, Q0:Q1], 2, 0)).astype(np.uint8)
        panels = [dict(width=a.width_km, proposed=True, z=crop_heights(zt_box, gbox), land=la_after[P0:P1, Q0:Q1].copy(),
                       chan=ch[P0:P1, Q0:Q1].copy(), threshold=rec["threshold"]["cells"], centre=rec["centreline_native"],
                       kind=kind)]
        for w_ in alts:
            ch2, gm2, zt2, gb2, g2, la2 = cut(w_)
            r2 = mouth_record(mid, c, gm2, ch2, z0, geo, sy, sx, water0, H, W, w_)
            panels.append(dict(width=w_, proposed=False, z=crop_heights(zt2, gb2), land=la2[P0:P1, Q0:Q1].copy(),
                               chan=ch2[P0:P1, Q0:Q1].copy(), threshold=r2["threshold"]["cells"], centre=r2["centreline_native"]))
            rec.setdefault("alternatives", []).append(dict(width_km=w_, channel_cells=int(ch2.sum()), cells_lowered=g2["cells_lowered"],
                                                           realized_width_km=r2["threshold"]["realized_width_km"],
                                                           new_shore_max_m=g2["shore_cell_height_m"]["after_max"]))
            del ch2, zt2, la2
        plate_jobs.append((mid, rec, panels, pbox, sy, sx, np.array(z0[P0:P1, Q0:Q1]), cls[P0:P1, Q0:Q1].copy()))
    land_after = land & ~chan_all
    # ---- the partition: the channel takes the fjord identity -----------------------------------------------------
    Pn = {k: (v.copy() if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in P.items()}
    Pn["cls"][chan_all] = 1
    for key in ("lake_id", "valley_id", "corridor_id"):
        if key in Pn:
            Pn[key][chan_all] = 0
    Pn["land_final"][chan_all] = False
    # ---- gates ---------------------------------------------------------------------------------------------------
    water1 = np.isin(Pn["cls"], (0, 1)) & ~Pn["land_final"].astype(bool)
    wl1, _ = ndimage.label(water1, S4)
    main1 = int(np.bincount(wl1[ocean_main]).argmax())
    connected = [bool(main1 in set(np.unique(wl1[b["mask"]]).tolist())) for b in bodies]
    del wl1
    part_outside = all(not ((Pn[k] != P[k]) & ~chan_all).any() for k in ("cls", "lake_id", "valley_id", "corridor_id", "land_final") if k in P)
    changed = z != z0
    zone_or_chan = (zones > 0) | chan_all
    lakes = (cls == 2) | (P["lake_id"] > 0)
    guard = lakes | (cls == 3)
    contact_before = lakes & ndimage.binary_dilation(water0, S8)
    contact_after = lakes & ndimage.binary_dilation(water1, S8)
    near = chan_all | ndimage.binary_dilation(chan_all, S8, iterations=LAKE_GUARD)
    frag_new = 0
    for r in records:
        wy0, wx0 = r["window"]["origin"]
        wh, ww = r["window"]["shape"]
        sl = (slice(wy0, wy0 + wh), slice(wx0, wx0 + ww))
        lb, nb = ndimage.label(land[sl], S8)
        la_, na = ndimage.label(land_after[sl], S8)
        sz_a = ndimage.sum(np.ones_like(la_), la_, np.arange(1, na + 1))
        sz_b = ndimage.sum(np.ones_like(lb), lb, np.arange(1, nb + 1))
        frag_new += max(0, int((sz_a < MIN_FRAGMENT_CELLS).sum()) - int((sz_b < MIN_FRAGMENT_CELLS).sum()))
    shore = land_after & ndimage.binary_dilation(chan_all, S8)
    gates = dict(
        bodies_opened_as_expected=len(records) == a.expect_bodies,
        each_body_4connected_to_main_ocean=all(connected),
        heights_changed_only_in_mouth_zones=bool(not (changed & ~zone_or_chan).any()),
        partition_changed_only_on_channel=bool(part_outside),
        land_never_raised=bool(not ((z > z0 + 1e-6) & land_after).any()),
        locked_classes_unchanged=bool(not (changed & np.isin(cls, LOCKED)).any()),
        new_water_clear_of_lakes_and_channels=bool(not (near & guard).any()),
        no_new_lake_sea_contact=bool(not (contact_after & ~contact_before).any()),
        new_shore_le_1100=bool((z[shore].max() if shore.any() else 0.0) <= CLIFF_CAP_M),
        no_new_land_fragment=frag_new == 0,
        channel_at_sea_value=bool(np.all(z[chan_all] == 0.0)))
    log(f"gates: {gates}")
    if not all(gates.values()):
        raise SystemExit(f"REFUSED: gates failed {[k for k, v in gates.items() if not v]}")
    # ---- outputs ---------------------------------------------------------------------------------------------------
    out.mkdir(parents=True)
    outp.mkdir(parents=True)
    np.save(out / f"{slug}_elev_fjordmouth.npy", z)
    np.save(out / f"{slug}_fjordmouth_channel.npy", chan_all)
    zones[chan_all] = 255
    np.save(out / f"{slug}_fjordmouth_zones.npy", zones)
    for wv in windows:
        y0, x0 = wv["origin"]
        h, w_ = wv["shape"]
        np.save(out / wv["file"], np.ascontiguousarray(z[y0:y0 + h, x0:x0 + w_]))
    meta = dict(producer=Path(__file__).name, slug=slug, date=str(date.today()),
                authority="R116-4 (ADQ-181 a): LP's two R13 fjords opened, each with a natural mouth through the R12 sill; R13; "
                          "R12 (the lake rules unchanged); R107-7 (1,100 m); D29 (the integrity pass windowed)",
                derived_from=str(pdir.name), heights=str(hp),
                change="the channel cells of each fjord mouth turned to water (cls 1, the fjord identity); land near the "
                       "channels graded down; every other cell identical")
    Pn["_meta"] = np.array(json.dumps(meta))
    np.savez_compressed(outp / f"{slug}_partition.npz", **Pn)
    pj = pdir / f"{slug}_partition.json"
    if pj.exists():
        jd = json.loads(pj.read_text(encoding="utf-8"))
        cp = dict(jd.get("class_px", {}))
        if cp:
            names = ["ocean", "fjord", "lake", "channel", "range", "lone", "hill", "pass_authored", "valley", "pass_corridor",
                     "rift", "margin", "plain"]
            vals, cnts = np.unique(Pn["cls"], return_counts=True)
            cp = {names[int(v)] if int(v) < len(names) else str(int(v)): int(n) for v, n in zip(vals, cnts)}
        jd.update(generation=outp.name, derived_from=pdir.name, producer=Path(__file__).name, change=meta["change"],
                  class_px=cp or jd.get("class_px"),
                  fjord_mouth=[dict(id=r["id"], channel_cells=r["channel_cells"], width_km=r["width_km"]) for r in records])
        (outp / f"{slug}_partition.json").write_text(json.dumps(jd, indent=1), encoding="utf-8")
    rp = pdir / f"{slug}_elev_feathered.npy"
    if rp.exists():
        zr = np.load(rp)
        zr[chan_all] = 0.0
        np.save(outp / f"{slug}_elev_feathered.npy", zr)
    for extra in ("promotion.json",):
        if (pdir / extra).exists():
            (outp / extra).write_bytes((pdir / extra).read_bytes())
    plate_files = []
    for mid, rec, panels, pbox, sy, sx, z0c, clsc in plate_jobs:
        fn = f"fjord_mouth_{slug}_{mid}.png"
        plate(out / fn, slug, mid, rec, z0c, panels, clsc, pbox, sy, sx)
        plate_files.append(fn)
        if a.pub_dir:
            (PUB_ROOT / a.pub_dir).mkdir(parents=True, exist_ok=True)
            (PUB_ROOT / a.pub_dir / fn).write_bytes((out / fn).read_bytes())
    report = dict(meta, splice_authority="R116-4 (the fjord mouths); D29 (why windowed)",
                  inputs=dict(heights=dict(path=str(hp), sha256=sha256(hp)),
                              partition=dict(path=str(pdir / f"{slug}_partition.npz"), sha256=sha256(pdir / f"{slug}_partition.npz")),
                              fjord_regions=str(a.fjord_regions)),
                  mouths=records, gates=gates, cells_to_water=int(chan_all.sum()), cells_changed=int(changed.sum()),
                  lake_sea_contact_cells=dict(before=int(contact_before.sum()), after=int(contact_after.sum())),
                  constants=dict(width_km=a.width_km, width_status="[PROPOSED]", alt_widths_km=alts, locked_classes=LOCKED,
                                 gradable_classes=GRADABLE, lake_guard_cells=LAKE_GUARD, profile_radius_km=PROFILE_RADIUS_KM,
                                 profile_bin_km=PROFILE_BIN_KM, profile_dmax_km=PROFILE_DMAX_KM, d_grade_clip_km=D_GRADE_CLIP,
                                 win_pad=WIN_PAD, zone_pad=ZONE_PAD, quantiles=QS, seed=SEED, seed_schema=SS.SEED_SCHEMA,
                                 schema=SCHEMA),
                  windows=windows,
                  outputs=dict(heights=f"{slug}_elev_fjordmouth.npy", channel=f"{slug}_fjordmouth_channel.npy",
                               zones=f"{slug}_fjordmouth_zones.npy", windows=[w["file"] for w in windows],
                               partition=str(outp.name), plates=plate_files), log=logs)
    (out / "report.json").write_text(json.dumps(report, indent=1, default=float), encoding="utf-8")
    (outp / "report.json").write_text(json.dumps(dict(producer=Path(__file__).name, generation=outp.name, derived_from=pdir.name,
                                                      cells_to_water=int(chan_all.sum()), mouths=[r["id"] for r in records],
                                                      companion=str(out.name)), indent=1), encoding="utf-8")
    print(f"FJORD_MOUTH_OK {slug}: {len(records)} mouths, {int(chan_all.sum())} cells to water, {int(changed.sum())} heights changed")


if __name__ == "__main__":
    main()
