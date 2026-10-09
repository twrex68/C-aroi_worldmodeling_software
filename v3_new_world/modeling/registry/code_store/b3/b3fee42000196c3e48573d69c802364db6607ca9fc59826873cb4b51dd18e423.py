#!/usr/bin/env python3
"""l3_world_island_outline_v2.py -- Stage H: the Farhold world-island OUTLINES on a frame record (Agent K, 2026-10-01;
PROPOSED producer, not yet tracked). R107 batch 23 applied:
v2 (Agent K, 2026-10-01): R109 batch 25 -- ADQ-155 the V a sea bay with a 3-km inlet opened at the narrowest seam
crossing and held through the feather; ADQ-158 2-3 / 1-2 inward bays on the W-ISL-02 / W-ISL-06 completed coasts;
--feather-core v4 (the feather fix: thin holds at true necks only). --no-inlet --no-bays --feather-core v3 == v1.

  1. the world art (`Review/Cearoi reference images/Cëaroi New World Map flat no grid.png`, 8192 x 3848, R16-4) as a
     continuous LANDNESS = clip((233 - B) / 147, 0, 1) (ocean (83,172,233) -> 0, fill (109,170,86) -> 1), sampled
     bilinearly at the frame's 1-km cell centres (the cell centres come from cearoi_s12_sheet_geom_v2.LatLonSheet),
     land at landness >= 0.5;
  2. R107-3 (ADQ-141): Titha's north lobe is part of Titha -- the faint 1-px line across the join is repaired at the
     art pixel (a pixel with landness in [0.15, 0.9) and >= 5 of its 8 neighbours >= 0.9 becomes land, twice, inside
     the join box 2.0-3.4 S, 12.8-14.8 E); the open-water inlet (landness < 0.15) is untouched;
  3. R107-1 (ADQ-139): W-ISL-03 is ONE island; W-ISL-04 is the id of its south lobe (a sub-id raster: south of the
     narrowest row between the two lobe centres);
  4. R107-2 (ADQ-140): the two straight inset edges are replaced by natural coasts -- W-ISL-02's south edge and
     W-ISL-06's east edge (measured from the art at run time). Departure d(s) from the straight line, s along it
     (0..L, u = s / L), positive OUTWARD: d = 0.30 L tanh(x / 0.30 L) (a soft cap at R107-2's 30%), x = b (1 -
     (2u - 1)^2)^0.6 + sin(pi u) [2-3 seeded raised-cosine lobes + a multi-octave fractal]: b ~ U(0.12, 0.22) L is the
     CLOSURE -- a rounded end like the drawn blob lobes (the drawn coasts converge toward closure beyond the cut),
     leaving the corners near-perpendicular so no straight stretch survives; the lobes are headlands / bays of the
     island's pen character (centres U(0.15, 0.85) L, half-widths U(0.10, 0.22) L, amplitudes U(-0.12, +0.10) L); the
     fractal octaves run from L/4 down to the Stage G floor (4 km), weight (lam / lam_max) ** 0.55, RMS 0.025 L. Seeds:
     cearoi_seeds_v1 (20260918, <island slug>, "adq140_completion_v1", <part>). The corners where the new coast meets
     the drawn one are rounded (a 7-km Gaussian level set inside 40-km discs at the two segment ends). Enclosed water
     smaller than 150 km^2 (sub-art-pixel threshold specks, < 2.3 art px) is filled; larger enclosed water is kept and
     reported (Titha's V inlet);
  5. the Stage G feather at R86-1 / R107-11's 2x (A_rms = 2 x 0.25 x 8.0603 km = 4.030 km, A_peak 8.061 km, lam_max
     80 km, octave floor 4 px) with the PRODUCTION core (cearoi_shore_feather_v3.feather, the core
     l3_shoreline_feather_v4 calls), ONE noise window per island (its bbox + 100 km), seeded per island
     (20260918, <island slug>, "shore_feather_v3", <lam m>), each cell taking the noise of its nearest island;
     land of other sheets inside the frame (if any) is recorded as foreign and left out;
  6. carried forward (R107-7, R107-12): the sea-cliff cap 1,100 m and the reef record (coast cells eligible under the
     reef rule A, cearoi_reef_rule_v1; the R107-5 age stages; Titha's authored NW-bay reef).

Areas: each cell's own area from the adapter (LatLonSheet.area_km2 = the equirectangular cell, 1 km x cos(lat)/cos(phi_c)
km). Coast length: 4-neighbour land/water edges, each edge's km length, x pi/4 (the Crofton isotropic correction).

    python l3_world_island_outline_v1.py --frame <dir>/farhold_group/frame.json --out <new dir> [--no-feather]
"""
import argparse
import hashlib
import json
import os
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
PROJECT = Path(os.environ.get("CEAROI_PROJECT", str(Path(__file__).resolve().parents[3])))
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
sys.path.insert(0, str(HERE))
import cearoi_metric_v1 as M  # noqa: E402
import cearoi_seeds_v1 as SS  # noqa: E402
import cearoi_shore_feather_v3 as SF  # noqa: E402   (the core l3_shoreline_feather_v4 uses)
import cearoi_shore_feather_v4 as SF4  # noqa: E402   (v2: --feather-core v4, the neck-only thin holds)
import cearoi_s12_sheet_geom_v2 as SG2  # noqa: E402
import cearoi_reef_rule_v1 as RR  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
ART = PROJECT / "Review/Cearoi reference images/Cëaroi New World Map flat no grid.png"
SEED = 20260918
KMD = M.KM_PER_DEG
AH, AW, LM = 3848, 8192, M.WORLD_LAT_MAX
ADLAT, ADLON = 2 * LM / AH, 360.0 / AW
WORLD_CELL_KM = 360.0 / 8192 * 183.416            # exactly l3_shoreline_feather_v4's constant
MULT = 2.0                                          # R86-1 / R107-11
A_RMS = MULT * 0.25 * WORLD_CELL_KM
A_PEAK = 2.0 * A_RMS
LAM_MAX_KM = 40.0 * MULT
CLIFF_CAP_M = 1100.0                                # R107-7: the illiriac sea-cliff limit (a world constant)
CLIFF_SHARE = 0.20                                  # R96 / R107-7
COMPLETION_SHARE = 0.30                             # R107-2
BAYS = {"w_isl_02": (2, 3), "w_isl_06": (1, 2)}      # v2 (R109 / ADQ-158): inward bays on the completed edges (min, max)
BAY_HW, BAY_DEPTH, BAY_SEP = (0.08, 0.12), (0.02, 0.05), 0.26   # x L: half-width, depth inward of the line, centre spacing
BAY_P, BAY_FRAC = 1.5, 0.02                         # the bay window (1 - t^2)^1.5 (rounded floor); its fractal shore RMS x L
INLET_W_KM = 3.0                                    # v2 (R109 / ADQ-155): the V's inlet width (the reading: 2-5 km)
BAYS_ON = True
INLET_ON = True
POND_FILL_KM2 = 150.0                               # enclosed water below this (< 2.3 art px) is a threshold speck
LP_FRAME_WEST_LON = 17.288883367233726              # the LP refit sheet's west edge (Agent K k05; NativeTransform corners)
AU_FRAME_NORTH_LAT = -10.7                          # the AU refit sheet's north edge (k05)

