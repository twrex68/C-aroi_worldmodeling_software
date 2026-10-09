import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
Q = "AUTHOR_DECISION_QUEUE.md"
q_old = "### S12, batch 29 (2026-10-01 evening, THE BATHYMETRY FRONT v2"
q_new = ("### S12, batch 29 — **ANSWERED 2026-10-01: `AUTHOR_RULINGS_2026-10-01_R116.md`** (178 a: B3's deep in 12–35°N; 179 a: B10 exactly "
"−11,500 m; 180: the author's widths — 4 / 10 / 18 km, varying with warmth, depth, island size and reef type; 181 a: LP's R13 fjords opened "
"with natural mouths + submerged sills; 182 a: LP-ISL-141 accepted). The original batch:\n" + q_old)
edits.append((Q, q_old, q_new))

Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **1 Oct, late evening — THE BASE STITCH (F86):"
h_new = ("     **1 Oct, late evening — R116 (`AUTHOR_RULINGS_2026-10-01_R116.md`): batch 29 answered — B3 in 12–35°N; B10 exact −11,500 m;\n"
"     reef widths 4 / 10 / 18 km varying with warmth, depth, island size and type (a width model, on a plate first); LP's R13 fjords\n"
"     OPENED (a mouth-cut producer + a delta stitch of the LP tiles; the sill a bathymetry contract); LP-ISL-141 accepted.**\n" + h_old)
edits.append((Hf, h_old, h_new))

M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "none is a pointer until the checker and the integrator pass it. Batch 29 = ADQ-178…182.**"
m_new = (m_old + " **R116: batch 29 answered (B3 12–35°N; B10 −11,500 m exact; reef widths 4 / 10 / 18 km by warmth / depth / island size / "
"type; LP's R13 fjords opened → a delta stitch; LP-ISL-141 accepted).**")
edits.append((M, m_old, m_new))

G = "AGENTS.md"
g_old = "ADQ-182 (LP-ISL-141 −36%) join batch 29.**"
g_new = g_old + (" **R116 (`AUTHOR_RULINGS_2026-10-01_R116.md`): batch 29\n"
"     answered — B3 12–35°N; B10 exact; reef widths 4 / 10 / 18 km varying with warmth, depth, island size, type; LP's fjords opened\n"
"     (mouth cut + a delta stitch); LP-ISL-141 accepted.**")
edits.append((G, g_old, g_new))

texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor count {n} in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
