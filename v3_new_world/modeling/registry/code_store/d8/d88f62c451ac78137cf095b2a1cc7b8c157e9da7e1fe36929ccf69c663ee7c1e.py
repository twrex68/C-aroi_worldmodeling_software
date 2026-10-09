"""Patcher (S12, chain N on Ela Tarem, 2026-09-26): l3_plains_stage_v4 -> v5.
 (1) THE ANTECEDENT CARVE HAS A LAND FLOOR. On the ET sheet, v4 cut 28,009 plain cells below sea level (to -150 m)
     where a coastal channel's donor sat low. The later land floor then kept them, because it takes min(start, 0.5)
     and the start was already negative. Receivers are now never lowered below LAND_FLOOR_M (and never below a value
     they already hold). The v4 heights failed the land-above-sea gate; v5's must pass it.
 (2) THE CANYON TRUNK IS OUT OF THE RECORD-PROTECTION GATE. Stage C v11 protects the R99 trunk cells so they are held,
     but their heights are the trunk's graded profile, not the record. All 528 cells that "failed" the v4 gate on ET
     were trunk cells. The gate now excludes them and reports them separately.
 (3) SUPER-RIVER CANDIDATES ARE DE-DUPLICATED. Adjacent mouth cells of one river, within 5 px, appeared as separate
     candidates.
Null path: without --plains-variety and canyons the result equals v4."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_plains_stage_v4.py").read_text(encoding="utf-8")
assert p.count('"""' + NL + 'l3_plains_stage_v4.py --') == 1
p = p.replace('"""' + NL + 'l3_plains_stage_v4.py --',
              '"""' + NL + 'l3_plains_stage_v5.py -- v4 with a land floor in the antecedent carve (ET cut coastal cells below sea level),' + NL
              + 'the R99 canyon trunk out of the record-protection gate, and de-duplicated super-river mouths.' + NL + NL
              + 'l3_plains_stage_v4.py --', 1)
R = []
# (1) the kernel's floor
R.append(("def antecedent_carve(order_desc, recv, z, chan, free, dist_m, eps_per_m, max_cut):",
          "def antecedent_carve(order_desc, recv, z, chan, free, dist_m, eps_per_m, max_cut, floor_m=1.0):"))
R.append(("            if z[r] - new > max_cut:" + NL + "                new = z[r] - max_cut" + NL + "            z[r] = new" + NL,
          "            if z[r] - new > max_cut:" + NL + "                new = z[r] - max_cut" + NL
          + "            if new < floor_m:                  # v5: never below the land floor" + NL
          + "                new = floor_m" + NL
          + "            if new >= z[r]:" + NL
          + "                continue" + NL
          + "            z[r] = new" + NL))
# (2) the gate
R.append(("             record_protection_bitexact=bool(np.array_equal(z[protC & ~released], z_rec[protC & ~released])),",
          "             record_protection_bitexact=bool(np.array_equal(z[protC & ~released & ~trunk_c], z_rec[protC & ~released & ~trunk_c])),   # v5: the R99 trunk is its own profile"))
R.append(("    protC, outl = F[\"protect\"][sw], F[\"outlets\"][sw].copy()" + NL,
          "    protC, outl = F[\"protect\"][sw], F[\"outlets\"][sw].copy()" + NL
          + "    trunk_c = F[\"canyon_trunk\"][sw] if \"canyon_trunk\" in F.files else np.zeros(protC.shape, bool)   # v5" + NL))
# (3) de-duplicated mouths
R.append(("        mouthsF = mouthsF[np.argsort(-QF[mouthsF])][:60]" + NL,
          "        mouthsF = mouthsF[np.argsort(-QF[mouthsF])]" + NL
          + "        keep_m = []" + NL
          + "        for mo_ in mouthsF:                    # v5: one candidate per river mouth (adjacent mouth cells within 5 px)" + NL
          + "            my_, mx_ = divmod(int(mo_), Wf)" + NL
          + "            if all(abs(my_ - k_ // Wf) > 5 or abs(mx_ - k_ % Wf) > 5 for k_ in keep_m):" + NL
          + "                keep_m.append(int(mo_))" + NL
          + "            if len(keep_m) >= 60:" + NL
          + "                break" + NL
          + "        mouthsF = np.array(keep_m, np.int64)" + NL))
for o, n in R:
    assert p.count(o) == 1, o[:90]
    p = p.replace(o, n)
out = S / "l3_plains_stage_v5.py"
assert not out.exists(), "REFUSED: v5 exists"
out.write_text(p, encoding="utf-8")
print("wrote", out)
