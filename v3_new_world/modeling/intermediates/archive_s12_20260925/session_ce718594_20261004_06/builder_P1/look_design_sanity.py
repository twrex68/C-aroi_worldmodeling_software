import numpy as np
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
d = np.load(HERE / "control_design.npz")
z0 = d["z_start_original"]; z1 = d["z_start_edited"]; delta = d["delta_z_start"]

def norm_img(a, lo=None, hi=None):
    lo = np.percentile(a, 1) if lo is None else lo
    hi = np.percentile(a, 99) if hi is None else hi
    x = np.clip((a - lo) / max(hi - lo, 1e-6), 0, 1)
    return (x * 255).astype(np.uint8)

Image.fromarray(norm_img(z0), "L").save(HERE / "sanity_z0.png")
Image.fromarray(norm_img(z1, lo=z0.min(), hi=z0.max()), "L").save(HERE / "sanity_z1_samescale.png")
dd = delta.copy()
m = np.abs(dd).max()
disp = ((dd / max(m,1e-6)) * 0.5 + 0.5)
Image.fromarray((disp*255).astype(np.uint8), "L").save(HERE / "sanity_delta.png")
print("z0 min/max", z0.min(), z0.max())
print("z1 min/max", z1.min(), z1.max())
print("delta min/max", delta.min(), delta.max())
print("shape", z0.shape)
