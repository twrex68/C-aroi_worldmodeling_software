import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f85 = """**F85 — The bathymetry front v2 (Worker B1, 2026-10-01 evening; workspace `<scratchpad>/worker_B1/`, NOTES.md 2094b86b…;
`CHANGELIST_v2_vs_R1.json` d6d56cd9…). All 13 of Reviewer R1's defects (F84) fixed and its 8 items answered; R115 folded in.
Design only under R115-4: smoke tests, no real measurement. The v1 files stay unchanged as the record. Plates copied to
`S12_bathymetry_front/` (`*_v2.png`).**
- *Checked by the integrator:* `b1_verify_pins_v1.py verify` → pins 29, manifest files 274: ALL MATCH
  (`PINS_runbook_v1.json` sha256 9c06ce3e…); the QA v4 diff against v3 touches only the year basis (`YEAR_S =
  cearoi_hydro_v2.YEAR_ED × 86400`, l.142), the `CEAROI_PROJECT` override and a `year_basis` report key; the Farhold
  smoke proof `qa_proof/proof_farhold_group.json` all_pass (Q_v4 = Q_v3 × 0.5891129, max rel. dev. 1.09e-7; conditioned
  surface, acc, strahler bit-identical).
- *What changed:*
  - **mouths (D37):** `provisional_mouths_v2.json`, 939 mouths ≥ 1,000 m³/s on the fixed basis (v1 1,319), both bases per
    mouth, confidence 211 HIGH / 306 MEDIUM / 422 LOW; the flagged Kethara mouth (77,374 m³/s fixed; L8 ≤ 19,377 nearby) stays
    LOW and seeds no fan; a catchment diagnostic `b1_qa_mouth_diag_v1.py` reproduces the QA routing exactly (smoke: Farhold);
  - **atlas v2:** trench locks on the R115 ruled margins only (B10: 90 north-coast cells dropped, 150 west-facing ruled; B5:
    393 south-facing); B7 an ordinary-trench contract; the arc trenches a GAP; the R30-2 hold dependency-derived (4.50 M km²,
    v1 14.57); the ACC guard on the real bottleneck (min 1,510 km, 41 sections 335.03–346.01°E); 96 quotes verbatim, the
    R15-6 misattribution fixed;
  - **enclosed waters from the masks:** Palan an open gulf (mouth ≥ 1,600 km), Holsein semi-enclosed (~400–600 km), Libera
    ~300–400 km, Kunis control-only (its label 285 km off LP's frame);
  - **provinces v2:** 305, from tectonics, slope, coast-normal sediment strips and sea-floor drainage basins (none
    unassigned; no coast-distance bands or Voronoi);
  - **reefs v2:** the Solis barrier share 31.5–32.1% by discharge basis; the dependency ledger 215 reef-segment + 57 mouth
    rows; the chain key "Eversummer" (k32 has 86 rows against R108-3's 84 islands — recorded, not reconciled);
  - **input manifest v2:** 158 rows (28 new: the pass-2 winds, the collapse and seam masks, the routing year basis);
  - goal register, reference catalogue (+ an M02 scarps-and-blocks window, the California Borderland; Monterey's quiet
    control inside its bounds), pilot plan (v1's pre-flight relabelled a floor), worker plan, questions: all v2.
- *The runbook* `RUNBOOK_bathymetry_preflight_v1.md` (3696500b…): R-0 pins → R-1 QA v4 proof on Kal Ushar → R-2 mouth
  diagnostics on the 12 sources → R-3 the 1,012-tile census → R-4 eight hardest cases with dependency-sized halos (300 / 420 km;
  0.1 / 0.2 km patches) × replay × 1.5-halo sufficiency → R-5 3×3 tile independence → R-6 enclosed waters on the 2 km raster →
  R-7 the global 2 km pre-pass → R-8 the Solis re-rank (null first, one lever at a time) → R-9 summary → R-10 cross-process
  replays; §15 the independent check. No tracked runs; Agent N's scratch 2 km raster is the pinned stand-in for the stitch
  (part B reruns R-3/4/6/7 on the tracked map). Estimate ~4–5 h on one process, < 3 GB disk. At 0.1 scale every case
  replays bit-exact and the tiles equal the single tile — the rule for the tile engine: operators exact to position (great-
  circle distances, position-keyed seeds).
- *The trench spec* `SPEC_trench_rerealization_v1.md` (0d7d80c3…; T0 = B2's first task): a new patcher → bed
  `c1_bathymetry_stageb_v9` (`--trench-mode v7|r115`, `--along-strike`, `--asym`, `--b3-band`, `--b10-deepest`); axes from
  the mainland only (no rings), ordered along the coast contour, smoothed and resampled every 10 km; the deepest point seeded in
  the central 60% and snapped exact; depth 0.70–1.00 × target along strike [PROPOSED]; ordinary trenches 6,000–8,000 m;
  asymmetric 80 / 130 km cross-section [PROPOSED]; held classes reset to v7 before the mean solve; lever sequence R0 null
  (bit-exact to v7) → R1 siting → R2 along-strike → R3 asymmetry; gates T1–T12; the L4 friction-depth comparison on its own grid
  with the coupled replay PENDING (R115-1); six plates; a check section. The tracked generation waits for the author's answers
  to ADQ-178 / ADQ-179 and the integrator's go.
- *Questions → batch 29 (ADQ-178…180).* Integrator defaults taken without asking (implementation choices inside rulings,
  listed in the batch): the R109 river-mouth exclusion uses the union of both discharge bases; Minith's approach contract
  covers the drawn corridor up to twice its narrowest drawn width; Palan / Holsein classified from the masks; the arc trenches
  a recorded gap.
- *Not done:* no real measurement; every coast-dependent product still on bed v7's 65 km coast; no trench rebuilt; QA v4 not
  installed (it installs after the runbook's R-1 proof passes). Some of B1's own new files were patched by sed / python
  one-liners (anchors asserted, every file re-run; NOTES §8).

"""
edits.append((A, "\n## 5. Successes", "\n" + f85 + "## 5. Successes"))

