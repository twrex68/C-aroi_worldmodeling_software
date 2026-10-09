from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
dst = D / "l3_rift_authored_v5.py"
assert not dst.exists()
s = (D / "l3_rift_authored_v4.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)


R('"""\nl3_rift_authored_v4.py -- v3 + the VACATED STRIP.',
  '"""\nl3_rift_authored_v5.py -- v4 + two clean-ups seen on the v4 check plate:\n'
  '  (1) SLIVERS: floor pixels left outside the author\'s line (plus 2 px) inside the band, e.g. the NW wedges where\n'
  '      the strip stepped between rays, become land, taking the height and class of the nearest non-floor pixel\n'
  '      (EDT). Frozen pass corridors (class 7/9) are never touched: the authored passes still cut the rim.\n'
  '  (2) STRIP HEIGHTS: mirrored strip heights are capped at the rim-terrace height at the clipped edge + 150 m, so\n'
  '      mirrored mountain-foot samples (v4: 1,050 px) cannot drop mountain-like bumps against the floor.\n'
  'Outputs: heights_v16_20260923_v11/, partition_20260923_v15/, lp_rift_canyon_20260923_v12.npz.\n\n'
  'l3_rift_authored_v4.py -- v3 + the VACATED STRIP.')
R('OUT_H = RF / "heights_v16_20260923_v10"', 'OUT_H = RF / "heights_v16_20260923_v11"')
R('OUT_P = RF / "partition_20260923_v14"', 'OUT_P = RF / "partition_20260923_v15"')
R('OUT_C = RF / "lp_rift_canyon_20260923_v11.npz"', 'OUT_C = RF / "lp_rift_canyon_20260923_v12.npz"')
R('R78-2_lp_rift_authored_check_plate_v4.png', 'R78-2_lp_rift_authored_check_plate_v5.png')
R('''        zn = np.where(strip, np.maximum(zm, -99.0), zn)''', '''        ey = cy + (R_edge_c + 3.0) * np.sin(th) - y0
        ex = cx + (R_edge_c + 3.0) * np.cos(th) - x0
        z_edge = ndimage.map_coordinates(zn, [ey, ex], order=1, mode="nearest")
        zm = np.minimum(zm, z_edge + 150.0)                          # v5: no mirrored mountain bumps
        zn = np.where(strip, np.maximum(zm, -99.0), zn)''')
R('''    strip_px = int(strip.sum())
    f16 = floor_mask(zn)''', '''    strip_px = int(strip.sum())
    # v5: slivers -- floor left outside the authored line (+2 px) inside the band -> nearest land
    fl_now = floor_mask(zn)
    nat_d = ndimage.binary_dilation(nat, iterations=2)
    passes = np.isin(cls_n, (7, 9))
    sliver = fl_now & ~nat_d & act & ~passes
    if sliver.any():
        landish = ~fl_now
        _, (iy_, ix_) = ndimage.distance_transform_edt(~landish, return_indices=True)
        zn = np.where(sliver, zn[iy_, ix_], zn)
        cls_n = np.where(sliver, cls_n[iy_, ix_], cls_n)
        can_n = np.where(sliver, False, can_n)
        tq_n = np.where(sliver, tq_n[iy_, ix_], tq_n)
    sliver_px = int(sliver.sum())
    f16 = floor_mask(zn)''')
R('''                            non_star_rays_sampled=nonstar, vacated_strip_px=strip_px,''',
  '''                            non_star_rays_sampled=nonstar, vacated_strip_px=strip_px, sliver_px_filled=sliver_px,''')
R('print(f"R78-2 v4 done: vacated strip {strip_px:,} px', 'print(f"R78-2 v5 done: slivers {sliver_px:,} px; vacated strip {strip_px:,} px')
dst.write_text(s, encoding="utf-8")
print("wrote l3_rift_authored_v5.py")
