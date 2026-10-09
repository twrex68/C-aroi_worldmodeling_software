"""cid_lib2.py -- shared helpers for the S13 REBUILD of the continent-ID rasters from the author's corrected
split lines (R126, plan r2 S13 W1 item 5). Copied from the predecessor workspace's cid_lib.py (builder_CID),
scoped-builder-to-scoped-builder, per the brief ("a new producer version is a NEW file ... made from a copy of
the named source"). UNCHANGED from the source: sha256_file, peak_mem_mb, Timer, partition_path, load_land,
geom_for, row_area_km2, full_area_grid, area_by_id, save_npy_json, two_sided_split (the brief: "Rebuild the
split exactly as the predecessor's cid_lib.py does"). REPLACED: crest_line_from_blocks (the district-crest
linear fit) -> authored_line_from_plates (extracts the author's painted line from the two reference images and
maps it to native row/col via the exact plate render transform). All calibration choices below are
[PROPOSED] and are also written into the run report.

Scoped builder workspace only. Reads MOD/ROOT read-only; writes nothing there.
"""
from __future__ import annotations

import ctypes
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import scipy.ndimage as ndi
from PIL import Image

ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
MOD = ROOT / "v3_new_world" / "modeling"
RF = MOD / "intermediates" / "rf1"
SCRIPTS = MOD / "scripts"

sys.path.insert(0, str(SCRIPTS))
import cearoi_s12_sheet_geom_v3 as SG  # noqa: E402
import cearoi_metric_v1 as M  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plate_geom import PlateGeom  # noqa: E402

SQMI_KM2 = 2.58998811

