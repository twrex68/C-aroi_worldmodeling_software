from pathlib import Path

ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
D = ROOT / "v3_new_world/modeling/scripts"
dst = D / "c1_l6_precip_v9.py"
assert not dst.exists()
s = (D / "c1_l6_precip_v8.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)


s = '"""\nc1_l6_precip_v9.py -- v8 + --lake-field (pass-2 lever A, R81): the freshwater fraction f_lake comes from L8\'s actual water\n' \
    'bodies (c1_l8_lake_field_v1: ruled, standing, valley and terminal lakes at native resolution, aggregated to this grid)\n' \
    'instead of the box-resampled 64-km physics mask. f_lake enters exactly where v8 used it: the evaporation source\n' \
    'E = esat(T)(ocean + f_lake) and the lake-effect factor (1 + f_lake). No other change; without --lake-field it is v8.\n\n' + s[4:] \
    if s.startswith('"""\n') else s
R('    GEN = RF / f"l6_precip_20260922_v8_{a.tag}"', '    GEN = RF / f"l6_precip_20260924_v9_{a.tag}"')
R('    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])',
  '    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])\n'
  '    ap.add_argument("--lake-field", default=None, help="L8 lake field npz (lever A); default: physics mask (= v8)")')
R('''    f_lake = np.where(land, np.clip(f_lake, 0, 1), 0.0)
    lake = f_lake > 0.3''', '''    f_lake = np.where(land, np.clip(f_lake, 0, 1), 0.0)
    if a.lake_field:
        f_pm = f_lake
        f_lake = np.where(land, np.clip(np.load(a.lake_field)["f_lake"].astype(float), 0, 1), 0.0)
        print(f"  LEVER A: f_lake from {Path(a.lake_field).parent.name} (physics-mask field kept for comparison: "
              f"{100*float((AR*f_pm).sum()/AR[land].sum()):.2f}% of land)")
    lake = f_lake > 0.3''')
dst.write_text(s, encoding="utf-8")
print("wrote c1_l6_precip_v9.py")
