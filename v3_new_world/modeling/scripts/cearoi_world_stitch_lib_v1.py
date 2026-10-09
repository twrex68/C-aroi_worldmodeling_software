"""cearoi_world_stitch_lib_v1.py -- the shared library of the Stage I BASE STITCH producers (Agent N, 2026-10-01;
PROPOSED for installation in v3_new_world/modeling/scripts/). Used by c1_stitch_manifest_v1, c1_world_stitch_v2,
c1_world_master_v1, c1_world_raster_2km_v1, c1_connectivity_ledger_v2, c1_stitch_rechecks_v2, plates_stitch_v2.

  GRIDS      the three world grids (WORLD_STITCH_INSTRUCTIONS §1, §3; stitch_plan_v1): physics65 (481 x 1024, the R21 /
             physics frame), map32k (15,360 x 32,768, R51-5 / R114-2), master (43,766 x 93,368, R51-5's detailed master,
             independent x / y steps). North-up, pixel-as-area, centres at half-pixel offsets, row 0 at +84.375,
             column 0 at 0 E, longitude wraps with no duplicate column, the +-84.375 rows are BOUNDARIES (not poles).
  TILES      2,048-px cores, half-open global integer bounds, the stitch_plan_v1 schedules (46 x 22 = 1,012 master,
             16 x 8 = 128 map32k), int64 indices.
  SOURCES    read only through the frozen stitch_input_manifest.json (paths + sha256 verified before use).
  SAMPLER    sample_block(): the canonical land/water sampler (resampling_contract.json): every target pixel centre
             is inverse-mapped into each source (cearoi_s12_sheet_geom_v3); the source's class indicators and heights
             are low-passed IN THE SOURCE FRAME by a Gaussian matched to the target footprint (variance of the
             footprint box, sigma = s / sqrt(12) per native axis; none where the native cell is the coarser one -- an
             enlargement), then bilinear-sampled (bounded: no overshoot). The footprint is CONSTANT per affine source
             (an equirectangular target maps affinely into an affine sheet) and fixed per global 256 x 256 target block
             for the azimuthal sheet, so a pixel's value never depends on the execution tile (tile independence).
             Fractions: f_dry, f_lake (lakes + channels: freshwater), f_ocean (ocean + fjord + any uncovered water),
             closure exact; heights aggregated within the DRY domain only (never averaged with water); summit / floor
             = max / min of native dry cells in the footprint box (the nearest cell under enlargement).
  TILE IO    write_tile(): new attempt path -> flush + fsync -> read back -> canonical decoded-data hash compared ->
             same-volume atomic rename -> ledger line (fsync). Resume only when the dependency digest, the file sha256
             and the decoded hash all match; corrupt / interrupted attempts preserved, never adopted.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import sys
import time
import uuid
from pathlib import Path

import numpy as np
from scipy import ndimage

_HERE = Path(__file__).resolve().parent
_PARENTS = Path(__file__).resolve().parents
_CAND = _PARENTS[3] if len(_PARENTS) > 3 else _HERE
PROJECT = Path(os.environ["CEAROI_PROJECT"]) if os.environ.get("CEAROI_PROJECT") else (
    _CAND if (_CAND / "v3_new_world").exists() else Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding"))
SCRIPTS = PROJECT / "v3_new_world/modeling/scripts"
for _p in (str(_HERE), str(SCRIPTS)):
    if _p not in sys.path:
        sys.path.insert(0 if _p == str(_HERE) else 1, _p)
import cearoi_metric_v1 as M  # noqa: E402
import cearoi_s12_sheet_geom_v3 as G3  # noqa: E402

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PUB_ROOT = PROJECT / "Review/overlays and ai output"
PLAN = PROJECT / "ChatGPT/world_stitch_instructions_20260925/stitch_plan_v1"
LIB_VERSION = "cearoi_world_stitch_lib_v1"
LAT_MAX = M.WORLD_LAT_MAX

# ------------------------------------------------------------------------------------------------------------- grids
GRIDS = {
    "physics65": dict(H=481, W=1024),
    "map32k": dict(H=15360, W=32768),
    "master": dict(H=43766, W=93368),
}
for _k, _g in GRIDS.items():
    _g["dlat"] = 2 * LAT_MAX / _g["H"]
    _g["dlon"] = 360.0 / _g["W"]
TILE = 2048
OWNER_NONE_COVERED = 254       # sea drawn by at least one source frame, no land
OWNER_NONE = 255               # no source frame: ocean by the world default (R5-4: no world-only land remains)
WATER_NONE, WATER_OCEAN, WATER_FJORD, WATER_LAKE, WATER_CHANNEL = 0, 1, 2, 3, 4
LAKE_UID_MULT = 10000          # lake_uid = (owner code + 1) * 10000 + lake_id  (0 = none)
VALID_COVERED, VALID_ZDRY, VALID_WATER, VALID_MULTIFRAME, VALID_BOUNDARY_ROW = 1, 2, 4, 8, 16
COAST_MIXED, COAST_LAND_EDGE, COAST_SEA_EDGE = 1, 2, 4
MASTER_FIELDS = (("f_dry", "float32"), ("f_lake", "float32"), ("f_ocean", "float32"), ("z_dry", "float32"),
                 ("zmax", "float32"), ("zmin", "float32"), ("water_level", "float32"), ("owner", "uint8"),
                 ("water_class", "uint8"), ("lake_uid", "int32"), ("valid", "uint8"), ("coast", "uint8"))


def grid_centres(name, r0, r1, c0, c1):
    g = GRIDS[name]
    rows = np.arange(r0, r1, dtype=np.int64)
    cols = np.arange(c0, c1, dtype=np.int64) % g["W"]
    lat = LAT_MAX - (rows + 0.5) * g["dlat"]
    lon = (cols + 0.5) * g["dlon"]
    return rows, cols, lat, lon


def row_area_km2(name, rows):
    """Exact spherical area of a pixel in each row: R^2 dlon (sin(lat_n) - sin(lat_s))."""
    g = GRIDS[name]
    rows = np.asarray(rows, np.int64)
    ln = np.radians(LAT_MAX - rows * g["dlat"])
    ls = np.radians(LAT_MAX - (rows + 1) * g["dlat"])
    return M.RADIUS_KM ** 2 * np.radians(g["dlon"]) * (np.sin(ln) - np.sin(ls))


def tiles(name):
    """The canonical core schedule: list of dict(tile_id, tx, ty, x0, x1, y0, y1) (half-open, clipped edges)."""
    g = GRIDS[name]
    pref = "detailed_master" if name == "master" else ("32k" if name == "map32k" else name)
    out = []
    for ty, y0 in enumerate(range(0, g["H"], TILE)):
        for tx, x0 in enumerate(range(0, g["W"], TILE)):
            out.append(dict(tile_id=f"{pref}_y{ty:03d}_x{tx:03d}", tx=tx, ty=ty, x0=x0, x1=min(g["W"], x0 + TILE),
                            y0=y0, y1=min(g["H"], y0 + TILE)))
    return out


def plan_schedule_check():
    """The schedules must equal stitch_plan_v1's CSVs (tile ids and bounds)."""
    res = {}
    for name, fn in (("master", "tiles_detailed_master.csv"), ("map32k", "tiles_32k.csv")):
        p = PLAN / fn
        if not p.exists():
            res[name] = dict(ok=None, note=f"{p} absent")
            continue
        with open(p, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        mine = tiles(name)
        ok = len(rows) == len(mine) and all(
            r["tile_id"] == m["tile_id"] and int(r["x0"]) == m["x0"] and int(r["x1"]) == m["x1"] and int(r["y0"]) == m["y0"]
            and int(r["y1"]) == m["y1"] for r, m in zip(rows, mine))
        res[name] = dict(ok=bool(ok), tiles=len(mine), csv_sha256=sha256(p))
    return res


# --------------------------------------------------------------------------------------------------------- hashing
def sha256(p, chunk=1 << 22):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(chunk), b""):
            h.update(c)
    return h.hexdigest()


