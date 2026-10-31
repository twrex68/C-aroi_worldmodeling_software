"""Terrain review renderer v1 (R38-2): hypsometric tint x hillshade — the
house render discipline (master prompt §7). Replaces flat grayscale on
review plates. Water (sea/fjord/lake) tinted separately so provinces and
water identity read at any zoom.
"""
import numpy as np


HYPSO = [  # (elevation m, RGB) — house-style ramp
    (-1.0, (168, 199, 166)), (150.0, (190, 212, 170)),
    (400.0, (214, 222, 170)), (800.0, (226, 214, 158)),
    (1400.0, (216, 186, 134)), (2200.0, (196, 154, 108)),
    (3200.0, (176, 130, 96)), (4200.0, (188, 168, 154)),
    (5200.0, (218, 210, 202)), (7200.0, (245, 244, 242))]
SEA = (196, 214, 228)
FJORD = (176, 202, 222)
LAKE = (150, 196, 222)


def hypso_tint(z):
    e = np.asarray([p[0] for p in HYPSO])
    cols = np.asarray([p[1] for p in HYPSO], np.float64)
    out = np.empty(z.shape + (3,), np.float64)
    for c in range(3):
        out[..., c] = np.interp(z, e, cols[:, c])
    return out


def hillshade01(z, step_km, az_deg=315.0, alt_deg=45.0, exag=2.0, shade_transfer=None):
    gy, gx = np.gradient(z.astype(np.float64), step_km * 1000.0 / exag)
    az, alt = np.radians(az_deg), np.radians(alt_deg)
    sx, sy = np.cos(az), -np.sin(az)
    s = (np.sin(alt) + np.cos(alt) * (gx * sx + gy * sy)) / \
        np.sqrt(1 + gx ** 2 + gy ** 2)
    # ALL terrain families need 6-12 qualified varied Earth examples per
    # affected subclass before shaping and after saved output. Rendering is
    # evidence, never qualification by itself. Shared transfer avoids hiding
    # morphology/amplitude differences through per-image normalization.
    if shade_transfer is None:
        lo, hi = np.percentile(s, 1), np.percentile(s, 99)
    else:
        lo, hi = shade_transfer
        if not np.isfinite([lo, hi]).all() or not lo < hi:
            raise ValueError('finite increasing common shade transfer required')
    return np.clip((s - lo) / max(hi - lo, 1e-9), 0, 1)


DEPTH = [  # (depth m below surface, RGB) — bathymetric ramp (annex §7)
    (0.0, (214, 234, 240)), (100.0, (180, 216, 232)),
    (400.0, (144, 194, 222)), (900.0, (108, 168, 208)),
    (1800.0, (76, 138, 188)), (3000.0, (52, 106, 162)),
    (4500.0, (36, 78, 130)), (6500.0, (24, 52, 96)),
    (9000.0, (16, 32, 64)), (12500.0, (10, 18, 40))]


def render_bathy(z_bed, step_km, eta=0.0, land_mask=None, exag=6.0):
    """Coloured DEPTH map x hillshade for marine review plates (annex §7:
    same lighting/depth scale across candidates; state exaggeration).
    Depth = eta - z_bed where wet; land cells (if given) take the hypso
    tint."""
    depth = np.maximum(np.asarray(eta) - z_bed, 0.0)
    e = np.asarray([p[0] for p in DEPTH])
    cols = np.asarray([p[1] for p in DEPTH], np.float64)
    tint = np.empty(z_bed.shape + (3,), np.float64)
    for c in range(3):
        tint[..., c] = np.interp(depth, e, cols[:, c])
    hs = hillshade01(z_bed, step_km, exag=exag)[..., None]
    img = tint * (0.45 + 0.55 * hs)
    if land_mask is not None:
        lt = hypso_tint(np.where(land_mask, z_bed, 0.0))
        img[land_mask] = (lt * (0.35 + 0.65 * hs))[land_mask]
    return np.clip(img, 0, 255).astype(np.uint8)


def render(z, step_km, cls=None, lake_id=None, exag=2.0, shade_transfer=None):
    """Tinted shaded relief (uint8 RGB). cls/lake_id (partition rasters)
    paint sea/fjord/lake identities when given."""
    tint = hypso_tint(z)
    hs = hillshade01(z, step_km, exag=exag, shade_transfer=shade_transfer)[..., None]
    img = tint * (0.35 + 0.65 * hs)
    if cls is not None:
        img[cls == 0] = SEA
        img[cls == 1] = FJORD
    if lake_id is not None:
        img[lake_id > 0] = LAKE
    return np.clip(img, 0, 255).astype(np.uint8)
