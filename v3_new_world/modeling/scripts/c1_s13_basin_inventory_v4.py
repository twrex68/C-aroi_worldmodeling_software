#!/usr/bin/env python3
"""
c1_s13_basin_inventory_v4.py (CANDIDATE, physical IDs; v3 parent. REUSE CHECK: v3 H3 and source support v2; see work record.

c1_s13_basin_inventory_v3.py (CANDIDATE, physical-bed reporting; v2 parent. REUSE CHECK: v2, current handoff and 19 October inventory; same checker line.

c1_s13_basin_inventory_v2.py (CANDIDATE, builder P23, 2026-10-03; S13 W0.5 proofs 2-3; plan r2 Sec2.1 H3/Sec5.0/
Appendix A3; Codex review finding P2) -- v1 + SPILL CHAINS, ENCLOSURE classification, and LAKES AS NODES.

v1's blind spots (the finding this fixes): a basin is only called "mountain" by the MOUNTAIN-CLASS SHARE OF ITS
FLOOR. A 2,500 km2 plain-floor basin enclosed by a 1,000 m mountain rim gets floor share 0.0 and is missed
entirely; and an unverified lake seed sitting at a basin's centre removes the whole basin from the inventory (the
lake seeds the fill, so depth drops to zero everywhere the lake's flood reaches).

v2 ADDS, v1's own computation and outputs otherwise UNTOUCHED (same seeds, same fill, same component labelling,
same CSV columns/summary keys -- this is the null-path proof: with the new optional inputs absent, every v1-named
field is bit-identical to v1 on the same inputs):

  (a) per retained component: the SPILL POINT (the lowest cell on the component's immediate 8-connected boundary,
      read off the SAME epsilon-filled surface zf v1 already computes), its elevation, and the SPILL TARGET -- the
      chain is walked by always stepping to the strictly-lower-zf 8-neighbour (no new geometry needed: the
      epsilon fill already guarantees a monotonic, cycle-free gradient even across nominally flat ground, Barnes
      2014) until the chain reaches a seed cell (sea/fjord/lake, a "terminal") or another already-labelled
      component, or it cannot find a strictly-lower neighbour ("none") or exceeds the step cap ("maxsteps", a
      from-bug guard -- the chain is mathematically acyclic by construction of the fill).
  (b) ENCLOSURE classification: `rim_mountain_share` = the mountain-class (4/5/6/11) share of a RING dilated
      [PROPOSED 30 km] outside the component's own footprint (land cells only), plus the optional flags
      `in_interior_extent` / `in_mountain_district` from caller-supplied masks (majority share >= 0.5
      [PROPOSED], skipped silently -> False when no mask is given). `kind_v2` = "mountain_enclosed" if
      (mountain_share >= 0.5 OR rim_mountain_share >= 0.5 OR either flag), else v1's own 3-way kind
      (mountain/mixed/lowland) is kept.
  (c) LAKES AS NODES: a SECOND epsilon fill in which lake cells (cls==2 / lake_id>0) are NOT seeds (only
      sea+fjord are), so a lake behind a blocked outlet shows its TRUE spill, not the model's assumed one. Per
      lake_id: bed min/mean and the (flat) surface level read off the SAME elevation surface, the lake's own
      spill point/target/chain from this second fill, and `outlet_found` = the natural spill elevation is at or
      below the lake's mapped surface level (+ a small [PROPOSED 1 m] tolerance) -- i.e. the model's assumed
      outlet is physically real on this DEM.

PERFORMANCE SCOPING [PROPOSED]: the rim dilation + spill chase are the new, non-trivial cost; by default they run
for every row v1 would have retained (area_km2 >= --min-area-km2), matching (a) literally. `--enclosure-min-km2`
lets a caller raise that floor for a single run on a large sheet without changing what v1-compat rows look like
(rows below the enclosure floor still get every v1 column, just blank new columns) -- a compute-scoping knob, not
a gate: no kind is changed, no gate relaxed by setting it.

    python c1_s13_basin_inventory_v2.py --slug ela_tarem --heights <npy> --partition <dir> [--basins <npy>]
        [--interior-mask <npy>] [--district-mask <npy>] [--continent-ids <npy>] [--enclosure-min-km2 X] --out <dir>

Outputs (all NEW on top of v1's unchanged ones): basin_inventory.csv gains spill_y/spill_x/spill_elev_m/
spill_depth_m/spill_target/spill_chain/receives_spill_from/rim_mountain_share/in_interior_extent/
in_mountain_district/kind_v2; summary.json gains an "enclosure" and "lakes" section (incl.
kind_change_v1_to_v2_ge_1000km2, the list the review asked for); a new <slug>_lake_inventory.csv lists every
lake_id as its own node. <slug>_depression_labels.npz is unchanged.

Internals: `compute(...)` is the pure array-in/dict-out core (no file I/O, no geometry lookup -- it takes `area`
already built); `main()` is the CLI: it loads files, builds `area` via the sheet geometry adapter exactly as v1
did, calls `compute(...)`, and writes the same files v1 wrote plus the new lake CSV. A synthetic-grid test harness
calls `compute(...)` directly with a hand-built uniform-km2 area array, bypassing the real-sheet geometry lookup
(which only knows the ten continents / world-island frames, not a test fixture).
"""
from __future__ import annotations

