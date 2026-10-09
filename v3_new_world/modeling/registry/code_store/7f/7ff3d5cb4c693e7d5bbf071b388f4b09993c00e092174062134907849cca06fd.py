"""Detail operator library v1 (rev-2 pipeline §4: OP-FABRIC / OP-CARVE /
OP-FLOOR / OP-RIDGE / OP-CONE + the synthetic case bases). Everything is
seeded (cearoi_seeds_v1), protection-safe (protected cells are NEVER
written), metric-aware, and returns a report dict alongside the field.

Design rules carried from canon:
- No global smoothing (the one prohibition, R28/R29).
- Texture is CREATED (fabric + carving), not diffused away.
- Fabric wavelengths/amplitudes are stated in PHYSICAL units first (S1,
  F5 fix) and converted to pixels per patch.
- OP-CARVE consumes/produces inspectable drainage: it derives its network
  with the ENGINE V4 kernels (fill + steepest receivers + accumulation) on
  the true per-cell frame, so its dissection is hydrologically ordered by
  construction; carve depth grows with accumulation (feathered heads, S2).
- OP-RIDGE never creates new summits (window-max cap) - crest envelopes
  (V1/R24) stay authoritative.
- OP-CONE gets MILD IRREGULAR radial drainage (review F6), not a smooth
  funnel and not full dendrites.
"""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_erosion_v4 as E4
import cearoi_noise_v1 as N
import cearoi_seeds_v1 as SS

PROJECT_SEED = 20260918


# ---------------------------------------------------------------------------
# OP-FABRIC: S1 slope combing / S6 structural fabric
# ---------------------------------------------------------------------------

def op_fabric(z, amp_m, wavelength_km, mean_step_km, *seed_keys,
              theta_deg=None, protect=None, slope_gate=0.004,
              along_stretch=4.0):
    """Anisotropic ridge-and-ravine fabric.

    amp_m: scalar or (H,W) amplitude field (metres). theta_deg: elongation
    direction field (deg, mod 180); None = local downslope direction (S1
    spur/ravine combing). Fabric is gated onto significant slopes when
    theta is None (S1's 'every significant slope'); with an explicit theta
    (S6/trellis) the gate is off. Returns (z_out, report)."""
    H, W = z.shape
    zs = ndimage.gaussian_filter(z.astype(np.float64), 6)
    gy, gx = np.gradient(zs)
    if theta_deg is None:
        theta = np.arctan2(gy, gx)            # downslope direction
        slope = np.hypot(gy, gx) / (mean_step_km * 1000.0)
        gate = np.clip(slope / slope_gate, 0.0, 1.0)
    else:
        theta = np.radians(np.asarray(theta_deg, np.float64))
        gate = np.ones((H, W))
    wl_px = max(2.0, wavelength_km / mean_step_km)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    u = np.cos(theta) * xx + np.sin(theta) * yy       # along
    v = -np.sin(theta) * xx + np.cos(theta) * yy      # across
    base = N.value_noise((H + 256, W + 256), wl_px, *seed_keys, "fab",
                         octaves=3)
    cu = np.clip(u / along_stretch % (W + 255), 0, W + 255)
    cv = np.clip(v % (H + 255), 0, H + 255)
    f = ndimage.map_coordinates(base, [cv, cu], order=1, mode="wrap")
    amp = np.asarray(amp_m, np.float64)
    dz = amp * gate * f
    if protect is not None:
        dz[protect] = 0.0
    out = z.astype(np.float64) + dz
    return out.astype(np.float32), dict(
        op="OP-FABRIC", amp_m=(float(np.max(amp))), wl_km=wavelength_km,
        rms_added=round(float(dz[dz != 0].std()) if (dz != 0).any() else 0.0,
                        2))


# ---------------------------------------------------------------------------
# OP-CARVE: graph-constrained dendritic dissection (S2/S8)
# ---------------------------------------------------------------------------

