"""agent_G quick look: start | raw model | final for runs on one window at 1 km/px, + Norway at the build sampling."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure_lib as ML  # noqa: E402
import plates_fjord_review_v1 as PF  # noqa: E402

out = HERE / sys.argv[1]; runs = sys.argv[2:]
MK = np.load(HERE / "kethara_masks.npz")
nt = ML.nt_of("kethara")
import json
tiles = []
for run in runs:
    rep = json.loads((HERE / "runs" / run / "report.json").read_text(encoding="utf-8"))
    y0, x0, h, w = rep["window"]
    sy_r, sx_r = ML.row_steps(nt, y0, h, x0 + w / 2.0)
    wat = MK["water"][y0:y0 + h, x0:x0 + w]
    for f in ("kethara_lem_start.npy", "kethara_lem_raw.npy", "kethara_lem.npy"):
        z = np.load(HERE / "runs" / run / f)
        zi, (wi,), ins = ML.to_iso(z, float(np.median(sy_r)), sx_r, 1.0, [wat])
        im = PF.tint_shade(zi, wi, 1.0); im[~ins] = (230, 230, 230)
        tiles.append((f"{run} {f.split('_', 1)[1]}", im))
zn, land = ML.norway_native(1.88, 0.9)
zi, (wi,), ins = ML.to_iso(zn, 1.88, np.full(zn.shape[0], 0.9), 1.0, [~land])
tiles.append(("Norway @1.88x0.9 -> 1 km/px", PF.tint_shade(zi, wi, 1.0)))
Wt = sum(t[1].shape[1] + 8 for t in tiles); Ht = max(t[1].shape[0] for t in tiles) + 24
cv = Image.new("RGB", (Wt, Ht), (245, 245, 245)); d = ImageDraw.Draw(cv)
x = 0
for name, im in tiles:
    cv.paste(Image.fromarray(im), (x, 20)); d.text((x + 2, 4), name, fill=(0, 0, 0)); x += im.shape[1] + 8
cv.save(out)
print(out, cv.size)