def sha256_json(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")).hexdigest()


def decoded_hash(arrays, order=None):
    """Canonical hash of decoded arrays: name, dtype, shape and C-order bytes, in a fixed field order."""
    h = hashlib.sha256()
    for k in (order or sorted(arrays)):
        a = np.ascontiguousarray(arrays[k])
        h.update(k.encode()); h.update(str(a.dtype).encode()); h.update(str(a.shape).encode()); h.update(a.tobytes())
    return h.hexdigest()


def code_digest(files):
    return {Path(f).name: sha256(f) for f in files}


# --------------------------------------------------------------------------------------------------------- sources
class Source:
    """One manifest source: heights (memory-mapped), partition (loaded), geometry (v3), lake levels."""

    def __init__(self, entry, verify=True):
        self.e = entry
        self.slug = entry["slug"]
        self.code = int(entry["owner_code"])
        self.heights_path = Path(entry["heights"]["path"])
        self.partition_path = Path(entry["partition"]["path"])
        if verify:
            for k, p in (("heights", self.heights_path), ("partition", self.partition_path)):
                if sha256(p) != entry[k]["sha256"]:
                    raise SystemExit(f"REFUSED: {self.slug} {k} hash differs from the manifest ({p})")
        self.z = np.load(self.heights_path, mmap_mode="r")
        P = np.load(self.partition_path)
        self.cls = P["cls"]
        self.land = P["land_final"].astype(bool)
        self.lake_id = P["lake_id"]
        self.foreign = P["foreign"].astype(bool) if "foreign" in P.files else None
        self.geo = G3.sheet_geom(self.slug)
        H, W = self.geo.frame_shape
        if self.z.shape != (H, W) or self.cls.shape != (H, W):
            raise SystemExit(f"REFUSED: {self.slug}: heights {self.z.shape} / partition {self.cls.shape} != frame {(H, W)}")
        self.levels = {int(k): float(v) for k, v in entry.get("lake_levels_m", {}).items()}
        self._sigma = {}

    def vote(self):
        """Cells that vote (inside the frame and not another sheet's land -- the Farhold 'foreign' mask)."""
        return ~self.foreign if self.foreign is not None else None


_SRC_CACHE = {}


def load_sources(manifest, slugs=None, verify=True):
    out = []
    for e in manifest["sources"]:
        if slugs is not None and e["slug"] not in slugs:
            continue
        key = (e["slug"], e["heights"]["sha256"], e["partition"]["sha256"])
        if key not in _SRC_CACHE:
            _SRC_CACHE[key] = Source(e, verify=verify)
        out.append(_SRC_CACHE[key])
    return out


def lake_levels(z, cls, lake_id):
    """Per lake id: the median surface height of its cells and the spread (R12: one level)."""
    out = {}
    ids = np.unique(lake_id[lake_id > 0])
    for k in ids:
        v = np.asarray(z[lake_id == k], np.float64)
        out[int(k)] = dict(level_m=float(np.median(v)), spread_m=float(v.max() - v.min()), cells=int(v.size))
    return out


# --------------------------------------------------------------------------------------------------------- sampler
def footprint_sigma(src, grid, lat, lon):
    """Per-native-axis box sizes (sy, sx) and Gaussian sigmas of one target pixel's footprint in the source frame."""
    g = GRIDS[grid]
    vr, vc = src.geo.footprint_px(lat, lon, g["dlat"], g["dlon"])
    det = abs(vr[0] * vc[1] - vr[1] * vc[0])
    ry = abs(vr[0]) + abs(vc[0])
    rx = abs(vr[1]) + abs(vc[1])
    sy = math.sqrt(det * ry / max(rx, 1e-12))
    sx = math.sqrt(det * rx / max(ry, 1e-12))
    sig = (sy / math.sqrt(12.0) if sy > 1.0 else 0.0, sx / math.sqrt(12.0) if sx > 1.0 else 0.0)
    return sy, sx, sig


def source_sigma(src, grid, group_key=None, lat=None, lon=None):
    """Affine sources: ONE footprint for the whole grid (exactly constant); azeq: per global 256 x 256 target block."""
    if src.geo.kind == "affine":
        key = (grid, "affine")
        if key not in src._sigma:
            H, W = src.geo.frame_shape
            la, lo = src.geo.latlon(np.array([(H - 1) / 2.0]), np.array([(W - 1) / 2.0]))
            src._sigma[key] = footprint_sigma(src, grid, float(la[0]), float(lo[0]))
        return src._sigma[key]
    key = (grid, group_key)
    if key not in src._sigma:
        src._sigma[key] = footprint_sigma(src, grid, lat, lon)
    return src._sigma[key]


def _sample_source(src, grid, rows, cols, lat_r, lon_c, sel_rows=None):
    """Sample ONE source on the block rows x cols (global indices). Returns dict of per-pixel arrays (None if no overlap)."""
    h, w = rows.size, cols.size
    LAT = np.repeat(lat_r[:, None], w, 1)
    LON = np.repeat(lon_c[None, :], h, 0)
    yy, xx = src.geo.inverse(LAT, LON)
    ins = src.geo.inside(yy, xx, 0.5)
    if not ins.any():
        return None
    H, W = src.geo.frame_shape
    out = {k: np.zeros((h, w), np.float32) for k in ("w1", "dry", "lake", "chan", "ocean", "fjord", "zdry", "zchan")}
    out["zmax"] = np.full((h, w), -np.inf, np.float32)
    out["zmin"] = np.full((h, w), np.inf, np.float32)
    out["lake_id"] = np.zeros((h, w), np.int32)
    out["inside"] = ins
    # groups with one footprint each: the whole block for affine sources; global 256 x 256 target blocks for azeq
    if src.geo.kind == "affine":
        groups = [(slice(0, h), slice(0, w), None)]
    else:
        groups = []
        gr = rows // 256
        gc = cols // 256
        for a in np.unique(gr):
            ri = np.nonzero(gr == a)[0]
            for b in np.unique(gc):
                ci = np.nonzero(gc == b)[0]
                groups.append((slice(ri[0], ri[-1] + 1), slice(ci[0], ci[-1] + 1), (int(a), int(b))))
    vote = src.vote()
    for rs, cs, gk in groups:
        insg = ins[rs, cs]
        if not insg.any():
            continue
        if gk is None:
            sy, sx, sig = source_sigma(src, grid)
        else:
            gl = GRIDS[grid]
            la_c = LAT_MAX - (gk[0] * 256 + 128 + 0.5) * gl["dlat"]
            lo_c = ((gk[1] * 256 + 128 + 0.5) * gl["dlon"]) % 360.0
            sy, sx, sig = source_sigma(src, grid, gk, la_c, lo_c)
        ky = max(1, int(math.ceil(sy))) | 1
        kx = max(1, int(math.ceil(sx))) | 1
        rad = max(int(4.0 * max(sig) + 0.5), 0)
        pad = rad + max(ky, kx) // 2 + 3
        yg, xg = yy[rs, cs], xx[rs, cs]
        y0 = max(0, int(math.floor(yg[insg].min())) - pad)
        y1 = min(H, int(math.ceil(yg[insg].max())) + pad + 1)
        x0 = max(0, int(math.floor(xg[insg].min())) - pad)
        x1 = min(W, int(math.ceil(xg[insg].max())) + pad + 1)
        cls = src.cls[y0:y1, x0:x1]
        land = src.land[y0:y1, x0:x1]
        vt = vote[y0:y1, x0:x1] if vote is not None else np.ones(cls.shape, bool)
        z = np.asarray(src.z[y0:y1, x0:x1], np.float32)
        one = vt.astype(np.float32)
        dry = (land & vt & (cls >= 4)).astype(np.float32)
        lake = (vt & (cls == 2)).astype(np.float32)
        chan = (vt & (cls == 3)).astype(np.float32)
        ocean = (vt & ~land & (cls == 0)).astype(np.float32)
        fjord = (vt & ~land & (cls == 1)).astype(np.float32)
        if sig[0] > 0 or sig[1] > 0:
            gf = lambda a: ndimage.gaussian_filter(a, sig, mode="constant", cval=0.0, truncate=4.0)
        else:
            gf = lambda a: a
        F = dict(w1=gf(one), dry=gf(dry), lake=gf(lake), chan=gf(chan), ocean=gf(ocean), fjord=gf(fjord),
                 zdry=gf(z * dry), zchan=gf(z * chan))
        cy = (yg - y0).ravel()
        cx = (xg - x0).ravel()
        smp = lambda a: ndimage.map_coordinates(a, [cy, cx], order=1, mode="nearest").reshape(yg.shape)
        for k, a in F.items():
            v = smp(a)
            out[k][rs, cs] = np.where(insg, v, 0.0)
        # summit / floor over dry cells in the footprint box; lake id over the box (at least the bilinear 2 x 2)
        zl = np.where(dry > 0, z, -np.inf).astype(np.float32)
        zh = np.where(dry > 0, z, np.inf).astype(np.float32)
        if ky > 1 or kx > 1:
            zl = ndimage.maximum_filter(zl, size=(ky, kx), mode="constant", cval=-np.inf)
            zh = ndimage.minimum_filter(zh, size=(ky, kx), mode="constant", cval=np.inf)
        lid = np.where(vt, src.lake_id[y0:y1, x0:x1], 0).astype(np.int32)
        lid = ndimage.maximum_filter(lid, size=(max(ky, 3), max(kx, 3)), mode="constant", cval=0)
        iy = np.clip(np.rint(cy).astype(np.int64), 0, zl.shape[0] - 1)
        ix = np.clip(np.rint(cx).astype(np.int64), 0, zl.shape[1] - 1)
        out["zmax"][rs, cs] = np.where(insg, zl[iy, ix].reshape(yg.shape), -np.inf)
        out["zmin"][rs, cs] = np.where(insg, zh[iy, ix].reshape(yg.shape), np.inf)
        out["lake_id"][rs, cs] = np.where(insg, lid[iy, ix].reshape(yg.shape), 0)
    return out


def sample_block(grid, r0, r1, c0, c1, sources, halo=1):
    """The canonical sampler on global rows [r0, r1) x cols [c0, c1) (cols may exceed W: they wrap). Computes a
    `halo`-pixel ring for the coast adjacency (rows clipped at the +-84.375 boundaries, columns wrapped) and returns the
    CORE fields (MASTER_FIELDS) plus diagnostics."""
    g = GRIDS[grid]
    R0, R1 = max(0, r0 - halo), min(g["H"], r1 + halo)
    C0, C1 = c0 - halo, c1 + halo
    rows, cols, lat_r, lon_c = grid_centres(grid, R0, R1, C0, C1)
    h, w = rows.size, cols.size
    n = len(sources)
    f_dry = np.zeros((h, w), np.float64)
    f_lake = np.zeros((h, w), np.float64)
    f_fjord = np.zeros((h, w), np.float64)
    zsum = np.zeros((h, w), np.float64)
    zmax = np.full((h, w), -np.inf, np.float32)
    zmin = np.full((h, w), np.inf, np.float32)
    best_land = np.zeros((h, w), np.float64)
    owner = np.full((h, w), OWNER_NONE, np.uint8)
    best_lake = np.zeros((h, w), np.float64)
    lake_uid = np.zeros((h, w), np.int32)
    chan_lvl_num = np.zeros((h, w), np.float64)
    chan_w = np.zeros((h, w), np.float64)
    frames = np.zeros((h, w), np.uint8)
    land_srcs = np.zeros((h, w), np.uint8)
    timing = {}
    for src in sources:
        t0 = time.time()
        o = _sample_source(src, grid, rows, cols, lat_r, lon_c)
        timing[src.slug] = round(time.time() - t0, 3)
        if o is None:
            continue
        w1 = o["w1"].astype(np.float64)
        ok = w1 > 1e-6
        inv = np.where(ok, 1.0 / np.where(ok, w1, 1.0), 0.0)
        fd = o["dry"] * inv
        fl = (o["lake"] + o["chan"]) * inv
        ff = o["fjord"] * inv
        frames += (ok & o["inside"]).astype(np.uint8)
        land_s = fd + fl
        land_srcs += (land_s > 1e-9).astype(np.uint8)
        f_dry += fd
        f_lake += fl
        f_fjord += ff
        zsum += np.where(o["dry"] > 1e-9, o["zdry"] / np.where(o["dry"] > 1e-9, o["dry"], 1.0), 0.0) * fd
        zmax = np.maximum(zmax, o["zmax"])
        zmin = np.minimum(zmin, o["zmin"])
        better = land_s > best_land
        owner = np.where(better, np.uint8(src.code), owner)
        best_land = np.maximum(best_land, land_s)
        fl_only = o["lake"] * inv
        bl = (fl_only > best_lake) & (o["lake_id"] > 0)
        lake_uid = np.where(bl, (src.code + 1) * LAKE_UID_MULT + o["lake_id"], lake_uid)
        best_lake = np.where(bl, fl_only, best_lake)
        cw = o["chan"] * inv
        chan_lvl_num += np.where(o["chan"] > 1e-9, o["zchan"] / np.where(o["chan"] > 1e-9, o["chan"], 1.0), 0.0) * cw
        chan_w += cw
    covered = frames > 0
    owner = np.where((owner == OWNER_NONE) & covered, np.uint8(OWNER_NONE_COVERED), owner)
    land_tot = f_dry + f_lake
    over = land_tot > 1.0
    scale = np.where(over, 1.0 / np.where(over, land_tot, 1.0), 1.0)
    f_dry_c = f_dry * scale
    f_lake_c = f_lake * scale
    # fractions below 1e-9 are numerical dust of the filters: zeroed, so 'z_dry valid' == 'stored f_dry > 0' exactly
    f_dry_c = np.where(f_dry_c > 1e-9, f_dry_c, 0.0)
    f_lake_c = np.where(f_lake_c > 1e-9, f_lake_c, 0.0)
    f_ocean = np.clip(1.0 - f_dry_c - f_lake_c, 0.0, 1.0)
    f_fjord_c = np.minimum(f_fjord, f_ocean)
    z_dry = np.where(f_dry_c > 0, zsum / np.where(f_dry > 1e-9, f_dry, 1.0), np.nan).astype(np.float32)
    zmax = np.where(np.isfinite(zmax), zmax, np.nan).astype(np.float32)
    zmin = np.where(np.isfinite(zmin), zmin, np.nan).astype(np.float32)
    # water identity: the dominant water class by fraction; its level
    lake_only = np.where(lake_uid > 0, best_lake, 0.0)
    chan_frac = chan_w
    open_ocean = f_ocean - f_fjord_c
    cand = np.stack([np.zeros_like(f_ocean), open_ocean, f_fjord_c, lake_only, chan_frac], 0)
    wclass = np.argmax(cand, 0).astype(np.uint8)
    water = (f_ocean + f_lake_c) > 1e-9
    wclass = np.where(water, wclass, WATER_NONE).astype(np.uint8)
    wlevel = np.full((h, w), np.nan, np.float64)
    wlevel = np.where((wclass == WATER_OCEAN) | (wclass == WATER_FJORD), 0.0, wlevel)
    if (wclass == WATER_LAKE).any():
        lv = np.zeros((h, w), np.float64)
        for uid in np.unique(lake_uid[wclass == WATER_LAKE]):
            code, lid = divmod(int(uid), LAKE_UID_MULT)
            src = next(s for s in sources if s.code == code - 1)
            lv[lake_uid == uid] = src.levels.get(lid, np.nan)
        wlevel = np.where(wclass == WATER_LAKE, lv, wlevel)
    wlevel = np.where(wclass == WATER_CHANNEL, chan_lvl_num / np.maximum(chan_w, 1e-12), wlevel)
    lake_uid = np.where(wclass == WATER_LAKE, lake_uid, np.where(f_lake_c > 1e-9, lake_uid, 0)).astype(np.int32)
    valid = (covered * VALID_COVERED + (f_dry_c > 1e-9) * VALID_ZDRY + water * VALID_WATER
             + (frames >= 2) * VALID_MULTIFRAME).astype(np.uint8)
    brow = (rows == 0) | (rows == g["H"] - 1)
    valid[brow, :] |= VALID_BOUNDARY_ROW
    # coast flags (4-neighbour, inside the computed block; the halo ring supplies the core's neighbours)
    landdom = (f_dry_c + f_lake_c) >= 0.5
    mixed = (f_ocean > 1e-6) & ((f_dry_c + f_lake_c) > 1e-6)
    sea_dom = ~landdom
    nb_sea = np.zeros_like(landdom)
    nb_land = np.zeros_like(landdom)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sh_s = np.zeros_like(landdom)
        sh_l = np.zeros_like(landdom)
        ys = slice(max(0, dy), h + min(0, dy)); yd = slice(max(0, -dy), h + min(0, -dy))
        xs = slice(max(0, dx), w + min(0, dx)); xd = slice(max(0, -dx), w + min(0, -dx))
        sh_s[yd, xd] = sea_dom[ys, xs]
        sh_l[yd, xd] = landdom[ys, xs]
        nb_sea |= sh_s
        nb_land |= sh_l
    coast = (mixed * COAST_MIXED + (landdom & nb_sea) * COAST_LAND_EDGE + (sea_dom & nb_land) * COAST_SEA_EDGE).astype(np.uint8)
    # crop the core
    ry0 = r0 - R0
    ry1 = ry0 + (r1 - r0)
    cx0 = halo
    cx1 = halo + (c1 - c0)
    core = (slice(ry0, ry1), slice(cx0, cx1))
    fields = dict(f_dry=f_dry_c[core].astype(np.float32), f_lake=f_lake_c[core].astype(np.float32),
                  f_ocean=f_ocean[core].astype(np.float32), z_dry=z_dry[core], zmax=zmax[core], zmin=zmin[core],
                  water_level=wlevel[core].astype(np.float32), owner=owner[core], water_class=wclass[core],
                  lake_uid=lake_uid[core], valid=valid[core], coast=coast[core])
    # closure in float32 as stored: make f_ocean the exact complement of the stored float32 fractions
    fields["f_ocean"] = np.clip(np.float32(1.0) - fields["f_dry"] - fields["f_lake"], 0.0, 1.0).astype(np.float32)
    diag = dict(timing=timing, land_from_2plus_sources_px=int((land_srcs[core] >= 2).sum()),
                land_overflow_px=int((land_tot[core] > 1.0 + 1e-6).sum()))   # beyond float rounding (the bilinear ratio
    # F(dry)/F(1) etc. can exceed 1 by ~1e-7; the scaling above still applies there, the count ignores it)
    return fields, diag


# ------------------------------------------------------------------------------------------------------------ tile IO
def ledger_append(path, rec):
    rec = dict(rec, logged=time.strftime("%Y-%m-%dT%H:%M:%S"))
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, sort_keys=True, default=str) + "\n")
        f.flush()
        os.fsync(f.fileno())


