"""Scratch unit test (agent C): the region memberships of c1_rough_regions_v1 on Ela Tarem, timed and rendered, plus
the max-not-sum and water checks on the per-province memberships."""
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import c1_rough_provinces_v1 as RP  # noqa: E402
import c1_rough_regions_v1 as RR  # noqa: E402

OUT = Path(__file__).resolve().parent
slug = "ela_tarem"
RB = RR.load_bindings(OUT / "rough_region_bindings_et_v1.json", slug)
PV = RP.recompute(slug)
P = np.load(RP.RF / PV["partition"] / f"{slug}_partition.npz"); cls = P["cls"]; lake = P["lake_id"] > 0
water = np.isin(cls, (0, 1, 2, 3)) | lake
H, W = cls.shape
M = np.zeros((H, W), np.float32); I = np.zeros((H, W), np.int16)
rep = []
for ri, reg in enumerate(RB["regions"], 1):
    t0 = time.perf_counter()
    R = RR.membership(slug, PV, reg, water, lake, RB["kinds"])
    y0, y1, x0, x1 = R["bbox"]
    b = R["m"] > M[y0:y1, x0:x1]
    M[y0:y1, x0:x1][b] = R["m"][b]; I[y0:y1, x0:x1][b] = ri
    st = R["stats"]; st["seconds"] = round(time.perf_counter() - t0, 1)
    st["m_on_water"] = int((R["m"][water[y0:y1, x0:x1]] > 0).sum())
    rep.append(st)
    print(st, flush=True)
np.savez_compressed(OUT / "test_membership_et.npz", m=M, i=I)
f = 4
im = np.full((H // f, W // f, 3), 235, np.uint8)
mm = M[::f, ::f][:H // f, :W // f]; ii = I[::f, ::f][:H // f, :W // f]; ww = water[::f, ::f][:H // f, :W // f]
cols = np.array([[235, 235, 235], [200, 60, 40], [40, 120, 200], [60, 160, 60]], np.float32)
base = np.array([235, 235, 235], np.float32)
im = (base[None, None, :] * (1 - mm[..., None]) + cols[ii] * mm[..., None]).astype(np.uint8)
im[ww] = (120, 160, 205)
Image.fromarray(im).save(OUT / "test_membership_et.png")
json.dump(rep, open(OUT / "test_membership_et.json", "w"), indent=1)
