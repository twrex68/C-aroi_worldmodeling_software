"""Patcher (S12, the critical review of chain N4, 2026-09-26): l3_plains_stage_v5 -> v6.
 (1) THE ANTECEDENT CARVE'S LATERAL SPREAD IS BOUNDED BY THE CHANNEL BED. v5 floored the carved channel cells at 1 m,
     but the valley spread (a grey dilation of the channel CUT with a Gaussian falloff) subtracted that cut from the
     neighbours whatever their own height: where a trunk cut 100 m through a variety rise, the low plain beside the
     rise was lowered by up to 100 m too. On ET (heights_v17_20260926_v2) 9,939 plain cells in ~900 patches went below
     sea level (to -32 m; record 90-260 m), the land-above-sea gate failed, and the land floor could not help because
     it takes min(start, 0.5) and the start itself was already negative. A neighbour is now lowered at most to the bed of
     its nearest carved channel cell (a valley has its river at the bottom), and never below the 1 m land floor; a
     cell already below that level is not lowered at all.
 (2) THE LAND FLOOR AFTER THE SUPER RIVERS. The super-river floodplain near the mouth is graded to ~1 m and then takes
     a +-1.5 m texture; its oxbow scars cut 2.5 m. The first v6 test left 1,332 cells at -3.4..0 m around the ET mouth
     (1103, 1145). The land floor (min(start, 0.5 m), the idiom already applied after the meanders and the deltas) is
     applied once more after the super rivers.
Null path: without --plains-variety the antecedent carve does not run, and without --super-rivers the second floor
changes nothing (= v5)."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_plains_stage_v5.py").read_text(encoding="utf-8")
HEAD = '"""' + NL + 'l3_plains_stage_v5.py --'
assert p.count(HEAD) == 1
p = p.replace(HEAD, '"""' + NL + 'l3_plains_stage_v6.py -- v5 with the antecedent carve\'s lateral spread bounded by the nearest channel bed and' + NL
              + 'the land floor (ET v2 put 9,939 plain cells below sea level through the spread), and the land floor again after the super rivers.' + NL + NL + 'l3_plains_stage_v5.py --', 1)
R = []
OLD = ("        zs = np.where(qv, zs.astype(np.float64) - spread_, zs.astype(np.float64)).astype(np.float32)" + NL)
NEW = NL.join([
    "        # v6: the spread lowers a neighbour at most to the bed of its nearest carved channel cell and never below the",
    "        # land floor (v5 subtracted the full cut from low neighbours: ET v2 went below sea level in ~900 patches)",
    "        chm_ = c2_ > 0.01",
    "        if chm_.any():",
    "            bed_ = zfl.reshape(H, W)",
    "            _, (iyb_, ixb_) = ndimage.distance_transform_edt(~chm_, return_indices=True)",
    "            lim_ = np.maximum(bed_[iyb_, ixb_], 1.0)",
    "            del iyb_, ixb_",
    "            zs64 = zs.astype(np.float64)",
    "            low_ = np.minimum(zs64, lim_)",
    "            zs = np.where(qv, np.maximum(zs64 - spread_, low_), zs64).astype(np.float32)",
    "            rep_spread = dict(bounded_px=int((qv & (zs64 - spread_ < low_)).sum()))",
    "            del bed_, lim_, zs64, low_",
    "        else:",
    "            rep_spread = dict(bounded_px=0)",
    ""])
R.append((OLD, NEW))
R.append(('        rep["antecedent_carve_v4"] = dict(channel_px=int(ch0.sum()), cells_lowered=int(n_ant), acc_km2=ANT_ACC_KM2, max_cut_m=ANT_MAX_CUT_M,',
          '        rep["antecedent_carve_v4"] = dict(channel_px=int(ch0.sum()), cells_lowered=int(n_ant), acc_km2=ANT_ACC_KM2, max_cut_m=ANT_MAX_CUT_M, spread_bound_v6=rep_spread,'))
R.append(("    # protection restore (bit-exact)" + NL,
          "    z = np.where(land_floor & ~water & ~protF & (z < 0.5), np.maximum(z, np.minimum(zs, 0.5)), z).astype(np.float32)   # v6: the land floor after the super rivers" + NL
          + "    # protection restore (bit-exact)" + NL))
for o, n in R:
    assert p.count(o) == 1, o[:80]
    p = p.replace(o, n)
# the spread uses c2_ after the reassignment below; keep c2_ alive until the bound is applied (it is deleted after)
assert p.count("        cut_a = spread_.ravel()" + NL + "        del c2_, spread_" + NL) == 1
out = S / "l3_plains_stage_v6.py"
assert not out.exists(), "v6 exists: never regenerate a producer in use (make v7)"
out.write_text(p, encoding="utf-8")
print("wrote", out)
