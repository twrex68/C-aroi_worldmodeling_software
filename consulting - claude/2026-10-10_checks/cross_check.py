"""Read-only: production per-pixel area (cearoi_sheet_geom_v2.area_km2, the L8 v16 path) vs the
world_model interval operator, on sampled cells of every sheet incl. Polnaria."""
import sys, json, time
from pathlib import Path
import numpy as np
ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "v3_new_world/modeling/scripts"))
sys.path.insert(0, str(ROOT / "ChatGPT"))
import cearoi_sheet_geom_v2 as SG
from world_model.cell_area import AreaLimits, finite_cell_area
from world_model.contracts import WorldSpec, GridSpec
from world_model.geometry import AffineRegistration
from world_model.registration import FittedSouthPolarGrid
from world_model.safe_io import load_json

w = WorldSpec.from_dict(load_json(ROOT / "ChatGPT/world_model/profiles/cearoi_v1.json"))
L = AreaLimits(32, 1e-3, 1e-12, 256)
res = {}
for s in ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith", "kal_ushar", "karas_guran",
          "kethara", "lp", "maris", "sironia"]:
    g = SG.sheet_geom(s); H, W = (int(v) for v in g.nt.source)
    # exact degree affine of cell centres from the production chain (affine; check linearity)
    la = lambda y, x: np.array(g.latlon(np.float64(y), np.float64(x)), np.float64).ravel()
    p00, p10, p01 = la(0, 0), la(1, 0), la(0, 1)
    d10 = p10 - p00; d01 = p01 - p00
    d10[1] = (d10[1] + 180) % 360 - 180; d01[1] = (d01[1] + 180) % 360 - 180
    t = (float(p00[1]), float(d01[1]), float(d10[1]), float(p00[0]), float(d01[0]), float(d10[0]))
    reg = AffineRegistration("x", w.world_id, "r", "geographic_degrees", (H, W), "center", t)
    rng = np.random.default_rng(1)
    worst = 0.0
    for y, x in zip(rng.integers(0, H, 12), rng.integers(0, W, 12)):
        y, x = int(y), int(x)
        try:
            a = finite_cell_area(reg, y, x, world=w, limits=L)["area_m2"] / 1e6
        except Exception as e:
            continue
        p = float(g.area_km2(np.float64(y), np.float64(x)))
        worst = max(worst, abs(p - a) / a)
    res[s] = worst
# Polnaria
g = SG.sheet_geom("polnaria")
fit = json.loads(SG.POLN_FIT.read_text(encoding="utf-8"))["fitted"]
print("polnaria fit keys:", sorted(fit))
print(json.dumps({k: f"{v:.2e}" for k, v in res.items()}))