def ledger_read(path):
    last = {}
    if Path(path).exists():
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    r = json.loads(line)
                    if r.get("status") == "committed":
                        last[r["tile_id"]] = r
                    elif r.get("status") in ("refused", "superseded") and r.get("tile_id") in last:
                        last.pop(r["tile_id"], None)
    return last


def write_tile(work, tile_id, fields, meta, field_order):
    """Atomic commit: attempt path -> fsync -> read back -> decoded hash -> rename. Returns the ledger record."""
    att_dir = Path(work) / "attempts"
    com_dir = Path(work) / "tiles"
    att_dir.mkdir(parents=True, exist_ok=True)
    com_dir.mkdir(parents=True, exist_ok=True)
    attempt = f"{tile_id}__{uuid.uuid4().hex[:12]}"
    ap = att_dir / f"{attempt}.npz.part"
    dh = decoded_hash(fields, field_order)
    with open(ap, "wb") as f:
        np.savez_compressed(f, _meta=np.array(json.dumps(meta, sort_keys=True, default=str)), **fields)
        f.flush()
        os.fsync(f.fileno())
    if os.environ.get("CEAROI_STITCH_TEST_KILL_AFTER_ATTEMPT") == tile_id:   # the interrupt-and-resume proof ONLY
        os._exit(9)                                                          # (a hard kill between write and commit)
    with np.load(ap) as z:
        back = {k: z[k] for k in field_order}
    dh2 = decoded_hash(back, field_order)
    if dh2 != dh:
        bad = att_dir / f"{attempt}.npz.readback_mismatch"
        os.replace(ap, bad)
        raise RuntimeError(f"{tile_id}: read-back decoded hash mismatch (preserved as {bad.name})")
    fsha = sha256(ap)
    final = com_dir / f"{tile_id}.npz"
    if final.exists():
        old = com_dir.parent / "superseded"
        old.mkdir(exist_ok=True)
        os.replace(final, old / f"{tile_id}__{time.strftime('%Y%m%dT%H%M%S')}.npz")
    os.replace(ap, final)
    return dict(tile_id=tile_id, status="committed", attempt=attempt, file=str(final.relative_to(work)),
                file_sha256=fsha, decoded_sha256=dh, bytes=final.stat().st_size)


