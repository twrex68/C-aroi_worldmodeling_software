import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
Q = "AUTHOR_DECISION_QUEUE.md"
q_old = "## OPEN-ITEMS INDEX (2026-10-02, integrator; every ADQ checked against the rulings R1–R116)"
q_new = ("## OPEN-ITEMS INDEX — **UPDATED by R117 (`AUTHOR_RULINGS_2026-10-02_R117.md`, 2 Oct):** ANSWERED: 183 (→ R117-1, the 40% fjord "
"rule applied NOW on every fjord coast), 184 (withdrawn; plates must carry context, R117-2), 186 (a, 170 m), 187 (yes), 188 (old sea floor "
"discarded except the habitability controls; resolves as (a)), 189 (an integrator decision, explained in R117-4), 102 (CHANGED: passes = raised "
"high plains, medium update), 103, 104, 105, 108, 109 (+ an outlet valley for mountain basins > 1,000 km²; ≤ 1 balanced endorheic basin per "
"continent), 133 (LP-level fjord detail on all fjord coasts). STILL OPEN: 185 (reef widths), 132/134, 136 (→ R117-10), 137 + D34, 138, "
"107 (recommend close), and the deferred items in E.\n\n"
"## OPEN-ITEMS INDEX (2026-10-02, integrator; every ADQ checked against the rulings R1–R116)")
edits.append((Q, q_old, q_new))
H = "CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md"
h_old = "regenerate `island_areas` and an inventory v4 from `island_gazetteer_authored_v4.json` (the \"Eversummser\" spelling enters via \"\n"
h_old = None
t = rd(H)
anchor = "*This handoff is updated in place by the sending integrator as the §3 items land, each with a dated line under this one.*\n"
assert t.count(anchor) == 1
i = t.index(anchor) + len(anchor)
# append at end of the dated list (end of file)
add = ("\n- **2026-10-02 — R117 (`AUTHOR_RULINGS_2026-10-02_R117.md`) CHANGES THE PLAN; read it before anything in §8.**\n"
"  - **The 40% fjord rule now runs BEFORE the bathymetry**, on every fjord coast (LP, Kethara, Kal Torith, AU south), and is part of b2. "
"Mouth = canyon width; −100 m centre; U-shaped, 10% of max depth per 10 m from shore; 5 m per 8–15 km upstream; all branches. The two R13 "
"fjords use the same rule. M-4 is therefore DONE in the base, not in the medium update. Producer being designed: Agent F, "
"`<scratchpad>/agent_F/` (`l3_fjord_extension_v1`). The 4 km two-mouth design (`l3_fjord_mouth_v1`) is superseded.\n"
"  - **The old sea floor is discarded except the habitability controls (R117-3).** B-2 builds the structural bed FRESH on the new coasts "
"from the provinces + the controls (walls by FUNCTION — basins, crest and mouth gates for the Scandinavia / Scotland conditions; Minith; the "
"circumpolar passage; the authored deeps; the 3,834 m mean). **T0 is NOT run as a tracked 65 km generation**; its trench rules (with the "
"R117-4 stop rule and water-only joining) go straight into B-2.\n"
"  - **Medium update additions:** passes become raised high plains between mountain bands (R117-7); closed mountain basins > 1,000 km² get "
"an outlet valley, ≤ 1 balanced endorheic basin per continent (R117-9); LP-level fjord detail on every fjord coast incl. Kal Torith / AU "
"(R117-10, with ADQ-136). Fidelity is judged on like-for-like, equal-extent windows (R117-8).\n"
"  - **Process (the author's warning in R117):** fresh, tightly scoped agents (do not resume huge-context agents); Sonnet for every non-design "
"step; technical choices decided and explained by the integrator, only authored/art choices asked; author plates with a locator, scale, "
"lat/lon, legend and a caption saying what is asked (R117-2).\n")
t = t.rstrip("\n") + "\n" + add
texts = {H: t}
for f, old, new in edits:
    tt = texts.get(f) or rd(f)
    n = tt.count(old); print(f"{f}: count {n}")
    assert n == 1
    texts[f] = tt.replace(old, new, 1)
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
tm = rd(M)
m_old = "lib v2 + b2 runbook designed; b2 waits for ADQ-183.**"
assert tm.count(m_old) == 1
texts[M] = tm.replace(m_old, m_old + " **R117 (`AUTHOR_RULINGS_2026-10-02_R117.md`): the 40% fjord rule applied NOW on every fjord coast "
"(b2 includes it; Agent F designing); the old sea floor discarded except the habitability controls (no tracked T0; B-2 builds fresh); passes "
"as raised high plains, basin outlets and LP-level fjord detail go to the medium update; ADQ-185 open.**", 1)
G = "AGENTS.md"
tg = rd(G)
g_old = "S12-11. **`CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md` —"
assert tg.count(g_old) == 1
texts[G] = tg.replace(g_old, "S12-12. **`AUTHOR_RULINGS_2026-10-02_R117.md` — R117 CHANGES THE BATHYMETRY/MEDIUM PLAN (read with S12-11):** the 40% "
"fjord rule now runs before the bathymetry on every fjord coast; the old sea floor is discarded except the habitability controls; passes become "
"raised high plains (medium update); author plates must carry context; the author's process warning (careful, cheap: fresh scoped agents, "
"Sonnet for non-design work).\n" + g_old, 1)
for f, tt in texts.items():
    wr(f, tt); print("written", f, len(tt))
