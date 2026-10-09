"""Patcher (S12): l3_mountain_lem_v1 -> v2 and c1_lem_sweep_windows_v1 -> v2.
Finding (sweep window pick): LP's fjord family has NO class-4 range pixels -- its 452k mountain pixels are lone and
hill stamps -- so the v1 selector picked an empty corner and the v1 driver's family metrics (range pixels only) would
have measured nothing; and the himalayan window landed on a symmetric range, not LP-E008 (the one-sided range, R87-3).
driver v2: the crest tracking (stop criterion), family bands/hull, the plate crop and the ridge metric use the
MOUNTAIN pixels (range + lone classes, unprotected); rescale, ceilings and gates are unchanged.
selector v2: counts range + lone pixels; the LP himalayan window is centred on district instance 8 (LP-E008)."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
p = (S / "l3_mountain_lem_v1.py").read_text(encoding="utf-8")
p = p.replace('"""\nl3_mountain_lem_v1.py --', '"""\nl3_mountain_lem_v2.py -- v1 with the family metrics, crest tracking, plate crop and ridge metric on the\n'
              'MOUNTAIN pixels (range + lone classes): LP\'s fjord family is lone/hill stamps only, so v1\'s range-only\n'
              'measures were empty there.\n\nl3_mountain_lem_v1.py --', 1)
old = "    rngm = (cls == 4) & ~prot\n"
assert p.count(old) == 1
p = p.replace(old, old + "    mtm = np.isin(cls, (4, 5)) & ~prot          # v2: the measured mountain = range + lone classes\n", 1)
for a_, b_ in (("stop=stop, track_mask=rngm)", "stop=stop, track_mask=mtm)"),
               ("        m = rngm & (fam == code)\n", "        m = mtm & (fam == code)\n"),
               ("ridge=F5.ridge_continuity(z, rngm)", "ridge=F5.ridge_continuity(z, mtm)"),
               ("    inner = rngm.copy();", "    inner = mtm.copy();"),
               ("    yy, xx = np.nonzero(inner if inner.any() else rngm)", "    yy, xx = np.nonzero(inner if inner.any() else mtm)"),
               ("int((rngm & (fam == [c for c, w_ in FAM_ANCHOR.items() if w_ == k_][0])).sum())",
                "int((mtm & (fam == [c for c, w_ in FAM_ANCHOR.items() if w_ == k_][0])).sum())")):
    assert p.count(a_) == 1, a_
    p = p.replace(a_, b_, 1)
(S / "l3_mountain_lem_v2.py").write_text(p, encoding="utf-8")
w = (S / "c1_lem_sweep_windows_v1.py").read_text(encoding="utf-8")
w = w.replace('"""\nc1_lem_sweep_windows_v1.py --', '"""\nc1_lem_sweep_windows_v2.py -- v1 counting range + lone pixels (LP\'s fjord family is lone stamps), with the\n'
              'LP himalayan window restricted to district instance 8 (LP-E008, the one-sided range of R87-3).\n\nc1_lem_sweep_windows_v1.py --', 1)
old_w = "        m = (cls == 4) & ~prot & (fam == code)\n"
assert w.count(old_w) == 1
w = w.replace(old_w, "        m = np.isin(cls, (4, 5)) & ~prot & (fam == code)\n"
              "        if name == \"lp_himalayan\":\n"
              "            import cearoi_districts_loader_v1 as DL\n"
              "            ins = np.kron(DL.load_districts(slug, purpose=\"terrain\")[\"instance\"], np.ones((96, 96), np.int32))\n"
              "            ins = np.pad(ins, ((0, max(0, m.shape[0] - ins.shape[0])), (0, max(0, m.shape[1] - ins.shape[1]))), mode=\"edge\")[:m.shape[0], :m.shape[1]]\n"
              "            m &= ins == 8\n", 1)
(S / "c1_lem_sweep_windows_v2.py").write_text(w, encoding="utf-8")
print("written")
