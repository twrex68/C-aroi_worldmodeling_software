from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
s = (D / "c1_l4_air2d_v2.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70])
    s = s.replace(a, b)


R('c1_l4_air2d_v2.py  --  R66-6 physics item 3', 'c1_l4_air2d_v3.py  --  R66-6 physics item 3')
R('Run:  python c1_l4_air2d_v2.py\n"""',
  'v3 (R69) = v2 + --coupled / --s0-scale / --tag, so the R69 star+greenhouse\n'
  'candidate runs on its own coupled baseline. Defaults reproduce v2.\n\n'
  'Run:  python c1_l4_air2d_v3.py --tag base\n"""')
R('import json\nimport math\n', 'import argparse\nimport json\nimport math\n')
R('GEN = RF / "l4_air2d_20260922_v2"\n', '')
R('''def main():
    if GEN.exists():''', '''def main():
    global COUPLED
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--coupled", default=str(COUPLED))
    ap.add_argument("--s0-scale", type=float, default=1.0)
    a = ap.parse_args()
    COUPLED = Path(a.coupled)
    EBM.S0_CEAROI = EBM.S0_CEAROI * a.s0_scale
    GEN = RF / f"l4_air2d_20260922_v3_{a.tag}"
    if GEN.exists():''')
R('''    CKPT = RF / "_ckpt_l4_air2d_20260922_v2"''', '''    CKPT = RF / f"_ckpt_l4_air2d_20260922_v3_{a.tag}"''')
R('''        producer="c1_l4_air2d_v2.py", date=str(date.today()),''',
  '''        producer="c1_l4_air2d_v3.py", date=str(date.today()), tag=a.tag,
        s0_scale=a.s0_scale, S0=EBM.S0_CEAROI,''')
(D / "c1_l4_air2d_v3.py").write_text(s, encoding="utf-8")
print("wrote c1_l4_air2d_v3.py")
