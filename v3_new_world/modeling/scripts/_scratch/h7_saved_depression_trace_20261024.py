"""Read-only exact check of saved lone depression locations.

REUSE CHECK: import the installed v50 lone_ring and _fill_from_edge;
do not duplicate or replace their scientific model or gate.
"""
import json
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage

scripts = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(scripts))
import l3_mountain_lem_v50 as model

root = scripts.parent
rf = root / "intermediates/rf1"
field = np.load(rf / "uplift_field_20261024_lp_native_windows_g53_g68_v33/lp_uplift_field.npz")
saved = rf / "mountain_lem_20261024_lp_configured_g53_five_v50"
y0, x0, h, w = 1536, 4480, 256, 128
area = np.s_[y0:y0+h, x0:x0+w]
cls = field["source_cls"][area]
dom = np.load(saved / "lp_lem_domain.npy", mmap_mode="r")
lab, nlab = ndimage.label(cls == 5, model.S8_)
local_yx = (1650-y0, 4525-x0)
cid = int(lab[local_yx])
assert cid > 0
sll = ndimage.find_objects(lab)[cid-1]
ss, m, ring = model.lone_ring(lab, cid, sll, cls, 2)
inner = ndimage.binary_dilation(m, model.S8_, 2) & ~m
reg = ndimage.binary_dilation(m, model.S8_, 2)
out = {"component": cid, "component_px": int(m.sum()), "global_window": [y0,x0,h,w]}
for label, filename in (("field_start",None),("start","lp_lem_start.npy"), ("raw","lp_lem_raw.npy"), ("fit","lp_lem.npy")):
    z = field["z_start"][area] if filename is None else np.load(saved / filename, mmap_mode="r")
    zi = np.asarray(z[ss], np.float64)
    dep = model._fill_from_edge(zi, reg) - zi
    row = {}
    for name, mask in (("crater",m & dom[ss]), ("moat",inner & dom[ss])):
        yy, xx = np.unravel_index(np.argmax(np.where(mask,dep,-np.inf)),dep.shape)
        row[name] = {"depth_m":round(float(dep[yy,xx]),2),
                     "global_yx":[int(y0+ss[0].start+yy),int(x0+ss[1].start+xx)],
                     "source_cls":int(cls[ss][yy,xx]),"domain":bool(dom[ss][yy,xx])}
    out[label] = row
print(json.dumps(out,indent=2))
