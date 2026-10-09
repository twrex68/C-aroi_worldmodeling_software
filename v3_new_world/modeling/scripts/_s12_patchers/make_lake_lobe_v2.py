"""Patcher (S12): l3_lake_lobe_v1 -> v2. Finding (v17c rollout): Kal Ushar lake 1 and Karas Guran lakes 2/3 failed
'ring_sealed' -- perched lakes, as at Stage G (feather v4). v2 adds the same perched-lake hold per lake: land within
the band, not water/channel, no higher than the lake's level, dilated by the R12 seal + 1 px."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
p = (S / "l3_lake_lobe_v1.py").read_text(encoding="utf-8")
p = p.replace('"""\nl3_lake_lobe_v1.py --', '"""\nl3_lake_lobe_v2.py -- v1 + the PERCHED-LAKE hold (as feather producer v4): land near lake k no higher than\n'
              'its level is held, dilated by the seal + 1 px (v1 unsealed perched lakes on Kal Ushar and Karas Guran).\n\n'
              'l3_lake_lobe_v1.py --', 1)
old = "        hold = prot[sl] | (d_ot <= d_me) | (d_me > band + 2 * px)\n"
assert p.count(old) == 1
new = (old +
       "        lvl_k = float(np.unique(z[sl][me])[0])\n"
       "        low = (~me) & ~(l_ > 0) & ~np.isin(c_, (0, 1, 3)) & (z[sl] <= lvl_k) & (d_me <= band + 4 * px)\n"
       "        if low.any():\n"
       "            hold |= ndimage.distance_transform_edt(~low) <= 4\n"
       "        perched_px = int(low.sum())\n")
p = p.replace(old, new, 1)
old2 = "                              gates=g, crop="
assert p.count(old2) == 1
p = p.replace(old2, "                              perched_low_px=perched_px,\n" + old2, 1)
# seed key kept as "lake_lobe_v1": the noise field must equal the approved f08 plate's; only the hold differs
(S / "l3_lake_lobe_v2.py").write_text(p, encoding="utf-8")
print("v2 written; seed key", p.count('"lake_lobe_v2"'))
