from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
s = (D / "c1_l5_winds_v6.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70])
    s = s.replace(a, b)


R('c1_l5_winds_v6.py  --  v5 with the subtropical-high AMPLITUDE ANCHORED TO EARTH',
  'c1_l5_winds_v7.py  --  (v7 = v6 + INTERFACE ONLY, R72 M1: --tag for a fresh output generation;\n'
  '--freeze/--purpose; --lag-entry, the freeze entry the circulation lag is derived from, default\n'
  '"lag_seed_air2d" = the pinned historical air2d r69_w4 (v6 read whatever "air2d" the default\n'
  'freeze selected). NUMERICS UNCHANGED.)\n\n'
  'c1_l5_winds_v6.py  --  v5 with the subtropical-high AMPLITUDE ANCHORED TO EARTH')
R('GEN = RF / "l5_winds_20260922_v6"\n', '')
R('''def main() -> None:
    if GEN.exists():''', '''def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--freeze", default=None)
    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])
    ap.add_argument("--lag-entry", default="lag_seed_air2d",
                    help="freeze entry whose EBM columns set the lag (R71: lag_seed_air2d)")
    a = ap.parse_args()
    FZ = Path(a.freeze) if a.freeze else None
    GEN = RF / f"l5_winds_20260922_v7_{a.tag}"
    if GEN.exists():''')
R('''    A2, a2m = CL.load("air2d", purpose="solve",''',
  '''    A2, a2m = CL.load(a.lag_entry, purpose=a.purpose, freeze_path=FZ,''')
R('''        GEN / "l5_winds_v6.npz",''', '''        GEN / "l5_winds_v7.npz",''')
R('''        producer="c1_l5_winds_v6.py", date=str(date.today()), contrast_Pa=CONTRAST_PA,''',
  '''        producer="c1_l5_winds_v7.py", date=str(date.today()), contrast_Pa=CONTRAST_PA, tag=a.tag,
        lag_entry=a.lag_entry,''')
R('/l5_winds_v6.npz")', '/l5_winds_v7.npz")')
(D / "c1_l5_winds_v7.py").write_text(s, encoding="utf-8")
print("wrote c1_l5_winds_v7.py")