# ---------------------------------------------------------------------------------------------------------------
# sheet -> partition folder (UNCHANGED from the predecessor's cid_lib.py)
PARTITIONS = {
    "ela_tarem": "partition_20260925_v17e_ela_tarem",
    "kal_ushar": "partition_20260925_v17e_kal_ushar",
    "polnaria": "partition_20260925_v17e_polnaria",
    "sironia": "partition_20260924_v17b_sironia",
    "alturasia": "partition_20260924_v17d_alturasia",
    "kal_torith": "partition_20260924_v17d_kal_torith",
    "kethara": "partition_20260924_v17d_kethara",
    "maris": "partition_20260924_v17d_maris",
    "arisca_ulthwain": "partition_20261001_b1_cc_arisca_ulthwain",
    "karas_guran": "partition_20261001_b1_cc_karas_guran",
    "lp": "partition_20261001_b1_cc_lp",
    "farhold_group": "partition_20261001_v2_farhold_group",
}
ALL_SHEETS = list(PARTITIONS.keys())
SINGLE_NAMES = {
    "ela_tarem": "Ela Tar\u00ebm", "alturasia": "Altur\u00ebasia", "kal_torith": "Kal Torith",
    "kal_ushar": "Kal Ushar", "karas_guran": "Karas Guran", "kethara": "Kethara",
    "maris": "Maris", "polnaria": "Polnaria", "sironia": "Sironia", "farhold_group": "Farhold",
}
AZEQ_SLUGS = ("polnaria",)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def peak_mem_mb() -> float:
    """Windows-native peak working-set size via ctypes/psapi -- no psutil (not installed), no resource module
    (POSIX-only, not on Windows). R15-11/R119-2: install nothing. (Verbatim from the predecessor's cid_lib.py.)"""
    try:
        class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
            _fields_ = [
                ("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong),
                ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        ctypes.windll.psapi.GetProcessMemoryInfo.argtypes = [
            ctypes.c_void_p, ctypes.POINTER(PROCESS_MEMORY_COUNTERS), ctypes.c_ulong]
        ctypes.windll.psapi.GetProcessMemoryInfo.restype = ctypes.c_int
        counters = PROCESS_MEMORY_COUNTERS()
        counters.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
        h = ctypes.windll.kernel32.GetCurrentProcess()
        ok = ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(h), ctypes.byref(counters), counters.cb)
        if not ok:
            return float("nan")
        return counters.PeakWorkingSetSize / (1024.0 * 1024.0)
    except Exception:
        return float("nan")


class Timer:
    def __init__(self, label):
        self.label = label

    def __enter__(self):
        self.t0 = time.perf_counter()
        return self

    def __exit__(self, *a):
        self.dt = time.perf_counter() - self.t0


def partition_path(slug: str) -> Path:
    return RF / PARTITIONS[slug] / f"{slug}_partition.npz"


def load_land(slug: str):
    p = partition_path(slug)
    h = sha256_file(p)
    d = np.load(p, allow_pickle=True)
    land = d["land_final"]
    return np.asarray(land, dtype=bool), p, h


def geom_for(slug: str, H: int, W: int):
    return SG.sheet_geom(slug, H, W)


def row_area_km2(slug: str, H: int, W: int) -> np.ndarray:
    g = geom_for(slug, H, W)
    return np.asarray(g.area_km2(np.arange(H, dtype=np.float64), np.full(H, W / 2.0, dtype=np.float64)), np.float64)


def full_area_grid(slug: str, H: int, W: int, block: int = 256) -> np.ndarray:
    g = geom_for(slug, H, W)
    out = np.empty((H, W), np.float32)
    xs = np.arange(W, dtype=np.float64)
    for y0 in range(0, H, block):
        y1 = min(H, y0 + block)
        yy = np.repeat(np.arange(y0, y1, dtype=np.float64)[:, None], W, axis=1)
        xx = np.repeat(xs[None, :], y1 - y0, axis=0)
        out[y0:y1] = g.area_km2(yy, xx).astype(np.float32)
    return out


def area_by_id(slug: str, cid: np.ndarray, ids) -> dict:
    H, W = cid.shape
    out = {}
    if slug in AZEQ_SLUGS:
        area = full_area_grid(slug, H, W)
        for i in ids:
            out[i] = float(area[cid == i].sum(dtype=np.float64))
    else:
        ar = row_area_km2(slug, H, W)
        for i in ids:
            counts = (cid == i).sum(axis=1)
            out[i] = float((counts.astype(np.float64) * ar).sum())
    return out


def save_npy_json(workdir: Path, slug: str, cid: np.ndarray, id_to_name: dict):
    npy_path = workdir / f"{slug}_continent_ids.npy"
    json_path = workdir / f"{slug}_continent_ids.json"
    np.save(npy_path, cid)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({str(k): v for k, v in id_to_name.items()}, f, indent=2, ensure_ascii=False)
    return npy_path, json_path


# ---------------------------------------------------------------------------------------------------------------
# UNCHANGED from the predecessor's cid_lib.py (the brief: "rebuild the split exactly as ... cid_lib.py does")
def two_sided_split(land: np.ndarray, col_line: np.ndarray, fit: dict):
    """[PROPOSED method, verbatim from the predecessor] Cut `land` with a barrier straddling col_line (width set
    from the fit slope so no 8-connected diagonal gap survives), label connected components of land-minus-
    barrier, take the two largest as the west/east seed bodies, then assign EVERY land pixel to whichever seed
    body is EUCLIDEAN-nearer. Rows where col_line is NaN get no barrier there (no cut applied) -- this is how a
    not-extended line naturally leaves far rows uncut, while nearest-seed assignment still places their land on
    a side, exactly like an island. Returns (cid uint8 {0,1,2}: 1=west label, 2=east label, 0=sea; diagnostics)."""
    H, W = land.shape
    hw = max(1, int(np.ceil(abs(fit["a"]))) + 1)
    cols = np.arange(W)
    with np.errstate(invalid="ignore"):
        # a NaN row in col_line (no barrier there, by construction) compares False everywhere -- no cut applied
        barrier = np.abs(cols[None, :] - col_line[:, None]) <= hw
    land_minus = land & ~barrier
    structure = ndi.generate_binary_structure(2, 2)
    lbl, n = ndi.label(land_minus, structure=structure)
    if n < 2:
        raise RuntimeError(f"two_sided_split: only {n} component(s) after cutting -- line/geometry mismatch")
    sizes = ndi.sum(np.ones_like(lbl, dtype=np.float64), lbl, index=np.arange(1, n + 1))
    order = np.argsort(sizes)[::-1]
    top2_lbl = (order[:2] + 1).tolist()
    mean_col = {}
    for lid in top2_lbl:
        ys, xs = np.where(lbl == lid)
        mean_col[lid] = float(xs.mean())
    west_lbl, east_lbl = sorted(top2_lbl, key=lambda l: mean_col[l])
    seedA = (lbl == west_lbl)
    seedB = (lbl == east_lbl)
    distA = ndi.distance_transform_edt(~seedA)
    distB = ndi.distance_transform_edt(~seedB)
    cid = np.zeros((H, W), dtype=np.uint8)
    west_mask = land & (distA <= distB)
    east_mask = land & ~west_mask
    cid[west_mask] = 1
    cid[east_mask] = 2
    total_land = int(land.sum())
    diag = dict(
        barrier_halfwidth_px=hw,
        n_components_after_cut=int(n),
        top2_sizes_px=[float(sizes[top2_lbl[0] - 1]), float(sizes[top2_lbl[1] - 1])],
        top2_share_of_land=float((sizes[top2_lbl[0] - 1] + sizes[top2_lbl[1] - 1]) / total_land) if total_land else None,
        west_label_mean_col=mean_col[west_lbl],
        east_label_mean_col=mean_col[east_lbl],
        west_px=int(west_mask.sum()),
        east_px=int(east_mask.sum()),
        total_land_px=total_land,
    )
    return cid, diag


# ---------------------------------------------------------------------------------------------------------------
# NEW: extract the author's painted line from the two reference images (replaces crest_line_from_blocks)

HUE_LO_DEG, HUE_HI_DEG, SAT_MIN = 25.0, 75.0, 0.20  # [PROPOSED] tuned on the actual diff-pixel hue/sat distribution
CLOSE_ITERATIONS = 2  # [PROPOSED] binary_closing(3x3) iterations -- bridges small gaps along the stroke
ALREADY_SEPARATED_RATIO = 0.10  # [PROPOSED] 2nd/1st component-size ratio above which we call the cut "resolved"
                                 # without needing to extend further (a real 2nd mainland body, not a sliver)
MAX_EXTENSION_SEARCH_ROWS = 4000  # safety cap for the row-by-row extension search


def _load_rgb(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.uint8)


def _rgb_to_hsv(rgb_u8: np.ndarray):
    arr = rgb_u8.astype(np.float32) / 255.0
    maxc = arr.max(axis=-1)
    minc = arr.min(axis=-1)
    delta = maxc - minc
    s = np.where(maxc > 0, delta / np.where(maxc == 0, 1, maxc), 0.0)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    h = np.zeros_like(maxc)
    mask = delta > 1e-6
    rc = (maxc == r) & mask
    gc = (maxc == g) & mask & ~rc
    bc = (maxc == b) & mask & ~rc & ~gc
    h[rc] = ((g[rc] - b[rc]) / delta[rc]) % 6
    h[gc] = (b[gc] - r[gc]) / delta[gc] + 2
    h[bc] = (r[bc] - g[bc]) / delta[bc] + 4
    return h * 60.0, s


def registration_diff(corrected_path: Path, draft_path: Path):
    """Step 1 of the brief: confirm same pixel dims and report the changed-pixel count/colour distribution."""
    corr = _load_rgb(corrected_path)
    draft = _load_rgb(draft_path)
    same_shape = corr.shape == draft.shape
    if not same_shape:
        raise RuntimeError(f"registration mismatch: corrected {corr.shape} vs draft {draft.shape}")
    diff = np.any(corr != draft, axis=-1)
    n_diff = int(diff.sum())
    r, g, b = corr[diff][:, 0].astype(int), corr[diff][:, 1].astype(int), corr[diff][:, 2].astype(int)
    yellow_example_rule = int(((r > 180) & (g > 180) & (b < 120)).sum()) if n_diff else 0
    diag = dict(
        corrected_shape=list(corr.shape), draft_shape=list(draft.shape), same_shape=True,
        total_px=int(diff.size), n_changed_px=n_diff, frac_changed=n_diff / diff.size if diff.size else 0.0,
        n_changed_matching_example_rgb_rule=yellow_example_rule,
    )
    return corr, draft, diff, diag


def yellow_mask(corrected_rgb: np.ndarray, diff: np.ndarray) -> np.ndarray:
    """diff (registration) AND hue/sat colour test, tuned on the actual corrected-image pixel data (see
    cid_lib2.HUE_LO_DEG/HUE_HI_DEG/SAT_MIN and the builder's run report for the tuning numbers)."""
    h, s = _rgb_to_hsv(corrected_rgb)
    return diff & (h >= HUE_LO_DEG) & (h <= HUE_HI_DEG) & (s >= SAT_MIN)


def authored_knots_native(slug: str, H: int, W: int, corrected_rgb: np.ndarray, diff: np.ndarray):
    """Extract the author's line as native (row, col) knots: yellow mask (diff & colour test) -> restrict to the
    main plot axes (excludes legend/title/locator-inset areas, which never differ from the draft anyway but are
    excluded defensively) -> morphological closing along the stroke -> one column-centroid knot per image row
    with any yellow -> map every knot to native (row, col) by inverting run_plates.py's exact figure transform
    (plate_geom.PlateGeom). Returns (row_native sorted ascending, col_native, diagnostics dict)."""
    pg = PlateGeom(H, W)
    bbox_disp = pg.ax.get_window_extent()
    ax_top_row, ax_left_col = pg._disp_to_img(bbox_disp.x0, bbox_disp.y1)
    ax_bot_row, ax_right_col = pg._disp_to_img(bbox_disp.x1, bbox_disp.y0)
    yellow = yellow_mask(corrected_rgb, diff)
    n_yellow_total = int(yellow.sum())
    axes_mask = np.zeros_like(yellow)
    r0, r1 = int(np.floor(ax_top_row)), int(np.ceil(ax_bot_row))
    c0, c1 = int(np.floor(ax_left_col)), int(np.ceil(ax_right_col))
    axes_mask[r0:r1, c0:c1] = True
    yellow_in_axes = yellow & axes_mask
    n_outside_axes = int((yellow & ~axes_mask).sum())

    closed = ndi.binary_closing(yellow_in_axes, structure=np.ones((3, 3), bool), iterations=CLOSE_ITERATIONS)
    ys, xs = np.where(closed)
    if len(ys) == 0:
        pg.close()
        raise RuntimeError(f"{slug}: no yellow stroke pixels found inside the main axes")
    y0, y1 = int(ys.min()), int(ys.max())
    rows_total = y1 - y0 + 1
    knot_rows, knot_cols = [], []
    missing = []
    for row in range(y0, y1 + 1):
        cols = np.where(closed[row])[0]
        if len(cols):
            knot_rows.append(row)
            knot_cols.append(float(cols.mean()))
        else:
            missing.append(row)
    knot_rows = np.asarray(knot_rows, dtype=float)
    knot_cols = np.asarray(knot_cols, dtype=float)
    row_native, col_native = pg.pixel_to_native(knot_rows, knot_cols)
    pg.close()
    order = np.argsort(row_native)
    row_native, col_native = row_native[order], col_native[order]
    diag = dict(
        n_yellow_px_in_axes=n_yellow_total - n_outside_axes, n_yellow_px_outside_axes=n_outside_axes,
        img_row_bbox=[y0, y1], rows_total_in_bbox=rows_total,
        rows_with_knot_before_closing=rows_total - len([m for m in missing]),
        missing_rows_after_closing=missing,
        n_knots=int(len(row_native)),
        row_native_range=[float(row_native.min()), float(row_native.max())],
        col_native_range=[float(col_native.min()), float(col_native.max())],
        hue_rule=dict(hue_lo_deg=HUE_LO_DEG, hue_hi_deg=HUE_HI_DEG, sat_min=SAT_MIN),
        close_iterations=CLOSE_ITERATIONS,
    )
    return row_native, col_native, diag


def _top2_components(land_minus_barrier: np.ndarray):
    structure = ndi.generate_binary_structure(2, 2)
    lbl, n_comp = ndi.label(land_minus_barrier, structure=structure)
    if n_comp == 0:
        return [], 0
    sizes = ndi.sum(np.ones_like(lbl, np.float64), lbl, index=np.arange(1, n_comp + 1))
    order = np.argsort(sizes)[::-1]
    return sizes[order].tolist(), n_comp


def _build_barrier(H: int, W: int, col_at_row: dict, halfwidth: float) -> np.ndarray:
    barrier = np.zeros((H, W), bool)
    for r, c in col_at_row.items():
        lo = max(0, int(np.floor(c - halfwidth)))
        hi = min(W, int(np.ceil(c + halfwidth)) + 1)
        barrier[r, lo:hi] = True
    return barrier


def build_col_line_with_gap_check(slug: str, H: int, W: int, land: np.ndarray,
                                   row_native: np.ndarray, col_native: np.ndarray,
                                   max_gap_km: float = 50.0):
    """Build the full-height (H,) col_line used as the two_sided_split barrier, from the author's drawn knots,
    WITHOUT inventing an extension unless the connectivity test shows the drawn line (as-is) fails to separate
    the mainland into two components. Method:
      1. Dense per-row column for the drawn range only: linear interpolation between knots (already ~1 knot per
         image row, i.e. per ~`f` native rows -- see plate_geom.PlateGeom.f).
      2. Connectivity test: cut `land` with a barrier confined to the drawn range only; if the two largest
         components already have a healthy size ratio (ALREADY_SEPARATED_RATIO), no extension is applied --
         rows outside the drawn range keep col_line = NaN (two_sided_split then does not cut there at all;
         nearest-seed assignment places that land like any island/peninsula, per the brief).
      3. If NOT separated without help, search row-by-row outward from the nearer drawn end, holding its last
         column flat, until the ratio recovers; report the extension length in native rows AND in km (great-
         circle, cearoi_metric_v1.gc_km, mid-column latitude change) -- if that length exceeds `max_gap_km`,
         DO NOT bridge it: flag it in the returned diagnostics instead (brief: "if a gap exceeds ~50 km, flag it
         instead of bridging silently").
    Returns (col_line (H,) float64 with NaN outside the active range, fit_for_barrier dict, diagnostics dict).
    """
    r_lo = int(round(float(row_native.min())))
    r_hi = int(round(float(row_native.max())))
    r_lo = max(0, r_lo)
    r_hi = min(H - 1, r_hi)
    rows_drawn = np.arange(r_lo, r_hi + 1)
    col_drawn = np.interp(rows_drawn, row_native, col_native)
    col_at_row = {int(r): float(c) for r, c in zip(rows_drawn, col_drawn)}
    halfwidth = max(1.0, float(np.max(np.abs(np.diff(col_drawn))))) + 1.0 if len(col_drawn) > 1 else 2.0

    barrier0 = _build_barrier(H, W, col_at_row, halfwidth)
    sizes0, n_comp0 = _top2_components(land & ~barrier0)
    ratio0 = (sizes0[1] / sizes0[0]) if len(sizes0) >= 2 and sizes0[0] > 0 else 0.0
    already_separated = ratio0 > ALREADY_SEPARATED_RATIO

    g = geom_for(slug, H, W)
    diag = dict(
        drawn_row_range=[r_lo, r_hi], halfwidth_px=halfwidth,
        n_components_no_extension=n_comp0, top2_sizes_no_extension=sizes0[:2] if len(sizes0) >= 2 else sizes0,
        second_over_first_ratio_no_extension=ratio0, already_separated_no_extension=already_separated,
        already_separated_threshold=ALREADY_SEPARATED_RATIO, extensions={},
    )

    col_line = np.full(H, np.nan, dtype=np.float64)
    for r, c in col_at_row.items():
        col_line[r] = c

    if already_separated:
        diag["extensions"]["above"] = dict(applied=False, reason="already separated without extension")
        diag["extensions"]["below"] = dict(applied=False, reason="already separated without extension")
        return col_line, dict(a=halfwidth - 1.0), diag

    # need a bridging extension: search both directions independently from the current (merged) state
    for direction, rng, edge_row, hold_col in (
            ("above", range(r_lo - 1, -1, -1), r_lo, col_drawn[0]),
            ("below", range(r_hi + 1, H), r_hi, col_drawn[-1])):
        extended = dict(col_at_row)
        found = None
        for i, r in enumerate(rng, start=1):
            extended[r] = hold_col
            barrier = _build_barrier(H, W, extended, halfwidth)
            sizes, _ = _top2_components(land & ~barrier)
            ratio = (sizes[1] / sizes[0]) if len(sizes) >= 2 and sizes[0] > 0 else 0.0
            if ratio > ALREADY_SEPARATED_RATIO:
                lat_edge, lon_edge = g.latlon(np.array([float(edge_row)]), np.array([hold_col]))
                lat_stop, lon_stop = g.latlon(np.array([float(r)]), np.array([hold_col]))
                gap_km = float(M.gc_km(lat_edge[0], lon_edge[0], lat_stop[0], lon_stop[0]))
                found = dict(extra_rows=i, stop_row=int(r), ratio=float(ratio), gap_km=gap_km)
                break
            if i >= MAX_EXTENSION_SEARCH_ROWS:
                found = dict(extra_rows=i, stop_row=int(r), ratio=float(ratio),
                              gap_km=None, note="search cap reached, still merged")
                break
        if found is None:
            found = dict(applied=False, reason="direction scan exhausted the sheet without resolving")
            diag["extensions"][direction] = found
            continue
        if found.get("gap_km") is not None and found["gap_km"] <= max_gap_km:
            for r in (rng[:found["extra_rows"]] if direction == "above" else list(rng)[:found["extra_rows"]]):
                col_line[r] = hold_col
            found["applied"] = True
        else:
            found["applied"] = False
            found["flagged_exceeds_max_gap_km"] = max_gap_km
        diag["extensions"][direction] = found

    return col_line, dict(a=halfwidth - 1.0), diag
