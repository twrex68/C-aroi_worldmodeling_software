"""
helpers_v11.py — shared registration / warp helpers for the Cearoi v11 mask rebuild.

Saved per CEAROI_MASTER_PROMPT_physical.md s1 (reproducibility rule): every helper a build
step depends on must exist as a versioned file on disk and be referenced by name in the
layer's state doc. Companion derivation: modeling/derivations/08_v11_registration_and_warp.md

Grid convention (model): 2625 rows x 5250 cols, equirectangular.
    row 0   = +90.0 N      col 0   = 0.0 E
    one cell = 0.068571 deg = 7.81 mi at the equator

Planet constants (canon, CEAROI_PLANETARY_REFERENCE.md):
    radius 6530 mi, equatorial circumference 41030 mi
    1 deg = 113.972 mi
    1 drawn grid square = 360/210 = 1.714286 deg = 195.4 mi
      (the charts print "200 miles"; that is the in-world round number and is 2.4% optimistic)
    mapped belt of the two rectilinear sheets: +/- 51.43 deg
      -> the two polar sheets cover the caps above/below that, and the four sheets tile
         the globe with no gap and no overlap.
"""

import numpy as np
from scipy import ndimage

# ---------------------------------------------------------------- constants

NROW, NCOL = 2625, 5250
DEG_PER_ROW = 180.0 / NROW
DEG_PER_COL = 360.0 / NCOL
MI_PER_DEG = 41030.0 / 360.0          # 113.972
DEG_PER_SQUARE = 360.0 / 210.0        # 1.714286
MI_PER_SQUARE = DEG_PER_SQUARE * MI_PER_DEG   # 195.4
BELT_LAT = 51.4286                    # canon mapped-belt limit
POLAR_K = (90.0 - BELT_LAT) / 1536.0  # deg per px on a 3072-px polar sheet

# Derived polar projections (see derivation doc s3; fitted against the Koppen anchor,
# then found to land on the canon belt limit independently).
NORTH_POLE = dict(cx=1535.5, cy=1535.5, k=POLAR_K, A=345.0, sign=-1)
SOUTH_POLE = dict(cx=1535.5, cy=1535.5, k=POLAR_K, A=316.0, sign=+1)


# ---------------------------------------------------------------- grid utils

def row_of_lat(lat):
    return np.clip(((90.0 - np.asarray(lat, float)) / DEG_PER_ROW).astype(int), 0, NROW - 1)


def col_of_lon(lon):
    return (np.asarray(lon, float) % 360.0 / DEG_PER_COL).astype(int) % NCOL


def lat_of_row(r):
    return 90.0 - (np.asarray(r, float) + 0.5) * DEG_PER_ROW


def lon_of_col(c):
    return (np.asarray(c, float) + 0.5) * DEG_PER_COL


def latlon_grids():
    """Full (lat, lon) arrays for every model cell."""
    lat = lat_of_row(np.arange(NROW))[:, None] * np.ones((1, NCOL))
    lon = lon_of_col(np.arange(NCOL))[None, :] * np.ones((NROW, 1))
    return lat, lon


# ---------------------------------------------------------------- art masks

def art_land_mask(path, open_size=3):
    """Land mask from an Inkarnate sheet. Water is BLUE; everything else is land.

    Test: water where (B - R) > 15.

    The earlier test (G - B > 10, i.e. "land is green") is wrong for desaturated terrain and
    silently deleted it. It classified the Riftlands' grey disc (RGB ~90,90,82 -> G-B = +8)
    as ocean, punching a ~1,000-mile hole in Palantine -- where canon in fact requires LAND,
    a dry basin below sea level. Keying on blue instead is the physically meaningful test
    (ocean and lakes are the only blue things on these sheets) and recovers grey and dark
    terrain of every kind. Measured effect: +0.4 to +2.1 percentage points of land per sheet.

    Reference values from the Lishan/Palantine sheet:
        open ocean          (141,169,180)  B-R = +39  -> water
        interior lake       (140,169,175)  B-R = +35  -> water
        grey Riftlands disc ( 90, 90, 82)  B-R =  -8  -> land
        plain green land    (148,162, 77)  B-R = -71  -> land
        dark upland         ( 93, 94, 76)  B-R = -17  -> land
    """
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    a = np.array(Image.open(path).convert("RGB")).astype(int)
    m = ~((a[:, :, 2] - a[:, :, 0]) > 15)
    if open_size:
        m = ndimage.binary_opening(m, np.ones((open_size, open_size)))
    return m


