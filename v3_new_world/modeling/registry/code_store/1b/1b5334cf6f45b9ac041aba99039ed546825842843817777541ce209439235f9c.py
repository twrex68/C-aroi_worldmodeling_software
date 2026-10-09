import io, os, shutil, hashlib
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
SRC = r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_K\STAGE_H_PROPOSAL.md"
DST = "CEAROI_S12_STAGE_H_PROPOSAL_2026-10-01.md"
if not os.path.exists(DST):
    shutil.copyfile(SRC, DST)
print("dossier", DST, hashlib.sha256(open(DST, "rb").read()).hexdigest()[:16])
edits = []
Q = "AUTHOR_DECISION_QUEUE.md"
anchor = "### S12, batch 22 (2026-09-29 midday, on the seam producer):"
batch = """### S12, batch 23 (2026-10-01, STAGE H — the Farhold world islands, a PROPOSAL for your correction before any heights, R85-1): dossier `CEAROI_S12_STAGE_H_PROPOSAL_2026-10-01.md` (Agent K; §1 the bodies, §2 the sheets, §3 coastlines, §4 the layouts with their Earth analogues, §7 the canon comparison, §8 what the stitch needs); plates `Review/overlays and ai output/S12_world_islands_H/` (`stageH_overview_farhold_world_islands.png`, `stageH_art_findings.png`, one `stageH_W-ISL-0n_*_layout.png` per body). The eleven continent sheets are rolled (audit F67); these answers gate Stage H, then the stitch (Stage I).

| ID | question | options (recommended first) | doc |
|---|---|---|---|
| ADQ-139 | **W-ISL-03 / W-ISL-04 are ONE island on the art** (lobes joined by a ~112 km neck at 2.02°S; the 64 km stitch split it). | (a) one island W-ISL-03, W-ISL-04 kept as its south lobe's id — *recommended*; (b) cut a strait at the neck; (c) keep a "pair" record | dossier §1, art-findings plate (2) |
| ADQ-140 | **Two coasts are inset edges, not drawn coasts:** W-ISL-02's south coast (straight along 10.72°S, 325 km — the Arisca-Ulthwain inset edge) and W-ISL-06's east coast (along 17.60°E, 249 km — the LP inset edge; LP's own sheet draws ocean there). | (b) complete each coast in the island's own pen character (≤ ~100 km past the cut, +5–12% area) on a plate for your confirmation — *recommended*; (a) keep the straight line as a giant collapse-scar cliff; (c) round off inside the cut; (d) you redraw them | §1, plates (3), (4) |
| ADQ-141 | **Titha's north lobe** (191,063 km², 18% of Titha) joins across a faint 1-px line. | (a) part of Titha (a brush-overlap remnant, like others inside the body) — *recommended*; (b) a separate island across a 1–5 km strait | §1, plate (1) |
| ADQ-142 | **Titha's summit position** ("the southern center", R45-5; the R16 red dot sits at 0.52 of the N–S extent). | (a) 7.66°S 13.58°E, the centroid of the main body's southern half — *recommended*; (b) the red dot, 5.21°S 13.17°E; (c) the main-body centroid 6.23°S 13.28°E | §4.1, Titha plate |
| ADQ-143 | **The age order** ("by position on the track"; only W-ISL-06 lies on the principal limb). | (a) by distance from Titha: Titha active < W-ISL-06 < W-ISL-03/04 ≈ W-ISL-02 < Mon Alar (the plume-spread reading, cf. Réunion–Rodrigues) — *recommended*; (b) strict along-track (W-ISL-02 and 03/04 then upstream: an earlier pulse); (c) you assign | §1, §4 |
| ADQ-144 | **Heights and forms by age.** | (a) as proposed: Titha's shield radius 90 km to the 6,500 m datum; W-ISL-06 summit 2,400–2,800 m (Réunion stage); W-ISL-02 1,900–2,300 m and W-ISL-03/04 1,500–1,900 m each (Kauai stage, radial canyons, cirques); Mon Alar a 1,300–1,900 m plateau with central volcanoes to 2,200–2,700 m; uncut-surface shares from the ETOPO analogues — *recommended*; (b) Titha's shield 140 km radius; (c) scale the older summits by a factor you name | §4 |
| ADQ-145 | **Cliffs.** | (a) R96's 20% on every island on the windward (E) headlands, Titha's authored south tip at the plateau edge (450–650 m), 100–300 m elsewhere, R106-4's graded patches — *recommended*; (b) the old shields' windward cliffs at Nā Pali scale (500–900 m) — and: do illiriac rock strengths change basalt cliff stability at those heights? | §3 |
| ADQ-146 | **The island contract (R100-3) and R104-7 on these hotspot islands.** | (a) authored-recipe exceptions (R85-1): Mon Alar's plateau held inside the contract's numbers, the old shields' uncut surfaces as the surviving plateau share, Titha and Mon Alar "busy", the other three "medium", R104-7 not applied — *recommended*; (b) apply the contract in full (conflicts with the shields); (c) make W-ISL-06 a lower-detail R104-7 island | §4.6 |
| ADQ-147 | **What Mon Alar is.** | (a) an extinct plume-built trap plateau: stepped benches, three eroded central volcanoes, deep gorges in the equatorial rain — *recommended*; (b) an Iceland-type plateau astride a spreading ridge (needs the unbuilt B4 / B8 geometry); (c) a low Kerguelen-type plateau, mostly ≤ 1,000 m | §4.5 |
| ADQ-148 | **The frames.** | (b) one Farhold group frame, 3,200 × 2,224 cells at 1 km/px (one chain, continuous margins, no overlaps; per-body ids, plates and tables) — *recommended*; (a) one frame per body (6.1 M cells, overlapping frames) | §2 |
| ADQ-149 | **The Stage G shoreline feather on the world islands.** | (a) R86-1's 2× (RMS 4 km, peak 8 km, longest wave 80 km), seeded per island — *recommended*; (b) 1×; (c) 2× from an outline that keeps the 8 km area exactly | §3 |
| ADQ-150 | **Reefs and the summit.** | reef (a) Titha's authored NW fringing reef only (~657 km) — *recommended*; (a′) also fringing reefs on the old shields' leeward coasts. Summit (b) Titha's 6,500 m summit at 5°S follows the Stage E snowline rule (ice and small cirques if the climate says so) — *recommended*; (b′) exclude the cone (an active, hot summit) | §3, §4.1 |

"""
edits.append((Q, anchor, batch + anchor))
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f68 = """**F68 — Stage H started as a PROPOSAL (Agent K, 2026-10-01 06:2x–07:0x; dossier `CEAROI_S12_STAGE_H_PROPOSAL_2026-10-01.md`, plates
`S12_world_islands_H/`, 8; scripts k01–k12 and notes in `<scratchpad>/agent_K/`, reproducible bit-for-bit). No heights (R85-1).**
- *The bodies (the world art at 8.06 km/px; spherical areas):* Titha (W-ISL-01) 1,056,997 km² (+8% on R45-5's figure), W-ISL-06
  68,518, W-ISL-03 + 04 124,194 (ONE body), W-ISL-02 325,806, Mon Alar (W-ISL-05) 881,594 (+11%); the R45 square-mile figures were
  the 64 km stitch's cell areas (5–36% under the art). Findings on the art: W-ISL-03/04 one island joined by a ~112 km neck; two
  straight stroke-less coasts are inset edges (W-ISL-02's south at 10.72°S, 325 km; W-ISL-06's east at 17.60°E, 249 km); Titha's
  north lobe joins across a faint 1-px brush-overlap line; the R16 red dot sits at 0.52 of Titha's N–S extent; `farhold_track_v3`
  predates W-ISL-05/06.
- *The design:* local equirectangular frames at 1.0 km/px (the E-W / N-S step mismatch ≤ 1.85% — never resampled), served by the
  existing affine path of `cearoi_s12_sheet_geom_v1` through a synthetic transform record (checked to 1.4e-14°); a v2 adapter with
  a `LatLonSheet` class proposed; one Farhold group frame 3,200 × 2,224 recommended (ADQ-148). Coastlines from the art's landness at
  1 km, then Stage G's feather at R86-1's 2×. Interiors by the hotspot-age recipe (R85-1) with bands from in-repo ETOPO analogues
  (Big Island, Réunion, Kauai, Iceland, the Ethiopian traps — the Stage A rows) and the Hawaiian summit decline with age; the
  island contract read as authored-recipe exceptions (ADQ-146). Things outside the adapter to settle when built: per-slug inputs
  (partition, ranges / regions entries, `SHEET_TAG`), the small-cell trigger on a knife edge for Titha (0.99994 km vs 1.0), Stage F's
  R96 island-coast rule on a one-body sheet (pass the cliff arcs explicitly), the Stage E snowline on Titha's summit.
- *What the stitch (Stage I) needs from H:* per body or group frame the final surface, partition and frame record; owner codes
  per body (replacing the stitch's 254) under the area-preserving rule; a redefined Titha-datum gate (a 64 km cell mean holds
  ~2,000–3,000 m on the summit cell, not 6,500 m — the datum lives on the native sheet, carried as a feature record); the
  ADQ-139…141 answers (ids, outlines, areas; W-ISL-06 completed east enters the LP frame → a precedence rule); the marine
  handoffs (the reef, narrow volcanic shelves, island bases on the Farhold swell); native L8 routing (retiring
  `c1_l8_world_islands_v1`); the gates (volcanic band relief at 1 km, the R96 / R106-4 shares, the summit datum).
- *Canon (§3b):* the art adds ~92,000 sq mi across the five bodies (~0.06% of world land) — drift toward habitable, inform only;
  the L8 island figures become invalid once Stage H heights exist. **The questions are batch 23, ADQ-139…150.**

"""
edits.append((A, "\n## 5. Successes", "\n" + f68 + "## 5. Successes"))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     built until the author answers.**\n"
h_new = h_old + ("     **07:1x, 1 Oct: the STAGE H PROPOSAL IS IN (audit F68; `CEAROI_S12_STAGE_H_PROPOSAL_2026-10-01.md`; plates `S12_world_islands_H/`):\n"
"     batch 23 = ADQ-139…150 in the queue. Nothing runs until the author answers; then the Stage H build (the adapter v2, the per-slug\n"
"     inputs, Stages C–G on the island frame(s), native L8) and the stitch v2 (Stage I).**\n")
edits.append((Hf, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "Next: the stitch (H / I), then the world map.**"
m_new = m_old + (" **07:1x: the Stage H proposal for the six Farhold world islands is in (audit F68; dossier "
"`CEAROI_S12_STAGE_H_PROPOSAL_2026-10-01.md`; plates `S12_world_islands_H/`) — batch 23 (ADQ-139…150) awaits the author.**")
edits.append((M, m_old, m_new))
G = "AGENTS.md"
g_old = "     polar reduction) and the world-map render.**"
g_new = g_old + (" **07:1x: the STAGE H PROPOSAL (the six Farhold world islands; audit F68, dossier\n"
"     `CEAROI_S12_STAGE_H_PROPOSAL_2026-10-01.md`, plates `S12_world_islands_H/`) — batch 23, ADQ-139…150, awaits the author; no\n"
"     heights before the answers (R85-1).**")
edits.append((G, g_old, g_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
for f, old, new in edits:
    texts[f] = texts[f].replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
