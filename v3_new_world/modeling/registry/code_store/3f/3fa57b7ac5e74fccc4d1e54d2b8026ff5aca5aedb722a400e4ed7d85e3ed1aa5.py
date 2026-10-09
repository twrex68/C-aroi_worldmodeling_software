import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []

Q = "AUTHOR_DECISION_QUEUE.md"
q_old = "| ADQ-135 | **KT-1 is flat by its ruled band.**"
q_new = ("| ~~ADQ-135~~ | **RESOLVED — R106-1 (a), 2026-09-29: \"lets do a, point 1 is accepted\" — driver v32 `--hill-headroom` on EVERY "
"sheet (the run uplift of the hill kinds scaled to a ~150 m margin, the lone surroundings excluded from the fit statistics, the "
"symmetric fit about the mean for every hill-kind group), window-proven then rolled to the remaining sheets and refit onto the "
"finished ones from their archived tiles (R106-3). With it the author added THE SEAM RULE (R106-2: plateaus and cliffs grade into "
"the land, at most 10–15% of an interior join extreme; Pantal's north and south plateaus the example) → the new producer "
"`l3_seam_grade_v1` between Stages D and E.** *(the original question:)* **KT-1 is flat by its ruled band.**")
edits.append((Q, q_old, q_new))
q2_old = "### S12, batch 21 (2026-09-28 evening, after Kal Torith rolled):"
q2_new = ("**R106 (2026-09-29 morning, `AUTHOR_RULINGS_2026-09-29_R106.md`): ADQ-135 RESOLVED (a) — point 1 accepted (driver v32 for "
"every sheet); the SEAM RULE added (R106-2; the integrator's reading = the producer `l3_seam_grade_v1` between D and E, calibrated "
"on the ETOPO Colorado Plateau edges, 12% of each interior join kept sharp by default; plates for the author before it rolls); "
"the remaining sheets wait for both, the finished sheets are refit from their archived tiles (R106-3). Agents H (v32) and I (the "
"seam producer) building since 09:2x.**\n\n" + q2_old)
edits.append((Q, q2_old, q2_new))

G = "AGENTS.md"
g_old = "     ADQ-135); Maris running from 06:25 (a ~37 M-cell group tile, about a day).**"
g_new = (g_old + " **R106 (`AUTHOR_RULINGS_2026-09-29_R106.md`, 29 Sep\n"
"     morning): ADQ-135 RESOLVED (a), point 1 accepted → driver v32 `--hill-headroom` on every sheet (Agent H); THE SEAM RULE\n"
"     (R106-2): plateaus and cliffs grade into the land, at most 10–15% of an interior join extreme, Pantal the example → the new\n"
"     producer `l3_seam_grade_v1` between Stages D and E (Agent I); R106-3: the four remaining sheets WAIT for both (the v31\n"
"     waiter stopped 09:1x; Maris finishes on v31, its bookkeeping by a watcher), then chain v3 (C → [fjord] → D v32 → seam grade\n"
"     → E → F → integrity → QA → plates → review → hill cap); the finished sheets are REFIT by a refit chain from their ARCHIVED\n"
"     tiles (only the changed tiles re-run) — the compute is kept.**")
edits.append((G, g_old, g_new))

M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "one giant group tile of ~37 M cells — a day's run).**"
m_new = (m_old + " **R106 (29 Sep morning): ADQ-135 RESOLVED (a) → driver v32 `--hill-headroom` on every sheet (Agent H); the SEAM "
"RULE (plateaus/cliffs grade into the land, ≤ 10–15% of an interior join extreme; Pantal) → `l3_seam_grade_v1` between D and E "
"(Agent I); the four remaining sheets wait for both (the v31 waiter stopped; Maris finishes on v31), then chain v3; the seven "
"finished sheets are refit from their archived tiles by a refit chain (the compute kept).**")
edits.append((M, m_old, m_new))

Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_anchor = "     **THE ORDER FROM HERE:** AU finishes on v30 →"
h_new = ("     **R106 (29 Sep 09:1x–09:2x; `AUTHOR_RULINGS_2026-09-29_R106.md`): ADQ-135 RESOLVED (a), point 1 accepted; THE SEAM RULE\n"
"     added; the fixes roll to the remaining plates and are RE-RUN on the finished ones keeping the compute.** Done at once: the v31\n"
"     sequence waiter's loop shell (bash 15608) was stopped (Maris's chain 48892 runs on; a watcher does its bookkeeping and\n"
"     launches nothing); Agent H builds driver **v32 `--hill-headroom`** (patcher `_s12_patchers/make_mountain_lem_v32.py`; the run\n"
"     uplift of the hill kinds by a 150 m margin, the lone surroundings excluded from the fit statistics, the symmetric fit for\n"
"     every hill-kind group; the signature change only on tiles holding hill-kind cells so range tiles resume; windows KT-1,\n"
"     SI-2a, UA-4, KE-2 + three bit-exact nulls; plates `S12_hill_headroom_v32/`; notes `<scratchpad>/agent_H/NOTES.md`);\n"
"     Agent I builds the producer **`l3_seam_grade_v1.py`** (between D and E; feature-unit seams, the extreme threshold\n"
"     calibrated on the ETOPO Colorado Plateau edges, 12% of each interior join kept sharp, the rest graded as a dissected\n"
"     escarpment; gates: extreme share ≤ 15% per sheet and class, protections bit-exact, ceiling, outlet-connected; tests on\n"
"     Sironia/Pantal, ET, LP, Kethara; plates `S12_seam_grade_v1/`; notes `<scratchpad>/agent_I/NOTES.md`).\n"
"     **THE ORDER FROM HERE (R106-3):** Maris finishes on v31 (its watcher: archive + registry) → v32 and the seam producer\n"
"     checked by the integrator (audit F60/F61), the chain v3 written (`c1_s12_rollout_v3.sh`: C → [fjord] → D v32 (+ the case\n"
"     on small-cell sheets) → seam grade → E → F → integrity → QA → plates → review → [fjord review] → hill cap) and the refit\n"
"     chain (`c1_s12_refit_v1.sh <slug> <src_gen> <new_gen>`: copy the archived tiles to a fresh work folder → D v32 resumes,\n"
"     only the hill-kind tiles re-run → seam grade → E … hill cap) → the four remaining sheets on chain v3 (Alturasia, Karas\n"
"     Guran, Kal Ushar, Polnaria) → the seven finished sheets refit (ET, LP, Kethara, Kal Torith (~11.5 h: its group tile),\n"
"     Arisca-Ulthwain, Sironia, Maris) → the stitch. One tracked run at a time; each sheet reported with its plates.\n"
"     *(The older order below stands as the record of the v30/v31 sequence.)*\n" + h_anchor)
edits.append((Hf, h_anchor, h_new))

texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
for f, old, new in edits:
    texts[f] = texts[f].replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
