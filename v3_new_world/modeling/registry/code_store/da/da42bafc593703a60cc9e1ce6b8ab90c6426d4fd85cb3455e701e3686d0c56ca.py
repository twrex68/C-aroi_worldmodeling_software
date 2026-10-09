import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
add = (" **R106-4 (09:3x): water-facing cliffs are not all sharp — a water-facing cliff over 50 km long gets seeded graded "
"patches (gentle grades or canyons down to the water): ~5% of its length at 50–250 km, ~10% at 250 km+; passed to Agent I.**")
edits = []
G = "AGENTS.md"
g_old = "     tiles (only the changed tiles re-run) — the compute is kept.**"
edits.append((G, g_old, g_old + add))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "finished sheets are refit from their archived tiles by a refit chain (the compute kept).**"
edits.append((M, m_old, m_old + add))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     Sironia/Pantal, ET, LP, Kethara; plates `S12_seam_grade_v1/`; notes `<scratchpad>/agent_I/NOTES.md`)."
edits.append((Hf, h_old, h_old + "\n    " + add))
Q = "AUTHOR_DECISION_QUEUE.md"
q_old = "the seam producer) building since 09:2x.**"
edits.append((Q, q_old, q_old + add))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
for f, old, new in edits:
    texts[f] = texts[f].replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
