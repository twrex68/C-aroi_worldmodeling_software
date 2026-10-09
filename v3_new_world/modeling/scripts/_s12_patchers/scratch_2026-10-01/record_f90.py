import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f90 = """**F90 — R116-4, LP's fjord mouths and the delta stitch `20261001_b2`: DESIGNED and INSTALLED (Agent N2, 2026-10-02;
`<scratchpad>/agent_N2/`; runbook `RUNBOOK_stageI_delta_v1.md` cde47ebf…; expected hashes `expected_stageI_delta_smoke_v1.json`
5f44c031…). Proposal plates: `Review/overlays and ai output/S12_fjord_mouth_proposal/`.**
- *Installed by the integrator* (9 files, 9/9 sha256 equal the runbook §3): `l3_fjord_mouth_v1` c3deecb9…, `l3_clip_coast_splice_v2`
  1457e7e4…, `c1_stitch_delta_sources_v1` 05ec8237…, `c1_stitch_delta_seed_v1` af721934…, `c1_stitch_delta_compare_v1` 2b2d156a…,
  `c1_connectivity_ledger_v3` 360e847e…, `c1_stitch_rechecks_v3` 84ddf9b4…, `plates_stitch_v3` 5e14b9cd…, the chain
  `c1_stageI_delta_chain_v1.sh` 3a2a19f6… (`DELTA_WIDTH_KM`, default 4); the four patchers copied to `_s12_patchers/`.
- *The mouth cut:* each enclosed R13 body is opened at its shortest land crossing to the open ocean, measured in physical km. The
  channel cells become water with the fjord identity, at 0 m. Nearby land is only lowered, toward LP's own Norway-calibrated
  fjord-coast profile, which forms a saddle in the old sill ridge. The integrity pass is windowed per mouth, and splice v2
  (`--strict-zone`) keeps everything outside the mouth zones bit-exact. Each mouth records its centreline, width, length, bearing,
  threshold cells and former crest, for the bathymetry's sill contract.

  | | LP-FJ1-MOUTH | LP-FJ2-MOUTH |
  |---|---|---|
  | fjord body | 62,402 km² | 41,218 km² |
  | crossing | 4.49 km | 3.29 km |
  | former crest | 81 m | 817 m |
  | realized width at 4 km | 5.1 km | 5.46 km |
  | grade | nothing lowered | 43 cells lowered (max 377 m) |
  | new shore max | 82 m | 585 m |
- *Smoke on the real b1 LP products:*
  - the mouth cut: 11/11 gates;
  - integrity windows green, with no cuts or fills;
  - the splice: bit-exact outside the zones;
  - the 1,100 m check green;
  - `fjords_connected` false → TRUE on the native grid and on the master;
  - null proofs: the new versions equal the installed ones when their new options are off;
  - the delta manifest: the code digest is identical to b1's, and exactly the 182 LP-dependent master tiles change their
    dependency;
  - seeding copies 830 tiles (5.1 GB, hash-verified) and computes 182;
  - locality: 26 of 28 compared tiles are bit-identical to b1, and the 2 others differ only inside the mouth footprints.
- *Cost:* about 1.3–1.5 h (b1 took about 5 h); ≤ 8–10 GB; about 11 GB of disk.
- *For the author → batch 30:*
  - ADQ-183: the channel width (2 / 4 / 6 km; 4 [PROPOSED]), with the grade reach of 3 × the width;
  - ADQ-184: the FJ2 crossing site.
- *Integrator defaults:*
  - the channel takes the fjord identity rather than the ocean identity (both are sea at 0 m);
  - L8 routes both bodies as enclosed until the medium update (R116-4);
  - the technical IDs LP-FJ1/2-MOUTH are not names;
  - the delta's LP tail keeps `c1_terrain_routing_qa_v3`, for like-for-like comparison with b1's QA. That reading carries D37's
    ×1.6975 bias, which is recorded, and v4 is used everywhere else.
- *Run order:* the delta runs only after b1 (steps E–F, running) and its independent check pass, and after the author's width.
- *Incidents (recorded):*
  - three smoke processes exceeded the 4 GB smoke limit: the installed master producer loads all twelve sources (~4.3 GB), and the
    ledger fixture used 5.1 GB. Free RAM never fell below 39 GB;
  - three heredoc slips: two files were checked afterwards, and one stray Python process was killed by its own PID. No data was
    touched.

"""
edits.append((A, "\n## 5. Successes", "\n" + f90 + "## 5. Successes"))
Q = "AUTHOR_DECISION_QUEUE.md"
anchor = "### S12, batch 29 — **ANSWERED 2026-10-01"
batch = ("### S12, batch 30 (2026-10-02, LP's FJORD MOUTHS — R116-4; audit F90): plates `Review/overlays and ai output/S12_fjord_mouth_proposal/` "
"(each plate shows before, the proposed 4 km, the 2 km and 6 km alternatives, and the ridge transect). Defaults taken (say if you want any "
"changed): the new channel counts as part of the fjord, not open ocean (both are sea at 0 m); the land beside each mouth is graded down over 3× "
"the channel width; the underwater sill at each mouth is built in the bathymetry stage.\n\n"
"| ID | question | options (recommended first) | doc |\n|---|---|---|---|\n"
"| ADQ-183 | **How wide the two new fjord mouths are.** The channel cuts the old 4.6–6.7 km strip at the shortest crossing to the sea. On LP's grid "
"(cells 2.25 km north–south) a 2 / 4 / 6 km channel comes out at about 2.7 / 5.1 / 7.3 km at FJ1 and 2.2 / 5.5 / 6.6 km at FJ2. Norwegian fjord "
"mouths are narrow — roughly 1.5–5 km at their narrows (general figures, not from the project's reference set); the LP fjords themselves are "
"20–60 km wide. | (a) 4 km (realized 5.1 / 5.5 km) — *recommended*: still a clear narrows, at least two cells wide; (b) 2 km — the "
"narrowest, but FJ2 becomes a two-cell channel; (c) 6 km | F90 |\n"
"| ADQ-184 | **Where FJ2's mouth crosses the ridge.** The shortest crossing (3.29 km, as you accepted in R116-4) cuts a 817 m crest, and the land "
"beside it is graded down to a 585 m shore (43 cells lowered, up to 377 m). The next-best crossing is 3.97 km long over a 697 m crest. FJ1's "
"crossing is only 81 m high and needs no grading. | (a) keep the shortest crossing as built — *recommended* (what R116-4 accepted; the plate "
"shows a natural saddle); (b) use the lower 3.97 km crossing (less ridge lowered, a slightly longer channel) | F90 |\n\n")
t = rd(Q); assert t.count(anchor) == 1
edits.append((Q, anchor, batch + anchor))
H = "CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md"
h_old = "and resume a design agent from its workspace.\n"
h_new = h_old + ("\n- **2026-10-02 — the LP fjord mouths and the delta stitch b2 are designed and INSTALLED (F90).** Runbook "
"`<scratchpad>/agent_N2/RUNBOOK_stageI_delta_v1.md`, chain `scripts/c1_stageI_delta_chain_v1.sh` (`DELTA_WIDTH_KM`). It runs after b1 and its check "
"pass and after the author answers ADQ-183/184 (batch 30). The stitch the bathymetry binds to (B-0) is then **b2**, not b1: `fjords_connected` is true "
"and the ledger carries `bathymetry_interface.fjord_mouth_sills`.\n")
edits.append((H, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "(negative QA discharge over net-evaporating lakes) recorded for M-5.**"
m_new = m_old + (" **F89: b1's master DONE and checked; E–F resumed. F90: the LP fjord mouths + the delta stitch b2 installed "
"(`c1_stageI_delta_chain_v1.sh`); batch 30 (ADQ-183 width, ADQ-184 FJ2 site).**")
edits.append((M, m_old, m_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor count {n} in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