def op_carve(z, geom, protect, outlets, *seed_keys, depth_m=120.0,
             acc0_km2=60.0, depth_exp=0.35, tiers=((1, 1.0), (30, 1.6),
                                                   (300, 2.2)),
             wall_blur_px=1.2, wrap_x=False):
    """Carve a dendritic valley network derived by the ENGINE'S OWN kernels
    (fill + steepest receivers + accumulation on the per-cell frame).

    depth at a channel cell = depth_m * clip((acc/acc0)^depth_exp, 0..1)
    (feathered heads: depth ramps in as accumulation grows). `tiers`
    widen big trunks: (acc multiple of acc0, dilation px). Carving never
    touches protected cells and never cuts below the local downstream
    neighbour minus a grade step (bed stays ordered). Returns
    (z_out, channel_mask, acc_km2, report)."""
    H, W = z.shape
    gyy = np.ascontiguousarray(geom["gyy"], np.float32).ravel()
    gxy = np.ascontiguousarray(geom["gxy"], np.float32).ravel()
    gyx = np.ascontiguousarray(geom["gyx"], np.float32).ravel()
    gxx = np.ascontiguousarray(geom["gxx"], np.float32).ravel()
    area = np.ascontiguousarray(geom["area_km2"], np.float64).ravel()
    z64 = z.astype(np.float64)
    seeds = np.ascontiguousarray(outlets)
    dfac = np.ones(8, np.float64)
    zf = E4.fill_epsilon(z64, seeds, 1e-4, dfac, wrap_x)
    recv, dist = E4.steepest_receivers(zf, seeds.ravel(), gyy, gxy, gyx,
                                       gxx, H, W, wrap_x)
    order = np.argsort(zf, kind="stable").astype(np.int32)
    acc = np.zeros(H * W, np.float64)
    E4.accumulate_area(order, recv, area, acc)
    accg = acc.reshape(H, W)
    rel = np.clip(accg / acc0_km2, 0.0, None)
    depth = depth_m * np.clip(rel ** depth_exp, 0.0, 1.0)
    depth[rel < 1.0] *= rel[rel < 1.0]        # feathered heads (S2)
    chan = rel >= 1.0
    cut = np.zeros((H, W), np.float64)
    for mult, dil in tiers:
        m = rel >= mult
        if dil > 1:
            m = ndimage.binary_dilation(m, iterations=int(round(dil)))
        cut = np.maximum(cut, np.where(m, depth, 0.0))
    cut = ndimage.gaussian_filter(cut, wall_blur_px)
    prot = np.asarray(protect, bool)
    cut[prot] = 0.0
    out = z64 - cut
    # bed order guard: a carved cell never drops below its receiver - 0.1 m
    rr = recv.reshape(H, W)
    valid = rr >= 0
    flat = out.ravel()
    rz = np.where(valid.ravel(), flat[np.clip(rr.ravel(), 0, H * W - 1)],
                  -1e9)
    # guard: a carved cell is pulled back up to (receiver - grade step) so
    # the cut cannot invert a flow edge - but NEVER above its ORIGINAL bed
    # (receivers come from the conditioned surface; a raw-bed pit's
    # receiver can sit higher than the pit floor, and lifting the floor
    # would invent relief).
    floor_lim = np.minimum(rz - 0.1, z64.ravel())
    mask = (~prot.ravel()) & (flat < floor_lim) & (cut.ravel() > 0)
    flat[mask] = floor_lim[mask]
    out = flat.reshape(H, W)
    return (out.astype(np.float32), chan, accg,
            dict(op="OP-CARVE", depth_m=depth_m, acc0_km2=acc0_km2,
                 channel_px=int(chan.sum()),
                 max_cut_m=round(float(cut.max()), 1)))


# ---------------------------------------------------------------------------
# OP-FLOOR: sediment-placed flats (S4)
# ---------------------------------------------------------------------------

def op_floor(z, chan, protect, width_px=3.0, max_lift_m=8.0,
             noise_amp_m=1.5, *seed_keys):
    """Gentle valley-floor placement: within `width_px` of a channel, blend
    the bed toward the nearest channel elevation (never lifting more than
    max_lift_m, never touching protected cells) + a whisper of floor
    noise. Smoothness is PLACED locally, never global."""
    H, W = z.shape
    dist, (iy, ix) = ndimage.distance_transform_edt(~chan,
                                                    return_indices=True)
    near_z = z[iy, ix].astype(np.float64)
    wgt = np.clip(1.0 - dist / width_px, 0.0, 1.0)
    target = near_z + 0.2 * dist
    dz = (target - z) * wgt
    dz = np.clip(dz, -2.0 * max_lift_m, max_lift_m)
    n = N.value_noise((H, W), 6.0, *seed_keys, "floor", octaves=2) \
        * noise_amp_m * (wgt > 0)
    prot = np.asarray(protect, bool)
    dz[prot] = 0.0
    n[prot] = 0.0
    out = z.astype(np.float64) + dz + n
    return out.astype(np.float32), dict(op="OP-FLOOR", width_px=width_px,
                                        max_lift_m=max_lift_m)


# ---------------------------------------------------------------------------
# OP-RIDGE: crest coherence (S5) - no new summits
# ---------------------------------------------------------------------------

def op_ridge(z, amp_m, protect, mountain_mask, *seed_keys, sigma_px=4.0):
    """Sharpen crest spines inside mountain provinces: positive residual
    of z over its local mean, top-quantile masked, scaled to amp_m, capped
    so no cell exceeds its 5x5 pre-op window max (crest envelopes stay
    authoritative)."""
    z64 = z.astype(np.float64)
    res = z64 - ndimage.gaussian_filter(z64, sigma_px)
    m = np.asarray(mountain_mask, bool) & (res > 0)
    if m.any():
        q = np.quantile(res[m], 0.6)
        crest = m & (res > q)
    else:
        crest = m
    boost = np.where(crest, amp_m * np.clip(res / max(res.max(), 1e-9),
                                            0, 1), 0.0)
    n = 1.0 + 0.3 * N.value_noise(z.shape, 9.0, *seed_keys, "ridge",
                                  octaves=2)
    dz = boost * np.clip(n, 0.4, 1.6)
    prot = np.asarray(protect, bool)
    dz[prot] = 0.0
    cap = ndimage.maximum_filter(z64, size=5)
    out = np.minimum(z64 + dz, np.maximum(cap, z64))
    return out.astype(np.float32), dict(op="OP-RIDGE", amp_m=amp_m,
                                        crest_px=int(crest.sum()))


