"""agent C: gradient statistics (per km) of cearoi_noise_v1.value_noise, unit-normalized and clipped as the helper
uses it, for candidate (scale_km, octaves), on the ET-1 region box shape. Chooses warp / fade-variation amplitudes
that keep the membership free of walls."""
import json
import sys
from pathlib import Path

import numpy as np

S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import c1_rough_regions_v1 as RR  # noqa: E402

shape = (822, 1090)
dy, dx = 1.933952312376362, 1.5920619027190677
px_km = 0.5 * (dy + dx)
out = {}
for sc, octv in ((30.0, 3), (40.0, 2), (60.0, 2), (90.0, 3), (120.0, 1), (120.0, 2)):
    n = RR._unit(shape, sc / px_km, "ela_tarem", "noise_gradient_test", int(sc), octaves=octv)
    gy = np.diff(n, axis=0) / dy; gx = np.diff(n, axis=1) / dx
    g = np.hypot(gy[:, :-1], gx[:-1, :])
    out[f"{sc:.0f}km_o{octv}"] = dict(grad_per_km_p50=round(float(np.median(g)), 4), p99=round(float(np.percentile(g, 99)), 4), max=round(float(g.max()), 4))
    print(sc, octv, out[f"{sc:.0f}km_o{octv}"])
Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1), encoding="utf-8")
