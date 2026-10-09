#!/usr/bin/env python3
"""l3_clip_coast_v1.py -- THE CLIP-COAST COMPLETION (R114-6, R107-2's reading): a post-model pass on a sheet's final
candidate that replaces the straight coast a sheet's OWN frame edge cut through an island with a natural coast, built
INSIDE the sheet (Agent N, 2026-10-01; PROPOSED for installation in v3_new_world/modeling/scripts/).

    python l3_clip_coast_v1.py --slug arisca_ulthwain \
        --heights ../intermediates/rf1/drainage_integrity_20261001_c2_arisca_ulthwain/arisca_ulthwain_elev_integrity.npy \
        --partition partition_20260924_v17d_arisca_ulthwain \
        --islands ARISCA_ULTHWAIN-ISL-045,ARISCA_ULTHWAIN-ISL-058 \
        --inventory ../intermediates/rf1/island_inventory_20261001_v3/inventory.json \
        --out ../intermediates/rf1/clip_coast_<tag>_<slug> --out-partition ../intermediates/rf1/partition_<tag>_<slug> \
        [--pub-dir S12_clip_coast]

WHY. R114-6: the straight coasts where Arisca-Ulthwain's top edge (-10.707 deg) cuts ISL-045 (130.5 km) and ISL-058
(75.9 km), LP's bottom edge (-11.045 deg) cuts LP-ISL-141 (115.3 km) and Karas Guran's left edge cuts Larens Island
(KARAS_GURAN-ISL-017, 142.0 km) are completed "as R107-2 did". The land beyond each cut lies OUTSIDE the owning sheet's
raster (the overlapping sheet and the world art both draw sea there; Agent N s02), so the coast is built INSIDE the sheet.
Outward bulges would need land outside the raster: an island is never split across two sheets (the coordinator), so this
version departs INWARD only (the alternative -- re-hosting a whole island on its own local frame -- is documented in the
report, not built).

THE COAST (R107-2's machinery, l3_world_island_outline_v2.completion_profile, made inward-only). Along the cut, s in
[0, L], u = s / L; positive = INWARD (km):
  raw = b (1 - (2u-1)^2)^0.6 + sin(pi u) [lobes + fractal]        b ~ U(0.10, 0.18) L_eff (the island's arc)
     lobes: 2-3 seeded raised cosines (centres U(0.15, 0.85), half-widths U(0.10, 0.22), amplitudes U(-0.08, +0.08) L_eff)
     fractal: octaves L/4 .. 4 native px (the Stage G floor), weight (lam/lam_max)^0.55 (the R78 rim spectrum), RMS 0.025 L_eff
  d = cap tanh(raw / cap), cap = 0.30 L (R107-2's 30%), never below 0.03 L_eff sin(pi u)^0.6 (no straight stretch survives)
  bays (R109-4's "a few bays", the inward reading): 1-2 (L < 100 km) or 2-3 seeded bells, half-widths U(0.08, 0.12) L,
     depth U(0.03, 0.07) L_eff beyond the curve, their own fractal shore (RMS 0.02 L_eff); then d <= cap again
  L_eff = min(L, median inward depth of the island along the cut): a sliver island cut along its long side (LP-ISL-141,
     ~13 cells deep) is not given a 30%-of-115-km bite; d is also held to <= 0.5 x the island's local inward depth.
  The ends (u = 0, 1) are 0: the departure tapers to nothing where the drawn coast resumes.
Rasterised at native resolution: a cell of the island at inward index j (0 = the edge row/column) along-cut cell i
becomes SEA when (j + 0.5) step_in < d(s_i). Cells within 2 cells of a lake are never taken (R12 / I5). If a bay would
split the island, d is scaled by 0.85 until it does not.

THE SEA IDENTITY. Cells turned to sea take cls 0 (ocean), lake_id / valley_id / corridor_id 0, land_final False, height
0.0 (the candidate's sea value), and the record (elev_feathered) 0.0 in the output partition.

THE SHORE GRADE. The remaining island's new shore is graded to a profile measured on THAT ISLAND'S OWN natural coasts:
  natural-coast sample: island cells nearer (EDT, km, on the native metric) to the island's drawn sea than to the cut;
  P_q(d): the q-quantile of height at distance d from water, q in {0.25, 0.5, 0.75, 0.9}, 1-cell bins to D_prof;
  per cell q(x) in [0.25, 0.9], centred on the median (0.5 + 0.18 n, n smooth seeded noise): the new shore takes the
  natural coasts' own height distribution, not a uniform ring (a first draft centred on 0.7 set the shore ~p70);
  target T(x) = P_q(x)(d_new) + hp(x), hp = z - gaussian(z, 1.5 cells) (the terrain's own texture kept);
  z_new = z - w(d_new) max(0, z - T), w = 1 - smoothstep(d_new / D_g): ONLY LOWERS; D_g = the distance at which the
  natural P75 reaches 90 % of its own plateau, bounded to [3, 25] km; d_new = distance to the NEW sea only.
  The R107-7 1,100 m limit and R106-4's graded patches hold by construction (gate: the largest shore drop on the new coast).

GATES (any red = refused, nothing written): only the named islands' cells change; every other cell bit-exact (heights and
partition); land heights never raised; new sea not adjacent to a lake; each island stays one component; realised
departure <= 30 % L; no straight run of more than 3 cells left on the cut line (ends excepted); the new shore's largest
drop above the water <= 1,100 m. Reported: per-island area before/after, L, L_eff, departure max/mean/share, bays,
natural vs new-shore profiles and slope distributions; before/after plates beside the island's own natural coast.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

_HERE = Path(__file__).resolve().parent
_CAND = Path(__file__).resolve().parents[3] if len(Path(__file__).resolve().parents) > 3 else _HERE
PROJECT = Path(os.environ.get("CEAROI_PROJECT", "")) if os.environ.get("CEAROI_PROJECT") else (
    _CAND if (_CAND / "v3_new_world").exists() else Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding"))
SCRIPTS = PROJECT / "v3_new_world/modeling/scripts"
for p in (str(_HERE), str(SCRIPTS)):
    if p not in sys.path:
        sys.path.insert(0, p)
import cearoi_metric_v1 as M  # noqa: E402
import cearoi_s12_sheet_geom_v2 as SG2  # noqa: E402
import cearoi_seeds_v1 as SS  # noqa: E402

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PUB_ROOT = PROJECT / "Review/overlays and ai output"
SEED = 20260918
SCHEMA = "r114_6_clip_coast_v1"
CLOSURE_P = 0.6
SPEC_EXP = 0.55            # cearoi_shore_feather_v3.SPEC_EXP
LAM_MIN_PX = 4.0           # cearoi_shore_feather_v3.LAM_MIN_PX (the Stage G octave floor)
FRACTAL_RMS = 0.025
BAY_HW, BAY_DEP, BAY_SEP, BAY_P, BAY_FRAC = (0.08, 0.12), (0.03, 0.07), 0.26, 1.5, 0.02
FLOOR_SHARE = 0.03
DEPTH_SHARE = 0.5
LAKE_GUARD = 2
CORNER_R = 3              # the corner clean-up opening radius (cells)
TAIL_CELLS = 2            # a column this many cells deep (or fewer) at the cut is clip residue
WIN_PAD = 16              # the integrity window: the island's bounding box + this many cells
QS = (0.25, 0.5, 0.75, 0.9)
CLIFF_CAP_M = 1100.0
S4 = ndimage.generate_binary_structure(2, 1)
S8 = np.ones((3, 3), bool)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 22), b""):
            h.update(c)
    return h.hexdigest()


def resolve_part(name):
    p = Path(name)
    return p if p.exists() else RF / name


def border_runs(land):
    """Land runs on the four frame edges: (edge, along indices array)."""
    H, W = land.shape
    out = []
    for edge, line in (("top", land[0]), ("bottom", land[H - 1]), ("left", land[:, 0]), ("right", land[:, W - 1])):
        idx = np.nonzero(line)[0]
        if idx.size == 0:
            continue
        for run in np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1):
            out.append((edge, run))
    return out


def edge_cells(edge, run, H, W):
    """(y, x) of the edge cells of a run, and a function (i_along, j_inward) -> (y, x)."""
    if edge == "top":
        return (lambda i, j: (j, i))
    if edge == "bottom":
        return (lambda i, j: (H - 1 - j, i))
    if edge == "left":
        return (lambda i, j: (i, j))
    return (lambda i, j: (i, W - 1 - j))


def completion_profile(slug, gid, L, L_eff, step_along):
    """Inward departure d(s) (km) on a 0.25 km grid; R107-2's profile made inward-only (module docstring)."""
    ds = 0.25
    s = np.arange(0.0, L + ds / 2, ds)
    u = s / L
    r = SS.rng(SEED, slug, gid, SCHEMA, "large")
    b = float(r.uniform(0.10, 0.18)) * L_eff
    bulge = b * np.clip(1.0 - (2.0 * u - 1.0) ** 2, 0.0, None) ** CLOSURE_P
    nlob = int(r.integers(2, 4))
    lobes = np.zeros_like(s)
    lob_rec = []
    for _ in range(nlob):
        c = float(r.uniform(0.15, 0.85)); hw = float(r.uniform(0.10, 0.22)); amp = float(r.uniform(-0.08, 0.08)) * L_eff
        t = np.clip((u - c) / hw, -1, 1)
        lobes += amp * 0.5 * (1 + np.cos(np.pi * t))
        lob_rec.append(dict(centre=round(c, 3), half_width=round(hw, 3), amp_km=round(amp, 2)))

    def fractal(rr, rms):
        lam = L / 4.0
        lam_max = lam
        f = np.zeros_like(s)
        lams = []
        while lam >= LAM_MIN_PX * step_along - 1e-9:
            g = ndimage.gaussian_filter1d(rr.standard_normal(s.size), lam / 4.0 / ds, mode="reflect")
            sd = float(g.std())
            if sd > 0:
                f += (lam / lam_max) ** SPEC_EXP * g / sd
            lams.append(round(lam, 2))
            lam /= 2.0
        return f / (float(f.std()) or 1.0) * rms, lams

    frac, lams = fractal(SS.rng(SEED, slug, gid, SCHEMA, "fractal"), FRACTAL_RMS * L_eff)
    raw = bulge + np.sin(np.pi * u) * (lobes + frac)
    cap = 0.30 * L
    d = cap * np.tanh(raw / cap)
    floor = FLOOR_SHARE * L_eff * np.clip(np.sin(np.pi * u), 0.0, None) ** CLOSURE_P
    d = np.maximum(d, floor)
    rb = SS.rng(SEED, slug, gid, SCHEMA, "bays")
    nb_rng = (1, 2) if L < 100.0 else (2, 3)
    nbay = int(rb.integers(nb_rng[0], nb_rng[1] + 1))
    cs = []
    for _ in range(400):
        if len(cs) == nbay:
            break
        c = float(rb.uniform(0.15, 0.85))
        if all(abs(c - c2) >= BAY_SEP for c2 in cs):
            cs.append(c)
    bfr, _ = fractal(SS.rng(SEED, slug, gid, SCHEMA, "bay_fractal"), BAY_FRAC * L_eff)
    bays = []
    for c in sorted(cs):
        hw = float(rb.uniform(*BAY_HW)); dep = float(rb.uniform(*BAY_DEP)) * L_eff
        t = np.clip((u - c) / hw, -1, 1)
        w = np.clip(1.0 - t * t, 0.0, 1.0) ** BAY_P
        d = d + (dep + bfr) * w
        bays.append(dict(centre_u=round(c, 3), centre_km=round(c * L, 1), half_width_km=round(hw * L, 1),
                         extra_depth_km=round(dep, 2)))
    d = np.clip(d, 0.0, cap)
    d[0] = d[-1] = 0.0
    rec = dict(L_km=round(L, 2), L_eff_km=round(L_eff, 2), cap_km=round(cap, 2), arc_b_km=round(b, 2),
               closure_p=CLOSURE_P, lobes=lob_rec, bays=bays, fractal_rms_km=round(FRACTAL_RMS * L_eff, 3),
               fractal_lams_km=lams, floor_share=FLOOR_SHARE,
               seeds=[SEED, slug, gid, SCHEMA, "large|fractal|bays|bay_fractal"],
               seed_ints=[SS.feature_seed(SEED, slug, gid, SCHEMA, k) for k in ("large", "fractal", "bays", "bay_fractal")])
    return s, d, rec


