"""agent_G2 (read-only): the calibrated sheets' range components on their FINAL Stage D surface: the hypsometry
(mean - base) / (envelope - base), the raw model's, and the bands (2-6 / 6-15 / 15-40 km) per big component."""
import json
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS))
import cearoi_f5_metrics_v1 as F5  # noqa: E402

RF = SCRIPTS.parent / "intermediates/rf1"
BANDS = ((2, 6), (6, 15), (15, 40))
for slug, gen, fld in (("ela_tarem", "mountain_lem_20260927_v2_ela_tarem", "uplift_field_20260927_v2_ela_tarem"),
                       ("kethara", "mountain_lem_20260927_v2_kethara", None)):
    L = RF / gen
    rep = json.loads((L / "report.json").read_text(encoding="utf-8"))
    part = rep["partition"]
    cls = np.load(RF / part / f"{slug}_partition.npz")["cls"]
    dom = np.load(L / f"{slug}_lem_domain.npy")
    zf = np.load(L / f"{slug}_lem.npy", mmap_mode="r"); zr = np.load(L / f"{slug}_lem_raw.npy", mmap_mode="r")
    step = rep["step_km"]
    lab, n = ndimage.label(cls == 4, np.ones((3, 3), bool))
    objs = ndimage.find_objects(lab)
    big = sorted([r for r in rep["rescale"] if r.get("scale")], key=lambda r: -r["px"])[:4]
    for r in big:
        i = r["comp"]; sl = objs[i - 1]
        S = (slice(max(0, sl[0].start - 40), sl[0].stop + 40), slice(max(0, sl[1].start - 40), sl[1].stop + 40))
        m = (lab[S] == i) & dom[S]
        z = np.asarray(zf[S]).astype(np.float64); zi = np.asarray(zr[S]).astype(np.float64)
        T = r["envelope"] - r["base"]
        b = F5.band_rms(z, step, BANDS, m)
        print(slug, dict(comp=i, px=int(m.sum()), scale=r["scale"], hyps_final=round((float(z[m].mean()) - r["base"]) / T, 3),
                         hyps_raw=round((float(zi[m].mean()) - r["base"]) / (r["p99_free"] - r["base"]), 3),
                         bands={k: round(v, 1) for k, v in b.items()}), flush=True)