ISLANDS = {   # id -> slug, name, seeds (lat, lon) on the art body, the Darwin stage (R107-5 ages), completion edge
    1: dict(id="W-ISL-01", slug="w_isl_01_titha", name="Titha", seeds=[(-5.371, 13.317), (-1.0, 12.9)],
            stage="fringing", stage_note="active, youngest (R107-5); reef only along the authored NW bay (R45-5, R107-4)"),
    2: dict(id="W-ISL-02", slug="w_isl_02", name="(unnamed)", seeds=[(-9.251, 8.716)], edge="south",
            stage="fringing+barrier", stage_note="old eroded shield, Kauai stage (R107-5)"),
    3: dict(id="W-ISL-03", slug="w_isl_03", name="(unnamed; south lobe = W-ISL-04)", seeds=[(-1.08, 8.70), (-3.05, 8.28)],
            stage="fringing+barrier", stage_note="two old eroded shields, Kauai-Oahu stage (R107-5)"),
    5: dict(id="W-ISL-05", slug="w_isl_05_mon_alar", name="Mon Alar", seeds=[(2.637, 12.902)],
            stage="barrier", stage_note="the oldest, an eroded plume plateau (R107-5, R107-9)"),
    6: dict(id="W-ISL-06", slug="w_isl_06", name="(unnamed; UNLEDGERED-B)", seeds=[(-3.291, 16.900)], edge="east",
            stage="fringing", stage_note="older shield, Reunion stage (R107-5)"),
}
TITHA_SEAM_BOX = (-3.4, -2.0, 12.8, 14.8)          # lat_s, lat_n, lon_w, lon_e
TITHA_LOBE_LAT = -2.95                              # north of it = the north lobe (sub-id 11)
TITHA_NW_BAY = (-4.25, -2.2, 11.0, 13.75)           # the authored fringing reef's bay (Agent K proposal, R107-4 plan)
W03_LOBE_CENTRES = ((-1.08, 8.70), (-3.05, 8.28))
S4 = ndimage.generate_binary_structure(2, 1)
S8 = np.ones((3, 3), bool)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 22), b""):
            h.update(c)
    return h.hexdigest()


# ------------------------------------------------------------------ art
def load_art_landness(lat_n, lat_s, lon_w, lon_e, pad=0.5):
    """The art crop covering the frame (+pad deg), as landness and as the raw B<180 mask; with its pixel origin."""
    art = Image.open(ART).convert("RGB")
    y0 = max(0, int((LM - (lat_n + pad)) / ADLAT)); y1 = min(AH, int((LM - (lat_s - pad)) / ADLAT) + 1)
    x0 = max(0, int((lon_w - pad) / ADLON)); x1 = min(AW, int((lon_e + pad) / ADLON) + 1)
    B = np.asarray(art.crop((x0, y0, x1, y1)))[..., 2].astype(np.float32)
    lnd = np.clip((233.0 - B) / (233.0 - 86.0), 0.0, 1.0)
    return lnd, (B < 180), (y0, x0)


def repair_seam(lnd, org, box):
    """R107-3: the faint 1-px line across Titha's lobe join becomes land; open water (< 0.15) untouched."""
    la_s, la_n, lo_w, lo_e = box
    ya, xa = int((LM - la_n) / ADLAT) - org[0], int(lo_w / ADLON) - org[1]
    yb, xb = int((LM - la_s) / ADLAT) - org[0] + 1, int(lo_e / ADLON) - org[1] + 1
    if yb <= 0 or xb <= 0 or ya >= lnd.shape[0] or xa >= lnd.shape[1]:
        return 0
    ya, xa = max(ya, 0), max(xa, 0)
    sub = lnd[ya:yb, xa:xb].copy()
    changed = 0
    for _ in range(2):
        strong = (sub >= 0.9).astype(np.int32)
        nbr = ndimage.convolve(strong, np.ones((3, 3), np.int32), mode="constant") - strong
        fix = (sub >= 0.15) & (sub < 0.9) & (nbr >= 5)
        changed += int(fix.sum())
        sub[fix] = 1.0
    lnd[ya:yb, xa:xb] = sub
    return changed