import argparse
import csv
import ctypes
import hashlib
import json
import time
from datetime import date
from pathlib import Path

import numpy as np
from numba import njit
from scipy import ndimage

import cearoi_erosion_v5 as E5
import l3_source_support_v2 as PHYS
import cearoi_s12_sheet_geom_v3 as SGEO3

VERSION = "c1_s13_basin_inventory_v4"
MTN_CLS = (4, 5, 6, 11)
CLS_NAME = {0: "ocean", 1: "fjord", 2: "lake", 3: "channel", 4: "range", 5: "lone", 6: "hill", 7: "pass_authored",
            8: "valley", 9: "pass_corridor", 10: "rift", 11: "margin", 12: "plain"}

# [PROPOSED] calibration constants (none ruled by the author; S13 plan Sec2.1 H3 names the mechanism, not the numbers)
RIM_RING_KM = 30.0           # (b): the enclosure ring width outside a component's own footprint
MASK_SHARE_THRESH = 0.5      # (b): share of a component's own footprint inside a supplied mask/ring to flag it
LAKE_OUTLET_TOL_M = 1.0      # (c): tolerance between a lake's mapped level and its natural (unseeded) spill level
CHASE_MAX_STEPS = 2_000_000  # (a): absolute guard on the spill chase; the fill's epsilon gradient is acyclic so
                             # this should never bind on real input -- it exists only to catch a bug, not a case.


def sha_file(p, chunk=1 << 22):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def peak_mem_mb():
    """Windows has no `resource` module and this box has no psutil (R119-2: install nothing) -- read the OS's own
    counter via ctypes (stdlib on Windows), falling back to None off-Windows or on any failure."""
    try:
        from ctypes import wintypes

        class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                        ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                        ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]

        ctypes.windll.psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
        ctypes.windll.psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(PROCESS_MEMORY_COUNTERS),
                                                               wintypes.DWORD]
        counters = PROCESS_MEMORY_COUNTERS()
        counters.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
        h = ctypes.windll.kernel32.GetCurrentProcess()
        ok = ctypes.windll.psapi.GetProcessMemoryInfo(h, ctypes.byref(counters), counters.cb)
        if ok:
            return counters.PeakWorkingSetSize / (1024.0 * 1024.0)
    except Exception:
        pass
    return None


def make_disk(radius_px):
    r = max(1, int(round(radius_px)))
    yy, xx = np.ogrid[-r:r + 1, -r:r + 1]
    return (yy * yy + xx * xx) <= r * r


@njit(cache=True)
def _chase_spill(zf_flat, seed_kind_flat, seed_aux_flat, lab_flat, H, W, y0, x0, max_steps):
    """Walk the strictly-decreasing-zf chain from (y0, x0) until a seed/labelled cell/local-min/step-cap.
    Returns (term_type, term_val, n_steps): term_type 0=sea 1=fjord 2=lake(aux=lake_id) 3=label(aux=label id)
    4=none(local min, not a seed/label) 5=maxsteps. The caller decides what `lab_flat` labels (components for the
    main pass, lake ids for the lake pass) and what `seed_kind_flat` marks as terminal (sea/fjord/lake for the main
    pass; sea/fjord ONLY for the lake pass, so a lake is never its own terminal there)."""
    y = y0
    x = x0
    for step in range(max_steps):
        c = y * W + x
        sk = seed_kind_flat[c]
        if sk == 1:
            return 0, 0, step
        if sk == 2:
            return 1, 0, step
        if sk == 3:
            return 2, seed_aux_flat[c], step
        lv = lab_flat[c]
        if lv > 0:
            return 3, lv, step
        zc = zf_flat[c]
        best_z = zc
        best_y = -1
        best_x = -1
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if dy == 0 and dx == 0:
                    continue
                ny = y + dy
                nx = x + dx
                if ny < 0 or ny >= H or nx < 0 or nx >= W:
                    continue
                nz = zf_flat[ny * W + nx]
                if nz < best_z:
                    best_z = nz
                    best_y = ny
                    best_x = nx
        if best_y == -1:
            return 4, 0, step
        y = best_y
        x = best_x
    return 5, 0, max_steps


def _term_label(term_type, term_val):
    if term_type == 0:
        return "sea"
    if term_type == 1:
        return "fjord"
    if term_type == 2:
        return f"lake:{int(term_val)}"
    if term_type == 4:
        return "none"
    if term_type == 5:
        return "maxsteps"
    return f"component:{int(term_val)}"


def _resolve_chain(cid, direct, cache, trail=None):
    """Follow `direct[cid]` (a (kind, value) direct-hop) to a terminal, with cycle detection. `direct` maps an id
    to either ('terminal', label_str) or ('component', other_id) or ('none'/'maxsteps', None). Mathematically the
    fill's strict zf descent makes a true cycle impossible; this guards a bug, not a real case."""
    if cid in cache:
        return cache[cid]
    trail = trail or []
    if cid in trail:
        cache[cid] = trail[trail.index(cid):] + ["CYCLE"]
        return cache[cid]
    kind, val = direct.get(cid, ("none", None))
    if kind == "terminal":
        result = [cid, val]
    elif kind == "component":
        if val not in direct:
            result = [cid, f"component:{val}(unresolved)"]
        else:
            result = [cid] + _resolve_chain(val, direct, cache, trail + [cid])
    else:
        result = [cid, kind]
    cache[cid] = result
    return result


