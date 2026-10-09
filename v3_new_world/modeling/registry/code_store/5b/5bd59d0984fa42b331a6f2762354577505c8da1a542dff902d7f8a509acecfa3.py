"""L4/L5 review plate: wind belts, stress curl, and the barotropic
streamfunction — plus the friction sensitivity that decides whether this
solver can carry the heat budget.

Publishes `l4_l5_currents_plate_v1.png` and folds the sensitivity finding
into the L4 report.
"""
import json
import sys
import textwrap
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_metric_v1 as M

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
L4G = RF / "l4_currents_20260921_v1"
L5G = RF / "l5_winds_20260921_v1"
PUB = PROJECT / "Review/overlays and ai output"
OUT = PUB / "l4_l5_currents_plate_v1.png"

SENS = [(3.0e-6, 358, 1.40, 24.0, 86.0), (1.0e-6, 119, 0.47, 50.3, 165.9),
        (3.0e-7, 36, 0.14, 93.8, 358.3), (1.0e-7, 12, 0.05, 266.9, 538.5)]
INK = (24, 28, 34)


def font(n, sz):
    for c in (n, "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(c, sz)
        except OSError:
            continue
    return ImageFont.load_default()


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    d = np.load(L4G / "psi_annual.npz")
    psi, land, lat, lon = d["psi"], d["land"], d["lat"], d["lon"]
    w = np.load(L5G / "l5_winds_v1.npz")
    rep4 = json.loads((L4G / "report.json").read_text(encoding="utf-8"))
    H, W = land.shape
    SV = 1e6

    UP = 5
    mw, mh = W * UP, H * UP
    pad_l, pad_t, gap = 250, 150, 30
    prof_w = 200
    cw = pad_l + mw + gap + prof_w + 40
    ch = pad_t + mh + 430
    canvas = Image.new("RGB", (cw, ch), (250, 249, 246))
    dr = ImageDraw.Draw(canvas)
    f_t, f_h, f_s = font("arialbd.ttf", 30), font("arial.ttf", 18), \
        font("arial.ttf", 15)

    # ---- streamfunction field ----
    p = psi / SV
    lim = float(np.nanpercentile(np.abs(p[~land]), 99))
    img = np.zeros((H, W, 3), np.uint8)
    t = np.clip(p / max(lim, 1e-6), -1, 1)
    img[..., 0] = np.clip(128 + 127 * t, 0, 255)
    img[..., 1] = np.clip(128 - 60 * np.abs(t), 0, 255)
    img[..., 2] = np.clip(128 - 127 * t, 0, 255)
    img[land] = (105, 115, 95)
    base = Image.fromarray(img).resize((mw, mh), Image.LANCZOS)
    canvas.paste(base, (pad_l, pad_t))

    # contours of psi
    step = max(10.0, round(lim / 8 / 10) * 10)
    for lev in np.arange(-lim, lim + step, step):
        m = (np.abs(p - lev) < step * 0.12) & (~land)
        ys, xs = np.nonzero(m)
        for y, x in zip(ys, xs):
            dr.point((pad_l + x * UP + UP // 2, pad_t + y * UP + UP // 2),
                     (250, 250, 250))

    for la in (-75, -60, -45, -30, -15, 0, 15, 30, 45, 60, 75):
        y = int((M.WORLD_LAT_MAX - la) / (2 * M.WORLD_LAT_MAX) * mh) + pad_t
        dr.line([(pad_l, y), (pad_l + mw, y)], (255, 255, 255), 1)
        dr.text((pad_l - 32, y - 8), f"{la:+d}", (70, 78, 86), font=f_s)
    for lo in range(0, 360, 60):
        x = int(lo / 360 * mw) + pad_l
        dr.line([(x, pad_t), (x, pad_t + mh)], (255, 255, 255), 1)
        dr.text((x + 3, pad_t + 3), f"{lo}E", (245, 245, 245), font=f_s)

    # ---- wind profile strip ----
    px0 = pad_l + mw + gap
    u = w["u_annual"]
    lat_f = w["lat"]
    umax = float(np.abs(u).max())
    dr.rectangle([px0, pad_t, px0 + prof_w, pad_t + mh], outline=(180, 186, 194))
    zero_x = px0 + prof_w // 2
    dr.line([(zero_x, pad_t), (zero_x, pad_t + mh)], (150, 156, 164), 1)
    prev = None
    for i, la in enumerate(lat_f):
        y = int((M.WORLD_LAT_MAX - la) / (2 * M.WORLD_LAT_MAX) * mh) + pad_t
        x = zero_x + int(u[i] / umax * (prof_w // 2 - 6))
        if prev:
            dr.line([prev, (x, y)], (40, 90, 170), 2)
        prev = (x, y)
    dr.text((px0 + 6, pad_t - 26), "L5 zonal wind u (m/s)", INK, font=f_s)
    dr.text((px0 + 4, pad_t + mh + 4), f"easterly  0  westerly (±{umax:.0f})",
            (90, 96, 104), font=f_s)
    for la, tag in ((42.5, "westerly max"), (-42.5, "westerly max"),
                    (24.6, "calm belt"), (-24.6, "calm belt"),
                    (20.8, "Hadley term."), (-20.8, "Hadley term.")):
        y = int((M.WORLD_LAT_MAX - la) / (2 * M.WORLD_LAT_MAX) * mh) + pad_t
        dr.line([(px0, y), (px0 + prof_w, y)], (200, 120, 60), 1)
        dr.text((px0 + prof_w + 4, y - 8), tag, (170, 100, 50), font=f_s)

    # ---- titles ----
    dr.text((pad_l - 200, 18), "Cëaroi — L5 WINDS + L4 BAROTROPIC CURRENTS",
            INK, font=f_t)
    r = rep4["results"]["annual"]
    dr.text((pad_l - 200, 58),
            f"barotropic Stommel on bed v5 · {rep4['grid'][0]}×{rep4['grid'][1]} · "
            f"r = {rep4['r_friction_s']:.0e} s⁻¹ · island rule ON "
            f"({rep4['n_island_constants']} island constants) · ψ "
            f"{r['psi_min_Sv']:+.0f}…{r['psi_max_Sv']:+.0f} Sv · "
            f"red = clockwise, blue = anticlockwise",
            (60, 66, 74), font=f_h)
    dr.text((pad_l - 200, 84),
            "Hadley terminus 20.8° derived from Ω·a (canon 21.3 — CONFIRMED) · "
            "westerly max 42.5° (canon 35–50 — CONFIRMED) · calm belt 24.6° "
            "(canon's provisional ~31° SUPERSEDED)",
            (40, 110, 60), font=f_h)
    dr.text((pad_l - 200, 110),
            "Geography checked before any brake: southern corridor wraps at "
            "every latitude −40…−70; north CLOSED above +55° (canon: land "
            "closes every circle 50–78°N — CONFIRMED). No artificial brake "
            "imposed.", (60, 66, 74), font=f_h)

    # ---- the finding ----
    ly = pad_t + mh + 24
    dr.text((40, ly), "THE FINDING — this solver cannot carry the heat budget "
            "on its own", (170, 40, 40), font=font("arialbd.ttf", 21))
    ly += 30
    body = ("A single-parameter linear Stommel model cannot reproduce canon's "
            "ACC and gyre transports at the same time on this geography. "
            "Friction r is the only knob, and it moves both — in the same "
            "direction, at different rates:")
    for line in textwrap.wrap(body, 150):
        dr.text((40, ly), line, (60, 66, 74), font=f_h)
        ly += 22
    ly += 8
    dr.text((60, ly), f"{'r (s⁻¹)':>10}  {'Stommel layer':>14}  "
            f"{'grid cells':>11}  {'ACC (Sv)':>10}  {'N-subtropical (Sv)':>19}",
            INK, font=f_h)
    ly += 24
    for rr, ds, cells, acc, gy in SENS:
        note = ""
        if abs(acc - 232) < 45:
            note = "  ← ACC ≈ canon, but the gyre is 4× canon"
        if abs(gy - 120) < 45:
            note = "  ← gyre ≈ canon, but the ACC is 8× too small"
        dr.text((60, ly), f"{rr:>10.0e}  {ds:>11d} km  {cells:>11.2f}  "
                f"{acc:>10.1f}  {gy:>19.1f}{note}",
                (150, 40, 40) if note else (60, 66, 74), font=f_h)
        ly += 22
    ly += 10
    for line in textwrap.wrap(
            "Canon (ACC 232 Sv, N subtropical 120 Sv) was not produced by a "
            "Stommel model — canon_final/03 records a Sverdrup+Munk solve "
            "with an explicit form-drag brake (R_CHAN = 1.47e-6). Physical "
            "bottom friction is r ≈ 3–9×10⁻⁸ s⁻¹, at which the western "
            "boundary layer is under a twentieth of a grid cell — so every r "
            "that gives a credible ACC leaves the gyres grid-limited rather "
            "than physical. What IS trustworthy here: the circulation "
            "pattern, and the southern subtropical gyre at 78 Sv against "
            "canon's 75.", 150):
        dr.text((40, ly), line, (60, 66, 74), font=f_h)
        ly += 22

    PUB.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT)

    rep4["friction_sensitivity"] = {
        "why": "diagnosis for the author's decision, NOT a fit to canon "
               "(master prompt §2 empirical-sweep clause: present the range "
               "and the criterion, then wait)",
        "physical_bottom_friction_s": "3e-8 to 9e-8 (Cd*|u|/H, Cd 2.5e-3, "
                                      "|u| 0.05-0.15 m/s, H 4000 m)",
        "table": [{"r": rr, "stommel_layer_km": ds, "grid_cells": cells,
                   "ACC_Sv": acc, "N_subtropical_Sv": gy}
                  for rr, ds, cells, acc, gy in SENS],
        "conclusion": "no single r reproduces both canon numbers: at r giving "
                      "ACC~232 the subtropical gyre is ~4x canon; at r giving "
                      "the gyre~120 the ACC is ~8x too small. Canon came from "
                      "a Sverdrup+Munk solve with a form-drag brake "
                      "(R_CHAN=1.47e-6), not from Stommel.",
        "recommendation": "upgrade to Sverdrup + Munk lateral viscosity on a "
                          "finer grid before this layer feeds a heat budget; "
                          "the skill flags exactly this ('don't stop at "
                          "barotropic if the next layer needs SST or "
                          "boundary-current detail')",
        "trustworthy_now": ["circulation pattern and gyre polarity",
                            "S subtropical gyre 78 Sv vs canon 75",
                            "the geography checks (corridor wraps; north "
                            "closed above +55)"],
    }
    rep4["date_updated"] = str(date.today())
    (L4G / "report.json").write_text(json.dumps(rep4, indent=1,
                                                ensure_ascii=False),
                                     encoding="utf-8")
    print(f"published {OUT.name} ({canvas.size[0]}x{canvas.size[1]})")
    print("L4 report updated with the friction sensitivity")


if __name__ == "__main__":
    main()
