"""S13 W2 (plan r2 Sec4.2/4.3) -- shared library for the three ET fjord-district compositions.
Workspace-only code (builder_W2). Reads project files READ-ONLY; writes nothing outside this workspace.
All calibration numbers not already fixed by a ruling/line-cite are [PROPOSED] -- see each call site's docstring/comment.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
MOD = PROJECT / "v3_new_world" / "modeling"
SCRIPTS = MOD / "scripts"
RF = MOD / "intermediates" / "rf1"
WS = Path(__file__).parent

sys.path.insert(0, str(SCRIPTS))
import cearoi_metric_v1 as M          # noqa: E402  (project's own distance/metric constants, RADIUS_KM=10512.07 R53-3)
import cearoi_s12_sheet_geom_v3 as G3  # noqa: E402

SLUG = "ela_tarem"
# the brief's window == builder_P1's outD_b window == the ET_district_comb "context" in s13_windows_v1.json
WIN = dict(y0=6556, x0=2365, h=1297, w=1968)
FIELD_DIR = RF / "uplift_field_20261003_m1_ela_tarem"
PARTITION_DIR = RF / "partition_20260925_v17e_ela_tarem"
DISTRICT_NPZ = RF / "fjord_districts_20261002_v1" / "fjord_districts.npz"
OUTD_B = WS.parent / "builder_P1" / "outD_b"   # the real Stage D baseline (read-only prior workspace)
GLACIAL_V7 = SCRIPTS / "l3_glacial_v7.py"
GLACIAL_V7_SHA256 = "de8cd11c1315cb6d2907058aad660be202696ec4d518858eccc1f5cc0d521584"

EARTH_KM_PER_DEG = 111.195   # [PROPOSED] mean-Earth-radius (6371.0088 km) spherical approx, for the Norway/Earth side only
EARTH_RADIUS_KM = 6371.0088


def sha256_file(p: Path) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_array(a: np.ndarray) -> str:
    import hashlib
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


# ---------------------------------------------------------------------------------------------------------- geometry
class ETGeom:
    """Per-row anisotropic native metric for the ET window (affine sheet, gxy=gyx=0: no shear -- verified in
    builder_P1/rasterize_control_design.py and re-checked here). Row index below is WINDOW-LOCAL (0..h-1)."""

    def __init__(self, win=WIN):
        self.win = win
        self.g = G3.sheet_geom(SLUG)
        y0, h = win["y0"], win["h"]
        rows_global = np.arange(y0 - 2, y0 + h + 2, dtype=np.float64)
        gp = self.g.geom_grid(rows_global, np.array([win["x0"] + win["w"] / 2.0]))
        self._row0 = y0 - 2
        self.gyy_by_row = np.asarray(gp["gyy"], np.float64)[:, 0]   # km per row-cell, ~constant but tabulated
        self.gxx_by_row = np.asarray(gp["gxx"], np.float64)[:, 0]   # km per col-cell, varies slowly with row
        assert np.allclose(gp["gxy"], 0) and np.allclose(gp["gyx"], 0), "unexpected shear in ET window"

    def gyy(self, y_local):
        idx = np.clip(np.round(np.asarray(y_local) + self.win["y0"] - self._row0).astype(np.int64),
                       0, len(self.gyy_by_row) - 1)
        return self.gyy_by_row[idx]

    def gxx(self, y_local):
        idx = np.clip(np.round(np.asarray(y_local) + self.win["y0"] - self._row0).astype(np.int64),
                       0, len(self.gxx_by_row) - 1)
        return self.gxx_by_row[idx]

    def mean_steps(self):
        return float(self.gyy_by_row.mean()), float(self.gxx_by_row.mean())

    def latlon_local(self, y_local, x_local):
        gy = np.asarray(y_local, np.float64) + self.win["y0"]
        gx = np.asarray(x_local, np.float64) + self.win["x0"]
        return self.g.latlon(gy, gx)

    def local_to_global(self, y_local, x_local):
        return self.win["y0"] + np.asarray(y_local), self.win["x0"] + np.asarray(x_local)


def densify_polyline(pts_yx, geom: ETGeom, step_km=0.25):
    """pts_yx: list of (y_local, x_local) native-cell vertices (float). Returns dense y, x (float arrays),
    cumulative arc-length km, frac (0..1), total_km. Generalizes builder_P1's dense_centreline to any N >= 2 vertex
    polyline (same per-segment subdivision rule); local metric = geom.gyy/gxx at the segment's mean row."""
    ys_all, xs_all, cum_all = [], [], [0.0]
    total = 0.0
    pts = [(float(y), float(x)) for y, x in pts_yx]
    for (ya, xa), (yb, xb) in zip(pts[:-1], pts[1:]):
        dy_est = geom.gyy(np.array([0.5 * (ya + yb)]))[0]
        dx_est = geom.gxx(np.array([0.5 * (ya + yb)]))[0]
        seg_km_est = float(np.hypot((yb - ya) * dy_est, (xb - xa) * dx_est))
        n = max(int(seg_km_est / step_km), 4)
        ts = np.linspace(0.0, 1.0, n + 1)
        ys = ya + (yb - ya) * ts
        xs = xa + (xb - xa) * ts
        for i in range(len(ys)):
            if i == 0 and ys_all:
                continue
            ys_all.append(ys[i]); xs_all.append(xs[i])
            if len(ys_all) >= 2:
                y0_, x0_ = ys_all[-2], xs_all[-2]
                y1_, x1_ = ys_all[-1], xs_all[-1]
                dy_km = (y1_ - y0_) * geom.gyy(np.array([0.5 * (y0_ + y1_)]))[0]
                dx_km = (x1_ - x0_) * geom.gxx(np.array([0.5 * (y0_ + y1_)]))[0]
                seg = float(np.hypot(dy_km, dx_km))
                total += seg
                cum_all.append(total)
    y_s = np.array(ys_all); x_s = np.array(xs_all)
    cum = np.array(cum_all)
    frac = cum / max(total, 1e-9)
    return y_s, x_s, frac, total


