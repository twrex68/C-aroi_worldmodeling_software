"""Cëaroi shared geometry/metric library, v1 (S6 plan Phase A.3; heals audit F08 / handoff 4.8).

One versioned implementation of planet-true distances, scales and areas, replacing the
scattered `km_px = 183.42 / native_px_per_deg` isotropic-raster convention whose errors the
S5 audit measured (a rotated/equirectangular sheet has latitude-dependent east-west scale:
at 80° one degree east-west is ~17% of one north-south; the polar fill's sqrt(km_lat*km_lon)
cannot correct directional distances).

Constants: radius 10,512.07 km, circumference 66,049.3 km, world frame +/-84.375
over 360 degrees.

RADIUS CORRECTED 2026-09-22 (R53-3, debt D3). This module carried
RADIUS_KM = 10509.0, taken from `CEAROI_V3_CONSTANTS.md`'s "6,530 mi". But the
radius of record is 1.650 R_earth = 10,512.07 km, which is 6,531.9 mi -- the
constants document rounded 6,531.9 DOWN to 6,530 and this module inherited it.
Every distance derived here was therefore 0.029% short.

The corrected value is confirmed twice, independently:
  * canon's own derived geometry -- circumference 41,041 mi, surface area
    536.2 M sq mi, 1 deg latitude 114.003 mi, all reproducing at 10,512.07;
  * the planet calculator's horizon distance -- sqrt(2*R*h) at h = 1.83 m gives
    6.2028 km against its printed 6.203, from a completely different formula.

Downstream effect is 0.029% on every length: below every tolerance in the
project, but it was a known-wrong constant in the one library everything else
imports, so it is fixed at source rather than carried.

Conventions:
  * lat, lon in DEGREES; lat positive north; lon in [0, 360) increasing eastward,
    x=0 at 0°E (confirmed against the author's Titha mark, R16-4).
  * The world raster is equirectangular, row 0 at +84.375°, (H, W) e.g. (481, 1024)
    or the native 8192-wide frame; cell centers at half-pixel offsets.
  * Anisotropic raster distances (`edt_km`) are exact only where the scale is constant;
    over a wide latitude span use `nearest_gc_km` (exact great-circle via 3-D chord).

Run `python test_cearoi_metric_v1.py` for the fixture suite; it includes byte-level
reproduction of the S5 audit's polar-fill measurement (polar_fill_metric.json).
"""
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

RADIUS_KM = 10512.07                         # the single source of truth (R53-3)
RADIUS_KM_SUPERSEDED = 10509.0               # pre-2026-09-22; a rounding artifact, see above
CIRC_KM = 2.0 * np.pi * RADIUS_KM            # 66,049.29
KM_PER_DEG = CIRC_KM / 360.0                 # 183.4703
# Everything is DERIVED from the radius so arc distances and per-degree scales are
# mutually consistent.
WORLD_LAT_MAX = 84.375                       # world frame truncation (R6-2)


# ------------------------------------------------------------------ frames
def world_latlon(shape):
    """Cell-center lat/lon (degrees) for an equirectangular world raster of `shape`.

    Row 0 spans the top edge at +WORLD_LAT_MAX; column 0 starts at 0°E.
    Returns (lat[H], lon[W]) 1-D arrays.
    """
    H, W = shape
    lat = WORLD_LAT_MAX - (np.arange(H) + 0.5) * (2 * WORLD_LAT_MAX / H)
    lon = (np.arange(W) + 0.5) * (360.0 / W)
    return lat.astype(np.float64), lon.astype(np.float64)


def wrap_dlon(dlon):
    """Signed longitude difference folded to [-180, 180)."""
    return (np.asarray(dlon, np.float64) + 180.0) % 360.0 - 180.0


