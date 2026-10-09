"""F5-corrected acceptance metrics (rev-2 §2.5): physical wavelength-band
relief, network connectivity/branching, ridge continuity, directional
bias, quiet controls, new-pit and protection checks. RMS is a diagnostic,
never the gate; 1:1 fixed-light plates remain the visual gate.
"""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_erosion_v4 as E4


def band_rms(z, mean_step_km, bands_km, mask):
    """RMS of difference-of-gaussians bands, wavelengths in km (F5:
    physical units first)."""
    out = {}
    z64 = z.astype(np.float64)
    for (lo, hi) in bands_km:
        s_lo = max(0.6, lo / mean_step_km / 4.0)
        s_hi = max(s_lo * 1.5, hi / mean_step_km / 4.0)
        band = ndimage.gaussian_filter(z64, s_lo) - \
            ndimage.gaussian_filter(z64, s_hi)
        out[f"{lo}-{hi}km"] = float(band[mask].std()) if mask.any() else 0.0
    return out


def texture_gain(z_new, z_base, mean_step_km, bands_km, masks):
    """Per-province band relief before/after. Gate (R28/F5): target
    provinces must GAIN in every band; quiet controls must not."""
    rep = {}
    for name, m in masks.items():
        b0 = band_rms(z_base, mean_step_km, bands_km, m)
        b1 = band_rms(z_new, mean_step_km, bands_km, m)
        rep[name] = {k: dict(base=round(b0[k], 2), new=round(b1[k], 2),
                             gain=round(b1[k] / b0[k], 3) if b0[k] > 1e-9
                             else None) for k in b0}
    return rep


def network_stats(z, geom, outlets, acc0_km2, wrap_x=False):
    """Extract the result's OWN drainage (v4 kernels on the actual bed) and
    measure: channel density, junction density, outlet-connected fraction."""
    H, W = z.shape
    gyy = np.ascontiguousarray(geom["gyy"], np.float32).ravel()
    gxy = np.ascontiguousarray(geom["gxy"], np.float32).ravel()
    gyx = np.ascontiguousarray(geom["gyx"], np.float32).ravel()
    gxx = np.ascontiguousarray(geom["gxx"], np.float32).ravel()
    area = np.ascontiguousarray(geom["area_km2"], np.float64).ravel()
    z64 = z.astype(np.float64)
    seeds = np.ascontiguousarray(outlets)
    zf = E4.fill_epsilon(z64, seeds, 1e-4, np.ones(8), wrap_x)
    recv, _ = E4.steepest_receivers(zf, seeds.ravel(), gyy, gxy, gyx, gxx,
                                    H, W, wrap_x)
    order = np.argsort(zf, kind="stable").astype(np.int32)
    acc = np.zeros(H * W, np.float64)
    E4.accumulate_area(order, recv, area, acc)
    chan = acc >= acc0_km2
    n_chan = int(chan.sum())
    donors = np.zeros(H * W, np.int32)
    valid = (recv >= 0) & chan
    np.add.at(donors, recv[valid & chan], 1)
    junctions = int(((donors >= 2) & chan).sum())
    # outlet-connected fraction: ascending order => a cell's receiver is
    # lower and therefore already finalized when the cell is visited
    connected = seeds.ravel().astype(bool).copy()
    for c in order:
        r = recv[c]
        if r >= 0 and connected[r]:
            connected[c] = True
    frac = float(connected[chan].mean()) if n_chan else 0.0
    land_km2 = float(area.sum())
    return dict(channel_cells=n_chan,
                channel_density_per_1e3km2=round(n_chan / land_km2 * 1e3, 2),
                junctions=junctions,
                outlet_connected_frac=round(frac, 4)), chan.reshape(H, W)


def ridge_continuity(z, mountain_mask, sigma_px=4.0):
    res = z.astype(np.float64) - ndimage.gaussian_filter(
        z.astype(np.float64), sigma_px)
    m = np.asarray(mountain_mask, bool) & (res > 0)
    if not m.any():
        return dict(components=0, mean_len_px=0.0, max_len_px=0)
    q = np.quantile(res[m], 0.7)
    crest = m & (res > q)
    lab, n = ndimage.label(crest, np.ones((3, 3), bool))
    sizes = np.bincount(lab.ravel())[1:]
    return dict(components=int(n),
                mean_len_px=round(float(sizes.mean()), 1),
                max_len_px=int(sizes.max()))


def directional_bias(z, theta_deg, mask, sigma_px=2.0):
    """Variance of the directional derivative across vs along theta:
    > 1 means fabric elongated ALONG theta."""
    z64 = ndimage.gaussian_filter(z.astype(np.float64), sigma_px)
    gy, gx = np.gradient(z64)
    th = np.radians(theta_deg)
    d_along = gx * np.cos(th) + gy * np.sin(th)
    d_across = -gx * np.sin(th) + gy * np.cos(th)
    va = float(d_along[mask].var())
    vc = float(d_across[mask].var())
    return dict(across_over_along=round(vc / va, 3) if va > 0 else None)


def pits_and_protection(z_base, z_new, protect, outlets, wrap_x=False):
    p0 = E4.local_minima(z_base.astype(np.float64), wrap_x).astype(bool)
    p1 = E4.local_minima(z_new.astype(np.float64), wrap_x).astype(bool)
    seeds = np.asarray(outlets, bool)
    new_pits = int((p1 & ~p0 & ~seeds).sum())
    prot = np.asarray(protect, bool)
    bitexact = bool(np.array_equal(z_new[prot], z_base[prot]))
    return dict(new_interior_pits=new_pits, protected_bitexact=bitexact)


def seam_metric(z, boundary_mask, mean_step_km, band_km=(3, 15),
                strip_px=10):
    """Same-family no-seam gate: band relief in the boundary strip vs away
    from it - an identical recipe must show NO strip anomaly."""
    s_lo = max(0.6, band_km[0] / mean_step_km / 4.0)
    s_hi = band_km[1] / mean_step_km / 4.0
    band = ndimage.gaussian_filter(z.astype(np.float64), s_lo) - \
        ndimage.gaussian_filter(z.astype(np.float64), s_hi)
    near = ndimage.binary_dilation(boundary_mask, iterations=strip_px)
    far = ~ndimage.binary_dilation(boundary_mask, iterations=3 * strip_px)
    r_near = float(band[near].std()) if near.any() else 0.0
    r_far = float(band[far].std()) if far.any() else 0.0
    return dict(strip_rms=round(r_near, 2), away_rms=round(r_far, 2),
                seam_ratio=round(r_near / r_far, 3) if r_far > 1e-9
                else None)
