import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
G = "AGENTS.md"
g_old = "**START HERE, in order:**\nS12-10."
g_new = ("**START HERE, in order:**\n"
"S12-11. **`CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md` — THE HANDOFF FOR THE BATHYMETRY PHASE AND THE MEDIUM UPDATE (the\n"
"   author, 1 Oct: \"before running the real recipes write a handoff for the bathymetry and fine land tuning feedback run to be done by\n"
"   other agents\").** The hand-over point is the first REAL marine recipe. It binds the two governing packages\n"
"   (`ChatGPT/bathymetry_creation_instructions_20260925/`, `ChatGPT/s12v2 audit/medium_handoff_v1/`) to the actual state: the\n"
"   final land candidates (F80/F81), the base stitch `20261001_b1` (F86), the bathymetry front v2 (F85), the pre-flight findings\n"
"   that must be fixed first (F87: non-local tiling, exact lock masking, the QA v4 proof), R115–R116, the work packages B-0…B-7 and\n"
"   M-0…M-7, the in-flight items with their resume steps, and preservation. Read it after S12-10.\n"
"S12-10.")
edits.append((G, g_old, g_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = ("**R116: batch 29 answered (B3 12–35°N; B10 −11,500 m exact; reef widths 4 / 10 / 18 km by warmth / depth / island size / "
"type; LP's R13 fjords opened → a delta stitch; LP-ISL-141 accepted).**")
m_new = m_old + (" **F87: the pre-flight RUN (four findings to fix before real recipes; QA v4 not installed). THE HANDOFF for the bathymetry "
"phase and the medium update: `CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md` (other agents take over at the first real marine "
"recipe).**")
edits.append((M, m_old, m_new))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **1 Oct, late evening — R116 (`AUTHOR_RULINGS_2026-10-01_R116.md`):"
h_new = ("     **1 Oct, ~20:30 — F87 (the pre-flight run; findings) and THE BATHYMETRY + MEDIUM HANDOFF\n"
"     `CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md` (the author: other agents run the bathymetry and the fine land tuning\n"
"     feedback run; the hand-over point is the first real marine recipe).**\n" + h_old)
edits.append((Hf, h_old, h_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor count {n} in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
