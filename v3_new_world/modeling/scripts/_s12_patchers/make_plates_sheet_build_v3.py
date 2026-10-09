"""Patcher (S12): plates_sheet_build_v2 -> v3: --heights <npy> plates a given final surface (the drainage-integrity
output, spec point 8) instead of the Stage F heights in --v17; the label says which. --pub-dir names the Review
sub-folder (default S12_sheet_build). Null path: without --heights v3 = v2."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "plates_sheet_build_v2.py").read_text(encoding="utf-8")
p = p.replace('"""' + NL + 'plates_sheet_build_v2.py --', '"""' + NL + 'plates_sheet_build_v3.py -- v2 with --heights (plate a given final surface, e.g. the drainage-integrity output) and --pub-dir.' + NL + NL + 'plates_sheet_build_v2.py --', 1)
R = [('    ap.add_argument("--no-publish", action="store_true")' + NL,
      '    ap.add_argument("--no-publish", action="store_true")' + NL
      + '    ap.add_argument("--heights", default=None, help="v3: plate this final surface (npy) instead of <v17>/<slug>_elev_v17.npy")' + NL
      + '    ap.add_argument("--pub-dir", default="S12_sheet_build", help="v3: Review/overlays and ai output/<pub-dir>")' + NL),
     ('    z = np.load(V / f"{slug}_elev_v17.npy").astype(np.float32)',
      '    z = np.load(a.heights if a.heights else V / f"{slug}_elev_v17.npy").astype(np.float32)   # v3: --heights')]
for o, n in R:
    assert p.count(o) == 1, o[:60]
    p = p.replace(o, n)
assert p.count("    a = ap.parse_args()" + NL) == 1
p = p.replace("    a = ap.parse_args()" + NL, "    a = ap.parse_args()" + NL + "    PUB_ = PUB.parent / a.pub_dir   # v3" + NL, 1)
p = p.replace("PUB.mkdir(", "PUB_.mkdir(").replace("PUB / fn.name", "PUB_ / fn.name")
out = S / "plates_sheet_build_v3.py"
assert not out.exists()
out.write_text(p, encoding="utf-8"); print("wrote", out)