Q = "AUTHOR_DECISION_QUEUE.md"
anchor = "### S12, batch 28 — **ANSWERED 2026-10-01"
batch = ("### S12, batch 29 (2026-10-01 evening, THE BATHYMETRY FRONT v2 — Worker B1): audit F85; plates "
"`Review/overlays and ai output/S12_bathymetry_front/` (`B1_b3_west_segment_proposal_v2.png` for ADQ-178; `B1_atlas_world_65km_v2.png`). "
"Defaults the integrator took without asking (say if you want any changed): the reef river-mouth exclusion uses BOTH discharge bases (the "
"corrected routing QA and L8's own rivers, whichever is larger); Minith's approach contract covers the drawn corridor up to twice its narrowest "
"drawn width; Palan reads as an open gulf and Holsein as a semi-enclosed sea, from the masks; the island-arc trenches stay a recorded gap.\n\n"
"| ID | question | options (recommended first) | doc |\n|---|---|---|---|\n"
"| ADQ-178 | **Where Kethara's \"subtropical stretch\" lies for the B3 deep (−12,000 m)** (R115-2 asks for the segment on a plate before the bed is built). "
"Proposed: 12–35°N, the northern mirror of the −12° to −35° band R47-4 gave B10 on Karas Guran. On the current coast the west-facing margin inside it "
"runs 18.6–34.7°N (black on the plate, four pieces; the southern piece wraps the south-west corner). The ordinary trench takes the rest of the west "
"margin north of 35°N. The sea floor there is shallow today (median 258 m on the planned axis), so this is the largest change the ocean model will see "
"of the three deeps. | (a) 12–35°N as proposed — *recommended*; (b) a narrower band centred on the Andean ranges KE-R04 / R03 / R01 (R89-2); (c) another "
"band (give the latitudes) | F85 |\n"
"| ADQ-179 | **Does B10 keep an exact −11,500 m deepest point?** R115-1 names the −12,000 and −11,800 m deepest points; R43-3 says the three targets "
"−12,000 / −11,800 / −11,500 m stand. | (a) yes — B10's deepest point is exactly −11,500 m and the axis varies around it like the others — *recommended* "
"(nothing in R115 retires the third target); (b) B10 varies along its length with −11,500 m as a nominal level only | F85 |\n"
"| ADQ-180 | **Reef geometry bounds and the Solis barrier runs.** Agent K's reef types give fringing reefs ≤ 3 km wide, mixed fringing + barrier "
"segments with 1–5 km lagoons, and barrier reefs with 2–10 km lagoons (envelopes 3 / 8 / 13 km). The Solis barrier runs (about a third of the "
"eligible Solis coast) were ranked on an EXPERIMENT wind field, while reef rule A uses the production (pass-2) sea temperatures. | (a) use the "
"envelopes as pilot bounds, calibrate widths on the Great Barrier Reef / Society Islands / Bahamas, re-rank the Solis runs on the production pass-2 "
"winds (a Sonnet run is queued to measure the difference), and show the runs on a plate before building — *recommended*; (b) adopt K's widths and "
"runs as they are | F85 |\n\n")
edits.append((Q, anchor, batch + anchor))

Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **1 Oct, evening: STAGE I PROPOSAL IN (F82;"
h_new = ("     **1 Oct, late evening — R115 (batch 28 answered; R115-4: Opus designs, SONNET agents run compute and checks from runbooks) and\n"
"     the BATHYMETRY FRONT v2 (F85): Worker B1 fixed R1's 13 defects; the D37 QA fix `c1_terrain_routing_qa_v4` waits for its\n"
"     continent proof (runbook R-1); `RUNBOOK_bathymetry_preflight_v1.md` goes to a Sonnet runner (scratch only, on Agent N's 2 km\n"
"     prototype as the stand-in) then a Sonnet checker; `SPEC_trench_rerealization_v1.md` (bed v9) waits for batch 29\n"
"     (ADQ-178…180). The base stitch (Agent N) is still being designed; its runbook goes to a Sonnet runner next.**\n" + h_old)
edits.append((Hf, h_old, h_new))

M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "**R115: batch 28 answered; compute and checks run by Sonnet agents from the integrator's runbooks (R115-4).**"
m_new = (m_old + " **F85: the bathymetry front v2 (R1's defects fixed; QA v4 proposed, installs after its proof; the pre-flight runbook to a "
"Sonnet runner; the trench spec waits for batch 29, ADQ-178…180).**")
edits.append((M, m_old, m_new))

G = "AGENTS.md"
g_old = "SONNET AGENTS RUN THE COMPUTE AND THE CHECKS from written runbooks"
g_new = g_old + (" **F85: the bathymetry front v2; batch 29 (ADQ-178…180: the B3 band, B10's\n"
"     exact deepest point, the reef bounds); the pre-flight runbook with a Sonnet runner.**")
edits.append((G, g_old, g_new))

texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor count {n} in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