def _spill_point_and_target(comp_mask_local, zf_local, seed_kind_local, seed_aux_local, lab_local,
                             y_off, x_off, H, W, zf_flat, seed_kind_flat, seed_aux_flat, lab_flat):
    """comp_mask_local etc. are crops (y_off, x_off = the crop's origin in the full array). Returns
    (spill_y, spill_x, spill_elev, term_type, term_val, n_steps) in FULL-array coordinates, or None if the
    component has no in-bounds exterior neighbour at all (would only happen at a 1-cell sliver at the frame edge).
    `seed_kind_local`/`seed_aux_local` are unused directly (the chase re-reads the full-res flat arrays from the
    found start point onward) but kept as parameters for symmetry/clarity with the crops passed in."""
    del seed_kind_local, seed_aux_local
    ext = ndimage.binary_dilation(comp_mask_local, structure=np.ones((3, 3), bool)) & ~comp_mask_local
    if not ext.any():
        return None
    zf_ext = np.where(ext, zf_local, np.inf)
    ly, lx = np.unravel_index(np.argmin(zf_ext), zf_ext.shape)
    gy, gx = int(ly + y_off), int(lx + x_off)
    spill_elev = float(zf_local[ly, lx])
    term_type, term_val, n_steps = _chase_spill(zf_flat, seed_kind_flat, seed_aux_flat, lab_flat, H, W, gy, gx,
                                                 CHASE_MAX_STEPS)
    return gy, gx, spill_elev, int(term_type), int(term_val), int(n_steps)


