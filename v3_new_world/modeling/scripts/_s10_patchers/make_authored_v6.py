from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
dst = D / "l3_rift_authored_v6.py"
assert not dst.exists()
s = (D / "l3_rift_authored_v5.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)


R('"""\nl3_rift_authored_v5.py -- v4 + two clean-ups',
  '"""\nl3_rift_authored_v6.py -- v5 with the remap weight FLAT between the old rim and the target, so the old edge lands ON the\n'
  'target. v1-v5 peaked the weight at the OLD rim, so at the new edge w < 1 and bulges fell short (the SW lobe was ~30-40 px\n'
  'shy of the yellow line). Now w = 1 on [min(R_old, R_tgt), max(R_old, R_tgt)], tapering linearly to 0 over B_in inward\n'
  'and B_out outward. Fold-free limits:\n'
  '  bulge u > 0: u <= min(0.9 B_in, 0.8 room_out), outer taper B_out = room_out - u (so it ends before any mountain);\n'
  '  pull-in u < 0: |u| <= 0.9 B_out with B_out <= room_out; anything beyond goes to the v4 vacated strip.\n'
  'The v5 fill zones (strip + slivers) are blended with a 3-px Gaussian so the nearest-land fill leaves no comb streaks.\n'
  'Outputs: heights_v16_20260923_v12/, partition_20260923_v16/, lp_rift_canyon_20260923_v13.npz.\n\n'
  'l3_rift_authored_v5.py -- v4 + two clean-ups')
R('OUT_H = RF / "heights_v16_20260923_v11"', 'OUT_H = RF / "heights_v16_20260923_v12"')
R('OUT_P = RF / "partition_20260923_v15"', 'OUT_P = RF / "partition_20260923_v16"')
R('OUT_C = RF / "lp_rift_canyon_20260923_v12.npz"', 'OUT_C = RF / "lp_rift_canyon_20260923_v13.npz"')
R('R78-2_lp_rift_authored_check_plate_v4.png', 'R78-2_lp_rift_authored_check_plate_v6.png') if 'R78-2_lp_rift_authored_check_plate_v4.png' in s else None
R('R78-2_lp_rift_authored_check_plate_v5.png', 'R78-2_lp_rift_authored_check_plate_v6.png')
# limits + bands
R('''    need = np.clip(np.abs(u_req) / 0.9 * 1.05, B_MIN, B_MAX)
    b_out = np.minimum(bo_m, np.maximum(need, B_MIN))
    b_in = np.minimum(bi_m, np.maximum(need, B_MIN))
    lo_u = -0.9 * b_out
    hi_u = np.minimum(0.9 * b_in, 0.8 * b_out)
    u = np.clip(u_req, lo_u, hi_u)''', '''    need = np.clip(np.abs(u_req) / 0.9 * 1.05, B_MIN, B_MAX)
    b_in = np.minimum(bi_m, np.maximum(need, B_MIN))
    room = bo_m
    hi_u = np.minimum(0.9 * b_in, 0.8 * room)
    lo_u = -0.9 * np.minimum(room, np.maximum(need, B_MIN))
    u = np.clip(u_req, lo_u, hi_u)
    b_out = np.where(u >= 0, np.clip(room - u, 1.0, B_MAX), np.minimum(room, np.maximum(np.abs(u) / 0.9 * 1.05, B_MIN)))''')
# taper: flat between old rim and target
R('''    Rold_px = per(R_old)
    dr = r - Rold_px
    with np.errstate(divide="ignore", invalid="ignore"):
        taper = np.where(dr < 0, np.clip(1.0 + dr / np.maximum(bi_px, 1e-6), 0.0, 1.0),
                         np.clip(1.0 - dr / np.maximum(bo_px, 1e-6), 0.0, 1.0))''', '''    Rold_px = per(R_old)
    Rtgt_px = per(R_old + u)
    lo_e, hi_e = np.minimum(Rold_px, Rtgt_px), np.maximum(Rold_px, Rtgt_px)
    with np.errstate(divide="ignore", invalid="ignore"):
        taper = np.where(r < lo_e, np.clip(1.0 + (r - lo_e) / np.maximum(bi_px, 1e-6), 0.0, 1.0),
                         np.where(r > hi_e, np.clip(1.0 - (r - hi_e) / np.maximum(bo_px, 1e-6), 0.0, 1.0), 1.0))''')
# blend fill zones
R('''    sliver_px = int(sliver.sum())''', '''    sliver_px = int(sliver.sum())
    fillz = (strip | sliver)
    if fillz.any():
        zb = ndimage.gaussian_filter(zn, 3.0)
        wgt = ndimage.gaussian_filter(fillz.astype(float), 2.0)
        blend = np.clip(wgt * 1.5, 0, 1) * ndimage.binary_dilation(fillz, iterations=4) * ~np.isin(cls_n, MTN_CLS)
        zn = np.where(~floor_mask(zn), zn * (1 - blend) + zb * blend, zn)''')
R('print(f"R78-2 v5 done:', 'print(f"R78-2 v6 done:')
dst.write_text(s, encoding="utf-8")
print("wrote l3_rift_authored_v6.py")