# --------------------------------------------------------------- distances
def gc_km(lat1, lon1, lat2, lon2):
    """Great-circle distance in km (haversine on the Cëaroi sphere). Vectorized."""
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp = p2 - p1
    dl = np.radians(wrap_dlon(np.asarray(lon2, np.float64) - np.asarray(lon1, np.float64)))
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * RADIUS_KM * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))


def unit_xyz(lat, lon):
    """Unit-sphere Cartesian coordinates for lat/lon in degrees; shape (..., 3)."""
    p, l = np.radians(lat), np.radians(lon)
    return np.stack([np.cos(p) * np.cos(l), np.cos(p) * np.sin(l), np.sin(p)], axis=-1)


def nearest_gc_km(src_lat, src_lon, q_lat, q_lon):
    """Exact great-circle distance (km) from each query point to its nearest source point.

    KD-tree on 3-D unit vectors; the chord found by the tree minimizes the arc too
    (chord and arc are monotonically related), so the result is exact, wrap included.
    """
    tree = cKDTree(unit_xyz(np.asarray(src_lat, np.float64).ravel(),
                            np.asarray(src_lon, np.float64).ravel()))
    chord, _ = tree.query(unit_xyz(np.asarray(q_lat, np.float64).ravel(),
                                   np.asarray(q_lon, np.float64).ravel()))
    return (2 * RADIUS_KM * np.arcsin(np.clip(chord / 2, 0.0, 1.0))).reshape(
        np.shape(q_lat))


# ------------------------------------------------------------ scales, areas
def ew_km_per_deg(lat):
    """East-west km per degree of longitude at latitude `lat` (degrees)."""
    return KM_PER_DEG * np.cos(np.radians(lat))


def native_scale_km_per_px(lat, px_per_deg):
    """(north-south, east-west) km per pixel for an equirect native sheet row at `lat`."""
    return KM_PER_DEG / px_per_deg, ew_km_per_deg(lat) / px_per_deg


def cell_area_km2(lat, dlat_deg, dlon_deg):
    """Area of an equirect cell centered at `lat` spanning dlat x dlon degrees."""
    return (KM_PER_DEG * dlat_deg) * (ew_km_per_deg(lat) * dlon_deg)


def edt_km(mask, ns_km_px, ew_km_px, return_indices=False):
    """Anisotropic Euclidean distance (km) to the nearest False pixel of `mask`.

    `ns_km_px` / `ew_km_px` are SCALARS: exact only where the scale is uniform over the
    frame (a bounded-latitude crop). For wide latitude spans use `nearest_gc_km`.
    """
    return ndimage.distance_transform_edt(mask, sampling=(ns_km_px, ew_km_px),
                                          return_indices=return_indices)


def plains_height_m(d_coast_km):
    """Derivation 11 plains relation: h = 90 + 240 (1 − e^(−D / 450 km))."""
    return 90.0 + 240.0 * (1.0 - np.exp(-np.asarray(d_coast_km, np.float64) / 450.0))


# ------------------------------------------------- Polnaria polar adapter (R10-4 fit)
def azeq_south_px(lat, lon, center_xy, px_per_deg_colat, rot_deg=0.0, flip=False):
    """South-polar azimuthal-equidistant native pixel for lat/lon (degrees).

    Exactly the c1_polnaria_fit_v1 convention: colat = 90 + lat (southern hemisphere),
    theta = (−lon if flipped else lon) + rot, r = colat·px_per_deg_colat,
    px = cx + r·cos(theta), py = cy + r·sin(theta). Returns (px, py) float arrays;
    round-and-bounds-check is the caller's job. The adopted fit (R10-4): center
    (4032.0, 4097.5), 149.0 px/deg, rotation 357°, no flip.
    """
    colat = 90.0 + np.asarray(lat, np.float64)
    t = np.radians((-np.asarray(lon, np.float64) if flip
                    else np.asarray(lon, np.float64)) + rot_deg)
    r = colat * px_per_deg_colat
    cx, cy = center_xy
    return cx + r * np.cos(t), cy + r * np.sin(t)