def art_edge(Bmask, org, seed_latlon, edge):
    """The straight clipped edge of a body on the art: its bottom row (south) or rightmost column (east)."""
    lab, _ = ndimage.label(Bmask, S8)
    sy = int(round((LM - seed_latlon[0]) / ADLAT - 0.5)) - org[0]
    sx = int(round(seed_latlon[1] / ADLON - 0.5)) - org[1]
    comp = lab == lab[sy, sx]
    ys, xs = np.nonzero(comp)
    if edge == "south":
        r = ys.max()
        cols = xs[ys == r]
        lat_e = LM - (r + org[0] + 1) * ADLAT
        lon_a, lon_b = (cols.min() + org[1]) * ADLON, (cols.max() + org[1] + 1) * ADLON
        L = (lon_b - lon_a) * KMD * np.cos(np.radians(lat_e))
        return dict(edge="south", lat_e=float(lat_e), lon_a=float(lon_a), lon_b=float(lon_b), L_km=float(L),
                    art_px=int(len(cols)))
    c = xs.max()
    rows = ys[xs == c]
    lon_e = (c + org[1] + 1) * ADLON
    lat_top, lat_bot = LM - (rows.min() + org[0]) * ADLAT, LM - (rows.max() + org[0] + 1) * ADLAT
    L = (lat_top - lat_bot) * KMD
    return dict(edge="east", lon_e=float(lon_e), lat_top=float(lat_top), lat_bot=float(lat_bot), L_km=float(L),
                art_px=int(len(rows)))


# ------------------------------------------------------------------ the R107-2 completion
CLOSURE_P = 0.6          # the closure's shape exponent: (1 - (2u - 1)^2)^p (0.5 = a half-ellipse, vertical at the ends)
FRACTAL_RMS = 0.025      # x L


def completion_profile(slug, L, ds=0.25):
    """d(s) = cap tanh([b (1 - (2u-1)^2)^P + sin(pi u) (lobes + fractal)] / cap), u = s/L; positive = outward."""
    s = np.arange(0.0, L + ds / 2, ds)
    u = s / L
    r = SS.rng(SEED, slug, "adq140_completion_v1", "large")
    b = float(r.uniform(0.12, 0.22)) * L
    bulge = b * np.clip(1.0 - (2.0 * u - 1.0) ** 2, 0.0, None) ** CLOSURE_P
    nlob = int(r.integers(2, 4))
    lobes = np.zeros_like(s)
    lob_rec = []
    for _ in range(nlob):
        c = float(r.uniform(0.15, 0.85)); hw = float(r.uniform(0.10, 0.22)); amp = float(r.uniform(-0.12, 0.10)) * L
        t = np.clip((u - c) / hw, -1, 1)
        lobes += amp * 0.5 * (1 + np.cos(np.pi * t))
        lob_rec.append(dict(centre=round(c, 3), half_width=round(hw, 3), amp_km=round(amp, 1)))
    # fractal: octaves L/4 .. 4 km (the Stage G floor), weight (lam/lam_max)^0.55, gaussian-filtered white noise on s
    rf = SS.rng(SEED, slug, "adq140_completion_v1", "fractal")
    lam = L / 4.0
    lam_max = lam
    frac = np.zeros_like(s)
    lams = []
    while lam >= SF.LAM_MIN_PX * 1.0 - 1e-9:
        wn = rf.standard_normal(s.size)
        g = ndimage.gaussian_filter1d(wn, lam / 4.0 / ds, mode="reflect")
        sd = float(g.std())
        if sd > 0:
            frac += (lam / lam_max) ** SF.SPEC_EXP * g / sd
        lams.append(round(lam, 2))
        lam /= 2.0
    frac = frac / (float(frac.std()) or 1.0) * FRACTAL_RMS * L
    raw = bulge + np.sin(np.pi * u) * (lobes + frac)
    cap = COMPLETION_SHARE * L
    d = cap * np.tanh(raw / cap)
    d[0] = d[-1] = 0.0
    bays = []
    if BAYS_ON and slug in BAYS:                   # v2 (R109 / ADQ-158): a few INWARD bays, in the drawn blobs' rounded style
        rb = SS.rng(SEED, slug, "adq158_bays_v1", "bays")
        nbay = int(rb.integers(BAYS[slug][0], BAYS[slug][1] + 1))
        cs = []
        for _ in range(400):
            if len(cs) == nbay:
                break
            c = float(rb.uniform(0.15, 0.85))
            if all(abs(c - c2) >= BAY_SEP for c2 in cs):
                cs.append(c)
        bfr = np.zeros_like(s)                    # the bays' fractal: the completion's octaves (L/4 .. 4 km), RMS BAY_FRAC L
        rfb = SS.rng(SEED, slug, "adq158_bays_v1", "fractal")
        lam_ = L / 4.0
        while lam_ >= SF.LAM_MIN_PX * 1.0 - 1e-9:
            g_ = ndimage.gaussian_filter1d(rfb.standard_normal(s.size), lam_ / 4.0 / ds, mode="reflect")
            if float(g_.std()) > 0:
                bfr += (lam_ / (L / 4.0)) ** SF.SPEC_EXP * g_ / float(g_.std())
            lam_ /= 2.0
        bfr = bfr / (float(bfr.std()) or 1.0) * BAY_FRAC * L
        for c in sorted(cs):
            hw = float(rb.uniform(*BAY_HW)); dep = float(rb.uniform(*BAY_DEPTH)) * L
            t = np.clip((u - c) / hw, -1, 1)
            wgt = np.clip(1.0 - t * t, 0.0, 1.0) ** BAY_P      # a smooth bell: a ROUNDED floor (parabolic at the centre), no flat
            d0c = float(np.interp(c, u, d))
            d = d * (1.0 - wgt) + (-dep + bfr) * wgt          # the bay's own fractal shore (no straight floor)
            bays.append(dict(centre_u=round(c, 3), centre_km=round(c * L, 1), half_width_km=round(hw * L, 1), depth_inward_of_line_km=round(dep, 1),
                             depth_below_completed_coast_km=round(d0c + dep, 1)))
        d = np.maximum(d, -cap)
        d[0] = d[-1] = 0.0
    rec = dict(L_km=round(L, 2), cap_km=round(cap, 2), bulge_km=round(b, 2), closure_p=CLOSURE_P, lobes=lob_rec, bays=bays,
               fractal_rms_km=round(FRACTAL_RMS * L, 2),
               fractal_lams_km=lams, d_max_out_km=round(float(d.max()), 2), d_max_in_km=round(float(-d.min()), 2),
               d_max_out_share=round(float(d.max() / L), 4), d_max_in_share=round(float(-d.min() / L), 4),
               seeds=[SEED, slug, "adq140_completion_v1", "large|fractal"])
    return s, d, rec