def compute(z, cls, lake_id, land_final, area, basins=None, interior_mask=None, district_mask=None,
            continent_ids=None, lake_bed=None, water_surface=None, min_depth_m=0.5, min_area_km2=10.0, enclosure_min_km2=None, rim_km=RIM_RING_KM,
            label="", slug="", t0=None, verbose=True):
    """Pure array-in/dict-out core: no file I/O, no geometry lookup. `area` (km2 per cell, same shape as z) must
    already be built by the caller (the real sheet geometry adapter for `main()`; a uniform synthetic array for
    the proof harness). Returns (rows, lake_rows, summ, lab, depth)."""
    def log(msg):
        if verbose:
            print(msg, flush=True)

    t0 = time.time() if t0 is None else t0
    H, W = z.shape
    if (lake_bed is None) != (water_surface is None):
        raise ValueError("Physical lake bed and water surface must be supplied together")
    if lake_bed is not None and (lake_bed.shape != z.shape or water_surface.shape != z.shape):
        raise ValueError("Physical lake fields must match the terrain grid")
    if lake_bed is not None and (np.isfinite(lake_bed[lake_id <= 0]).any() or
                                 np.isfinite(water_surface[lake_id <= 0]).any()):
        raise ValueError("Physical lake fields extend outside identified lakes")
    enclosure_min_km2 = min_area_km2 if enclosure_min_km2 is None else enclosure_min_km2
    seeds = np.isin(cls, (0, 1, 2)) | (lake_id > 0)
    land = land_final & ~seeds

    # ------------------------------------------------------------------ v1 UNCHANGED from here to the CSV/summary
    log(f"geometry: cell area km2 median {np.median(area[land]):.3f} (min {area[land].min():.3f}, max {area[land].max():.3f})")

    zf = np.asarray(E5.fill_epsilon(z, np.ascontiguousarray(seeds), 1e-4, np.ones(8, np.float64), False)).reshape(H, W)
    depth = np.where(land, zf - z, 0.0)
    dep = depth > min_depth_m
    log(f"fill done {time.time() - t0:.0f} s; depression cells {int(dep.sum())} of {int(land.sum())} land")

    lab, n = ndimage.label(dep, np.ones((3, 3), bool))
    idx = np.arange(1, n + 1)
    ar = np.asarray(ndimage.sum(area, lab, idx), np.float64)
    mx = np.asarray(ndimage.maximum(depth, lab, idx), np.float64)
    vol = np.asarray(ndimage.sum(depth * area, lab, idx), np.float64) * 1e-3   # m * km2 -> km3
    pos = ndimage.maximum_position(depth, lab, idx)
    comp = {}
    for c in (4, 5, 6, 11, 12, 8, 9, 7, 10, 3):
        comp[c] = np.asarray(ndimage.sum(np.where(cls == c, area, 0.0), lab, idx), np.float64)
    mtn_share = sum(comp[c] for c in MTN_CLS) / np.maximum(ar, 1e-9)
    bas2 = bas3 = bas = None
    if basins is not None:
        bas = basins
        bas2 = np.asarray(ndimage.sum(np.where(bas == 2, area, 0.0), lab, idx), np.float64) / np.maximum(ar, 1e-9)
        bas3 = np.asarray(ndimage.sum(np.where(bas == 3, area, 0.0), lab, idx), np.float64) / np.maximum(ar, 1e-9)
    if n:
        lat_s = lon_s = None  # (lat/lon are a real-sheet-only concept; main() fills these in after compute())

    keep = ar >= min_area_km2
    order = np.argsort(-vol)
    rows = []
    for j in order:
        if not keep[j]:
            continue
        r = dict(id=int(j + 1), sink_y=int(pos[j][0]), sink_x=int(pos[j][1]),
                 area_km2=round(float(ar[j]), 1), max_depth_m=round(float(mx[j]), 1), volume_km3=round(float(vol[j]), 3),
                 mountain_share=round(float(mtn_share[j]), 3),
                 kind=("mountain" if mtn_share[j] >= 0.5 else ("mixed" if mtn_share[j] >= 0.2 else "lowland")),
                 range_km2=round(float(comp[4][j]), 1), lone_km2=round(float(comp[5][j]), 1), hill_km2=round(float(comp[6][j]), 1),
                 margin_km2=round(float(comp[11][j]), 1), plain_km2=round(float(comp[12][j]), 1), valley_km2=round(float(comp[8][j]), 1),
                 corridor_km2=round(float(comp[9][j]), 1), rift_km2=round(float(comp[10][j]), 1))
        if bas2 is not None:
            r["producer_sanctioned_share"] = round(float(bas2[j]), 3)
            r["producer_unresolved_share"] = round(float(bas3[j]), 3)
            r["producer_label"] = ("sanctioned" if bas2[j] >= 0.5 else ("unresolved" if bas3[j] >= 0.5 else
                                   ("partial" if (bas2[j] + bas3[j]) > 0 else "unlabelled")))
        rows.append(r)

    def count(mask):
        return dict(n=int(mask.sum()), area_km2=round(float(ar[mask].sum())), volume_km3=round(float(vol[mask].sum()), 1))
    big = ar >= 1000.0
    mtn = mtn_share >= 0.5
    summ = dict(producer=VERSION, v1_producer="c1_s13_basin_inventory_v1", date=str(date.today()), slug=slug, label=label,
                shape=[H, W], params=dict(min_depth_m=min_depth_m, min_area_km2=min_area_km2, eps_m=1e-4, connectivity=8,
                                           seeds="ocean+fjord+lake (cls 0/1/2 or lake_id>0)"),
                land_km2=round(float(area[land].sum())), depression_land_share=round(float(area[dep].sum() / max(area[land].sum(), 1e-9)), 6),
                components_total=int(n),
                all=count(np.ones(n, bool)), ge_1000km2=count(big), ge_1000km2_mountain=count(big & mtn),
                ge_1000km2_mixed=count(big & (mtn_share >= 0.2) & ~mtn), ge_1000km2_lowland=count(big & (mtn_share < 0.2)),
                ge_100km2=count(ar >= 100.0), deeper_than_100m=count(mx > 100.0), deeper_than_100m_and_ge_1000km2=count((mx > 100.0) & big))
    if bas2 is not None:
        summ["producer_overlap"] = dict(
            ge_1000km2_labelled_sanctioned=int((big & (bas2 >= 0.5)).sum()), ge_1000km2_labelled_unresolved=int((big & (bas3 >= 0.5)).sum()),
            ge_1000km2_partial=int((big & ((bas2 + bas3) > 0) & (bas2 < 0.5) & (bas3 < 0.5)).sum()),
            ge_1000km2_unlabelled=int((big & ((bas2 + bas3) == 0)).sum()),
            producer_cells=dict(sanctioned=int((bas == 2).sum()), unresolved=int((bas == 3).sum())))
    # ------------------------------------------------------------------ END v1-unchanged block (null-path proof
    # compares every key written up to here against v1 on the same inputs, plus the CSV columns up to rift_km2
    # and the producer_* ones, in that order)
    t_v1 = time.time() - t0

    # ================================================================== v2 ADDITIONS
    mtn_cell = np.isin(cls, MTN_CLS)
    cell_km = float(np.sqrt(max(np.median(area[land]), 1e-9)))
    radius_px = max(1, int(round(rim_km / cell_km)))
    disk = make_disk(radius_px)
    log(f"enclosure ring: {rim_km:.1f} km -> {radius_px} px (median land cell ~{cell_km:.3f} km)")

    seed_kind = np.zeros((H, W), np.int8)
    seed_aux = np.zeros((H, W), np.int32)
    seed_kind[cls == 0] = 1
    seed_kind[cls == 1] = 2
    lk = lake_id > 0
    seed_kind[lk] = 3
    seed_aux[lk] = lake_id[lk].astype(np.int32)
    zf_flat = np.ascontiguousarray(zf.ravel())
    seed_kind_flat = np.ascontiguousarray(seed_kind.ravel())
    seed_aux_flat = np.ascontiguousarray(seed_aux.ravel())
    lab_flat = np.ascontiguousarray(lab.astype(np.int32).ravel())

    objects = ndimage.find_objects(lab) if n else []
    enclosure_idx = [j for j in range(n) if keep[j] and ar[j] >= enclosure_min_km2]
    log(f"enclosure/spill: computing for {len(enclosure_idx)} of {len(rows)} retained components (>= {enclosure_min_km2:g} km2)")

    extra = {}
    direct = {}
    n_chase_steps_total = 0
    for j in enclosure_idx:
        cid = j + 1
        sl = objects[j]
        pad = radius_px + 2
        y0 = max(0, sl[0].start - pad); y1 = min(H, sl[0].stop + pad)
        x0 = max(0, sl[1].start - pad); x1 = min(W, sl[1].stop + pad)
        lab_c = lab[y0:y1, x0:x1]
        comp_mask = lab_c == cid
        zf_c = zf[y0:y1, x0:x1]
        land_c = land[y0:y1, x0:x1]
        area_c = area[y0:y1, x0:x1]
        mtn_c = mtn_cell[y0:y1, x0:x1]

        ring = ndimage.binary_dilation(comp_mask, structure=disk) & ~comp_mask & land_c
        ring_area = float(area_c[ring].sum())
        rim_share = float(area_c[ring & mtn_c].sum() / ring_area) if ring_area > 0 else 0.0

        in_interior = False
        if interior_mask is not None:
            im_c = interior_mask[y0:y1, x0:x1]
            comp_area = float(area_c[comp_mask].sum())
            in_interior = comp_area > 0 and float(area_c[comp_mask & im_c].sum() / comp_area) >= MASK_SHARE_THRESH
        in_district = False
        if district_mask is not None:
            dm_c = district_mask[y0:y1, x0:x1]
            comp_area = float(area_c[comp_mask].sum())
            in_district = comp_area > 0 and float(area_c[comp_mask & dm_c].sum() / comp_area) >= MASK_SHARE_THRESH

        is_enclosed = (mtn_share[j] >= 0.5) or (rim_share >= MASK_SHARE_THRESH) or in_interior or in_district
        kind_v2 = "mountain_enclosed" if is_enclosed else (
            "mountain" if mtn_share[j] >= 0.5 else ("mixed" if mtn_share[j] >= 0.2 else "lowland"))

        seed_kind_c = seed_kind[y0:y1, x0:x1]
        seed_aux_c = seed_aux[y0:y1, x0:x1]
        sp = _spill_point_and_target(comp_mask, zf_c, seed_kind_c, seed_aux_c, lab_c, y0, x0, H, W,
                                      zf_flat, seed_kind_flat, seed_aux_flat, lab_flat)
        if sp is None:
            extra[cid] = dict(spill_y="", spill_x="", spill_elev_m="", spill_depth_m="", spill_target="none",
                               rim_mountain_share=round(rim_share, 3), in_interior_extent=in_interior,
                               in_mountain_district=in_district, kind_v2=kind_v2)
            direct[cid] = ("none", None)
            continue
        gy, gx, spill_elev, term_type, term_val, n_steps = sp
        n_chase_steps_total += n_steps
        if term_type == 3:
            direct[cid] = ("component", int(term_val))
        elif term_type in (4, 5):
            direct[cid] = ({4: "none", 5: "maxsteps"}[term_type], None)
        else:
            direct[cid] = ("terminal", _term_label(term_type, term_val))
        extra[cid] = dict(spill_y=gy, spill_x=gx, spill_elev_m=round(spill_elev, 2),
                           spill_depth_m=round(spill_elev - float(z[int(pos[j][0]), int(pos[j][1])]), 2),
                           spill_target=_term_label(term_type, term_val),
                           rim_mountain_share=round(rim_share, 3), in_interior_extent=bool(in_interior),
                           in_mountain_district=bool(in_district), kind_v2=kind_v2)

    cache = {}
    chains = {cid: _resolve_chain(cid, direct, cache) for cid in direct}
    receives_from = {}
    for cid, (kind, val) in direct.items():
        if kind == "component":
            receives_from.setdefault(val, []).append(cid)
    for cid in direct:
        extra[cid]["spill_chain"] = "->".join(str(c) for c in chains.get(cid, [cid]))
        extra[cid]["receives_spill_from"] = ";".join(str(c) for c in sorted(receives_from.get(cid, [])))

    for r in rows:
        r.update(extra.get(r["id"], {}))

    kind_v2_by_id = {cid: extra[cid]["kind_v2"] for cid in extra}
    big_ids = [int(j + 1) for j in range(n) if big[j]]
    changed = []            # substantive additions ONLY: v1 did not call it mountain at all (floor share < 0.5)
    relabelled_only = []    # v1 already called it "mountain" by floor share; v2 just renames the string -- NOT
                             # a new finding, kept separately so it doesn't inflate the "additions" count
    for cid in big_ids:
        j = cid - 1
        old_kind = "mountain" if mtn_share[j] >= 0.5 else ("mixed" if mtn_share[j] >= 0.2 else "lowland")
        new_kind = kind_v2_by_id.get(cid, old_kind)
        if new_kind == old_kind:
            continue
        row = dict(id=cid, sink_y=int(pos[j][0]), sink_x=int(pos[j][1]), area_km2=round(float(ar[j]), 1),
                   old_kind=old_kind, new_kind=new_kind, rim_mountain_share=extra.get(cid, {}).get("rim_mountain_share"),
                   mountain_share=round(float(mtn_share[j]), 3))
        (relabelled_only if old_kind == "mountain" else changed).append(row)
    n_mtn_enclosed_big = sum(1 for cid in big_ids if kind_v2_by_id.get(cid) == "mountain_enclosed")

    # ------------------------------------------------------------------ (c) LAKES AS NODES (second, lake-unseeded fill)
    seeds2 = np.isin(cls, (0, 1))
    zf2 = np.asarray(E5.fill_epsilon(z, np.ascontiguousarray(seeds2), 1e-4, np.ones(8, np.float64), False)).reshape(H, W)
    seed_kind2 = np.zeros((H, W), np.int8)
    seed_kind2[cls == 0] = 1
    seed_kind2[cls == 1] = 2
    zf2_flat = np.ascontiguousarray(zf2.ravel())
    seed_kind2_flat = np.ascontiguousarray(seed_kind2.ravel())
    seed_aux2_flat = np.zeros(H * W, np.int32)
    lake_id_flat = np.ascontiguousarray(lake_id.astype(np.int32).ravel())

    lake_ids = sorted(int(v) for v in np.unique(lake_id) if v > 0)
    lake_rows = []
    lake_direct = {}
    for lid in lake_ids:
        m = lake_id == lid
        n_cells = int(m.sum())
        area_km2 = float(area[m].sum())
        physical = lake_bed is not None and np.isfinite(lake_bed[m]).any()
        if physical and (not np.isfinite(lake_bed[m]).all() or not np.isfinite(water_surface[m]).all()):
            raise ValueError(f"Incomplete physical bed/water surface for lake {lid}")
        if lake_bed is not None and np.isinf(lake_bed[m]).any():
            raise ValueError(f"Infinite physical bed value for lake {lid}")
        if lake_bed is not None and not physical and np.isfinite(water_surface[m]).any():
            raise ValueError(f"Water surface without a physical bed for lake {lid}")
        surface_values = water_surface[m] if physical else z[m]
        if not np.isfinite(surface_values).all():
            raise ValueError(f"Nonfinite lake surface for lake {lid}")
        if physical and not np.allclose(surface_values, z[m], rtol=0, atol=1e-3):
            raise ValueError(f"Physical water surface differs from supplied terrain for lake {lid}")
        surface_level = float(np.median(surface_values))
        flat_ok = bool(np.max(np.abs(surface_values - surface_level)) <= 1e-3)
        if physical and not flat_ok:
            raise ValueError(f"Physical lake surface is not level for lake {lid}")
        if physical:
            depths = surface_values - lake_bed[m]
            if np.any(depths <= 0):
                raise ValueError(f"Nonpositive physical lake depth for lake {lid}")
            if not np.isfinite(area[m]).all() or np.any(area[m] <= 0):
                raise ValueError(f"Invalid cell area for lake {lid}")
            bed_min = round(float(lake_bed[m].min()), 2)
            bed_mean = round(float(np.average(lake_bed[m], weights=area[m])), 2)
            mean_depth = round(float(np.average(depths, weights=area[m])), 2)
            max_depth = round(float(depths.max()), 2)
            storage = round(float(np.sum(depths * area[m]) * 1e-3), 3)
        else:
            bed_min = bed_mean = mean_depth = max_depth = storage = ""
        ys, xs = np.where(m)
        y0 = max(0, int(ys.min()) - 2); y1 = min(H, int(ys.max()) + 3)
        x0 = max(0, int(xs.min()) - 2); x1 = min(W, int(xs.max()) + 3)
        m_c = m[y0:y1, x0:x1]
        zf2_c = zf2[y0:y1, x0:x1]
        sk_c = seed_kind2[y0:y1, x0:x1]
        aux_c = np.zeros_like(sk_c, np.int32)
        lid_c = lake_id[y0:y1, x0:x1].astype(np.int32)
        lid_c_excl = np.where(lid_c == lid, 0, lid_c)
        sp = _spill_point_and_target(m_c, zf2_c, sk_c, aux_c, lid_c_excl, y0, x0, H, W,
                                      zf2_flat, seed_kind2_flat, seed_aux2_flat, lake_id_flat)
        row = dict(lake_id=lid, n_cells=n_cells, area_km2=round(area_km2, 2), bed_min_m=bed_min,
                   bed_mean_m=bed_mean, surface_level_m=round(surface_level, 2), flat_ok=flat_ok,
                   physical_bed=bool(physical), depth_mean_m=mean_depth, depth_max_m=max_depth,
                   geometric_storage_km3=storage)
        if sp is None:
            row.update(spill_y="", spill_x="", spill_elev_m="", spill_depth_m="", spill_target="none",
                       outlet_found=False)
            lake_direct[lid] = ("none", None)
        else:
            gy, gx, spill_elev, term_type, term_val, n_steps = sp
            if term_type == 3:
                lake_direct[lid] = ("component", int(term_val))
            elif term_type in (4, 5):
                lake_direct[lid] = ({4: "none", 5: "maxsteps"}[term_type], None)
            else:
                lake_direct[lid] = ("terminal", _term_label(term_type, term_val))
            outlet_found = spill_elev <= surface_level + LAKE_OUTLET_TOL_M
            row.update(spill_y=gy, spill_x=gx, spill_elev_m=round(spill_elev, 2),
                       spill_depth_m=round(spill_elev - surface_level, 2),
                       spill_target=_term_label(term_type, term_val).replace("component:", "lake:"),
                       outlet_found=bool(outlet_found))
        lake_rows.append(row)
    lake_cache = {}
    lake_chains = {lid: _resolve_chain(lid, lake_direct, lake_cache) for lid in lake_direct}
    for row in lake_rows:
        row["spill_chain"] = "->".join((f"lake:{c}" if isinstance(c, int) else str(c))
                                        for c in lake_chains.get(row["lake_id"], [row["lake_id"]]))

    if continent_ids is not None:
        for r in rows:
            vals, counts = np.unique(continent_ids[lab == r["id"]], return_counts=True)
            r["continent_id"] = int(vals[np.argmax(counts)]) if len(vals) else ""

    t_total = time.time() - t0
    summ["enclosure"] = dict(rim_km=rim_km, rim_px=radius_px, enclosure_min_km2=enclosure_min_km2,
                              n_components_enclosure_computed=len(enclosure_idx), chase_steps_total=int(n_chase_steps_total),
                              ge_1000km2_mountain_enclosed=n_mtn_enclosed_big,
                              kind_change_v1_to_v2_ge_1000km2=changed,
                              relabelled_only_ge_1000km2=relabelled_only)
    summ["lakes"] = dict(n_lakes=len(lake_ids), outlet_found=int(sum(1 for r in lake_rows if r.get("outlet_found"))),
                          outlet_blocked=int(sum(1 for r in lake_rows if r.get("outlet_found") is False)),
                          physical_bed_lakes=int(sum(r["physical_bed"] for r in lake_rows)),
                          physical_bed_cells=int(sum(r["n_cells"] for r in lake_rows if r["physical_bed"])))
    summ["timing"] = dict(v1_block_seconds=round(t_v1, 1), total_seconds=round(t_total, 1), peak_mem_mb=peak_mem_mb())
    summ["seconds"] = round(t_total, 1)
    return rows, lake_rows, summ, lab, depth


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--heights", required=True)
    ap.add_argument("--partition", required=True, help="the partition generation directory")
    ap.add_argument("--basins", default=None, help="the producer's <slug>_integrity_basins.npy (optional)")
    ap.add_argument("--interior-mask", default=None, help="boolean/int npy, same shape as heights (optional)")
    ap.add_argument("--district-mask", default=None, help="boolean/int npy, same shape as heights (optional)")
    ap.add_argument("--continent-ids", default=None, help="per-cell continent id npy (optional; majority vote)")
    ap.add_argument("--lake-bed", default=None, help="physical solid bed npy; NaN outside supplied complete lake IDs")
    ap.add_argument("--water-surface", default=None, help="paired physical water-surface npy; NaN outside supplied lake IDs")
    ap.add_argument("--physical-lake-npz", default=None, help="independent sparse physical lake IDs and beds")
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-depth-m", type=float, default=0.5)
    ap.add_argument("--min-area-km2", type=float, default=10.0)
    ap.add_argument("--enclosure-min-km2", type=float, default=None,
                     help="[PROPOSED] compute spill/enclosure columns only for rows >= this area; default = "
                          "--min-area-km2 (every retained row, matching (a)/(b) literally)")
    ap.add_argument("--rim-km", type=float, default=RIM_RING_KM, help="[PROPOSED] enclosure ring width, km")
    ap.add_argument("--label", default="", help="free text recorded in the summary (e.g. 'F80 baseline c2')")
    a = ap.parse_args()
    t0 = time.time()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)

    z = np.load(a.heights).astype(np.float64)
    H, W = z.shape
    part = np.load(Path(a.partition) / f"{a.slug}_partition.npz")
    cls = part["cls"]; lake_id = part["lake_id"]; land_final = part["land_final"]
    assert cls.shape == z.shape, (cls.shape, z.shape)

    geo = SGEO3.sheet_geom(a.slug, H, W)
    area = np.empty((H, W), np.float32)
    xs = np.arange(W, dtype=np.float64)
    for y0 in range(0, H, 256):
        y1 = min(H, y0 + 256)
        yy, xx = np.meshgrid(np.arange(y0, y1, dtype=np.float64), xs, indexing="ij")
        _, _, ar = geo.forward_cells(yy.ravel(), xx.ravel())
        area[y0:y1] = ar.reshape(y1 - y0, W)

    basins = np.load(a.basins) if a.basins else None
    interior_mask = None
    if a.interior_mask:
        interior_mask = np.load(a.interior_mask).astype(bool)
        assert interior_mask.shape == z.shape, (interior_mask.shape, z.shape)
    district_mask = None
    if a.district_mask:
        district_mask = np.load(a.district_mask).astype(bool)
        assert district_mask.shape == z.shape, (district_mask.shape, z.shape)
    continent_ids = None
    if a.continent_ids:
        continent_ids = np.load(a.continent_ids)
        assert continent_ids.shape == z.shape, (continent_ids.shape, z.shape)

    lake_bed = np.load(a.lake_bed) if a.lake_bed else None
    water_surface = np.load(a.water_surface) if a.water_surface else None
    rows, lake_rows, summ, lab, depth = compute(
        z, cls, lake_id, land_final, area, basins=basins, interior_mask=interior_mask, district_mask=district_mask,
        continent_ids=continent_ids, lake_bed=lake_bed, water_surface=water_surface,
        min_depth_m=a.min_depth_m, min_area_km2=a.min_area_km2,
        enclosure_min_km2=a.enclosure_min_km2, rim_km=a.rim_km, label=a.label, slug=a.slug, t0=t0)

    # lat/lon per retained row (real-sheet concept; computed here from the sink cell, v1-identical formula)
    if rows:
        ys = np.array([r["sink_y"] for r in rows], np.float64)
        xs2 = np.array([r["sink_x"] for r in rows], np.float64)
        lat_s, lon_s, _ = geo.forward_cells(ys, xs2)
        for r, lat, lon in zip(rows, lat_s, lon_s):
            r["lat"] = round(float(lat), 3)
            r["lon"] = round(float(lon), 3)
        # reorder so lat/lon sit right after sink_x, matching v1's column order exactly
        ordered_keys = ["id", "sink_y", "sink_x", "lat", "lon"] + [k for k in rows[0] if k not in
                        ("id", "sink_y", "sink_x", "lat", "lon")]
        rows = [{k: r[k] for k in ordered_keys} for r in rows]

    summ["heights"] = a.heights
    summ["heights_sha256"] = sha_file(a.heights)
    summ["partition"] = Path(a.partition).name
    summ["basins"] = a.basins
    summ["physical_lake_fields"] = dict(bed=a.lake_bed, bed_sha256=sha_file(a.lake_bed) if a.lake_bed else None,
                                          surface=a.water_surface, surface_sha256=sha_file(a.water_surface) if a.water_surface else None)
    physical_rows = []
    if a.physical_lake_npz is not None:
        with np.load(a.physical_lake_npz, allow_pickle=False) as payload:
            required = ("flat_index", "feature_id", "water_surface_m", "bed_elevation_m", "depth_m")
            if set(payload.files) != set(required):
                raise ValueError("Physical-lake payload fields differ from approved interface")
            physical = {key: payload[key] for key in required}
        flat = physical["flat_index"]
        if any(value.ndim != 1 or value.size != flat.size for value in physical.values()):
            raise ValueError("Physical-lake sparse fields have inconsistent length")
        if (np.any(flat < 0) or np.any(flat >= z.size)
                or not np.all((cls.ravel()[flat] == 2) | (lake_id.ravel()[flat] > 0))
                or not np.allclose(z.ravel()[flat], physical["water_surface_m"], rtol=0, atol=1e-3)):
            raise ValueError("Physical-lake cells or surface differ from final terrain")
        physical_rows = PHYS.physical_lake_inventory(physical, area, lake_id)
        summ["physical_lake_features"] = dict(source=a.physical_lake_npz,
            source_sha256=sha_file(a.physical_lake_npz), count=len(physical_rows),
            cells=int(flat.size), routed_outlets_qualified=False)
    summ["masks"] = dict(interior_mask=a.interior_mask, district_mask=a.district_mask, continent_ids=a.continent_ids)
    # restore v1's own key order/placement for the fields v1 wrote (producer/date/slug/label/heights/... /shape/...)
    v1_order = ["producer", "date", "slug", "label", "heights", "heights_sha256", "partition", "basins", "shape",
                "params", "land_km2", "depression_land_share", "components_total", "all", "ge_1000km2",
                "ge_1000km2_mountain", "ge_1000km2_mixed", "ge_1000km2_lowland", "ge_100km2", "deeper_than_100m",
                "deeper_than_100m_and_ge_1000km2", "seconds"]
    rest = [k for k in summ if k not in v1_order]
    summ = {**{k: summ[k] for k in v1_order if k in summ}, **{k: summ[k] for k in rest}}

    fieldnames = list(rows[0].keys()) if rows else ["id"]
    with open(out / "basin_inventory.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader(); w.writerows(rows)

    with open(out / f"{a.slug}_lake_inventory.csv", "w", newline="", encoding="utf-8") as f:
        fn = list(lake_rows[0].keys()) if lake_rows else ["lake_id"]
        w = csv.DictWriter(f, fieldnames=fn)
        w.writeheader(); w.writerows(lake_rows)

    if a.physical_lake_npz is not None:
        with open(out / f"{a.slug}_physical_lake_inventory.csv", "w", newline="", encoding="utf-8") as f:
            fn = list(physical_rows[0].keys()) if physical_rows else ["feature_id"]
            w = csv.DictWriter(f, fieldnames=fn)
            w.writeheader(); w.writerows(physical_rows)
    (out / "summary.json").write_text(json.dumps(summ, indent=1, default=str), encoding="utf-8")
    np.savez_compressed(out / f"{a.slug}_depression_labels.npz", labels=lab.astype(np.int32), depth_m=depth.astype(np.float32))
    print(json.dumps({k: v for k, v in summ.items() if k not in ("heights",)}, indent=1, default=str))


if __name__ == "__main__":
    main()