def anchor_land_mask(path, open_size=3):
    """Land mask from CEAROI_L7_koppen_v2_web.png, already cropped to its plot frame
    and saved as a bool npy (1910 x 3822, true 2:1 equirectangular)."""
    m = np.load(path)
    if open_size:
        m = ndimage.binary_opening(m, np.ones((open_size, open_size)))
    return m


def anchor_to_model(anchor):
    """Resample the anchor mask onto the model grid (nearest neighbour)."""
    h, w = anchor.shape
    rr = np.clip((np.arange(NROW) * h / NROW).astype(int), 0, h - 1)
    cc = np.clip((np.arange(NCOL) * w / NCOL).astype(int), 0, w - 1)
    return anchor[np.ix_(rr, cc)]


# ---------------------------------------------------------------- rectilinear registration

def rect_sample(art, lat, lon, lat_top, lon_left, dpp):
    """Sample a rectilinear (equirectangular-ish) art sheet at model lat/lon.

    lat_top  : latitude of the sheet's top pixel row
    lon_left : longitude of the sheet's leftmost pixel column
    dpp      : degrees per art pixel (isotropic; every sheet measured isotropic to <0.7%)

    Returns (values, inside) where `inside` marks cells that fall on the sheet.
    """
    h, w = art.shape
    py = (lat_top - lat) / dpp
    px = ((lon - lon_left + 180.0) % 360.0 - 180.0) / dpp
    inside = (py >= 0) & (py < h) & (px >= 0) & (px < w)
    yi = np.clip(py.astype(int), 0, h - 1)
    xi = np.clip(px.astype(int), 0, w - 1)
    return art[yi, xi], inside


def fit_rect_sheet(art, anchor_model, lat, lon, region,
                   lat_top_range, lon_left_range, dpp_range, refine=3):
    """Coarse-to-fine search for (lat_top, lon_left, dpp) maximising agreement between a
    warped art sheet and the anchor, within `region`.

    Score is Jaccard (intersection over union) restricted to `region` and to cells that
    actually fall on the sheet. IoU rather than hit-rate because hit-rate alone is
    maximised by a sheet that covers everything (this bit us on the south polar area fit).
    """
    best = None
    ranges = (np.asarray(lat_top_range, float),
              np.asarray(lon_left_range, float),
              np.asarray(dpp_range, float))
    for it in range(refine + 1):
        lt_r, ll_r, dp_r = ranges
        for lt in lt_r:
            for ll in ll_r:
                for dp in dp_r:
                    v, ins = rect_sample(art, lat, lon, lt, ll, dp)
                    m = region & ins
                    if m.sum() < 500:
                        continue
                    a = v & m
                    b = anchor_model & m
                    inter = (a & b).sum()
                    union = (a | b).sum()
                    if union == 0:
                        continue
                    s = inter / union
                    if best is None or s > best[0]:
                        best = (s, lt, ll, dp)
        if it < refine:
            _, lt, ll, dp = best
            sl = (lt_r[1] - lt_r[0]) if len(lt_r) > 1 else 0.0
            sll = (ll_r[1] - ll_r[0]) if len(ll_r) > 1 else 0.0
            sd = (dp_r[1] - dp_r[0]) if len(dp_r) > 1 else 0.0
            ranges = (np.linspace(lt - sl, lt + sl, 5) if sl else np.array([lt]),
                      np.linspace(ll - sll, ll + sll, 5) if sll else np.array([ll]),
                      np.linspace(dp - sd, dp + sd, 5) if sd else np.array([dp]))
    return best  # (iou, lat_top, lon_left, deg_per_px)