def apply_completion(mask, LAT, LON, edge, s_grid, d, rows_sl, cols_sl):
    """Replace the straight edge inside the band by the coast n = d(s); returns the new mask (body only)."""
    sub = mask[rows_sl, cols_sl]
    la, lo = LAT[rows_sl, cols_sl], LON[rows_sl, cols_sl]
    L = s_grid[-1]
    if edge["edge"] == "south":
        s = (lo - edge["lon_a"]) * KMD * np.cos(np.radians(edge["lat_e"]))
        n = (edge["lat_e"] - la) * KMD
    else:
        s = (edge["lat_top"] - la) * KMD
        n = (lo - edge["lon_e"]) * KMD * np.cos(np.radians(la))
    band = (s >= 0) & (s <= L) & (np.abs(n) <= COMPLETION_SHARE * L + 2.0)
    dd = np.interp(s, s_grid, d)
    new = sub.copy()
    new[band] = np.where(n[band] >= 0, n[band] < dd[band], sub[band] & (n[band] < dd[band]))
    out = mask.copy()
    out[rows_sl, cols_sl] = new
    ends = []
    for sv in (0.0, L):
        if edge["edge"] == "south":
            ends.append((edge["lat_e"], edge["lon_a"] + sv / (KMD * np.cos(np.radians(edge["lat_e"])))))
        else:
            ends.append((edge["lat_top"] - sv / KMD, edge["lon_e"]))
    return out, ends, int((new & ~sub).sum()), int((sub & ~new).sum())


def round_corners(mask, LAT, LON, ends, step_km=1.0, r_km=40.0, sigma_km=7.0):
    out = mask.copy()
    changed = 0
    for (la, lo) in ends:
        dkm = np.hypot((LAT - la) * KMD, (LON - lo) * KMD * np.cos(np.radians(la)))
        win = dkm <= r_km
        if not win.any():
            continue
        ys, xs = np.nonzero(win)
        sl = (slice(max(0, ys.min() - 20), ys.max() + 21), slice(max(0, xs.min() - 20), xs.max() + 21))
        sm = ndimage.gaussian_filter(mask[sl].astype(np.float32), sigma_km / step_km) >= 0.5
        w = win[sl]
        before = out[sl].copy()
        out[sl] = np.where(w, sm, out[sl])
        changed += int((out[sl] != before).sum())
    return out, changed


# ------------------------------------------------------------------ measures
def coast_km(mask, dy_rows, dx_rows):
    """Crofton: 4-neighbour land/water edges x their km lengths x pi/4."""
    m = mask.astype(np.int8)
    v = np.abs(np.diff(m, axis=0))                      # edges between rows r, r+1: length = dx at that latitude
    h = np.abs(np.diff(m, axis=1))                      # edges between columns: length = dy
    dxm = 0.5 * (dx_rows[:-1] + dx_rows[1:])
    return float((v.sum(axis=1) * dxm).sum() + (h.sum(axis=1) * dy_rows).sum()) * np.pi / 4.0


