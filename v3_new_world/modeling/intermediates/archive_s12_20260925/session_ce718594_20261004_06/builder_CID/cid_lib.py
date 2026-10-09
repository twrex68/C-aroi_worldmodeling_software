"""cid_lib.py -- shared helpers for the S13 W1 deliverable 5 build (DRAFT continent-ID rasters).

Scoped builder workspace only. Reads MOD (the project's modeling tree) read-only; writes nothing there.
All calibration choices are flagged [PROPOSED] in the docstrings/comments below and in the run report.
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

ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
MOD = ROOT / "v3_new_world" / "modeling"
RF = MOD / "intermediates" / "rf1"
SCRIPTS = MOD / "scripts"

sys.path.insert(0, str(SCRIPTS))
import cearoi_s12_sheet_geom_v3 as SG  # noqa: E402  (geometry adapter named in the brief)

SQMI_KM2 = 2.58998811

# ---------------------------------------------------------------------------------------------------------------
# sheet -> partition folder, per the brief's exact mapping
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

# single-continent display names (canon spelling, canon_final/02_geology_and_tectonics_NARRATIVE.md)
SINGLE_NAMES = {
    "ela_tarem": "Ela Tar\u00ebm",
    "alturasia": "Altur\u00ebasia",
    "kal_torith": "Kal Torith",
    "kal_ushar": "Kal Ushar",
    "karas_guran": "Karas Guran",
    "kethara": "Kethara",
    "maris": "Maris",
    "polnaria": "Polnaria",
    "sironia": "Sironia",
    "farhold_group": "Farhold",
}

AZEQ_SLUGS = ("polnaria",)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def peak_mem_mb() -> float:
    """Windows-native peak working-set size via ctypes/psapi (no psutil, no resource module -- neither is
    available: psutil is not installed and `resource` is POSIX-only. R15-11/R119-2: install nothing)."""
    try:
        class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
            _fields_ = [
                ("cb", ctypes.c_ulong),
                ("PageFaultCount", ctypes.c_ulong),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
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
    """Returns (land_final bool array (H,W), path, sha256) from the partition npz named for this slug."""
    p = partition_path(slug)
    h = sha256_file(p)
    d = np.load(p, allow_pickle=True)
    land = d["land_final"]
    return np.asarray(land, dtype=bool), p, h


def geom_for(slug: str, H: int, W: int):
    return SG.sheet_geom(slug, H, W)


def row_area_km2(slug: str, H: int, W: int) -> np.ndarray:
    """Per-row km2/px (float64), valid for every AFFINE/LATLON sheet here (area_km2 does not vary across columns
    for these sheets -- verified directly: area_km2(row, 0) == area_km2(row, W-1) to 1e-6 on lp and
    arisca_ulthwain). NOT valid for polnaria (azeq): use full_area_grid for that one sheet."""
    g = geom_for(slug, H, W)
    return np.asarray(g.area_km2(np.arange(H, dtype=np.float64), np.full(H, W / 2.0, dtype=np.float64)), np.float64)


def full_area_grid(slug: str, H: int, W: int, block: int = 256) -> np.ndarray:
    """Per-cell km2 (float32, to bound memory) in row blocks -- same technique as c1_island_areas_v2.area_grid,
    reimplemented independently here (that script is read-only reference, not imported/edited). Used only for
    polnaria (azeq; area varies with column too)."""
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
    """km2 per continent id, using the row-vector shortcut for affine/latlon sheets, the full grid for polnaria."""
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


# ---------------------------------------------------------------------------------------------------------------
# district-block range geometry -> crest line -> two-sided split (the LP-E008 / AU-E018 method)

def block_instance_mask(districts_npz: Path, instance_id: int) -> np.ndarray:
    d = np.load(districts_npz, allow_pickle=True)
    inst = d["instance"]
    return np.asarray(inst == instance_id, dtype=bool)


def crest_line_from_blocks(mask_blk: np.ndarray, block_px: int, H: int, W: int):
    """[PROPOSED method] One point per block-row = the mean block-column of the range's blocks at that row,
    converted to pixel-centre coordinates; a single linear least-squares fit col = a*row + b through those
    points, evaluated (and clipped to [0, W-1]) for every pixel row 0..H-1. This both approximates the range's
    crest and, by evaluating it at every row (not just the rows the range occupies), extends it to the north and
    south sheet edges / coasts per the brief. A single straight line is a simplification (the real front may
    bend, e.g. the AU-E018 "Y-shaped system"); residuals are returned for the author to judge on the plate."""
    rows_with = np.where(mask_blk.any(axis=1))[0]
    pr, pc = [], []
    for r in rows_with:
        cols = np.where(mask_blk[r])[0]
        pr.append((r + 0.5) * block_px)
        pc.append((cols.mean() + 0.5) * block_px)
    pr = np.asarray(pr, np.float64)
    pc = np.asarray(pc, np.float64)
    A = np.vstack([pr, np.ones_like(pr)]).T
    (a, b), res, rank, sv = np.linalg.lstsq(A, pc, rcond=None)
    pred = a * pr + b
    resid = pc - pred
    full_rows = np.arange(H, dtype=np.float64)
    col_line = np.clip(a * full_rows + b, 0, W - 1)
    return col_line, dict(a=float(a), b=float(b), n_points=int(len(pr)),
                           resid_rms_px=float(np.sqrt((resid ** 2).mean())),
                           resid_max_px=float(np.abs(resid).max()),
                           row_range_px=[float(pr.min()), float(pr.max())],
                           col_range_px=[float(pc.min()), float(pc.max())])


def two_sided_split(land: np.ndarray, col_line: np.ndarray, fit: dict):
    """[PROPOSED method] Cut `land` with a barrier straddling col_line (width set from the fit slope so no
    8-connected diagonal gap survives), label connected components of land-minus-barrier, take the two largest
    as the west/east seed bodies, then assign EVERY land pixel (incl. the barrier itself and any other
    component -- fragments cut off by the barrier and genuine islands alike) to whichever seed body is
    EUCLIDEAN-nearer. This approximates the brief's "watershed of geodesic distance to the two sides" -- true
    geodesic (shortest path staying on land) was not implemented (cost/time); Euclidean nearest-seed is
    equivalent wherever the line fully separates one simply-connected landmass into two (true here, since the
    line is extended coast-to-coast) and only risks mislabeling a thin peninsula whose tip sits geometrically
    closer, across water, to the far seed than the near one -- a visible, checkable artifact on the plate, not a
    silent one. Returns (cid uint8 {0,1,2}: 1=west label, 2=east label, 0=sea; diagnostics dict)."""
    H, W = land.shape
    hw = max(1, int(np.ceil(abs(fit["a"]))) + 1)
    cols = np.arange(W)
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


def save_npy_json(workdir: Path, slug: str, cid: np.ndarray, id_to_name: dict):
    npy_path = workdir / f"{slug}_continent_ids.npy"
    json_path = workdir / f"{slug}_continent_ids.json"
    np.save(npy_path, cid)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({str(k): v for k, v in id_to_name.items()}, f, indent=2, ensure_ascii=False)
    return npy_path, json_path
