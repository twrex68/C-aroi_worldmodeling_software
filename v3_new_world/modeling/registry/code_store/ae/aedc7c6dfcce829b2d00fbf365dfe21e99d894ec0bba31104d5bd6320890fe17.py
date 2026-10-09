"""Patcher (S12): l3_shoreline_feather_v3 -> v4. Finding (partition v17 rollout, Karas Guran, gate 'rings_sealed' red):
lakes 2/3 are perched -- level 310.8/311.4 m, the drawn ring's minimum only ~3 m above -- and the land beyond the
ring is lower than the lake; feathering moved their shores outward and the new 3-px ring took in land below the
level (the lake would spill). v4 holds, for every lake, the land within the band whose height is <= the lake's
level, dilated by the R12 seal (3 px) + 1: a lake can no longer grow toward land lower than itself. Elsewhere
the hold is empty, so v4 == v3 bit-for-bit wherever this mask is empty (checked per sheet)."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
p = (S / "l3_shoreline_feather_v3.py").read_text(encoding="utf-8")
p = p.replace('"""\nl3_shoreline_feather_v3.py --', '"""\nl3_shoreline_feather_v4.py -- v3 + the PERCHED-LAKE hold: land within the band of a lake whose height is\n'
              '<= that lake\'s level is held, dilated by the R12 seal + 1 px, so no lake grows toward land below its level\n'
              '(v3 unsealed two perched Karas Guran lakes). Where that mask is empty v4 == v3.\n\nl3_shoreline_feather_v3.py --', 1)
old = "    hold = np.zeros((H, W), bool)\n    for k, m in prot.items():\n        hold |= m\n    hold = dilate_px(hold, HOLD_MARGIN_PX)\n"
assert p.count(old) == 1
new = ("    hold = np.zeros((H, W), bool)\n    for k, m in prot.items():\n        hold |= m\n    hold = dilate_px(hold, HOLD_MARGIN_PX)\n"
       "    # perched-lake hold (v4): land near lake k no higher than its level, dilated by the seal (3 px) + 1\n"
       "    low = np.zeros((H, W), bool)\n"
       "    band_px = int(np.ceil((a_peak * 1.25 + px) / min(dy, dx))) + 4\n"
       "    for k_ in [int(v) for v in np.unique(lake_id) if v > 0]:\n"
       "        mk = lake_id == k_\n"
       "        ys_, xs_ = np.nonzero(mk)\n"
       "        s_ = (slice(max(0, ys_.min() - band_px), ys_.max() + band_px + 1), slice(max(0, xs_.min() - band_px), xs_.max() + band_px + 1))\n"
       "        lvl_ = float(np.unique(z[s_][mk[s_]])[0])\n"
       "        near_ = ndimage.distance_transform_edt(~mk[s_]) <= band_px\n"
       "        low[s_] |= near_ & ~mk[s_] & ~np.isin(cls[s_], (0, 1, 3)) & (lake_id[s_] == 0) & (z[s_] <= lvl_)\n"
       "    low_h = dilate_px(low, 4)\n"
       "    prot['perched_lake_low_land'] = low\n"
       "    hold |= low_h\n")
p = p.replace(old, new, 1)
(S / "l3_shoreline_feather_v4.py").write_text(p, encoding="utf-8")
print("v4 producer written")