def inlet_report(inlet, vbay, post, reef_coast, sea_p, chan, my, mx, sst, lat_r, lon_c):
    """v2: the inlet after the feather -- still open (the bay cell joined to the open ocean), the channel's water cells;
    the bay's shore in the reef record (rule A at its cells; Titha's reef code 3 = the authored NW bay box, which the V
    opens off, 2 = not reefed)."""
    if inlet is None:
        return None
    r = dict(inlet)
    by, bx = r.pop("bay_cell")
    r["open_after_feather"] = bool(sea_p[by, bx])
    cw = chan & (post == 0)
    r["channel_cells_water_after_feather"] = int(cw.sum())
    zone_ = ndimage.binary_dilation(vbay | chan, S8, 2)
    ys, xs = np.nonzero(zone_ & (reef_coast > 0))
    if ys.size:
        ok, tw, _ = sst.eligible(lat_r[ys], lon_c[xs], rule="A")
        codes, cnt = np.unique(reef_coast[ys, xs], return_counts=True)
        r["bay_shore"] = dict(reef_cells=int(ys.size), codes={int(c_): int(n_) for c_, n_ in zip(codes, cnt)},
                              rule_A_eligible_share=round(float(ok.mean()), 4), T_winter_C=[round(float(tw.min()), 2), round(float(tw.max()), 2)],
                              note="code 3 = inside Titha's authored NW-bay reef box (R45-5), 2 = outside it; rule A decides eligibility (R109 / ADQ-156)")
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frame", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-feather", action="store_true")
    ap.add_argument("--feather-core", choices=("v3", "v4"), default="v3", help="v2: the Stage G feather core (v3 = v1, the production core; v4 = the neck-only thin holds)")
    ap.add_argument("--no-inlet", action="store_true", help="v2: no ADQ-155 inlet (v1's enclosed V)")
    ap.add_argument("--no-bays", action="store_true", help="v2: no ADQ-158 inward bays (v1's completions)")
    a = ap.parse_args()
    global BAYS_ON, INLET_ON
    BAYS_ON, INLET_ON = not a.no_bays, not a.no_inlet
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.mkdir(parents=True)
    t0 = time.time()
    fpath = Path(a.frame)
    rec = json.loads(fpath.read_text(encoding="utf-8"))
    g = SG2.sheet_geom(rec["slug"], frame=fpath)               # the adapter v2 serves the frame
    H, W = g.H, g.W
    lat_r = np.asarray(g.latlon(np.arange(H, dtype=np.float64), np.zeros(H))[0], np.float64)
    lon_c = np.asarray(g.latlon(np.zeros(W), np.arange(W, dtype=np.float64))[1], np.float64)
    area_r = np.asarray(g.area_km2(np.arange(H, dtype=np.float64), np.zeros(H)), np.float64)
    dy_r = np.array([g.step_at(float(r), 0.0)[0] for r in range(H)])
    dx_r = np.array([g.step_at(float(r), 0.0)[1] for r in range(H)])
    my, mx = g.mean_step_km()
    print(f"frame {rec['slug']}: {H} x {W}; adapter {g.describe()}", flush=True)
    LAT = np.repeat(lat_r[:, None], W, 1)
    LON = np.repeat(lon_c[None, :], H, 0)
    # 1 + 2: landness, the seam repair, the 1-km sample
    lnd, Bm, org = load_art_landness(rec["lat_n"], rec["lat_s"], rec["lon_w"], rec["lon_e"])
    seam_px = repair_seam(lnd, org, TITHA_SEAM_BOX)
    land0 = np.zeros((H, W), bool)
    lnd0 = np.zeros((H, W), np.float32)
    for r0 in range(0, H, 256):
        r1 = min(H, r0 + 256)
        ay = (LM - LAT[r0:r1]) / ADLAT - 0.5 - org[0]
        ax = LON[r0:r1] / ADLON - 0.5 - org[1]
        v = ndimage.map_coordinates(lnd, [ay, ax], order=1, mode="nearest")
        lnd0[r0:r1] = v
        land0[r0:r1] = v >= 0.5
    # bodies
    lab, nlab = ndimage.label(land0, S8)
    island = np.zeros((H, W), np.uint8)
    seeds_hit = {}
    for iid, it in ISLANDS.items():
        comps = set()
        for (la, lo) in it["seeds"]:
            r = int(round((rec["lat_n"] - la) / rec["dlat_deg"] - 0.5)); c = int(round((lo - rec["lon_w"]) / rec["dlon_deg"] - 0.5))
            if not (0 <= r < H and 0 <= c < W):
                continue
            if lab[r, c] == 0:
                win = lab[max(0, r - 10):r + 11, max(0, c - 10):c + 11]
                vv, cnt = np.unique(win[win > 0], return_counts=True)
                if len(vv):
                    comps.add(int(vv[np.argmax(cnt)]))
            else:
                comps.add(int(lab[r, c]))
        if comps:
            island[np.isin(lab, list(comps))] = iid
            seeds_hit[it["id"]] = sorted(comps)
    foreign = land0 & (island == 0)
    art_only = island.copy()
    # 4: the completions
    comp_rep = {}
    for iid, it in ISLANDS.items():
        if "edge" not in it or it["id"] not in seeds_hit:
            continue
        edge = art_edge(Bm, org, it["seeds"][0], it["edge"])
        s_grid, d, prof = completion_profile(it["slug"], edge["L_km"])
        m = island == iid
        ys, xs = np.nonzero(m)
        pad = int(COMPLETION_SHARE * edge["L_km"]) + 40
        rows_sl = slice(max(0, ys.min() - pad), min(H, ys.max() + pad + 1))
        cols_sl = slice(max(0, xs.min() - pad), min(W, xs.max() + pad + 1))
        newm, ends, added, removed = apply_completion(m, LAT, LON, edge, s_grid, d, rows_sl, cols_sl)
        newm, rounded = round_corners(newm, LAT, LON, ends)
        newm &= ~foreign
        lb, nb = ndimage.label(newm, S8)
        if nb > 1:
            sizes = np.bincount(lb.ravel())[1:]
            newm = lb == (int(np.argmax(sizes)) + 1)
        newm = ndimage.binary_fill_holes(newm)
        island[m & ~newm] = 0
        island[newm] = iid
        a_art = float((m * area_r[:, None]).sum()); a_new = float((newm * area_r[:, None]).sum())
        extra = {}
        if it["edge"] == "east":
            inside_lp = LON >= LP_FRAME_WEST_LON
            extra = dict(lp_frame_west_lon=LP_FRAME_WEST_LON,
                         land_in_lp_frame_footprint_km2_art=round(float(((m & inside_lp) * area_r[:, None]).sum()), 1),
                         land_in_lp_frame_footprint_km2_completed=round(float(((newm & inside_lp) * area_r[:, None]).sum()), 1),
                         land_beyond_art_clip_km2=round(float(((newm & (LON > edge["lon_e"])) * area_r[:, None]).sum()), 1),
                         precedence="R5-4 / R107-2: the world island takes precedence on its own body at the stitch")
        else:
            below = LAT <= AU_FRAME_NORTH_LAT
            extra = dict(au_frame_north_lat=AU_FRAME_NORTH_LAT,
                         land_south_of_au_frame_edge_km2_completed=round(float(((newm & below) * area_r[:, None]).sum()), 1),
                         land_beyond_art_clip_km2=round(float(((newm & (LAT < edge["lat_e"])) * area_r[:, None]).sum()), 1))
        comp_rep[it["id"]] = dict(edge=edge, profile=prof, cells_added=added, cells_removed=removed,
                                  corner_cells_changed=rounded, area_art_km2=round(a_art, 1),
                                  area_completed_km2=round(a_new, 1), area_change_km2=round(a_new - a_art, 1),
                                  area_change_pct=round(100 * (a_new - a_art) / a_art, 3), **extra)
        print(it["id"], "completion:", json.dumps({k: v for k, v in comp_rep[it["id"]].items() if k != "edge"})[:400], flush=True)
    # enclosed water: fill specks < POND_FILL_KM2 inside one island; keep and report the larger bodies
    water = island == 0
    wl, nwl = ndimage.label(water, S8)
    sizes = np.bincount(wl.ravel(), weights=np.repeat(area_r[:, None], W, 1).ravel(), minlength=nwl + 1)
    ocean_id = int(np.argmax(sizes[1:]) + 1)
    enclosed = []
    filled_ponds = 0
    for k in range(1, nwl + 1):
        if k == ocean_id:
            continue
        mk = wl == k
        ring = ndimage.binary_dilation(mk, S8) & ~mk
        owners = np.unique(island[ring])
        owners = owners[owners > 0]
        ys_, xs_ = np.nonzero(mk)
        rec_k = dict(km2=round(float(sizes[k]), 1), lat=round(float(lat_r[int(ys_.mean())]), 3),
                     lon=round(float(lon_c[int(xs_.mean())]), 3), islands=[ISLANDS[int(o)]["id"] for o in owners])
        if sizes[k] < POND_FILL_KM2 and len(owners) == 1 and not foreign[ring].any():
            island[mk] = int(owners[0])
            filled_ponds += 1
            rec_k["action"] = "filled (a sub-art-pixel threshold speck)"
        else:
            rec_k["action"] = "KEPT as enclosed water (an author question)"
        enclosed.append(rec_k)
    # v2 (R109 / ADQ-155): Titha's V is a sea BAY joined to the NW bay by a NARROW INLET -- one channel INLET_W_KM wide
    # through the brush-overlap seam at the narrowest land crossing between the V water and the open ocean; held in the feather
    chan = np.zeros((H, W), bool)
    vbay = np.zeros((H, W), bool)
    inlet = None
    if INLET_ON and (island == 1).any():
        water = island == 0
        wl, nwl = ndimage.label(water, S8)
        sizes = np.bincount(wl.ravel(), weights=np.repeat(area_r[:, None], W, 1).ravel(), minlength=nwl + 1)
        ocean_id = int(np.argmax(sizes[1:]) + 1)
        cand = []
        for k in range(1, nwl + 1):
            if k == ocean_id or sizes[k] < POND_FILL_KM2:
                continue
            mk = wl == k
            own = np.unique(island[ndimage.binary_dilation(mk, S8) & ~mk])
            if set(own[own > 0].tolist()) == {1}:
                cand.append((float(sizes[k]), k))
        if cand:
            vk = max(cand)[1]
            vm = wl == vk
            vbay = vm.copy()
            oc = wl == ocean_id
            d_oc, (oy, ox) = ndimage.distance_transform_edt(~oc, sampling=(my, mx), return_indices=True)
            vy, vx = np.nonzero(vm)
            k0 = int(np.argmin(d_oc[vy, vx]))
            p0 = np.array([vy[k0], vx[k0]], float); p1 = np.array([oy[vy[k0], vx[k0]], ox[vy[k0], vx[k0]]], float)
            a0, a1 = int(min(p0[0], p1[0])) - 6, int(max(p0[0], p1[0])) + 7
            b0, b1 = int(min(p0[1], p1[1])) - 6, int(max(p0[1], p1[1])) + 7
            Yc, Xc = np.mgrid[a0:a1, b0:b1].astype(np.float64)
            vv = (p1 - p0) * np.array([my, mx]); Lseg = float(np.hypot(*vv))
            qy, qx = (Yc - p0[0]) * my, (Xc - p0[1]) * mx
            tt = np.clip((qy * vv[0] + qx * vv[1]) / max(Lseg ** 2, 1e-9), 0.0, 1.0)
            dperp = np.hypot(qy - tt * vv[0], qx - tt * vv[1])
            sub = (dperp <= INLET_W_KM / 2.0)
            chan[a0:a1, b0:b1] = sub
            chan &= (island == 1) | vm | oc
            cut = chan & (island == 1)
            island[cut] = 0
            pm = 0.5 * (p0 + p1)
            inlet = dict(reading='R109 / ADQ-155: a sea bay joined to the NW bay by a narrow inlet; width = INLET_W_KM (the integrator reading 2-5 km)',
                         width_km=INLET_W_KM, crossing_km=round(Lseg, 2), cells_opened=int(cut.sum()), channel_cells=int(chan.sum()),
                         centre_latlon=[round(float(lat_r[int(round(pm[0]))]), 4), round(float(lon_c[int(round(pm[1]))]), 4)],
                         bay_km2=round(float(sizes[vk]), 1), bay_end_latlon=[round(float(lat_r[int(p0[0])]), 4), round(float(lon_c[int(p0[1])]), 4)],
                         ocean_end_latlon=[round(float(lat_r[int(p1[0])]), 4), round(float(lon_c[int(p1[1])]), 4)],
                         held_in_feather=True, bay_cell=[int(vy[k0]), int(vx[k0])])
            print('v2 inlet (ADQ-155):', inlet, flush=True)
    # 3 (+R107-3): the sub-lobes
    lobe = np.zeros((H, W), np.uint8)
    lobe[(island == 1) & (LAT >= TITHA_LOBE_LAT)] = 11
    neck = None
    if (island == 3).any():
        (la1, lo1), (la2, lo2) = W03_LOBE_CENTRES
        r1 = int(round((rec["lat_n"] - la1) / rec["dlat_deg"])); r2 = int(round((rec["lat_n"] - la2) / rec["dlat_deg"]))
        widths = (island == 3).sum(axis=1)
        rr = np.arange(min(r1, r2), max(r1, r2))
        nr = int(rr[np.argmin(widths[rr])])
        neck = dict(row=nr, lat=round(float(lat_r[nr]), 4), width_km=round(float(widths[nr] * dx_r[nr]), 1))
        lobe[(island == 3) & (np.arange(H)[:, None] > nr)] = 4
    pre = island.copy()
    # 5: the Stage G feather
    feather_rep = None
    post = pre.copy()
    if not a.no_feather:
        land = pre > 0
        water = ~land
        wl, nw = ndimage.label(water, S8)
        body = wl.astype(np.int32)
        hold = chan.copy()                          # v2: the ADQ-155 inlet is held through the feather (v1: no hold)
        noise = np.zeros((H, W), np.float32)
        best = np.full((H, W), np.inf, np.float32)
        lam_used = None
        for iid, it in ISLANDS.items():
            m = pre == iid
            if not m.any():
                continue
            ys, xs = np.nonzero(m)
            pad = 100
            sl = (slice(max(0, ys.min() - pad), min(H, ys.max() + pad + 1)),
                  slice(max(0, xs.min() - pad), min(W, xs.max() + pad + 1)))
            nz, lams = SF.octave_noise(m[sl].shape, (my, mx), LAM_MAX_KM,
                                       lambda lam, s_=it["slug"]: SS.rng(SEED, s_, "shore_feather_v3", int(round(lam * 1000))))
            lam_used = lams
            dist = ndimage.distance_transform_edt(~m[sl]).astype(np.float32)
            take = dist < best[sl]
            noise[sl] = np.where(take, nz, noise[sl])
            best[sl] = np.where(take, dist, best[sl])
            del nz, dist
        new_body, frep = (SF4 if a.feather_core == "v4" else SF).feather(body, hold, noise, (my, mx), A_RMS, A_PEAK, log=lambda s: print(s, flush=True))
        del noise, best
        nland = new_body == 0
        lb, nb = ndimage.label(nland, S8)
        # map each feathered land component to the pre id it overlaps most (the core keeps components 1:1)
        ov = np.bincount(lb[nland].ravel() * 8 + pre[nland].astype(np.int64), minlength=(nb + 1) * 8).reshape(nb + 1, 8)
        cid = np.argmax(ov[:, 1:], axis=1) + 1
        cid[0] = 0
        post = cid[lb].astype(np.uint8)
        post[~nland] = 0
        feather_rep = dict(a_rms_km=round(A_RMS, 4), a_peak_km=round(A_PEAK, 4), lam_max_km=LAM_MAX_KM, lams_km=lam_used,
                           step_yx_km=[round(my, 6), round(mx, 6)], core=("cearoi_shore_feather_v4.feather" if a.feather_core == "v4" else "cearoi_shore_feather_v3.feather"),
                           seeds=dict(project_seed=SEED, keys=["<island slug>", "shore_feather_v3", "<lam m>"]),
                           report={k: v for k, v in frep.items() if k != "rounds_log"}, rounds_log=frep.get("rounds_log"),
                           land_components_pre=int(ndimage.label(land, S8)[1]), land_components_post=int(nb))
        lobe_post = np.zeros_like(lobe)
        lobe_post[(post == 1) & (LAT >= TITHA_LOBE_LAT)] = 11
        if neck is not None:
            lobe_post[(post == 3) & (np.arange(H)[:, None] > neck["row"])] = 4
    else:
        lobe_post = lobe.copy()
    # 6: measures + carried records
    sst = RR.SSTField()
    wl_p, _ = ndimage.label(post == 0, S8)
    sea_p = wl_p == (int(np.argmax(np.bincount(wl_p.ravel())[1:])) + 1)     # the open ocean (enclosed water carries no reef)
    tab = {}
    reef_coast = np.zeros((H, W), np.uint8)       # 1 eligible, 2 ineligible (cold), 3 authored (Titha NW bay)
    for iid, it in ISLANDS.items():
        row = dict(id=it["id"], slug=it["slug"], name=it["name"])
        for nm, arr in (("art_1km", art_only), ("completed_pre_feather", pre), ("feathered", post)):
            m = arr == iid
            if not m.any():
                continue
            akm = float((m * area_r[:, None]).sum())
            row[f"area_km2_{nm}"] = round(akm, 1)
            row[f"area_sqmi_{nm}"] = round(akm / 2.589988, 1)
            row[f"coast_km_{nm}"] = round(coast_km(m, dy_r, dx_r), 1)
        if iid == 1:
            for nm, arr in (("completed_pre_feather", lobe), ("feathered", lobe_post)):
                row[f"north_lobe_km2_{nm}"] = round(float(((arr == 11) * area_r[:, None]).sum()), 1)
        if iid == 3:
            for nm, arr in (("completed_pre_feather", lobe), ("feathered", lobe_post)):
                s4 = float(((arr == 4) * area_r[:, None]).sum())
                row[f"south_lobe_W-ISL-04_km2_{nm}"] = round(s4, 1)
            row["neck"] = neck
        # reef record on the feathered coast: the water cells 4-adjacent to the island
        m = post == iid
        if m.any():
            cw = ndimage.binary_dilation(m, S4) & sea_p
            ys, xs = np.nonzero(cw)
            ok, tw, ta = sst.eligible(lat_r[ys], lon_c[xs], rule="A")
            code = np.where(ok, 1, 2).astype(np.uint8)
            if iid == 1:
                la_s, la_n, lo_w, lo_e = TITHA_NW_BAY
                inb = (lat_r[ys] >= la_s) & (lat_r[ys] <= la_n) & (lon_c[xs] >= lo_w) & (lon_c[xs] <= lo_e)
                code = np.where(inb, 3, 2).astype(np.uint8)          # Titha: the authored bay only (R45-5)
            reef_coast[ys, xs] = code
            frac_ok = float(ok.mean())
            row["reef"] = dict(stage=it["stage"], stage_note=it["stage_note"], coast_cells=int(len(ys)),
                               T_winter_C=[round(float(tw.min()), 2), round(float(tw.max()), 2)],
                               SST_annual_C=[round(float(ta.min()), 2), round(float(ta.max()), 2)],
                               eligible_share_rule_A=round(frac_ok, 4),
                               eligible_coast_km_rule_A=round(frac_ok * row.get("coast_km_feathered", 0.0), 1),
                               authored_bay_coast_km=(round(float((code == 3).mean()) * row.get("coast_km_feathered", 0.0), 1)
                                                      if iid == 1 else None),
                               river_mouth_rule=f"pending Stage H routing: no reef within {RR.R0_KM} km x sqrt(Q/1000) of a "
                                                f"mouth with Q >= {RR.Q_MIN_M3S:.0f} m3/s")
        tab[it["id"]] = row
    carried = dict(cliff_cap_m=CLIFF_CAP_M, cliff_cap_authority="R107-7: 'Illiriac rocks should allow for a maximum of "
                   "1100m sea cliffs before crumbling occurs' -- a world constant, a hard cap in the Stage H recipe",
                   cliff_share=CLIFF_SHARE, cliff_authority="R96 / R107-7 (windward E headlands; Titha's authored south tip "
                   "at the plateau edge 450-650 m; R106-4 graded patches)",
                   layout_plan="R107-4: stageH_W-ISL-01_titha_layout.png is the Titha plan (summit 7.66 S, 13.58 E, 6,500 m)",
                   reef_rule=dict(rule="A: T_winter >= 18 C (Kleypas et al. 1999); B (alt): annual SST in 23-29 C (canon)",
                                  sst=sst.paths, mouth_rule=dict(q_min_m3s=RR.Q_MIN_M3S, r0_km=RR.R0_KM),
                                  stages=RR.STAGE, per_island={k: v.get("reef") for k, v in tab.items()},
                                  raster="reef_coast in outline.npz: 1 eligible (rule A), 2 not eligible, 3 Titha authored bay"),
                   summit_rule="R107-12: Titha's summit follows the Stage E snowline rule (ADQ-83 a)")
    np.savez_compressed(out / "outline.npz", island_art_1km=art_only, island_pre=pre, island_post=post, lobe_pre=lobe,
                        lobe_post=lobe_post, foreign=foreign, reef_coast=reef_coast, landness=lnd0.astype(np.float16))
    rep = dict(producer=Path(__file__).name, date=str(date.today()), frame=str(fpath), frame_record=rec,
               adapter=g.describe(), runtime_s=round(time.time() - t0, 1),
               inputs=dict(art=str(ART), art_sha256=sha256(ART), frame_sha256=sha256(fpath)),
               seam_repair_art_px=seam_px, seeds_components=seeds_hit, enclosed_water=enclosed,
               ponds_filled=filled_ponds, pond_fill_km2=POND_FILL_KM2,
               foreign_land_cells=int(foreign.sum()), foreign_land_km2=round(float((foreign * area_r[:, None]).sum()), 1),
               completions=comp_rep, feather=feather_rep, islands=tab, carried_records=carried,
               inlet_v2=inlet_report(inlet, vbay, post, reef_coast, sea_p, chan, my, mx, sst, lat_r, lon_c), options_v2=dict(feather_core=a.feather_core, inlet=INLET_ON, bays=BAYS_ON),
               authority="R107-1/2/3/7/10/11/12 (batch 23), R85-1, R86-1, R96, R106-4")
    (out / "report.json").write_text(json.dumps(rep, indent=1, default=float), encoding="utf-8")
    (out / "carried_records.json").write_text(json.dumps(carried, indent=1, default=float), encoding="utf-8")
    print(f"DONE {rec['slug']} in {time.time() - t0:.0f} s", flush=True)
    for k, v in tab.items():
        print(k, {kk: vv for kk, vv in v.items() if kk.startswith("area_km2") or kk.startswith("coast")})


if __name__ == "__main__":
    main()
