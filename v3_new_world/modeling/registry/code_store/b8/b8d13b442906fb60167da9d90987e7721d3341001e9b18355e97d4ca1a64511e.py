"""Agent K: the feather-fix BEFORE / AFTER plates, one per island: a 280 x 280 km coast window at native 1 km for each of
the four variants of k40 (V0 = production core v3 4 px; V1 core v3 8 km; V2 core v4 4 px; V3 core v4 8 km), the pre-feather
outline in black; the island overview with the window box; the k40 numbers.
    python k41_feather_plates.py <k40 out dir> <plates dir> <suffix>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

D, PL, SUF = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
PL.mkdir(parents=True, exist_ok=True)
F = {s: ImageFont.truetype("C:/Windows/Fonts/arial.ttf", s) for s in (12, 13, 14)}
FB = {s: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", s) for s in (14, 16, 18)}
z = np.load(D / "k40_variants.npz")
R = json.loads((D / "k40_feather_fix.json").read_text(encoding="utf-8"))["variants"]
pre = z["pre"]
VAR = ["V0_core3_floor4px", "V1_core3_floor8km", "V2_core4_floor4px", "V3_core4_floor8km"]
LAB = {"V0_core3_floor4px": "V0 production: core v3, floor 4 px", "V1_core3_floor8km": "V1 core v3, floor 8 km",
       "V2_core4_floor4px": "V2 core v4 (neck-only holds), floor 4 px  [RECOMMENDED]", "V3_core4_floor8km": "V3 core v4, floor 8 km"}
ISL = {1: ("W-ISL-01 Titha", "w_isl_01_titha"), 5: ("W-ISL-05 Mon Alar", "w_isl_05_mon_alar"), 2: ("W-ISL-02", "w_isl_02"),
       3: ("W-ISL-03 (+04)", "w_isl_03"), 6: ("W-ISL-06", "w_isl_06")}
WIN = 160
Z = 3
for iid, (nm, slug) in ISL.items():
    m = pre == iid
    edge = m & ~ndimage.binary_erosion(m)
    # the window: centred on the coast pixel where V0 and V2 differ most within 140 km (the busiest stretch)
    dif = ((z["V0_core3_floor4px"] == iid) ^ (z["V2_core4_floor4px"] == iid)).astype(np.float32)
    dens = ndimage.uniform_filter(dif, size=WIN // 2) * edge
    cy, cx = np.unravel_index(int(np.argmax(dens)), dens.shape)
    y0 = int(np.clip(cy - WIN // 2, 0, pre.shape[0] - WIN)); x0 = int(np.clip(cx - WIN // 2, 0, pre.shape[1] - WIN))
    tiles = []
    for v in VAR:
        p = z[v][y0:y0 + WIN, x0:x0 + WIN] == iid
        q = m[y0:y0 + WIN, x0:x0 + WIN]
        rgb = np.full((WIN, WIN, 3), (205, 226, 240), np.uint8)
        rgb[p & q] = (170, 205, 150)
        rgb[p & ~q] = (30, 110, 40)
        rgb[~p & q] = (225, 110, 40)
        im = Image.fromarray(rgb).resize((WIN * Z, WIN * Z), Image.NEAREST)
        d = ImageDraw.Draw(im)
        r = R[v]
        isl = r["islands"][slug]
        d.rectangle([0, 0, WIN * Z, 52], fill=(255, 255, 250))
        d.text((4, 2), LAB[v], font=FB[14], fill=(0, 0, 0))
        d.text((4, 20), f"shore weight mean {r['weight_on_shore']['mean']:.2f}, w<0.5 on {100 * r['weight_on_shore']['share_below_half']:.0f}%; "
                        f"realized RMS {r['realized_displacement_km']['rms_all']:.2f} km, max {r['realized_displacement_km']['max_abs']:.1f}", font=F[12], fill=(0, 0, 0))
        d.text((4, 36), f"this island: coast +{isl['coast_growth_pct']:.1f}%, area {isl['area_change_km2']:+.1f} km2; topology "
                        f"{'OK' if r['topology']['ok'] else 'RED'} in {r['topology']['rounds']} rounds", font=F[12], fill=(0, 0, 0))
        d.line([(10, WIN * Z - 14), (10 + 50 * Z, WIN * Z - 14)], fill=(0, 0, 0), width=3)
        d.text((12, WIN * Z - 32), "50 km", font=F[12], fill=(0, 0, 0))
        tiles.append(im)
    # whole-island overviews, V0 and V2: block max-pooled (any land lost in the block -> orange, else any gained -> dark green)
    ys, xs = np.nonzero(m)
    oy0, oy1, ox0, ox1 = max(0, ys.min() - 20), min(pre.shape[0], ys.max() + 21), max(0, xs.min() - 20), min(pre.shape[1], xs.max() + 21)
    s = max(1, int(np.ceil(max((oy1 - oy0) / 460, (ox1 - ox0) / 690))))
    hh, ww = (oy1 - oy0) // s, (ox1 - ox0) // s
    ovs = []
    for v in ("V0_core3_floor4px", "V2_core4_floor4px"):
        pp = z[v][oy0:oy0 + hh * s, ox0:ox0 + ww * s] == iid
        qq = m[oy0:oy0 + hh * s, ox0:ox0 + ww * s]
        blk = lambda a: a.reshape(hh, s, ww, s)
        lost = blk(~pp & qq).any(axis=(1, 3)); gain = blk(pp & ~qq).any(axis=(1, 3)); land = blk(qq).mean(axis=(1, 3)) >= 0.5
        ov = np.full((hh, ww, 3), (205, 226, 240), np.uint8)
        ov[land] = (170, 205, 150); ov[gain] = (30, 110, 40); ov[lost] = (225, 110, 40)
        oim = Image.fromarray(ov)
        od = ImageDraw.Draw(oim)
        od.rectangle([(x0 - ox0) / s, (y0 - oy0) / s, (x0 + WIN - ox0) / s, (y0 + WIN - oy0) / s], outline=(200, 0, 0), width=2)
        ovs.append(oim)
    gap = 10
    Wp = 2 * WIN * Z + 3 * gap + ovs[0].size[0] + gap
    Hp = 70 + 2 * WIN * Z + 3 * gap
    plate = Image.new("RGB", (max(Wp, 1700), max(Hp, 2 * ovs[0].size[1] + 140)), (248, 246, 240))
    dp = ImageDraw.Draw(plate)
    dp.text((10, 8), f"FEATHER FIX (Agent K, v3) — {nm}: the R86-1 2x feather, four variants, one pre-feather outline; "
                     f"native 1 km, a 160 km window (red box); light green kept land, dark green land gained, orange land lost", font=FB[16], fill=(0, 0, 0))
    dp.text((10, 32), f"target: A_rms {R['V0_core3_floor4px']['a_rms_target_km']} km, A_peak {R['V0_core3_floor4px']['a_peak_target_km']} km; the field "
                      f"A_peak tanh(A_rms n / A_peak) has an unattenuated shore RMS of {R['V0_core3_floor4px']['field_on_shore_km']['unattenuated_rms']} km "
                      f"(the tanh bound) — the realized RMS is measured against it", font=F[13], fill=(30, 30, 30))
    for i, t in enumerate(tiles):
        plate.paste(t, (gap + (i % 2) * (WIN * Z + gap), 60 + gap + (i // 2) * (WIN * Z + gap)))
    ox = 2 * (WIN * Z + gap) + gap
    yy = 60 + gap
    for oim, lab in zip(ovs, ("V0 production (core v3)", "V2 recommended (core v4)")):
        dp.text((ox, yy), f"{nm}, whole island, {lab}: a {s} km block shows any loss (orange) / gain (dark green)", font=F[12], fill=(0, 0, 0))
        plate.paste(oim, (ox, yy + 16))
        yy += oim.size[1] + 30
    p = PL / f"stageH_feather_fix_{slug}_{SUF}.png"
    plate.save(p)
    print(p, plate.size)
