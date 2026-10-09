"""Patcher (S12, R93-1 fix iii): l3_plains_stage_v1 -> v2. Plains and the unreached margins inside MOUNTAIN districts
(whose recipe pre-relief is 0: alpine, himalayan, cordillera, trellis, fjord) were smooth and took long straight D8
channels (ET v3 plates, et_alpine crop). v2 floors their pre-relief at the intermontane recipe's value (16 m before
the B lever, i.e. 48 m at B 3) and lets their low-gradient trunks meander (the intermontane recipe's meander flag).
The floor is max(field, floor) on the smoothed recipe field, so district edges stay continuous. Nothing else changes."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_plains_stage_v1.py").read_text(encoding="utf-8")
p = p.replace('"""' + NL + 'l3_plains_stage_v1.py --',
              '"""' + NL + 'l3_plains_stage_v2.py -- v1 with a pre-relief floor at the intermontane value for plains inside mountain districts' + NL
              + '(no long straight D8 channels on smooth mountain-district plains; R93-1).' + NL + NL + 'l3_plains_stage_v1.py --', 1)
a = '    fields["prerelief"] = np.where(rift, fields["prerelief"], fields["prerelief"] * pre_share)' + NL
assert p.count(a) == 1
p = p.replace(a, a + NL.join([
    "    # v2 (R93-1): plains / unreached margins in mountain districts get the intermontane pre-relief floor and may meander",
    "    im_ = FAM.recipe_for(13)",
    "    mtn_d_ = [c_ for c_ in range(1, 17) if float(FAM.recipe_for(c_)['prerelief']) == 0.0]   # mountain districts (recipe pre-relief 0)",
    "    low_ = np.isin(cls, (11, 12)) & np.isin(dist_px, mtn_d_) & (fields['prerelief'] < float(im_['prerelief']))",
    "    fields['prerelief'] = np.where(low_, np.float32(im_['prerelief']), fields['prerelief'])",
    "    meander = meander | (low_ & bool(im_['meander']))",
    "    PRERELIEF_FLOOR_PX[0] = int(low_.sum())",
]) + NL, 1)
b = "V13_FADE_PX = 12 "
assert p.count(b) == 1
p = p.replace(b, "PRERELIEF_FLOOR_PX = [0]      # v2: count of floored cells (reported)" + NL + b, 1)
c = "params=dict(a=A_AMP, B=PLAINS_B,"
assert p.count(c) == 1
p = p.replace(c, "params=dict(prerelief_floor='intermontane recipe (v2)', prerelief_floored_px=PRERELIEF_FLOOR_PX[0], a=A_AMP, B=PLAINS_B,", 1)
(S / "l3_plains_stage_v2.py").write_text(p, encoding="utf-8"); print("plains v2 written")

q = (S / "plates_sheet_build_v1.py").read_text(encoding="utf-8")
q = q.replace('"""' + NL + 'plates_sheet_build_v1.py --', '"""' + NL + 'plates_sheet_build_v2.py -- v1 with the record labelled by its partition generation (v1 said v17d on every sheet).' + NL + NL + 'plates_sheet_build_v1.py --', 1)
R = [('f"{name}: record v17d (y{gy0} x{gx0})"', 'f"{name}: record {part.split(chr(95))[2] if part.count(chr(95)) >= 2 else part} (y{gy0} x{gx0})"'),
     ('f"heights v17 {slug}: record (v17d) | v17 full build;', 'f"heights v17 {slug}: record ({part}) | v17 full build;')]
for a_, b_ in R:
    assert q.count(a_) == 1, a_
    q = q.replace(a_, b_, 1)
(S / "plates_sheet_build_v2.py").write_text(q, encoding="utf-8"); print("plates v2 written")
