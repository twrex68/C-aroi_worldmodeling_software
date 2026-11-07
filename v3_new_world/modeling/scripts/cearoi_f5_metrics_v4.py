# REUSE CHECK: F5 v3; complete filter support, no new kernels. See make_physical_metrics_v4.py.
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



def physical_diagnostics(z, spacing_km, collar_km=15.0, *, bands_km=None):
    """Descriptive measurements, never universal morphological acceptance.

    Reuse F5's Gaussian-quarter-wavelength convention and E4 raw D8 kernels.
    Channels use geometric area, not Stage F's runoff-weighted accumulation.
    Boundary terminals are censored: no cropped catchment is certified complete.
    """
    z = np.asarray(z, dtype=np.float64)
    dy, dx = map(float, spacing_km)
    if z.ndim != 2 or min(z.shape) < 5 or z.size > 3_000_000:
        raise ValueError('unsupported diagnostic raster size')
    if not np.isfinite(z).all() or min(dy, dx) <= 0:
        raise ValueError('nonfinite terrain or invalid physical spacing')
    h, w = z.shape
    yy = (np.arange(h) + .5) * dy
    xx = (np.arange(w) + .5) * dx
    core = ((yy[:, None] >= collar_km) & (yy[:, None] <= h*dy-collar_km)
            & (xx[None, :] >= collar_km) & (xx[None, :] <= w*dx-collar_km))
    if core.sum() < 16:
        raise ValueError('insufficient complete measurement collar')
    # ALL terrain subclasses need 6-12 qualified Earth examples before/after
    # shaping. A cropped metric must not claim exterior support it does not own.
    # Gaussian radius follows scipy's default truncate=4, rounded to nearest
    # integer; curvature adds two gradient stencils. The 10 km extremum window
    # uses the same odd sample count as the retained v3 calculation below.
    bands = ((1, 3), (3, 6), (6, 15)) if bands_km is None else tuple(bands_km)
    if (not bands or not np.isfinite(collar_km) or collar_km < 0
            or any(len(b) != 2 or not np.isfinite(b).all()
                   or b[0] <= 0 or b[1] <= b[0] for b in bands)):
        raise ValueError('invalid physical bands/collar')
    radii = []
    for step in (dy, dx):
        band_radius = max(int(hi/step + .5) for lo, hi in bands
                          if lo >= 2.4 * max(dy, dx)) if any(
                              lo >= 2.4 * max(dy, dx) for lo, hi in bands) else 0
        curve_radius = int(4.0/step + .5) + 2
        relief_radius = (max(3, round(10/step)) | 1) // 2
        radii.append(max(band_radius, curve_radius, relief_radius))
    cy_idx, cx_idx = np.nonzero(core)
    if (cy_idx.min() < radii[0] or cy_idx.max() + radii[0] >= h
            or cx_idx.min() < radii[1] or cx_idx.max() + radii[1] >= w):
        raise ValueError('measurement kernel reaches unknown exterior support')
    selected_bands = bands
    gy, gx = np.gradient(z, dy*1000, dx*1000)
    slope = np.degrees(np.arctan(np.hypot(gy, gx)))
    # Explicit metric sigma, not pixel smoothing; Laplacian units m/km^2.
    smoothed = ndimage.gaussian_filter(z, (1.0/dy, 1.0/dx))
    cy, cx = np.gradient(smoothed, dy, dx)
    curvature = np.gradient(cy, dy, axis=0) + np.gradient(cx, dx, axis=1)
    bands = {}
    for lo, hi in selected_bands:
        if lo < 2.4 * max(dy, dx):
            continue  # do not report a pixel-floor band as resolved detail
        a = ndimage.gaussian_filter(z, (lo/dy/4, lo/dx/4))
        b = ndimage.gaussian_filter(z, (hi/dy/4, hi/dx/4))
        bands[f'{lo}-{hi}km'] = float((a-b)[core].std())
    geom = E4.geom_from_rows(dy, dx, None, h, w)
    boundary = np.zeros(z.shape, bool)
    boundary[[0,-1], :] = True; boundary[:, [0,-1]] = True
    args = [np.ascontiguousarray(geom[k], np.float32).ravel()
            for k in ('gyy','gxy','gyx','gxx')]
    recv, distance = E4.steepest_receivers(z.ravel(), boundary.ravel(), *args, h, w, False)
    order = np.argsort(z.ravel(), kind='stable').astype(np.int32)
    acc = np.zeros(z.size, np.float64)
    E4.accumulate_area(order, recv, np.full(z.size, dy*dx), acc)
    core_flat = core.ravel()
    destination_inside = np.zeros(z.size, bool)
    valid = recv >= 0
    destination_inside[valid] = core_flat[recv[valid]]
    # Full edges with both endpoints in core, not channel-cell-count * one step.
    networks = {}
    for threshold in (.25, 1., 4., 16., 40.):
        if threshold < dy*dx:
            networks[str(threshold)]={'resolved':False,'reason':'threshold below single cell area'}
            continue
        channels = acc >= threshold
        edges = valid & core_flat & destination_inside & channels
        donors = np.zeros(z.size, np.int32)
        np.add.at(donors, recv[edges], 1)
        networks[str(threshold)] = {
            'resolved':True,
            'edge_length_km': float(distance[edges].sum(dtype=np.float64)/1000),
            'density_km_per_km2': float(distance[edges].sum(dtype=np.float64)/1000/(core.sum()*dy*dx)),
            'junctions_with_two_core_channel_donors': int(((donors >= 2) & core_flat & channels).sum()),
            'channel_core_cells': int((channels & core_flat).sum())}
    n10 = (max(3, round(10/dy)) | 1, max(3, round(10/dx)) | 1)
    relief = ndimage.maximum_filter(z, size=n10) - ndimage.minimum_filter(z, size=n10)
    return {'shape': list(z.shape), 'spacing_km': [dy,dx], 'core_cells': int(core.sum()),
        'collar_km': collar_km, 'slope_deg_p10_p50_p90': np.percentile(slope[core], [10,50,90]).tolist(),
        'laplacian_1km_m_per_km2_p10_p50_p90': np.percentile(curvature[core],[10,50,90]).tolist() if max(dy,dx)<=1.0 else None,
        'local_relief_10km_m_p10_p50_p90': np.percentile(relief[core],[10,50,90]).tolist(),
        'gaussian_quarter_wavelength_band_rms_m': bands,
        'raw_network_by_geometric_area_km2': networks,
        'raw_nonboundary_terminal_core_cells': int(((recv < 0) & core_flat).sum()),
        'network_context': 'CENSORED at raster edges; no fill, no flat routing, no prescribed-outlet proof',
        'morphology_accepted': False}
