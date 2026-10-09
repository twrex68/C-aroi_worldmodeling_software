"""Patcher (S12, R93-1): l3_uplift_field_v7 -> v8.
 (1) CHANNEL SPACING (ADQ-99 fix i): the dissected-upland (3) and volcanic (18) channel-initiation areas 6 -> 10 km2 and
     the hills' 6 -> 10 km2. At 6 km2 (about 2 px) the channel spacing sat at the grid scale and D8's direction
     preference combed the dissected ranges into diagonal gully texture (ET v3 plates, et_mountain crop).
 (2) ROUNDED GAP FILL (ADQ-99 fix iv): v6/v7 filled the uplift funnel around an enclosed brush gap with a 49-px SQUARE
     grey closing and a linear fade, which left square plateaus and bright rings (the closing takes the neighbourhood
     maximum). v8 interpolates the undisturbed range uplift into the funnel by normalized Gaussian convolution
     (sigma FILL_SIGMA_PX over range cells OUTSIDE the funnel zone), blends with a smoothstep weight, only ever raises,
     and keeps the gap core at 0.85x (R91/R93-3). No square footprint anywhere.
Heights, ceilings, protections and every other field are unchanged (R93-4)."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_uplift_field_v7.py").read_text(encoding="utf-8")
p = p.replace('"""' + NL + 'l3_uplift_field_v7.py --',
              '"""' + NL + 'l3_uplift_field_v8.py -- v7 with channel-initiation areas >= 10 km2 for dissected, volcanic and hill ground, and the' + NL
              + 'enclosed-gap funnel filled by normalized Gaussian interpolation (no square closing, no rings) (R93-1).' + NL + NL
              + 'l3_uplift_field_v7.py --', 1)
R = [
    ('         3: (6.0, 1.6, 0.05, 1.5, "none", 3.0),', '         3: (10.0, 1.6, 0.05, 1.5, "none", 3.0),   # v8: acc 6 -> 10 (R93-1)'),
    ('         18: (6.0, 0.8, 0.00, 1.0, "none", 0.5)}', '         18: (10.0, 0.8, 0.00, 1.0, "none", 0.5)}   # v8: acc 6 -> 10 (R93-1)'),
    ("HILL_ACC, HILL_D, HILL_K = 6.0, 1.3, 2.0", "HILL_ACC, HILL_D, HILL_K = 10.0, 1.3, 2.0   # v8: acc 6 -> 10 (R93-1)"),
]
for a, b in R:
    assert p.count(a) == 1, a
    p = p.replace(a, b, 1)
old = NL.join([
    "            FUNNEL_PX = 24",
    "            dh = ndimage.distance_transform_edt(~hole_enc)",
    "            zone = (dh <= FUNNEL_PX) & (rng_c | hole_enc)",
    "            uc = ndimage.grey_closing(np.where(rng_c | hole_enc, u, 0.0).astype(np.float32), size=(2 * FUNNEL_PX + 1, 2 * FUNNEL_PX + 1))",
    "            tgt = np.where(hole_enc, 0.85 * uc, uc)",
    "            wz = np.clip(1.0 - dh / FUNNEL_PX, 0.0, 1.0)",
    "            u[zone] = (u[zone] + wz[zone] * np.maximum(tgt[zone] - u[zone], 0.0)).astype(np.float32)",
    "            del dh, uc, tgt, wz, zone",
]) + NL
new = NL.join([
    "            FUNNEL_PX, FILL_SIGMA_PX = 24, 10.0   # v8: rounded fill (R93-1)",
    "            dh = ndimage.distance_transform_edt(~hole_enc)",
    "            zone = (dh <= FUNNEL_PX) & (rng_c | hole_enc)",
    "            outer = rng_c & (dh > FUNNEL_PX)",
    "            num = ndimage.gaussian_filter(np.where(outer, u, 0.0).astype(np.float32), FILL_SIGMA_PX)",
    "            den = ndimage.gaussian_filter(outer.astype(np.float32), FILL_SIGMA_PX)",
    "            ui = np.where(den > 1e-3, num / np.maximum(den, 1e-6), u).astype(np.float32)",
    "            tgt = np.where(hole_enc, 0.85 * ui, ui)",
    "            wz = smoothstep(1.0 - dh / FUNNEL_PX)",
    "            u[zone] = (u[zone] + wz[zone] * np.maximum(tgt[zone] - u[zone], 0.0)).astype(np.float32)",
    "            del dh, num, den, ui, tgt, wz, zone, outer",
]) + NL
assert p.count(old) == 1
p = p.replace(old, new, 1)
(S / "l3_uplift_field_v8.py").write_text(p, encoding="utf-8"); print("v8 written")
