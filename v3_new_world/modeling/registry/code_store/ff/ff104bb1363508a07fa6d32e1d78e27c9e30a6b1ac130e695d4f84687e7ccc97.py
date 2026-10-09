"""Patcher (S12, R103-2, 2026-09-26): c1_rough_region_bindings_v1 -> v2.
 R103-2 (ADQ-125 a): four further directional wordings become tilts --
   UA-3 'softening to the north'                  -> tilt toward 0 deg, drop 0.5
   KE-2 'roughen and raise to the north and east' -> lower toward 225 deg, drop 0.5
   SI-3 'gentle sloping from the west'            -> tilt toward 270 deg, drop 0.5
   LP-8 'fades to a high plain'                   -> drop 0.3 (was 0.5), 270 deg
 In MAP only those four entries change (their tilt, their 'open' note, and R103-2 added to their ruling string); the
 output files are named rough_region_bindings_all_v2.json / .md; the producer and authority strings name v2 and R103-2.
 Same --src / --out / --exclude interface; everything else as v1."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "c1_rough_region_bindings_v1.py").read_text(encoding="utf-8")
HEAD = '"""c1_rough_region_bindings_v1.py -- the ALL-SHEET region bindings'
assert p.count(HEAD) == 1
p = p.replace(HEAD, '"""c1_rough_region_bindings_v2.py -- v1 with the R103-2 tilts (ADQ-125 a): UA-3 toward 0 deg drop 0.5; KE-2 lower toward 225 deg' + NL
              + 'drop 0.5; SI-3 toward 270 deg drop 0.5; LP-8 drop 0.3 (was 0.5) at 270 deg. Only those four MAP entries change (tilt, open note,' + NL
              + 'ruling string); outputs rough_region_bindings_all_v2.json / .md. Same --src / --out / --exclude interface (S12, 2026-09-26).' + NL + NL
              + 'c1_rough_region_bindings_v1.py -- the ALL-SHEET region bindings', 1)
R = []
R.append(('''    "LP-8": ("raised plateau", "partial", "'fades to a high plain in the west' (a HIGH plain: raised); the Utah-like canyons 'near lp-ro3' are LP-7's", {"toward_deg": 270.0, "drop": 0.5},
             "'fades to a high plain in the west': tilt 270 deg applied at the default drop 0.5; 'high plain' may argue for a smaller drop"),''',
          '''    "LP-8": ("raised plateau", "partial", "'fades to a high plain in the west' (a HIGH plain: raised); the Utah-like canyons 'near lp-ro3' are LP-7's", {"toward_deg": 270.0, "drop": 0.3},
             "R103-2 (ADQ-125 a): 'fades to a high plain in the west' = tilt 270 deg, drop 0.3 (a high plain: less than the default 0.5)"),'''))
R.append(('''    "SI-3": ("raised plateau", "fits", "'a raised central plateau ... plateau is gentle rolling hills'", None,
             "'Gentle Sloping from the west into a raised central plateau' is directional but not a plains fade: a 270 deg tilt is a candidate, not applied; "
             "'the east side having a sharper drop back to the lower elevated coast' needs the escarpment exception (not implemented)"),''',
          '''    "SI-3": ("raised plateau", "fits", "'a raised central plateau ... plateau is gentle rolling hills'", {"toward_deg": 270.0, "drop": 0.5},
             "R103-2 (ADQ-125 a): 'Gentle Sloping from the west into a raised central plateau' = tilt 270 deg, drop 0.5; "
             "'the east side having a sharper drop back to the lower elevated coast' needs the escarpment exception (not implemented)"),'''))
R.append(('''    "UA-3": ("hill and valley", "partial", "'dissected hill country'", None, "'softening to the north' is directional but not a plains fade: a 0 deg (north) tilt is a candidate, not applied"),''',
          '''    "UA-3": ("hill and valley", "partial", "'dissected hill country'", {"toward_deg": 0.0, "drop": 0.5}, "R103-2 (ADQ-125 a): 'softening to the north' = tilt toward 0 deg (north), drop 0.5"),'''))
R.append(('''    "KE-2": ("hill and valley", "fits", "'soft hills and valleys'", None,
             "'roughen and raise to the north and east' is directional but not a plains fade: a tilt toward 225 deg (lower in the south-west) is a candidate, not applied"),''',
          '''    "KE-2": ("hill and valley", "fits", "'soft hills and valleys'", {"toward_deg": 225.0, "drop": 0.5},
             "R103-2 (ADQ-125 a): 'roughen and raise to the north and east' = lower toward 225 deg (the south-west), drop 0.5"),'''))
R.append(('''                 description=e["description_verbatim"], ruling="R101-1 (bindings), R102-1 (the height rule and fractions)" + ("; R102-2" if e["id"].startswith("ET-") else ""),''',
          '''                 description=e["description_verbatim"], ruling="R101-1 (bindings), R102-1 (the height rule and fractions)" + ("; R102-2" if e["id"].startswith("ET-") else "")
                 + ("; R103-2 (the tilt)" if e["id"] in ("UA-3", "KE-2", "SI-3", "LP-8") else ""),'''))
R.append(('producer="c1_rough_region_bindings_v1.py (agent C build_bindings_all.py + --src/--out/--exclude; S12, 2026-09-26)"',
          'producer="c1_rough_region_bindings_v2.py (v1 + the R103-2 tilts; S12, 2026-09-26)"'))
R.append(('R102-2 (ADQ-118 a: ET-RC11 in ET-3; ET-3 south; the westward tilts), R102-3",',
          'R102-2 (ADQ-118 a: ET-RC11 in ET-3; ET-3 south; the westward tilts), R102-3, R103-2 (ADQ-125 a: the UA-3, KE-2, SI-3 tilts; LP-8 drop 0.3)",'))
R.append(('(AC / "rough_region_bindings_all_v1.json").write_text(', '(AC / "rough_region_bindings_all_v2.json").write_text('))
R.append(('Run with `--regions rough_region_bindings_all_v1.json --region-env-sigma-km 60` (R102-1).",',
          'Run with `--regions rough_region_bindings_all_v2.json --region-env-sigma-km 60` (R102-1; tilts R102-2, R103-2).",'))
R.append(('(AC / "rough_region_bindings_all_v1.md").write_text(', '(AC / "rough_region_bindings_all_v2.md").write_text('))
for o, n in R:
    o = o.replace("\r\n", NL); n = n.replace("\r\n", NL)
    assert p.count(o) == 1, o[:80]
    p = p.replace(o, n)
out = S / "c1_rough_region_bindings_v2.py"
assert not out.exists(), "v2 exists: never regenerate a producer in use"
out.write_text(p, encoding="utf-8")
print("wrote", out)
