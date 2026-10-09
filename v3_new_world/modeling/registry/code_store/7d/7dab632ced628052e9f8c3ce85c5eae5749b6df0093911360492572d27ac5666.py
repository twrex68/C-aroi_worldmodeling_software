from pathlib import Path
# AGENTS
p = Path("AGENTS.md"); s = p.read_text(encoding="utf-8")
R = [("S12-8. **The v4 candidates after the critical review (2026-09-26, chains P2 and Q2) — THE CURRENT CANDIDATES.**",
      "S12-8. **The candidates after the critical review (2026-09-26): ET v4 (chain P2), LP v5 (chain Q3) — THE CURRENT CANDIDATES.**"),
     ("audit §4 **F30–F38**, §6 **D18–D23**", "audit §4 **F30–F39**, §6 **D18–D23**"),
     ("   - driver `l3_mountain_lem_v13` (soft ceiling, the canyons' inner gorge, `--family-rough-v 2`);",
      "   - driver `l3_mountain_lem_v13` (soft ceiling, the canyons' inner gorge, `--family-rough-v 2`) and **v14** (the one-summit\n     rule for plateau lones; LP only, re-fitted from chain Q2's tiles);"),
     ("   Chains `c1_s12_chain_p2_v1.sh` (ET → `*_20260926_v4_ela_tarem`) and `c1_s12_chain_q2_v1.sh` (LP →\n   `*_20260926_v4_lp`); plates `Review/overlays and ai output/S12_sheet_build_v3/`. **The heights v17 candidates are\n   `drainage_integrity_20260926_v4_ela_tarem/…_elev_integrity.npy` and `drainage_integrity_20260926_v4_lp/…`.**",
      "   Chains `c1_s12_chain_p2_v1.sh` (ET → `*_20260926_v4_ela_tarem`) and `c1_s12_chain_q3_v1.sh` (LP →\n   `*_20260926_v5_lp`, on chain Q2's field `uplift_field_20260926_v4_lp` and tiles); plates\n   `Review/overlays and ai output/S12_sheet_build_v3/`. **The heights v17 candidates are\n   `drainage_integrity_20260926_v4_ela_tarem/…_elev_integrity.npy` and `drainage_integrity_20260926_v5_lp/…`.**"),
     ("second review measured) and `uplift_field_20260926_v3_lp` (chain Q, stopped).",
      "second review measured), LP `*_20260926_v4_lp` beyond its field (chain Q2: two twin-topped plateau lones, F39) and\n   `uplift_field_20260926_v3_lp` (chain Q, stopped).")]
for o, n in R:
    assert s.count(o) == 1, o[:70]
    s = s.replace(o, n)