def polyline_length_km_xy(xs_px, ys_px, row_scale_km_per_px, col_scale_km_per_px):
    """Arc length of a contourpy polyline given in (x=col, y=row) PIXEL coords (window-local, float), using
    CONSTANT per-axis physical scale (the window mean -- adequate at this window's size; see measure_coast.py)."""
    dx = np.diff(xs_px) * col_scale_km_per_px
    dy = np.diff(ys_px) * row_scale_km_per_px
    return float(np.sum(np.hypot(dx, dy)))


def hillshade(z, step_km, az_deg=315.0, alt_deg=45.0):
    gy, gx = np.gradient(z.astype(np.float64), step_km * 1000.0)
    a_ = np.radians(az_deg); h_ = np.radians(alt_deg)
    v = (np.sin(h_) + np.cos(h_) * (gx * np.cos(a_) - gy * np.sin(a_))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return np.clip(v, 0, 1)


# ------------------------------------------------------------------------------------------------ context data load
def load_context():
    """Loads everything needed from rf1 (read-only) for the ET window; returns a dict of window-sliced arrays +
    the ETGeom helper. Nothing here is written back anywhere."""
    y0, x0, h, w = WIN["y0"], WIN["x0"], WIN["h"], WIN["w"]
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    F = np.load(FIELD_DIR / f"{SLUG}_uplift_field.npz")
    part = np.load(PARTITION_DIR / f"{SLUG}_partition.npz")
    distmask = np.load(DISTRICT_NPZ)[SLUG]
    cls = np.asarray(part["cls"][sw])
    district = np.asarray(distmask[sw]).astype(bool)
    land_win = cls != 0           # land anywhere in the window (true physical coast test)
    land_district = land_win & district
    geom = ETGeom()
    return dict(cls=cls, district=district, land_win=land_win, land_district=land_district,
                z_start=np.asarray(F["z_start"][sw], np.float32),
                protect=np.asarray(F["protect"][sw]), family=np.asarray(F["family"][sw]),
                upl_type=np.asarray(F["upl_type"][sw]), geom=geom, win=WIN)


# -------------------------------------------------------------------------------------------- timed subprocess runs
def _sample_tree_working_set(root_pid):
    """Peak working-set of a process tree via `wmic` (no psutil/resource on this Windows host -- the SAME method
    already established and proven by builder_G6/G7/P1/V42's run_cmd.py; reimplemented here as an importable
    function so many short glacial-v7 runs can be looped without a new process per sample call's own overhead
    dominating a ~5 s run)."""
    try:
        out = subprocess.check_output(
            ["wmic", "process", "get", "ProcessId,ParentProcessId,WorkingSetSize", "/FORMAT:CSV"],
            stderr=subprocess.DEVNULL, text=True, timeout=30)
    except Exception:
        return None
    rows = []
    for line in out.splitlines():
        line = line.strip()
        if not line or line.startswith("Node") or "ParentProcessId" in line:
            continue
        parts = line.split(",")
        if len(parts) < 4:
            continue
        try:
            _, parent, pid_, ws = parts[-4], parts[-3], parts[-2], parts[-1]
            rows.append((int(pid_), int(parent), int(ws)))
        except Exception:
            continue
    by_parent = {}
    ws_by_pid = {}
    for pid_, parent, ws in rows:
        by_parent.setdefault(parent, []).append(pid_)
        ws_by_pid[pid_] = ws
    seen = set()
    frontier = [root_pid]
    while frontier:
        nxt = []
        for p in frontier:
            if p in seen:
                continue
            seen.add(p)
            nxt.extend(by_parent.get(p, []))
        frontier = nxt
    return sum(ws_by_pid.get(p, 0) for p in seen), len(seen)


def run_timed(cmd, log_path, poll_s=0.3):
    """Runs cmd (argv list), cwd=SCRIPTS (so bare sibling imports resolve exactly as the installed producers
    expect), CEAROI_PROJECT/PYTHONPATH set. Polls process-tree working set via wmic every poll_s. Returns
    dict(elapsed_seconds, peak_ws_gb, return_code, n_samples)."""
    env = dict(os.environ)
    env["CEAROI_PROJECT"] = str(PROJECT)
    env["PYTHONPATH"] = str(SCRIPTS) + (";" + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    log_fh = open(log_path, "w", encoding="utf-8")
    log_fh.write("CMD: " + " ".join(str(c) for c in cmd) + "\ncwd: " + str(SCRIPTS) + "\n")
    log_fh.flush()
    t0 = time.time()
    proc = subprocess.Popen([str(c) for c in cmd], cwd=str(SCRIPTS), stdout=log_fh, stderr=subprocess.STDOUT, env=env)
    peak_bytes, n_samples = 0, 0
    while True:
        rc = proc.poll()
        res = _sample_tree_working_set(proc.pid)
        if res is not None:
            total, _n = res
            peak_bytes = max(peak_bytes, total)
            n_samples += 1
        if rc is not None:
            break
        time.sleep(poll_s)
    t1 = time.time()
    log_fh.close()
    return dict(elapsed_seconds=round(t1 - t0, 3), peak_ws_gb=round(peak_bytes / 1e9, 4),
                return_code=proc.returncode, n_samples=n_samples, pid=proc.pid)


def seed_from_id(*parts) -> int:
    """[PROPOSED] deterministic per-object seed: low 8 bytes of sha256("|".join(parts)) as an int, for np.random.
    Fixed world-coordinate / fixed-normalization-domain spatial noise per plan Sec4.2 ('a seed hash alone is not
    enough: local centring or scaling changes overlapping samples') -- every noise call below samples in this
    window's own fixed native-cell frame, never re-centred per feature."""
    import hashlib
    h = hashlib.sha256("|".join(str(p) for p in parts).encode("utf-8")).digest()
    return int.from_bytes(h[:8], "big")
