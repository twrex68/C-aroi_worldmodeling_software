import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
R = "AUTHOR_RULINGS_2026-09-29_R106.md"
r_old = "## What stays open"
r_new = ("## R106-6 — Kal Ushar also runs at the coarser-axis isotropic resample\n\n"
"> *\"lets also add kal ushar to the .63 isotropic list, it's a border case on feature scale\"* (the author, 2026-09-29 ~17:45)\n\n"
"Kal Ushar (cells 1.43 km N-S × 1.05 km E-W) runs with `--iso-mode coarse` like Maris — its tiles resampled to the coarser\n"
"axis (1.43 km isotropic) instead of the finer (1.05 km). *(impl)* the orchestrator was relaunched at 17:5x: Karas Guran\n"
"(already in Stage D on the finer axis) finishes as it is and continues through the seam grade; then Kal Ushar on chain v3m\n"
"with `ROLLOUT_ISO=coarse`, Polnaria on v3m at the default (fine), then the six refits. The coarse-mode list is therefore\n"
"Maris and Kal Ushar; every other sheet keeps R93-4's finer axis.\n\n## What stays open")
edits.append((R, r_old, r_new))
G = "AGENTS.md"
g_old = "     waiter then re-runs the six finished sheets from their archived tiles (`20260929_r1`).**"
g_add = (" **R106-6 (17:45): Kal Ushar joins the coarse\n"
"     isotropic list (\"a border case on feature scale\"); the waiters were replaced by one orchestrator (Karas Guran continues →\n"
"     Kal Ushar coarse → Polnaria → the six refits). Alturasia `20260929_v1` DONE 17:14 (the first R106 sheet: v32 + seam v3).**")
edits.append((G, g_old, g_old + g_add))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "(0.63 km isotropic), tag `20260929_v1`.**"
m_add = (" **R106-6 (17:45): Kal Ushar also on the coarser axis (1.43 km isotropic). Alturasia `20260929_v1` DONE 17:14 "
"(seven of nine Stage D gates, the seam grade's gates all true; plates `S12_rollout_v2/`). One orchestrator now runs Karas "
"Guran's continuation → Kal Ushar (coarse) → Polnaria → the six refits; Maris runs beside it.**")
edits.append((M, m_old, m_old + m_add))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **THE ORDER FROM HERE (R106-3):** Maris finishes on v31"
h_new = ("     **R106-6 (17:45): KAL USHAR ALSO COARSE (\"a border case on feature scale\"): the three waiter loops (C+D, continuation,\n"
"     refits) were stopped — Karas Guran's Stage D chain (bash 27848, from 16:59) runs on — and ONE orchestrator replaces them:\n"
"     (1) waits for `STAGE D DONE (karas_guran, 20260929_v1)`, archives, continues it on chain v3 (seam → plates), registry;\n"
"     (2) `ROLLOUT_ISO=coarse bash c1_s12_rollout_v3m.sh kal_ushar 20260929_v1 …` then `ROLLOUT_ISO=fine … polnaria …`, each\n"
"     with bookkeeping; (3) the six refits as listed above. Maris runs beside it on v3m coarse (from 17:44). Alturasia\n"
"     `20260929_v1` DONE 17:14 — the first sheet through v32 + seam v3 (audit F55 row to follow).**\n" + h_old)
edits.append((Hf, h_old, h_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
for f, old, new in edits:
    texts[f] = texts[f].replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
