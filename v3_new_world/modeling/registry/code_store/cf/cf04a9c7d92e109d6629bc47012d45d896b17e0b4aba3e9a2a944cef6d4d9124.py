from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
s = (D / "c1_l8_route_sheet_v7.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)


R('"""\nc1_l8_route_sheet_v7.py -- v6 + MOUNTAIN VALLEYS ARE BREACHED',
  '"""\nc1_l8_route_sheet_v8.py -- v7 + a WIDER mountain test. p7 still left terminal lakes in pockets between\n'
  'lone-mountain stamps: their floors and 2-px rims are plain/margin, but they sit inside mountain country.\n'
  'v8 also breaches a depression whose SURROUNDINGS within SURR_KM = 10 km are >= SURR_FRAC = 25%\n'
  'mountain classes (measured on p7: 383 of 876 endorheic depressions). Large lowland basins with plains\n'
  'floors and plains surroundings are still judged by water balance.\n\n'
  'c1_l8_route_sheet_v7.py -- v6 + MOUNTAIN VALLEYS ARE BREACHED')
R('GEN = RF / f"l8_routing_20260923_v7_{a.tag}"', 'GEN = RF / f"l8_routing_20260923_v8_{a.tag}"')
R('TARN_M = 20.0\n', 'TARN_M = 20.0\nSURR_KM, SURR_FRAC = 10.0, 0.25\n')
R('''    res_breach = (res_rule == 0) & ((rim_f >= MTN_FRAC) | (fl_f >= MTN_FRAC))''',
  '''    it_s = max(1, int(round(SURR_KM / (0.5 * (dyk + dxk)))))
    lab_s = ndimage.grey_dilation(dep_lab, size=(2 * it_s + 1, 2 * it_s + 1))
    ring_s = (lab_s > 0) & (dep_lab == 0) & land
    rs = lab_s[ring_s]
    s_n = np.bincount(rs, minlength=nres + 1)[1:]
    s_m = np.bincount(rs, weights=is_mtn[ring_s].astype(float), minlength=nres + 1)[1:]
    surr_f = s_m / np.maximum(s_n, 1)
    res_breach = (res_rule == 0) & ((rim_f >= MTN_FRAC) | (fl_f >= MTN_FRAC) | (surr_f >= SURR_FRAC))''')
R('''                                    frac=MTN_FRAC, tarn_m=TARN_M, breached=int(res_breach.sum()),''',
  '''                                    frac=MTN_FRAC, tarn_m=TARN_M, surround_km=SURR_KM, surround_frac=SURR_FRAC,
                                    breached=int(res_breach.sum()),''')
(D / "c1_l8_route_sheet_v8.py").write_text(s, encoding="utf-8")
print("wrote v8")
