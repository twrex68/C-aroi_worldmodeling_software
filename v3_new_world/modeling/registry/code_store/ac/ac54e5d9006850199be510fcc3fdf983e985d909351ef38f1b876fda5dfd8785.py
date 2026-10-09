import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
R109 = """# Author rulings R109 (2026-10-01): batch 25 — Titha's inlet, the reefs, the completed coasts

Recorded by the integrator (S12, Opus). Chain: … R107 → R108 → **R109**. Source: the author's reply in session 2026-10-01,
quoted verbatim per item, on batch 25 (`AUTHOR_DECISION_QUEUE.md`; audit F71; plates `S12_world_islands_H/*_v2.png`).
*(impl)* marks the integrator's implementation of the author's words, shown on plates before adoption.

## R109-1 — Titha's "V inlet" (ADQ-155): **a bay with a narrow inlet**
> *"Accepted, bay with narrow inlet"*

(a): the enclosed V (3,085 km² at 3.02°S 13.53°E) is a sea bay, joined to the NW bay by a narrow inlet. *(impl)* One
channel is opened at the narrowest crossing of the brush-overlap seam. "Narrow" is read as about 2–5 km. The channel must
hold through the Stage G feather. The bay's reef follows R109-2.

## R109-2 — the reef rule (ADQ-156): **rule A**
> *"accepted"*

A coast is reef-eligible where the coldest-season sea surface is ≥ 18 °C (the reef-building coral limit, Kleypas et al.
1999; the pass-2 coupled SST). No reef lies within 20 km × √(Q / 1,000) of a river mouth carrying ≥ 1,000 m³/s. Canon's
older reef band (annual 23–29 °C, 17.4%) is superseded for placement (a §3b note).

## R109-3 — reef types (ADQ-157): **as proposed, with some barrier reef in Solis**
> *"accepted, with some barrier reef in the solis range"*

(a), by Darwin's sequence along the R107-5 age order:
- Titha: fringing, on its authored NW bay.
- W-ISL-06: fringing.
- W-ISL-02 and W-ISL-03/04: fringing with barrier segments.
- Mon Alar and the LP Farhold limb: barrier reefs with lagoons.
- Fain, Eversummer and Kyvan: fringing.
- No atolls on drawn land.

**Plus barrier-reef segments with lagoons on part of the Solis chain.** *(impl)* These go on the outer or windward coasts
and the widest eligible shelf, roughly a quarter to a third of Solis's eligible coast, proposed on a plate. Reefs are
realized as bathymetry in the marine stage; Stage H carries them as a feature record.

## R109-4 — the two completed coasts (ADQ-158): **accepted, with a few bays added**
> *"add a few basy, otherwise accepted"* (bays)

The completed coasts of W-ISL-02 (south) and W-ISL-06 (east) stand, with a few INWARD bays added inside the R107-2 30%
envelope. *(impl)* That means 2–3 bays on W-ISL-02 and 1–2 on W-ISL-06, in the island's pen character, on a before/after
plate.

## Still open
- **ADQ-159:** the one-cell 5,568 m spike on Ela Tarëm (D36), which also asks for a sweep of all eleven sheets for other
  isolated spikes.
- **ADQ-136, ADQ-137 (with D34), ADQ-138:** on the rolled sheets.
- **ADQ-132 / ADQ-134:** the passes.
- **ADQ-129:** its speck limit.
- **ADQ-109 / D29.**
- **ADQ-133.**
- **ADQ-102…105, 107, 108.**
"""
wr("AUTHOR_RULINGS_2026-10-01_R109.md", R109)
edits = []
Q = "AUTHOR_DECISION_QUEUE.md"
q_old = "### S12, batch 25 (2026-10-01, Stage H v2: the group frame built, the coast completions, the reefs):"
q_new = ("### S12, batch 25 — **ANSWERED 2026-10-01: `AUTHOR_RULINGS_2026-10-01_R109.md`** (155 a bay with a narrow inlet; 156 rule A; "
"157 as proposed + some barrier reef in Solis; 158 accepted with a few inward bays added). ADQ-159 (the Ela Tarëm spike) stays open. The original batch:\n" + q_old)
edits.append((Q, q_old, q_new))
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f73 = """**F73 — R109 (batch 25 answered, 2026-10-01):**
- Titha's V is a sea bay joined to the NW bay by a narrow inlet (about 2–5 km).
- Reef rule A: coldest-season SST ≥ 18 °C plus the river-mouth exclusion.
- Reef types as proposed, plus barrier-reef segments with lagoons on part of the Solis chain.
- The two completed coasts are accepted, with a few inward bays added (2–3 on W-ISL-02, 1–2 on W-ISL-06).

All four are passed to Agent K, alongside its running tasks: the feather fix and the Stage H heights inputs on the group
frame. ADQ-159 (D36) stays open.

"""
edits.append((A, "\n## 5. Successes", "\n" + f73 + "## 5. Successes"))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **1 Oct, 10:07: the COLLAPSE (F72):"
h_new = ("     **1 Oct, R109 (`AUTHOR_RULINGS_2026-10-01_R109.md`): batch 25 answered — Titha's V a bay with a narrow inlet; reef rule A; the\n"
"     reef types + some Solis barrier reef; the completed coasts with a few inward bays. Passed to Agent K (Stage H v3, running).**\n" + h_old)
edits.append((Hf, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "D36 → ADQ-159.**"
m_new = m_old + " **R109: batch 25 answered (the inlet, reef rule A, Solis barrier reefs, bays on the completed coasts) → Agent K's Stage H v3.**"
edits.append((M, m_old, m_new))
G = "AGENTS.md"
g_old = "     the island rebuild. New runs use chain v5.**"
g_new = g_old + (" **R109 (`AUTHOR_RULINGS_2026-10-01_R109.md`): batch 25 answered — Titha's V a bay with a narrow inlet; reef\n"
"     rule A; the reef types with some Solis barrier reef; a few bays on the completed coasts.**")
edits.append((G, g_old, g_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