def edt_km(water, dy, dx):
    return ndimage.distance_transform_edt(~water, sampling=(dy, dx))


def profile(dist, z, sample, dbin, dmax):
    edges = np.arange(0.0, dmax + dbin, dbin)
    rows = []
    for a, b in zip(edges[:-1], edges[1:]):
        m = sample & (dist >= a) & (dist < b)
        if m.sum() >= 5:
            rows.append([0.5 * (a + b)] + [float(np.quantile(z[m], q)) for q in QS] + [int(m.sum())])
    return np.array(rows) if rows else np.zeros((0, len(QS) + 2))


def slope_deg(z, dy, dx):
    gy, gx = np.gradient(z.astype(np.float64), dy * 1000.0, dx * 1000.0)
    return np.degrees(np.arctan(np.hypot(gy, gx)))


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def complete_island(slug, gid, edge, run, z, P, comp_mask, geo, H, W, log):
    """One island: the coast, the sea identity, the shore grade. Returns (changes, record) or raises."""
    cell = edge_cells(edge, run, H, W)
    a0, a1 = int(run[0]), int(run[-1])
    # native steps at the run's middle
    ym, xm = cell(int((a0 + a1) // 2), 0)
    dy, dx = geo.step_at(float(ym), float(xm))
    step_along, step_in = (dx, dy) if edge in ("top", "bottom") else (dy, dx)
    n_al = a1 - a0 + 1
    L = n_al * step_along
    # the island's inward depth along the cut
    depth = np.zeros(n_al)
    maxj = H if edge in ("top", "bottom") else W
    for k, i in enumerate(range(a0, a1 + 1)):
        j = 0
        while j < maxj:
            y, x = cell(i, j)
            if not comp_mask[y, x]:
                break
            j += 1
        depth[k] = j * step_in
    # the thin-tail rule: where the island is only TAIL_CELLS cells deep at the cut, the strip is clip residue (straight on
    # its cut side, one or two cells from the drawn coast on the other): the whole column joins the sea
    tail = np.rint(depth / step_in).astype(int) <= TAIL_CELLS
    d_i = np.where(tail, depth + 0.5 * step_in, 0.0)
    # every remaining contiguous stretch of the cut (a SEGMENT) takes its own completion profile: its own length L_seg and
    # L_eff = min(L_seg, its median inward depth); a floor of ONE cell in the segment's interior (x sin(pi u)^0.6) so the
    # raster cannot keep the straight row; never more than DEPTH_SHARE of the local depth, never more than 30 % of L
    idx = np.nonzero(~tail)[0]
    segs = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1) if idx.size else []
    seg_recs = []
    for k, sg in enumerate(segs):
        if sg.size < 3:
            d_i[sg] = depth[sg] + 0.5 * step_in
            seg_recs.append(dict(segment=k, columns=int(sg.size), treated_as="tail (shorter than 3 columns)"))
            continue
        L_seg = sg.size * step_along
        L_eff = float(min(L_seg, np.median(depth[sg])))
        key = gid if len(segs) == 1 else f"{gid}#seg{k}"
        s, d_prof, srec = completion_profile(slug, key, L_seg, L_eff, step_along)
        s_loc = (np.arange(sg.size) + 0.5) * step_along
        u_loc = s_loc / L_seg
        dd = np.interp(s_loc, s, d_prof)
        dd = np.maximum(dd, step_in * np.clip(np.sin(np.pi * u_loc), 0.0, None) ** CLOSURE_P)
        dd = np.minimum(dd, np.minimum(DEPTH_SHARE * depth[sg], 0.30 * L))
        d_i[sg] = dd
        srec.update(segment=k, columns=int(sg.size), along_index=[int(a0 + sg[0]), int(a0 + sg[-1])])
        seg_recs.append(srec)
    rec = dict(segments=seg_recs, L_km=round(L, 2),
               L_eff_km=round(float(max([r.get("L_eff_km", 0) for r in seg_recs] or [0])), 2),
               bays=[b for r in seg_recs for b in r.get("bays", [])])
    lake_near = ndimage.binary_dilation((P["lake_id"] > 0) | (P["cls"] == 2), S8, LAKE_GUARD)
    scale = 1.0
    for attempt in range(12):
        take = np.zeros((H, W), bool)
        for k, i in enumerate(range(a0, a1 + 1)):
            nj = int(np.ceil(scale * d_i[k] / step_in - 0.5))
            for j in range(max(nj, 0)):          # the contiguous prefix from the cut inward only
                y, x = cell(i, j)
                if not comp_mask[y, x] or lake_near[y, x]:
                    break
                take[y, x] = True
        rest = comp_mask & ~take
        # corner clean-up: where the departure tapers to 0 the drawn coast meets the new curve at a sharp angle and a
        # 1-2 cell spur can survive along the frame edge; an opening (disk r = CORNER_R cells) restricted to the cut band
        # removes spurs narrower than ~2 r + 1 cells there (they join the new sea), then only the main body is kept
        jmax = int(np.ceil(max(d_i.max(), step_in) / step_in)) + CORNER_R + 1
        band = np.zeros((H, W), bool)
        for i in range(max(0, a0 - 3 * CORNER_R), min((W if edge in ("top", "bottom") else H), a1 + 3 * CORNER_R + 1)):
            for j in range(min(jmax, maxj)):
                band[cell(i, j)] = True
        yy_, xx_ = np.mgrid[-CORNER_R:CORNER_R + 1, -CORNER_R:CORNER_R + 1]
        disk = (yy_ ** 2 + xx_ ** 2) <= CORNER_R ** 2 + 0.5
        opened = ndimage.binary_opening(rest, structure=disk)
        spur = rest & band & ~opened & ~lake_near
        take |= spur
        rest = comp_mask & ~take
        lab, n = ndimage.label(rest, S8)
        if n > 1:                                   # specks the opening cut off inside the band join the sea
            sizes = ndimage.sum(np.ones_like(lab), lab, np.arange(n + 1))
            main = int(np.argmax(sizes[1:])) + 1
            speck = rest & (lab != main) & band
            if not (rest & (lab != main) & ~band).any():
                take |= speck
                rest = comp_mask & ~take
                lab, n = ndimage.label(rest, S8)
        if n == 1:
            break
        log(f"   {gid}: the completion split the island into {n} parts at scale {scale:.2f}; reducing")
        scale *= 0.85
    else:
        raise SystemExit(f"REFUSED: {gid}: cannot complete without splitting the island")
    # realised departure per along cell (km): cells taken from the edge inward
    d_real = np.zeros(n_al)
    for k, i in enumerate(range(a0, a1 + 1)):
        j = 0
        while j < maxj:
            y, x = cell(i, j)
            if not take[y, x]:
                break
            j += 1
        d_real[k] = j * step_in
    # straight run left on the cut line (land cells on the edge row/col of this run, excluding 2 cells at each end)
    edge_land = np.array([rest[cell(i, 0)] for i in range(a0, a1 + 1)])
    inner = edge_land[2:-2] if n_al > 4 else edge_land
    longest = 0
    cur = 0
    for v in inner:
        cur = cur + 1 if v else 0
        longest = max(longest, cur)
    rec.update(edge=edge, run=[a0, a1], cells_on_cut=n_al, step_along_km=round(step_along, 4),
               step_in_km=round(step_in, 4), depth_median_km=round(float(np.median(depth)), 2),
               depth_min_km=round(float(depth.min()), 2), scale_applied=round(scale, 3),
               departure_max_km=round(float(d_real.max()), 2), departure_mean_km=round(float(d_real.mean()), 2),
               departure_max_share=round(float(d_real.max() / L), 4),
               departure_mean_share=round(float(d_real.mean() / L), 4),
               longest_straight_run_on_cut_cells=int(longest), cells_taken=int(take.sum()),
               tail_columns_removed=int(tail.sum()),
               profile_samples_km=[[round(float(a), 2), round(float(b), 3)] for a, b in
                                   zip(((np.arange(n_al) + 0.5) * step_along)[::max(1, n_al // 40)], d_real[::max(1, n_al // 40)])])
    return take, rest, rec, (dy, dx)


def grade_shore(slug, gid, z, take, rest, sea0, geo_steps, box):
    """The shore grade on the remaining island (module docstring). Returns z_new (on the box) and the record."""
    dy, dx = geo_steps
    y0, y1, x0, x1 = box
    zb = z[y0:y1, x0:x1].astype(np.float64)
    isl = rest[y0:y1, x0:x1]
    old_isl = isl | take[y0:y1, x0:x1]
    sea_old = sea0[y0:y1, x0:x1]
    new_sea = take[y0:y1, x0:x1]
    d_nat = edt_km(sea_old, dy, dx)                           # distance to the island's drawn sea
    d_cut = edt_km(new_sea, dy, dx) if new_sea.any() else np.full(zb.shape, 1e9)
    sample = old_isl & ~new_sea & (d_nat < d_cut)             # nearer the natural coast than the cut
    dbin = max(dy, dx)
    dmax = 40.0
    prof = profile(d_nat, zb, sample, dbin, dmax)
    if prof.shape[0] < 3:
        raise SystemExit(f"REFUSED: {gid}: too few natural-coast samples for a profile ({prof.shape[0]} bins)")
    p75 = prof[:, 3]
    plateau = float(np.max(p75))
    k = int(np.argmax(p75 >= 0.9 * plateau))
    D_g = float(np.clip(prof[k, 0], 3.0, 25.0))
    # per-cell quantile in [0.5, 0.9] from smooth seeded noise
    rq = SS.rng(SEED, slug, gid, SCHEMA, "grade_quantile")
    noise = ndimage.gaussian_filter(rq.standard_normal(zb.shape), 3.0)
    noise = (noise - noise.mean()) / (noise.std() or 1.0)
    q = np.clip(0.5 + 0.18 * noise, 0.25, 0.9)
    d_new = d_cut
    # interpolate the quantile profiles at d_new, then across q
    Pq = np.stack([np.interp(d_new, prof[:, 0], prof[:, 1 + i]) for i in range(len(QS))], -1)
    qs = np.array(QS)
    lo_i = np.clip(np.searchsorted(qs, q) - 1, 0, len(QS) - 2)
    t = (q - qs[lo_i]) / (qs[lo_i + 1] - qs[lo_i])
    T = np.take_along_axis(Pq, lo_i[..., None], -1)[..., 0] * (1 - t) + np.take_along_axis(Pq, (lo_i + 1)[..., None], -1)[..., 0] * t
    hp = zb - ndimage.gaussian_filter(np.where(old_isl, zb, 0.0), 1.5) / np.maximum(ndimage.gaussian_filter(old_isl.astype(float), 1.5), 1e-6)
    hp = np.where(old_isl, hp, 0.0)
    w = 1.0 - smoothstep(d_new / D_g)
    target = T + hp
    zn = zb - w * np.maximum(0.0, zb - target)
    zn = np.maximum(zn, np.minimum(zb, 0.5))
    zn = np.where(isl, zn, zb)
    # measures: natural vs new shore profile (heights vs distance), slopes in the first 2 cells, the largest shore drop
    sl_old = slope_deg(np.where(old_isl, zb, 0.0), dy, dx)
    sl_new = slope_deg(np.where(isl, zn, 0.0), dy, dx)
    nat_shore = old_isl & (d_nat <= 2.0 * dbin) & (d_nat < d_cut)
    new_shore = isl & (d_new <= 2.0 * dbin)
    shore1 = isl & ndimage.binary_dilation(new_sea, S4)
    prof_new = profile(d_new, zn, isl & (d_new < d_nat + 1e-9), dbin, min(dmax, 4 * D_g))
    prof_before = profile(d_new, zb, isl & (d_new < d_nat + 1e-9), dbin, min(dmax, 4 * D_g))
    q_ = lambda v, qq: float(np.quantile(v, qq)) if v.size else None
    rec = dict(D_grade_km=round(D_g, 2), natural_plateau_p75_m=round(plateau, 1), profile_bin_km=round(dbin, 3),
               natural_profile=[[round(float(v), 2) for v in r] for r in prof],
               new_shore_profile_after=[[round(float(v), 2) for v in r] for r in prof_new],
               new_shore_profile_before=[[round(float(v), 2) for v in r] for r in prof_before],
               slope_deg=dict(natural_shore_p50=q_(sl_old[nat_shore], 0.5), natural_shore_p90=q_(sl_old[nat_shore], 0.9),
                              new_shore_p50=q_(sl_new[new_shore], 0.5), new_shore_p90=q_(sl_new[new_shore], 0.9),
                              cut_section_before_p50=q_(sl_old[new_shore], 0.5), cut_section_before_p90=q_(sl_old[new_shore], 0.9)),
               shore_cell_height_m=dict(natural_p50=q_(zb[old_isl & ndimage.binary_dilation(sea_old, S4)], 0.5),
                                        natural_max=float(zb[old_isl & ndimage.binary_dilation(sea_old, S4)].max()),
                                        new_p50=q_(zn[shore1], 0.5), new_max=float(zn[shore1].max()) if shore1.any() else None,
                                        before_p50=q_(zb[shore1], 0.5), before_max=float(zb[shore1].max()) if shore1.any() else None),
               cells_lowered=int((zn < zb - 1e-6).sum()), max_lowering_m=round(float((zb - zn).max()), 1),
               mean_lowering_m_on_lowered=round(float((zb - zn)[zn < zb - 1e-6].mean()), 1) if (zn < zb - 1e-6).any() else 0.0,
               quantile_noise="q = clip(0.5 + 0.18 n, 0.25, 0.9), n = unit-variance gaussian(3 cells) noise",
               seeds=[SEED, slug, gid, SCHEMA, "grade_quantile"])
    return zn.astype(np.float32), rec


def plate(pub_path, slug, gid, z_before, z_after, take, land_before, land_after, box, steps, rec, grade):
    from PIL import Image, ImageDraw, ImageFont
    import cearoi_render_v1 as RD
    y0, y1, x0, x1 = box
    dy, dx = steps
    zb = z_before[y0:y1, x0:x1]
    za = z_after[y0:y1, x0:x1]
    land_b = land_before[y0:y1, x0:x1]
    land_a = land_after[y0:y1, x0:x1]
    up = max(1, int(round(420 / max(zb.shape))))

    def rend(z, land):
        gy, gx = np.gradient(np.where(land, z, 0.0).astype(np.float64), dy * 1000 / 3, dx * 1000 / 3)
        az, alt = np.radians(315), np.radians(45)
        s = (np.sin(alt) + np.cos(alt) * (gx * np.cos(az) - gy * np.sin(az))) / np.sqrt(1 + gx ** 2 + gy ** 2)
        s = np.clip((s - np.percentile(s, 1)) / max(np.percentile(s, 99) - np.percentile(s, 1), 1e-9), 0, 1)
        img = RD.hypso_tint(np.where(land, z, 0)) * (0.35 + 0.65 * s[..., None])
        img[~land] = RD.SEA
        return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((zb.shape[1] * up, zb.shape[0] * up), Image.NEAREST)

    A, B = rend(zb, land_b), rend(za, land_a)
    dA = ImageDraw.Draw(A)
    ty, tx = np.nonzero(take[y0:y1, x0:x1])
    for yy, xx in zip(ty, tx):
        dA.rectangle([xx * up, yy * up, xx * up + up - 1, yy * up + up - 1], outline=(255, 0, 0))
    # profile chart: natural p25..p90 band vs the new shore median before / after
    cw, chh = 460, A.height
    C_ = Image.new("RGB", (cw, chh), (252, 251, 248))
    d = ImageDraw.Draw(C_)
    F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 12)
    nat = np.array(grade["natural_profile"])
    aft = np.array(grade["new_shore_profile_after"]) if grade["new_shore_profile_after"] else np.zeros((0, 6))
    bef = np.array(grade["new_shore_profile_before"]) if grade["new_shore_profile_before"] else np.zeros((0, 6))
    xmax = max(float(nat[:, 0].max()), 1.0)
    ymax = max(float(nat[:, 4].max()), float(bef[:, 4].max()) if bef.size else 0, 100.0) * 1.1
    X = lambda v: 50 + v / xmax * (cw - 70)
    Y = lambda v: chh - 40 - v / ymax * (chh - 80)
    for gv in np.linspace(0, ymax, 5):
        d.line([50, Y(gv), cw - 20, Y(gv)], fill=(225, 225, 220))
        d.text((4, Y(gv) - 7), f"{gv:,.0f}", font=F, fill=(90, 90, 90))
    poly = [(X(r[0]), Y(r[1])) for r in nat] + [(X(r[0]), Y(r[4])) for r in nat[::-1]]
    d.polygon(poly, fill=(205, 222, 240))
    d.line([(X(r[0]), Y(r[2])) for r in nat], fill=(42, 120, 214), width=2)
    if bef.size:
        d.line([(X(r[0]), Y(r[2])) for r in bef if r[0] <= xmax], fill=(227, 73, 72), width=2)
    if aft.size:
        d.line([(X(r[0]), Y(r[2])) for r in aft if r[0] <= xmax], fill=(0, 131, 0), width=2)
    d.text((50, 6), "height (m) vs distance from water (km)", font=F, fill=(0, 0, 0))
    d.text((50, 22), "band: natural coasts p25-p90; blue: natural p50", font=F, fill=(42, 120, 214))
    d.text((50, 38), "red: the cut section BEFORE (p50 vs distance to the new sea)", font=F, fill=(227, 73, 72))
    d.text((50, 54), "green: the new shore AFTER the grade (p50)", font=F, fill=(0, 131, 0))
    d.text((50, chh - 30), f"0 .. {xmax:.0f} km   D_grade {grade['D_grade_km']} km", font=F, fill=(90, 90, 90))
    sl = grade["slope_deg"]
    d.text((50, 72), f"slope p50/p90 (deg): natural shore {sl['natural_shore_p50']:.1f}/{sl['natural_shore_p90']:.1f}; "
           f"new {sl['new_shore_p50']:.1f}/{sl['new_shore_p90']:.1f}", font=F, fill=(0, 0, 0))
    d.text((50, 88), f"cut section before {sl['cut_section_before_p50']:.1f}/{sl['cut_section_before_p90']:.1f}", font=F, fill=(0, 0, 0))
    W_ = A.width + B.width + cw + 40
    out = Image.new("RGB", (W_, A.height + 70), (255, 255, 255))
    dd = ImageDraw.Draw(out)
    FB = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 14)
    dd.text((10, 6), f"{gid} ({slug}) -- the clip-coast completion (R114-6, R107-2 inward): BEFORE (red = cells turned to sea) | "
            f"AFTER | the island's own natural-coast profile", font=FB, fill=(0, 0, 0))
    dd.text((10, 26), f"cut {rec['L_km']} km ({rec['edge']} edge), L_eff {rec['L_eff_km']} km; departure max {rec['departure_max_km']} km "
            f"({100 * rec['departure_max_share']:.1f}% L), mean {rec['departure_mean_km']} km; bays {len(rec['bays'])}; "
            f"area {rec['area_before_km2']:.0f} -> {rec['area_after_km2']:.0f} km2 ({rec['area_change_pct']:+.1f}%)", font=F, fill=(0, 0, 0))
    out.paste(A, (10, 60))
    out.paste(B, (A.width + 20, 60))
    out.paste(C_, (A.width + B.width + 30, 60))
    pub_path.parent.mkdir(parents=True, exist_ok=True)
    out.save(pub_path, optimize=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--slug", required=True)
    ap.add_argument("--heights", required=True, help="the sheet's final candidate (e.g. drainage_integrity_<tag>_<slug>/<slug>_elev_integrity.npy)")
    ap.add_argument("--partition", required=True, help="the partition the candidate's integrity pass read (name under rf1 or a path)")
    ap.add_argument("--islands", required=True, help="comma-separated gazetteer ids; every frame-edge land run must belong to one of them, and each must own a run")
    ap.add_argument("--inventory", required=True, help="island inventory JSON (gazetteer ids, centroids, areas)")
    ap.add_argument("--out", required=True, help="new dir: the completed heights + report + plates")
    ap.add_argument("--out-partition", required=True, help="new dir: the completed partition (a partition generation)")
    ap.add_argument("--pub-dir", default=None, help="also publish the plates to Review/overlays and ai output/<pub-dir>")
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
    pdir = resolve_part(a.partition)
    z0 = np.load(hp).astype(np.float32)
    P = dict(np.load(pdir / f"{slug}_partition.npz"))
    H, W = z0.shape
    if P["cls"].shape != (H, W):
        raise SystemExit(f"REFUSED: heights {z0.shape} != partition {P['cls'].shape}")
    land = P["land_final"].astype(bool)
    sea0 = np.isin(P["cls"], (0, 1)) & ~land
    geo = SG2.sheet_geom(slug)
    inv = json.loads(Path(a.inventory).read_text(encoding="utf-8"))
    rows = [r for r in inv["islands"] if r["sheet"] == slug]
    want = [s.strip() for s in a.islands.split(",") if s.strip()]
    lab, nlab = ndimage.label(land, S8)
    runs = border_runs(land)
    log(f"{slug}: {len(runs)} frame-edge land runs; islands asked {want}")
    jobs = []
    for edge, run in runs:
        cell = edge_cells(edge, run, H, W)
        comps = {int(lab[cell(int(i), 0)]) for i in run}
        if len(comps) != 1:
            raise SystemExit(f"REFUSED: a {edge}-edge run touches {len(comps)} components")
        cid = comps.pop()
        cm = lab == cid
        match = [r for r in rows if cm[int(r["centroid_yx"][0]), int(r["centroid_yx"][1])]]
        if not match:   # centroid outside its own body (a crescent): nearest centroid inside the bbox
            yy, xx = np.nonzero(cm)
            match = [r for r in rows if yy.min() <= r["centroid_yx"][0] <= yy.max() and xx.min() <= r["centroid_yx"][1] <= xx.max()]
        if len(match) != 1:
            raise SystemExit(f"REFUSED: the {edge}-edge run at {int(run[0])}-{int(run[-1])} matches {len(match)} inventory islands")
        gid = match[0]["gazetteer_id"]
        if gid not in want:
            raise SystemExit(f"REFUSED: frame-edge land run belongs to {gid}, which --islands does not name")
        jobs.append((gid, edge, run, cid, match[0]))
    got = {j[0] for j in jobs}
    if set(want) != got:
        raise SystemExit(f"REFUSED: islands named but owning no frame-edge run: {sorted(set(want) - got)}")
    z = z0.copy()
    take_all = np.zeros((H, W), bool)
    records = []
    plates = []
    for gid, edge, run, cid, row in jobs:
        cm = lab == cid
        yy, xx = np.nonzero(cm)
        area_cell = np.asarray(geo.area_km2(yy.astype(np.float64), xx.astype(np.float64)))
        area_before = float(area_cell.sum())
        log(f"== {gid}: {edge} edge, run {int(run[0])}-{int(run[-1])}, {cm.sum()} cells, {area_before:,.1f} km2 "
            f"(inventory {row['area_km2']:,.1f})")
        take, rest, rec, steps = complete_island(slug, gid, edge, run, z, P, cm, geo, H, W, log)
        pad = 12
        box = (max(0, yy.min() - pad), min(H, yy.max() + pad + 1), max(0, xx.min() - pad), min(W, xx.max() + pad + 1))
        zn_box, grade = grade_shore(slug, gid, z, take, rest, sea0, steps, box)
        y0, y1, x0, x1 = box
        z_before = z.copy()
        z[y0:y1, x0:x1] = np.where(rest[y0:y1, x0:x1], zn_box, z[y0:y1, x0:x1])
        z[take] = 0.0
        take_all |= take
        ry, rx = np.nonzero(rest)
        area_after = float(np.asarray(geo.area_km2(ry.astype(np.float64), rx.astype(np.float64))).sum())
        rec.update(gazetteer_id=gid, name=row.get("name"), group=row.get("group"), body=row.get("body"),
                   inventory_area_km2=row["area_km2"], area_before_km2=round(area_before, 1),
                   area_after_km2=round(area_after, 1), area_change_km2=round(area_after - area_before, 1),
                   area_change_pct=round(100 * (area_after / area_before - 1), 2), grade=grade, box=[int(v) for v in box])
        log(f"   departure max {rec['departure_max_km']} km ({100 * rec['departure_max_share']:.1f}% of L {rec['L_km']}), "
            f"mean {rec['departure_mean_km']} km; area {area_before:,.0f} -> {area_after:,.0f} km2 ({rec['area_change_pct']:+.2f}%); "
            f"grade D {grade['D_grade_km']} km, lowered {grade['cells_lowered']} cells (max {grade['max_lowering_m']} m)")
        records.append(rec)
        plates.append((gid, z_before, take, rest, box, steps, rec, grade))
    # the partition: the new sea takes the sea's identity
    Pn = {k: (v.copy() if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in P.items()}
    Pn["cls"][take_all] = 0
    for k in ("lake_id", "valley_id", "corridor_id"):
        Pn[k][take_all] = 0
    Pn["land_final"][take_all] = False
    # ---- gates ---------------------------------------------------------------------------------------------------
    isl_union = np.zeros((H, W), bool)
    for gid, edge, run, cid, row in jobs:
        isl_union |= lab == cid
    changed = (z != z0)
    gates = dict(
        only_named_islands_changed=bool(not (changed & ~isl_union).any()),
        partition_only_on_taken_cells=bool(all(np.array_equal(Pn[k][~take_all], P[k][~take_all]) for k in ("cls", "lake_id", "valley_id", "corridor_id", "land_final"))),
        land_never_raised=bool(not ((z > z0 + 1e-6) & Pn["land_final"]).any()),
        new_sea_not_next_to_lake=bool(not (ndimage.binary_dilation(take_all, S8) & ((P["lake_id"] > 0) | (P["cls"] == 2))).any()),
        islands_one_component=all(ndimage.label(r_rest := ((lab == j[3]) & ~take_all), S8)[1] == 1 for j in jobs),
        departure_within_30pct=all(r["departure_max_share"] <= 0.30 + 1e-9 for r in records),
        straight_run_le_3=all(r["longest_straight_run_on_cut_cells"] <= 3 for r in records),
        new_shore_drop_le_1100=all((r["grade"]["shore_cell_height_m"]["new_max"] or 0) <= CLIFF_CAP_M for r in records),
        sea_value_zero=bool(np.all(z[take_all] == 0.0)))
    ok = all(gates.values())
    log(f"gates: {gates}")
    if not ok:
        raise SystemExit(f"REFUSED: gates failed {[k for k, v in gates.items() if not v]}")
    out.mkdir(parents=True)
    outp.mkdir(parents=True)
    np.save(out / f"{slug}_elev_clipcoast.npy", z)
    np.save(out / f"{slug}_clipcoast_taken.npy", take_all)
    # the island labels (k + 1 = the remaining cells of island k; 255 = cells turned to sea) and one WINDOW per island for
    # the windowed integrity pass (l3_drainage_integrity_v4 --origin): the island's original bounding box + WIN_PAD cells
    labels = np.zeros((H, W), np.uint8)
    windows = []
    for k, (gid, edge, run, cid, row) in enumerate(jobs):
        m = lab == cid
        labels[m & ~take_all] = k + 1
        yy, xx = np.nonzero(m)
        y0, y1 = max(0, int(yy.min()) - WIN_PAD), min(H, int(yy.max()) + WIN_PAD + 1)
        x0, x1 = max(0, int(xx.min()) - WIN_PAD), min(W, int(xx.max()) + WIN_PAD + 1)
        fn = f"{slug}_window_{gid}.npy"
        np.save(out / fn, np.ascontiguousarray(z[y0:y1, x0:x1]))
        windows.append(dict(gazetteer_id=gid, label=k + 1, file=fn, origin=[y0, x0], shape=[y1 - y0, x1 - x0]))
    labels[take_all] = 255
    np.save(out / f"{slug}_clipcoast_islands.npy", labels)
    meta = dict(producer=Path(__file__).name, slug=slug, date=str(date.today()),
                authority="R114-6 (ADQ-169: all four clip seams completed as R107-2 did); R107-2; R109-4; R107-7; R106-4",
                derived_from=str(pdir.name), heights=str(hp), change="cells of the named islands cut by the sheet frame edge turned to sea (cls 0); "
                "every other cell identical")
    Pn["_meta"] = np.array(json.dumps(meta))
    np.savez_compressed(outp / f"{slug}_partition.npz", **Pn)
    # the partition folder's companions: the JSON (lake bodies etc. unchanged) and the record with the new sea at 0
    pj = pdir / f"{slug}_partition.json"
    if pj.exists():
        jd = json.loads(pj.read_text(encoding="utf-8"))
        jd.update(generation=outp.name, derived_from=pdir.name, producer=Path(__file__).name,
                  change=meta["change"], clip_coast=[dict(gazetteer_id=r["gazetteer_id"], cells_taken=r["cells_taken"]) for r in records])
        (outp / f"{slug}_partition.json").write_text(json.dumps(jd, indent=1), encoding="utf-8")
    rec_path = pdir / f"{slug}_elev_feathered.npy"
    if rec_path.exists():
        zr = np.load(rec_path)
        zr[take_all] = 0.0
        np.save(outp / f"{slug}_elev_feathered.npy", zr)
    for extra in ("promotion.json",):
        if (pdir / extra).exists():
            (outp / extra).write_bytes((pdir / extra).read_bytes())
    # plates
    plate_files = []
    for gid, z_before, take, rest, box, steps, rec, grade in plates:
        fn = f"clip_coast_{slug}_{gid}.png"
        plate(out / fn, slug, gid, z0, z, take, land, Pn["land_final"], box, steps, rec, grade)
        plate_files.append(fn)
        if a.pub_dir:
            (PUB_ROOT / a.pub_dir).mkdir(parents=True, exist_ok=True)
            (PUB_ROOT / a.pub_dir / fn).write_bytes((out / fn).read_bytes())
    report = dict(meta, inputs=dict(heights=dict(path=str(hp), sha256=sha256(hp)),
                                     partition=dict(path=str(pdir / f"{slug}_partition.npz"), sha256=sha256(pdir / f"{slug}_partition.npz")),
                                     inventory=dict(path=str(a.inventory), sha256=sha256(a.inventory))),
                  islands=records, gates=gates, cells_taken=int(take_all.sum()), cells_changed=int(changed.sum()),
                  outward_bulge="NOT BUILT: land beyond the cut lies outside the owning sheet's raster (the overlapping sheet and "
                                "the world art draw sea there); an outward bulge needs the island re-hosted whole on its own local frame "
                                "(a Stage H-style frame: Stage C/D/E/F + integrity for that island, the sheet's copy removed) -- "
                                "documented, not built (an island is never split across two sheets)",
                  constants=dict(cap_share=0.30, depth_share=DEPTH_SHARE, closure_p=CLOSURE_P, spec_exp=SPEC_EXP,
                                 lam_min_px=LAM_MIN_PX, fractal_rms=FRACTAL_RMS, bay_hw=BAY_HW, bay_depth=BAY_DEP,
                                 bay_sep=BAY_SEP, floor_share=FLOOR_SHARE, lake_guard_cells=LAKE_GUARD, quantiles=QS,
                                 corner_r_cells=CORNER_R, tail_cells=TAIL_CELLS,
                                 seed=SEED, seed_schema=SS.SEED_SCHEMA, schema=SCHEMA),
                  windows=windows,
                  outputs=dict(heights=f"{slug}_elev_clipcoast.npy", taken=f"{slug}_clipcoast_taken.npy",
                               islands=f"{slug}_clipcoast_islands.npy", windows=[w["file"] for w in windows],
                               partition=str(outp.name), plates=plate_files), log=logs)
    (out / "report.json").write_text(json.dumps(report, indent=1, default=float), encoding="utf-8")
    (outp / "report.json").write_text(json.dumps(dict(producer=Path(__file__).name, generation=outp.name, derived_from=pdir.name,
                                                      cells_to_sea=int(take_all.sum()), islands=[r["gazetteer_id"] for r in records],
                                                      companion=str(out.name)), indent=1), encoding="utf-8")
    print(f"CLIP_COAST_OK {slug}: {len(records)} islands, {int(take_all.sum())} cells to sea, {int(changed.sum())} heights changed")


if __name__ == "__main__":
    main()
