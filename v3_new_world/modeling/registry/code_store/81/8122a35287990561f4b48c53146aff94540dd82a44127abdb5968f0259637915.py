"""Scratch probe (2026-09-26): the PARALLEL-SCRATCH index of built mountain terrain against the ETOPO anchors.

Spec point 4 ("no carpet of parallel scratches"). The index is the structure-tensor COHERENCE of the high-pass relief:
parallel gullies give coherence near 1; a branching (dendritic) texture gives a low value. Everything is compared on
an ISOTROPIC grid at the build's spacing (ETOPO is prefiltered and resampled to it), on rough ground only (10-km relief
>= 400 m). A second number, the AXIS LOCK, is the share of oriented texture energy within +-5 deg of the build's own
pixel axes and diagonals, over the uniform expectation (1 = no grid imprint); it is measured in pixel space.

    python texture_coherence_probe.py <heights.npy> <slug> [name:y:x ...]
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS))
import cearoi_erosion_v6 as E5  # noqa: E402
import cearoi_metric_v1 as M  # noqa: E402
import cearoi_native_geom_v1 as G  # noqa: E402

RF = SCRIPTS.parent / "intermediates/rf1"
ETOPO = RF / "etopo2022_windows_20260924_v1"
HP_KM, WIN_KM, REL_KM, REL_MIN = 6.0, 8.0, 10.0, 400.0
ETOPO_DY = (1.0 / 120.0) * 111.195


def iso_resample(z, dy, dx, s):
    """Prefilter and resample to an isotropic grid of spacing s km."""
    sig = (max(0.0, 0.5 * s / dy - 0.25), max(0.0, 0.5 * s / dx - 0.25))
    zf = ndimage.gaussian_filter(z.astype(np.float64), sig) if max(sig) > 0 else z.astype(np.float64)
    return ndimage.zoom(zf, (dy / s, dx / s), order=1)


def coherence_stats(z, s):
    hp = z - ndimage.gaussian_filter(z, HP_KM / s)
    gy, gx = np.gradient(hp)
    w = WIN_KM / s
    jxx = ndimage.gaussian_filter(gx * gx, w); jyy = ndimage.gaussian_filter(gy * gy, w); jxy = ndimage.gaussian_filter(gx * gy, w)
    tr = jxx + jyy
    coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / np.maximum(tr, 1e-9)
    n = max(3, int(round(REL_KM / s)))
    rel = ndimage.maximum_filter(z, n) - ndimage.minimum_filter(z, n)
    m = (z > 0) & (rel >= REL_MIN)
    b = max(3, int(round(WIN_KM / s)))
    m[:b] = m[-b:] = False; m[:, :b] = m[:, -b:] = False
    if m.sum() < 200:
        return None
    q = np.percentile(coh[m], [25, 50, 75])
    return dict(coh_p25=round(float(q[0]), 3), coh_p50=round(float(q[1]), 3), coh_p75=round(float(q[2]), 3),
                rough_share=round(float(m.mean()), 3), rel_p50=round(float(np.median(rel[m])), 0))


def axis_lock(z, mask):
    """Pixel-space texture orientation: energy within +-5 deg of 0/45/90/135 over the uniform expectation."""
    zf = z.astype(np.float64)
    hp = zf - ndimage.gaussian_filter(zf, 4)
    gy, gx = np.gradient(hp)
    jxx = ndimage.gaussian_filter(gx * gx, 3); jyy = ndimage.gaussian_filter(gy * gy, 3); jxy = ndimage.gaussian_filter(gx * gy, 3)
    lam = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2)
    th = (np.degrees(0.5 * np.arctan2(2 * jxy, jxx - jyy)) + 180.0) % 180.0   # gradient direction; texture runs across it
    d = np.abs(((th + 22.5) % 45.0) - 22.5)
    wgt = lam[mask]
    near = (d[mask] <= 5.0)
    return round(float((wgt * near).sum() / max(wgt.sum(), 1e-9) / (40.0 / 180.0)), 3)


def build_crops(path, slug, sites, size=500, origin=(0, 0)):
    z = np.load(path, mmap_mode="r")
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape
    out = {}
    for name, yc, xc in sites:
        y0, x0 = yc - size // 2, xc - size // 2
        zc = np.asarray(z[y0 - origin[0]:y0 - origin[0] + size, x0 - origin[1]:x0 - origin[1] + size], dtype=np.float64)
        lat = c0 + np.add.outer(cy * np.arange(y0, y0 + size, dtype=np.float64), cx * np.arange(x0, x0 + size, dtype=np.float64))
        g = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat)
        gxx, gyy = float(np.asarray(g["gxx"]).mean()), float(np.asarray(g["gyy"]).mean())
        s = max(gxx, gyy)
        zi = iso_resample(zc, gyy, gxx, s)
        st = coherence_stats(zi, s)
        n = max(3, int(round(REL_KM / min(gxx, gyy))))
        rel = ndimage.maximum_filter(zc, n) - ndimage.minimum_filter(zc, n)
        m = (zc > 0) & (rel >= REL_MIN)
        m[:12] = m[-12:] = False; m[:, :12] = m[:, -12:] = False
        if st is not None:
            st["axis_lock"] = axis_lock(zc, m) if m.sum() > 200 else None
        out[name] = dict(km_px=[round(gxx, 3), round(gyy, 3)], **(st or {}))
    return out, s


def etopo(s):
    out = {}
    for f in sorted(ETOPO.glob("*.npz")):
        d = np.load(f)
        z = d["z"].astype(np.float64); lat = float(np.mean(d["lat"]))
        dx = ETOPO_DY * np.cos(np.radians(lat))
        zi = iso_resample(z, ETOPO_DY, dx, s)
        st = coherence_stats(zi, s)
        if st is not None:
            out[f.stem] = st
    return out


if __name__ == "__main__":
    path, slug = sys.argv[1], sys.argv[2]
    sites = [(a.split(":")[0], int(a.split(":")[1]), int(a.split(":")[2])) for a in sys.argv[3:]]
    b, s = build_crops(path, slug, sites)
    e = etopo(s)
    print(json.dumps(dict(build=b, etopo_at_build_spacing_km=round(s, 3), etopo=e), indent=1))
