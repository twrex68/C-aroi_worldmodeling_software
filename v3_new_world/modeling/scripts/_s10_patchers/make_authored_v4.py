from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
dst = D / "l3_rift_authored_v4.py"
assert not dst.exists() or "VACATED STRIP" not in dst.read_text(encoding="utf-8")
s = (D / "l3_rift_authored_v3.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)


R('"""\nl3_rift_authored_v3.py -- v2 with HILLS FREE TO DEFORM.',
  '"""\nl3_rift_authored_v4.py -- v3 + the VACATED STRIP. On the rays where the author\'s line pulls the rim in further than\n'
  'the room before a true mountain allows (v3: 6.9% of rays, WSW, up to 67 px short), the strip between the authored\n'
  'edge R_new and the clipped remapped edge becomes LAND. Heights, class and canyon/t are MIRRORED outward across the\n'
  'clipped edge (the rim terrace and the mountain foot), so the strip gets real foot-slope texture and class. The floor\n'
  'ends on the author\'s line; no mountain pixel moves (asserted). Outputs: heights_v16_20260923_v10/,\n'
  'partition_20260923_v14/, lp_rift_canyon_20260923_v11.npz.\n\n'
  'l3_rift_authored_v3.py -- v2 with HILLS FREE TO DEFORM.')
R('OUT_H = RF / "heights_v16_20260923_v9"', 'OUT_H = RF / "heights_v16_20260923_v10"')
R('OUT_P = RF / "partition_20260923_v13"', 'OUT_P = RF / "partition_20260923_v14"')
R('OUT_C = RF / "lp_rift_canyon_20260923_v10.npz"', 'OUT_C = RF / "lp_rift_canyon_20260923_v11.npz"')
R('R78-2_lp_rift_authored_check_plate_v3.png', 'R78-2_lp_rift_authored_check_plate_v4.png')
R('''    f16 = floor_mask(zn)
    a15, a16, a_auth''', '''    # ---- v4: vacated strip on rays clipped short of the authored line (pull-ins beyond the room)
    short = (u_req < u - 1.0)
    short_px = per(short.astype(float)) > 0.5
    R_edge_c = per(R_old + u)
    Rn_px = per(R_new)
    strip = short_px & (r > Rn_px) & (r <= R_edge_c + 1.0) & act
    mt_strip = 0
    if strip.any():
        r_mir = R_edge_c + (R_edge_c - r) + 2.0                   # mirror outward across the clipped edge
        my = cy + r_mir * np.sin(th) - y0
        mx = cx + r_mir * np.cos(th) - x0
        zm = ndimage.map_coordinates(zn, [my, mx], order=1, mode="nearest")
        cm = ndimage.map_coordinates(cls_n.astype(float), [my, mx], order=0, mode="nearest").astype(np.uint8)
        tm = np.rint(ndimage.map_coordinates(tq_n.astype(float), [my, mx], order=1, mode="nearest")).astype(np.uint8)
        mt_strip = int(np.isin(cm[strip], MTN_CLS).sum())
        zn = np.where(strip, np.maximum(zm, -99.0), zn)
        cls_n = np.where(strip, np.where(np.isin(cm, MTN_CLS), 11, cm), cls_n)
        can_n = np.where(strip, False, can_n)
        tq_n = np.where(strip, tm, tq_n)
    strip_px = int(strip.sum())
    f16 = floor_mask(zn)
    a15, a16, a_auth''')
R('''                            non_star_rays_sampled=nonstar),''', '''                            non_star_rays_sampled=nonstar, vacated_strip_px=strip_px,
                            strip_mirror_hit_mountain_class_px=mt_strip),''')
R('print(f"R78-2 done: u required', 'print(f"R78-2 v4 done: vacated strip {strip_px:,} px (mirror hit mountain-class {mt_strip}); u required')
dst.write_text(s, encoding="utf-8")
print("wrote l3_rift_authored_v4.py")