p.write_text(s, encoding="utf-8")
# queue header
q = Path("AUTHOR_DECISION_QUEUE.md"); t = q.read_text(encoding="utf-8")
o = "§4 F15–F38 and §6; the CANDIDATES are chain P2 `*_20260926_v4_ela_tarem` and chain Q2 `*_20260926_v4_lp`"
assert t.count(o) == 1
t = t.replace(o, "§4 F15–F39 and §6; the CANDIDATES are chain P2 `*_20260926_v4_ela_tarem` and chain Q3 `*_20260926_v5_lp`")
o2 = "Islands with drawn mountains stay under 0.6 x their stamp top; the authored Fain islands are excluded. | (a) **as built** — *recommended*; (b) a lower cap (e.g. 1,500 m); (c) name islands to raise, lower or flatten | audit F35, F37 |"
assert t.count(o2) == 1
t = t.replace(o2, "Islands with drawn mountains stay under 0.6 x their stamp top; the authored Fain islands are excluded. The seeded characters left 16 of LP's 159 islands \"flat\" (the record surface with carved valleys), four of them large (20,000–99,000 km²). | (a) **as built** — *recommended*; (b) a lower cap (e.g. 1,500 m); (c) no \"flat\" character above a size (say 10,000 km²); (d) name islands to raise, lower or flatten | audit F35, F37, F39 |")
q.write_text(t, encoding="utf-8")
# audit table
a = Path("CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"); u = a.read_text(encoding="utf-8")
R2 = [("**The candidates (status: CANDIDATE, awaiting the author's sign-off): ET v4 (chain P2), LP v4 (chain Q2).**",
       "**The candidates (status: CANDIDATE, awaiting the author's sign-off): ET v4 (chain P2), LP v5 (chain Q3).**"),
      ("| stage | LP (chain Q2) | Ela Tarëm (chain P2) |", "| stage | LP (chains Q2 / Q3) | Ela Tarëm (chain P2) |"),
      ("| D (driver v13) | `mountain_lem_20260926_v4_lp` (+ `_lem_start.npy`, `_lem_raw.npy`) | `mountain_lem_20260926_v4_ela_tarem` |",
       "| D (driver v14 LP / v13 ET) | `mountain_lem_20260926_v5_lp` (+ `_lem_start.npy`, `_lem_raw.npy`) | `mountain_lem_20260926_v4_ela_tarem` |"),
      ("| E (glacial v2) | `glacial_20260926_v4_lp` |", "| E (glacial v2) | `glacial_20260926_v5_lp` |"),
      ("| F (plains v6) | `heights_v17_20260926_v4_lp` |", "| F (plains v6) | `heights_v17_20260926_v5_lp` |"),
      ("| integrity v3 (**the candidate surface**) | `drainage_integrity_20260926_v4_lp` |", "| integrity v3 (**the candidate surface**) | `drainage_integrity_20260926_v5_lp` |"),
      ("| routing QA v2 | `routing_qa_20260926_v4_lp` |", "| routing QA v2 | `routing_qa_20260926_v5_lp` |"),
      ("| sheet plates v3 | `plates_v17_20260926_v4_lp` |", "| sheet plates v3 | `plates_v17_20260926_v5_lp` |"),
      ("| review sites / crops | `review_sites_20260926_v4_lp`, `plates_review_20260926_v4_lp` |", "| review sites / crops | `review_sites_20260926_v5_lp`, `plates_review_20260926_v5_lp` |"),
      ("| R94 fjord review | `plates_fjord_review_20260926_v4_lp` | — |", "| R94 fjord review | `plates_fjord_review_20260926_v5_lp` | — |"),
      ("- Chain Q (LP v3): `uplift_field_20260926_v3_lp` only (the 4,284 m island, F37); its Stage D was stopped.",
       "- Chain Q (LP v3): `uplift_field_20260926_v3_lp` only (the 4,284 m island, F37); its Stage D was stopped.\n- Chain Q2 (LP v4): `mountain_lem_20260926_v4_lp` onward (two twin-topped plateau lones, F39); its field\n  `uplift_field_20260926_v4_lp` and its tile checkpoints carry into LP v5.")]
for o, n in R2:
    assert u.count(o) == 1, o[:70]
    u = u.replace(o, n)
a.write_text(u, encoding="utf-8")
# dossier
d = Path("CEAROI_S12_STAGES_G_A_B_DOSSIER_2026-09-24.md"); v = d.read_text(encoding="utf-8")
R3 = [("## 13. The R93–R99 build, its critical review, and the v4 candidates (chains N, N4, P, Q, P2, Q2; 2026-09-26)",
       "## 13. The R93–R99 build, its critical review, and the candidates (chains N, N4, P, Q, P2, Q2, Q3; 2026-09-26)"),
      ("stamp-less island lifted to 4,284 m (LP v4, chain Q2). Everything is recorded in\n`CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md` §4 (F30–F38) and §6 (D18–D23).",
       "stamp-less island lifted to 4,284 m (LP v4, chain Q2) and re-fitted for two twin-topped plateau lones (LP v5, chain Q3).\nEverything is recorded in `CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md` §4 (F30–F39) and §6 (D18–D23)."),
      ("(`l3_mountain_lem_v13.py`) → Stage E v2", "(`l3_mountain_lem_v13.py`; LP `v14`) → Stage E v2"),
      ("(chain P2), LP `*_20260926_v4_lp` (chain Q2)**", "(chain P2), LP `*_20260926_v5_lp` (chain Q3, on chain Q2's field and tiles)**"),
      ("### 13.3 The candidates (ET v4 chain P2, LP v4 chain Q2)", "### 13.3 The candidates (ET v4 chain P2, LP v5 chain Q3)")]
for o, n in R3:
    assert v.count(o) == 1, o[:70]
    v = v.replace(o, n)
d.write_text(v, encoding="utf-8")
print("ok")