# ---------------------------------------------------------------- polar registration

def polar_sample(art, lat, lon, cx, cy, k, A, sign):
    """Sample an azimuthal-equidistant polar sheet at model lat/lon.

    North sheet: lat = 90 - k*r, lon = A - theta   (sign -1)
    South sheet: lat = -90 + k*r, lon = A + theta  (sign +1)
    theta measured clockwise from image-up.

    Warp, do not clip: the whole square sheet is used, so the corners reach further
    equatorward than the edge midpoints. Cells beyond the sheet return inside=False and
    are left to the neighbouring belt sheet, which is why no continent is distorted --
    the corner surplus is all open ocean (audit s0, Blocker C).
    """
    h, w = art.shape
    north = (sign == -1)
    colat = (90.0 - lat) if north else (lat + 90.0)
    r = colat / k
    theta = ((A - lon) % 360.0) if north else ((lon - A) % 360.0)
    th = np.radians(theta)
    px = cx + r * np.sin(th)
    py = cy - r * np.cos(th)
    inside = (py >= 0) & (py < h) & (px >= 0) & (px < w) & (colat >= 0)
    yi = np.clip(py.astype(int), 0, h - 1)
    xi = np.clip(px.astype(int), 0, w - 1)
    return art[yi, xi], inside


# ---------------------------------------------------------------- geometry

def great_circle_gap_miles(mask, lat, lon, lon_deg, lat_lo, lat_hi):
    """Largest open-water run, in miles, along a meridian between two latitudes."""
    c = int(col_of_lon(lon_deg))
    r_lo, r_hi = row_of_lat(lat_hi), row_of_lat(lat_lo)
    col = mask[r_lo:r_hi, c]
    best = cur = 0
    for v in col:
        cur = 0 if v else cur + 1
        best = max(best, cur)
    return best * DEG_PER_ROW * MI_PER_DEG


def drop_subcell_islands(mask, region, max_cells):
    """Drop connected land components smaller than `max_cells` inside `region`.

    Used for the Lishan/Palantine - Ulthwain strait corridor, where the art draws islets
    4-20 mi across against a 7.81 mi model cell. The author's ruling (2026-09-14) is to
    drop them to water: it is the only reading that reproduces the drawn strait at model
    resolution. Merging them into either neighbour is what closed the strait in v10.
    """
    sub = mask & region
    lab, n = ndimage.label(sub, np.ones((3, 3)))
    if n == 0:
        return mask, 0, 0
    sizes = ndimage.sum(sub, lab, np.arange(1, n + 1))
    small = np.where(sizes < max_cells)[0] + 1
    drop = np.isin(lab, small)
    out = mask.copy()
    out[drop] = False
    return out, len(small), int(drop.sum())


def summarise(mask, name="mask"):
    lab, n = ndimage.label(mask, np.ones((3, 3)))
    sizes = ndimage.sum(mask, lab, np.arange(1, n + 1))
    return dict(name=name, cells=int(mask.sum()), land_fraction=float(mask.mean()),
                components=int(n), largest=int(sizes.max()) if n else 0)


def extents(mask, lab, bid):
    """(lat_min, lat_max, lon_min, lon_max) of one labelled component, seam-aware."""
    rs, cs = np.where(lab == bid)
    if len(rs) == 0:
        return None
    full = np.zeros(NCOL, bool)
    full[np.unique(cs)] = True
    if full[0] and full[NCOL - 1]:
        gaps = np.where(~full)[0]
        if len(gaps):
            lon_min, lon_max = lon_of_col(gaps[-1] + 1), lon_of_col(gaps[0] - 1)
        else:
            lon_min, lon_max = 0.0, 360.0
    else:
        lon_min, lon_max = lon_of_col(cs.min()), lon_of_col(cs.max())
    return (float(lat_of_row(rs.max())), float(lat_of_row(rs.min())),
            float(lon_min), float(lon_max))