# ---------------------------------------------------------------------------
# synthetic case bases + OP-CONE
# ---------------------------------------------------------------------------

def base_trellis(size, step_km, fold_axis_deg, fold_wavelength_km,
                 *seed_keys, upland_m=900.0, ramp=0.0015, fold_amp_m=260.0,
                 ridge_sharp=0.6):
    """Folded upland: ramp toward the east outlet edge + parallel sinuous
    fold ridges along the axis (S6). Water gaps are NOT drawn here - the
    carve step must EARN them selectively."""
    H = W = size
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    th = np.radians(fold_axis_deg)
    v = -np.sin(th) * xx + np.cos(th) * yy            # across-axis coord
    u = np.cos(th) * xx + np.sin(th) * yy
    wl_px = fold_wavelength_km / step_km
    sinu = 0.18 * wl_px * N.value_noise((H, W), wl_px * 6, *seed_keys,
                                        "sinuosity", octaves=2)
    phase = 2 * np.pi * (v + sinu) / wl_px
    ridges = np.abs(np.cos(phase)) ** ridge_sharp * fold_amp_m
    amp_var = 1.0 + 0.25 * N.value_noise((H, W), wl_px * 4, *seed_keys,
                                         "ampvar", octaves=2)
    z = upland_m - ramp * (xx * step_km * 1000.0) + ridges * amp_var
    return z.astype(np.float32)


def base_coastal_plain(size, step_km, *seed_keys, plain_m=150.0,
                       sea_rows_frac=0.18):
    H = W = size
    yy = np.mgrid[0:H, 0:W][0].astype(np.float64)
    sea_start = H * (1.0 - sea_rows_frac)
    z = np.full((H, W), plain_m, np.float64)
    z += 20.0 * N.value_noise((H, W), 60.0, *seed_keys, "plain", octaves=3)
    ramp = np.clip((yy - (sea_start - 60)) / 60.0, 0.0, 1.0)
    z = z * (1 - ramp) + ramp * (-40.0)
    return z.astype(np.float32)


def op_cone(z, center_yx, radius_km, height_m, step_km, *seed_keys,
            flute_amp_frac=0.05, n_channels=(12, 20),
            channel_depth_frac=0.05, apron_frac=0.35):
    """Volcanic cone with fluted flanks and MILD IRREGULAR radial drainage
    (F6): seeded count of radial channels with meander jitter, depth a
    small fraction of local cone height, feathering to nothing at the rim
    and the apron. Debris apron beyond the cone radius."""
    H, W = z.shape
    cy, cx = center_yx
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    r_km = np.hypot(yy - cy, xx - cx) * step_km
    ang = np.arctan2(yy - cy, xx - cx)
    t = np.clip(r_km / radius_km, 0.0, None)
    prof = np.where(t < 1.0, (1.0 - t) ** 1.4, 0.0) * height_m
    apron = np.where((t >= 1.0) & (t < 1.0 + apron_frac),
                     height_m * 0.06 * (1.0 - (t - 1.0) / apron_frac) ** 2,
                     0.0)
    rng = SS.rng(PROJECT_SEED, "cone", *seed_keys)
    flutes = flute_amp_frac * height_m * np.where(t < 1.0, (1 - t), 0) * \
        np.cos(ang * rng.integers(14, 22) + 2.0 *
               N.value_noise((H, W), 90.0, *seed_keys, "flutephase",
                             octaves=2))
    nch = int(rng.integers(*n_channels))
    ch_cut = np.zeros((H, W))
    for k in range(nch):
        a0 = rng.uniform(0, 2 * np.pi)
        wig = 0.25 * N.value_noise((H, W), 70.0, *seed_keys, "chan", k,
                                   octaves=2)
        da = np.abs(((ang - a0 + np.pi) % (2 * np.pi)) - np.pi + wig * 0.3)
        width = 0.035 + 0.02 * rng.random()
        depth = channel_depth_frac * height_m * rng.uniform(0.5, 1.0)
        cut = np.where((da < width) & (t > 0.08) & (t < 1.0 + apron_frac),
                       depth * np.clip(1 - da / width, 0, 1)
                       * np.clip(t / 0.3, 0, 1)
                       * np.where(t < 1, 1.0, 1 - (t - 1) / apron_frac),
                       0.0)
        ch_cut = np.maximum(ch_cut, cut)
    out = z.astype(np.float64) + prof + apron + flutes - ch_cut
    return out.astype(np.float32), dict(op="OP-CONE", n_channels=nch,
                                        height_m=height_m,
                                        radius_km=radius_km)
