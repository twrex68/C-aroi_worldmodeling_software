"""agent_B2 scratch (D28 evidence): the texture-coherence probe (scripts/_s12_patchers/scratch_2026-09-26/
texture_coherence_probe.py, imported unchanged) on window outputs.
 (a) the probe as is: one 450x450 crop per run (the whole window, origin = the window corner) on its rough ground
     (10-km relief >= 400 m: mostly the lones / ranges in these windows), the record at the same crop, ETOPO at the
     build spacing;
 (b) a REGION variant (same code path, the probe's coherence field) restricted to the bound-region cells (resampled with
     the crop) with 10-km relief >= REL_MIN_REGION (100 m), and ETOPO recomputed with the same relief threshold.

    python texture.py <window name> <y0> <x0> <run> [<run> ...]
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

SP = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_B2")
SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS / "_s12_patchers" / "scratch_2026-09-26"))
import texture_coherence_probe as TP  # noqa: E402

RF = TP.RF
SLUG = "ela_tarem"
REL_MIN_REGION = 100.0
wname, y0, x0 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
runs = sys.argv[4:]
site = [(wname, y0 + 225, x0 + 225)]
out = dict(window=[y0, x0, 450, 450], probe="texture_coherence_probe.build_crops(size=450, origin=window corner)", build={}, region_variant={})
rec_path = RF / "partition_20260925_v17e_ela_tarem" / f"{SLUG}_elev_feathered.npy"
b, s = TP.build_crops(rec_path, SLUG, site, size=450, origin=(0, 0))
out["build"]["record"] = b[wname]
paths = {"record": None}
for r in runs:
    b, s = TP.build_crops(SP / "runs" / r / f"{SLUG}_lem.npy", SLUG, site, size=450, origin=(y0, x0))
    out["build"][r] = b[wname]
out["etopo_at_build_spacing_km"] = round(s, 3)
out["etopo"] = TP.etopo(s)

# (b) the region variant
F = np.load(RF / "uplift_field_20260926_v5_ela_tarem" / f"{SLUG}_uplift_field.npz")
sw = (slice(y0, y0 + 450), slice(x0, x0 + 450))
reg = (F["upl_group"][sw] >= 40000)
gxx, gyy = out["build"]["record"]["km_px"]
ss = max(gxx, gyy)


def region_stats(z):
    zi = TP.iso_resample(z, gyy, gxx, ss)
    mi = ndimage.zoom(reg.astype(np.float32), (zi.shape[0] / 450.0, zi.shape[1] / 450.0), order=0) > 0.5
    mi = mi[:zi.shape[0], :zi.shape[1]]
    hp = zi - ndimage.gaussian_filter(zi, TP.HP_KM / ss)
    gy, gx = np.gradient(hp)
    w = TP.WIN_KM / ss
    jxx = ndimage.gaussian_filter(gx * gx, w); jyy = ndimage.gaussian_filter(gy * gy, w); jxy = ndimage.gaussian_filter(gx * gy, w)
    coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / np.maximum(jxx + jyy, 1e-9)
    n = max(3, int(round(TP.REL_KM / ss)))
    rel = ndimage.maximum_filter(zi, n) - ndimage.minimum_filter(zi, n)
    m = mi & (rel >= REL_MIN_REGION)
    bb = max(3, int(round(TP.WIN_KM / ss)))
    m[:bb] = m[-bb:] = False; m[:, :bb] = m[:, -bb:] = False
    if m.sum() < 200:
        return dict(n=int(m.sum()))
    q = np.percentile(coh[m], [25, 50, 75])
    return dict(n=int(m.sum()), coh_p25=round(float(q[0]), 3), coh_p50=round(float(q[1]), 3), coh_p75=round(float(q[2]), 3),
                rel10km_p50=round(float(np.median(rel[m])), 0), hp_rms_m=round(float(np.sqrt(np.mean(hp[m] ** 2))), 1))


zr = np.load(rec_path, mmap_mode="r")[sw].astype(np.float64)
out["region_variant"]["record"] = region_stats(zr)
for r in runs:
    out["region_variant"][r] = region_stats(np.load(SP / "runs" / r / f"{SLUG}_lem.npy").astype(np.float64))
TP.REL_MIN = REL_MIN_REGION
out["etopo_rel_min_100"] = {k: dict(coh_p50=v["coh_p50"], rel_p50=v["rel_p50"]) for k, v in TP.etopo(s).items()}
(SP / "runs" / f"texture_{wname}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print("probe (whole window, rough >= 400 m):", {k: (v.get("coh_p50"), v.get("rel_p50"), v.get("axis_lock"), v.get("rough_share")) for k, v in out["build"].items()})
print("region variant (region & 10-km relief >= 100 m):", out["region_variant"])
print("etopo (>=400):", {k: v["coh_p50"] for k, v in out["etopo"].items()})
print("etopo (>=100):", {k: v["coh_p50"] for k, v in out["etopo_rel_min_100"].items()})