def verify_committed(work, rec, field_order, deep=True):
    """A committed tile is reusable only when its file exists, its sha256 and its decoded hash match the ledger."""
    p = Path(work) / rec["file"]
    if not p.exists():
        return False, "missing"
    if sha256(p) != rec["file_sha256"]:
        return False, "file sha256 mismatch"
    if deep:
        with np.load(p) as z:
            if decoded_hash({k: z[k] for k in field_order}, field_order) != rec["decoded_sha256"]:
                return False, "decoded hash mismatch"
    return True, "ok"


def read_tile(path, fields=None):
    with np.load(path) as z:
        keys = fields or [k for k in z.files if k != "_meta"]
        return {k: z[k] for k in keys}, json.loads(str(z["_meta"]))


def dependency_digest(tile, grid, sources_entries, code, policy):
    return sha256_json(dict(tile=[tile["tile_id"], tile["x0"], tile["x1"], tile["y0"], tile["y1"]], grid=grid,
                            sources=sorted([[e["slug"], e["heights"]["sha256"], e["partition"]["sha256"],
                                             e["transform"]["sha256"]] for e in sources_entries]),
                            code=code, policy=policy))


def tile_sources(manifest, grid, t, margin_px=2.0, n=33):
    """Which sources can contribute to a target tile: its boundary + interior sampled on n x n points (plus a margin
    ring) inverse-mapped; a source counts when any sample lands within its frame + margin (native px)."""
    g = GRIDS[grid]
    ys = np.linspace(t["y0"] - 1, t["y1"], n)
    xs = np.linspace(t["x0"] - 1, t["x1"], n)
    Y, X = np.meshgrid(ys, xs, indexing="ij")
    lat = LAT_MAX - (Y + 0.5) * g["dlat"]
    lon = ((X + 0.5) * g["dlon"]) % 360.0
    lat = np.clip(lat, -LAT_MAX, LAT_MAX)
    out = []
    for e in manifest["sources"]:
        geo = G3.sheet_geom(e["slug"])
        yy, xx = geo.inverse(lat, lon)
        # the sample spacing in native px bounds what the sparse grid can miss: widen the margin by it
        Hn, Wn = geo.frame_shape
        # (p90, not the max: the column that crosses 0/360 jumps by a whole world width in a far sheet's frame)
        sp = 1.5 * max(float(np.percentile(np.abs(np.diff(yy, axis=0)), 90)), float(np.percentile(np.abs(np.diff(xx, axis=1)), 90)),
                       float(np.percentile(np.abs(np.diff(yy, axis=1)), 90)), float(np.percentile(np.abs(np.diff(xx, axis=0)), 90)))
        m = margin_px + sp
        if ((yy >= -m) & (yy <= Hn - 1 + m) & (xx >= -m) & (xx <= Wn - 1 + m)).any():
            out.append(e["slug"])
    return out
