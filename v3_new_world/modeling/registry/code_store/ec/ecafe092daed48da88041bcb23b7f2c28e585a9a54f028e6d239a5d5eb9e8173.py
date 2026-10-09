"""agent_H: a quick look -- hillshade zooms of a run's start, raw model and final surface, plus fields (read-only).
python look.py RUN OUT.png [cy cx n f] [extra RUN ...]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

AG = Path(__file__).resolve().parent
sys.path.insert(0, str(AG))
from measure import load  # noqa: E402
from plate import hs  # noqa: E402

import cearoi_native_geom_v1 as G  # noqa: E402

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")


def main():
    name, out = sys.argv[1], sys.argv[2]
    cy, cx, n, f = (int(v) for v in sys.argv[3:7]) if len(sys.argv) > 6 else (200, 200, 100, 3)
    extra = sys.argv[7:]
    cmd, slug, fdir, (y0, x0, h, w), run, rep = load(name)
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    dy, dx = (float(v) for v in nt.step_km(float(np.asarray(nt.latlon(y0 + h / 2, x0 + w / 2)[0]))))
    sl = (slice(cy - n // 2, cy + n // 2), slice(cx - n // 2, cx + n // 2))
    ims = []
    for nm in [name] + extra:
        r = AG / "runs" / nm
        for key in (["start", "raw", ""] if nm == name else [""]):
            z = np.load(r / f"{slug}_lem{('_' + key) if key else ''}.npy").astype(np.float64)[sl]
            im = np.repeat(np.repeat(hs(z, dy, dx), f, 0), f, 1)
            ims.append((f"{nm} {key or 'final'} (relief {np.percentile(z, 99) - np.percentile(z, 1):.0f} m)", im))
    W = len(ims) * (n * f + 10) + 10
    cv = Image.new("RGB", (W, n * f + 40), (245, 245, 245)); d = ImageDraw.Draw(cv)
    for i, (lab, im) in enumerate(ims):
        cv.paste(Image.fromarray(im), (10 + i * (n * f + 10), 30))
        d.text((10 + i * (n * f + 10), 8), lab, fill=(0, 0, 0))
    cv.save(out)
    print("wrote", out)


if __name__ == "__main__":
    main()
