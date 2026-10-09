import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
R110 = """# Author rulings R110 (2026-10-01): ADQ-159 — isolated spikes flattened and graded

Recorded by the integrator (S12, Opus). Chain: … R108 → R109 → **R110**.

## R110-1 — the one-cell spikes (ADQ-159, D36): **flatten and grade to neighbours**
> *"adq159 flatten and grade to neighbours"*

*(impl)* A new pass, `l3_spike_grade_v1`, runs after Stage F and before the sea-cliff collapse (chain v6).

**What counts as a spike:** a group of 1–3 land cells standing more than **1,100 m above the highest cell of the ring
around it**, outside the authored range and lone stamps. The 1,100 m threshold is the integrator's reading: it is the
illiriac face limit (R107-7) exceeded on every side.

**The fix:** the group is replaced by the harmonic (Laplace) grade of its neighbours, so the ground grades smoothly
between them. A cell is never raised, and water never changes.

**The eleven-sheet sweep (2026-10-01, the candidates' Stage F):**
- Below the threshold: about 560 groups of 1–3 cells at 300–1,100 m above their ring, outside the stamps. These are the
  dissected terrain's own summits (300 m over a 1.6 km cell is about 10° on every side). They are left alone.
- Above the threshold: **16 needles on five sheets** — the D36 kind.
  - Ela Tarëm: 8 at the full threshold, three of them at about 5,560 m on low plains.
  - Arisca-Ulthwain: 3, one of 5,897 m.
  - Alturasia: 3.
  - LP: 2, one of 2,936 m in a channel.
  - Kal Torith: 1.
- Inside the stamps, 12 groups over 1,100 m are reported and left (Kal Torith 5, Maris 5, Kal Ushar 1, Karas Guran 1),
  since the author's lone and range rules govern those (ADQ-129).
- The Ela Tarëm test passes every gate: only lowering, only the spike cells, water bit-exact, and no spike left outside
  the stamps. D36's cell went from 5,568 m to 15.5 m.

**Refits.** Ela Tarëm, LP, Arisca-Ulthwain and Alturasia are refit again with the spike grade and the collapse together
(tag `20261001_c2`), superseding their `20261001_c1`. Kal Torith takes it in the three-island refit (R108-4). Kal Ushar,
Maris, Karas Guran, Kethara, Sironia and Polnaria have no spike outside the stamps.
"""
wr("AUTHOR_RULINGS_2026-10-01_R110.md", R110)
edits = []
Q = "AUTHOR_DECISION_QUEUE.md"
q_old = "| ADQ-159 | **A one-cell 5,568 m spike on Ela Tarëm's coastal plain**"
q_new = "| ADQ-159 | **ANSWERED R110-1: flatten and grade to neighbours (16 needles > 1,100 m above their ring, five sheets).** ~~A one-cell 5,568 m spike on Ela Tarëm's coastal plain~~"
edits.append((Q, q_old, q_new))
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
d_old = "  sea-cliff check does not see it (not adjacent to water), nor did the lone or range gates (it belongs to no stamp). **Open;\n  a despike is a one-cell fix — the author's word (ADQ-159).**"
d_new = ("  sea-cliff check does not see it (not adjacent to water), nor did the lone or range gates (it belongs to no stamp). **R110-1\n"
"  (ADQ-159): flatten and grade to neighbours. The sweep found 16 such needles (> 1,100 m above their whole ring, outside the\n"
"  stamps) on five sheets; `l3_spike_grade_v1` grades them (chain v6). CLOSED when the c2 / r2 refits land.**")
edits.append((A, d_old, d_new))
f74 = """**F74 — The spike grade (R110-1; the integrator, 2026-10-01).**
- *The producer:* `l3_spike_grade_v1.py` (new). A group of 1–3 land cells standing more than 1,100 m above its whole ring,
  outside the range and lone stamps, is replaced by the harmonic grade of its ring. It only lowers, leaves water bit-exact,
  and produces a byte-identical copy when nothing is found.
- *The sweep* (report-only, the eleven candidates' Stage F; `<scratchpad>/spike_sweep/`):
  - At 300 m: 578 groups outside the stamps. 562 of them are under 1,100 m — the dissected terrain's own summits, left alone.
  - At 1,100 m:
    - Ela Tarëm 8 (three at about 5,560 m on 17–270 m plains);
    - Arisca-Ulthwain 3 (one of 5,897 m on a margin);
    - Alturasia 3 (up to 1,915 m on a 270 m plain);
    - LP 2 (2,936 m in a 35 m channel bank);
    - Kal Torith 1.
  - In the stamps over 1,100 m (reported, left): Kal Torith 5, Maris 5, Kal Ushar 1, Karas Guran 1.
- *The Ela Tarëm test:* 8 groups, 11 cells graded, every gate true (D36's 5,568 → 15.5 m).
- **Chain v6** (`c1_s12_rollout_v6.sh` = v5 + the spike grade before the collapse) runs the four affected rolled sheets after
  the collapse sequence: Ela Tarëm, LP, Arisca-Ulthwain, Alturasia, tag `20261001_c2`, superseding `_c1`. Kal Torith goes
  with the three-island refit. Kal Ushar and Maris keep `_c1`; Sironia and Polnaria keep their candidates (neither a cliff
  nor a spike).

"""
edits.append((A, "\n## 5. Successes", "\n" + f74 + "## 5. Successes"))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **1 Oct, R109 (`AUTHOR_RULINGS_2026-10-01_R109.md`):"
h_new = ("     **1 Oct, R110 (ADQ-159): spikes flattened and graded — `l3_spike_grade_v1` + CHAIN v6 (`c1_s12_rollout_v6.sh`); after the\n"
"     c1 collapse sequence a waiter (task: SPIKE+COLLAPSE) runs ET / LP / AU / Alturasia on v6 → `20261001_c2`; KG / KE / KT on v6 with\n"
"     Agent M's rebuild (→ `20261001_r2`). The FINAL CANDIDATES then: ET / LP / AU / Alturasia `_c2`; KU / Maris `_c1`; KG / KE / KT\n"
"     `_r2`; Sironia `20260929_r1`; Polnaria `20260929_v1`.**\n" + h_old)
edits.append((Hf, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "→ Agent K's Stage H v3.**"
m_new = m_old + (" **R110: spikes (> 1,100 m over their ring, outside stamps; 16 on five sheets) flattened and graded — `l3_spike_grade_v1`, chain "
"v6; ET / LP / AU / Alturasia refit to `20261001_c2`.**")
edits.append((M, m_old, m_new))
G = "AGENTS.md"
g_old = "     rule A; the reef types with some Solis barrier reef; a few bays on the completed coasts.**"
g_new = g_old + (" **R110: isolated spikes graded (`l3_spike_grade_v1`,\n"
"     chain v6 `c1_s12_rollout_v6.sh`); new runs use chain v6.**")
edits.append((G, g_old, g_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
