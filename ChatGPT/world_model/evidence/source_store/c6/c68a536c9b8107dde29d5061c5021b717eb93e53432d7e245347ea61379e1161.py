"""OP-NOISE v1 (S8 plan Phase 4; handoff §4.1): seeded, smoothly interpolated
noise and block-field upsampling. Kills the kron checkerboard everywhere it
is consumed — `np.kron(block_field, ones((B, B)))` produces C0-discontinuous
plateaus whose edges survive every downstream operator; both helpers here are
C1-smooth.

- value_noise(shape, scale_px, *seed_keys, octaves, persistence): fractal
  value noise. Each octave is a Gaussian lattice at spacing scale_px/2^k,
  cubic-spline interpolated to full resolution (scipy zoom, order 3),
  weighted by persistence^k. Deterministic via cearoi_seeds_v1 (the octave
  index is part of the seed key). Output normalized to zero mean, unit std.
- smooth_upsample(block_field, block_px, out_shape): the kron REPLACEMENT
  for block-level fields (districts, structure, recipes): cubic
  interpolation through block centers, clamped to the input range so no
  overshoot invents values outside the blocks' span.

Both are pure functions of their arguments — safe to call anywhere without
generation bookkeeping. Fixtures: test_cearoi_noise_v1.py.
"""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_seeds_v1 as SS

PROJECT_SEED = 20260918


def value_noise(shape, scale_px, *seed_keys, octaves=1, persistence=0.5,
                periodic_x=False):
    """Seeded value noise.

    `periodic_x=False` is the ORIGINAL behaviour and remains the default,
    because the approved terrain generations were built on it and must
    reproduce bit-for-bit. Do not change it.

    `periodic_x=True` (added 2026-09-22 for debt D13) makes the field wrap in
    longitude. The original path zooms a lattice with `mode="nearest"` and
    crops, so column 0 and column W-1 are drawn from uncorrelated lattice
    nodes and the field steps across the 0/360 seam. On a GLOBAL raster that
    is a real defect: bed v5 carried a 358 m mean jump there and bed v6, once
    the trench far-field fix stopped flattening it, showed 538 m.

    The periodic path picks a lattice width that divides W exactly, tiles it
    three times, zooms, and takes the middle copy. Because the tiling repeats
    the same nodes, the result is exactly periodic with period W, and the
    interpolant is smooth across the seam rather than merely continuous.
    """
    H, W = shape
    out = np.zeros((H, W), np.float64)
    amp = 1.0
    total = 0.0
    for k in range(octaves):
        s = max(2.0, scale_px / (2 ** k))
        gh = int(np.ceil(H / s)) + 3
        rng = SS.rng(PROJECT_SEED, "noise-v1", *seed_keys, k)
        if periodic_x:
            gw = max(2, int(round(W / s)))
            s_x = W / gw                       # exact: gw * s_x == W
            lattice = rng.standard_normal((gh, gw))
            tiled = np.concatenate([lattice, lattice, lattice], axis=1)
            up = ndimage.zoom(tiled, (s, s_x), order=3, prefilter=True,
                              grid_mode=True, mode="nearest")
            out += amp * up[:H, W:W + W]       # the middle copy
        else:
            gw = int(np.ceil(W / s)) + 3
            lattice = rng.standard_normal((gh, gw))
            up = ndimage.zoom(lattice, s, order=3, prefilter=True,
                              grid_mode=True, mode="nearest")
            out += amp * up[:H, :W]
        total += amp
        amp *= persistence
    out /= total
    sd = out.std()
    if sd > 0:
        out = (out - out.mean()) / sd
    return out.astype(np.float32)


def smooth_upsample(block_field, block_px, out_shape=None):
    """C1 replacement for np.kron(block_field, ones((B, B))). Interpolates
    through block centers (cubic), clamps to the blocks' own range."""
    bf = np.asarray(block_field, np.float64)
    up = ndimage.zoom(bf, block_px, order=3, prefilter=True,
                      grid_mode=True, mode="nearest")
    if out_shape is not None:
        H, W = out_shape
        pad_h, pad_w = max(0, H - up.shape[0]), max(0, W - up.shape[1])
        if pad_h or pad_w:
            up = np.pad(up, ((0, pad_h), (0, pad_w)), mode="edge")
        up = up[:H, :W]
    return np.clip(up, bf.min(), bf.max()).astype(np.float32)
