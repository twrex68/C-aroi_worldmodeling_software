import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f86 = """**F86 — Stage I, the base stitch: DESIGNED, INSTALLED, RUNNING (Agent N design 2026-10-01; runbook
`<scratchpad>/agent_N/RUNBOOK_stageI_v1.md` 52f073bf…; expected-hash file `expected_stageI_smoke_v1.json` 281363a5…; Agent N's
STAGE_I_PROPOSAL erratum: 41 lake bodies, not 46).**
- *Installed by the integrator* (16 files copied byte-identically into `scripts/`, 16/16 sha256 equal to the runbook §3):
  `cearoi_world_stitch_lib_v1` 5a6be94c…, `cearoi_s12_sheet_geom_v3` 7c83f99f… (+ `test_cearoi_s12_sheet_geom_v3`),
  `l3_clip_coast_v1` 30dce94c…, `l3_clip_coast_splice_v1` 470ecbd5…, `c1_stitch_manifest_v1` dc4ce8fa…, `c1_world_stitch_v2`
  fa05c48c…, `c1_world_master_v1` f0683532…, `c1_world_raster_2km_v1` fbe703b0…, `c1_connectivity_ledger_v2` abc5527d…,
  `c1_stitch_rechecks_v2` c7792175…, `plates_stitch_v2` 077a95ea…, `test_stitch_stability_v1`, `test_stitch_independence_more_v1`,
  the checker's `check_stageI_independent_v1` aac91e91…, the chain `c1_stageI_chain_v1.sh` b0cb0736….
- *The chain:* A the clip coasts (AU, LP, KG; inward natural coast, the shore graded to each island's own natural-coast profile;
  the integrity pass WINDOWED per island and spliced — a sheet-wide rerun changed 7,577–23,357 cells outside the islands by up
  to 800 m, D29) → B the manifest (12 sources; 1,012 master / 128 map tiles) → C the 65 km grid + physics mask v2 + the canon
  relief set → D the detailed master 93,368 × 43,766 (~707 m; land / water layers only, R114-7) + a separate-process replay →
  E the 32,768 × 15,360 map grid by exact area aggregation + replay → the stability / independence proofs → F the ledger,
  rechecks, plates (`S12_stitch_v2_base/`, `S12_clip_coast/`). ~4.5–5.5 h; ≤ 10 GB; ~15 GB disk.
- *Smoke (untracked, final code):* clip coasts 9/9 gates per sheet (AU 503 / 782 cells taken / changed, LP 109 / 200, KG 904 /
  2,136; area ISL-045 −12.35%, ISL-058 −9.83%, LP-ISL-141 −36.33%, Larens −11.61%; QA and hill-cap measures equal F80's); the
  65 km grid 8/8 gates, land 155.2869 M sq mi (28.963%), two runs bit-identical; 31 master tiles (closure ≤ 3e-8, no land
  from two sources, Titha 6,500.0, Kethara 8,423.99, replay 23/23); one map tile (replay equal; land = the prototype to
  1e-12); the proofs ALL_OK; the checker tool green with its negative controls failing as they should.
- *Relief set (to canon per R114-9 once tracked):* mean 2,058 ft, median 868 ft, above 10,000 ft 4.09%, below 500 ft 26.3%,
  highest 8,424 m (Kethara), lowest land −3,630 m (the Sil craters). The class-to-canon-line mapping is Agent N's proposal
  (mountain belts 18.82 M sq mi = 12.1%; dissected upland / foothill 10.86 = 7.0%; passes 0.150; enclosed valleys 0.250; lakes
  and channels 3.455).
- *Found and put to the author (batch 29):*
  - **ADQ-181 — R13 not realized:** LP's two R13 fjords (62,402 and 41,218 km²; ruled "open to the ocean") are enclosed in every
    partition since v3 by a 2–3 cell (4.6–6.7 km) strip — the old R12 sill (highest land on the cut lines 80 m and 668 m). The
    ledger reports `fjords_connected: false` (expected; not a stop);
  - **ADQ-182 — LP-ISL-141** loses 36.3% of its area under the thin-tail rule (a column ≤ 2 cells deep goes to sea); the
    completion is inward only (an outward bulge needs the island re-hosted on a local frame; not built).
- *Recorded, not asked:* the Farhold foreign gap (in the ledger, R114-9); the 603 R6-3 cells stay sea (R114-4); some lake
  spill points are integrity outlet cuts below the lake level (the hydrology stage reconciles them); Kal Torith's tip off the
  grid (R114-5); bed v7 a manifest reference only (R114-7).
- *R115-4 execution:* a Sonnet RUNNER executes the runbook as `TAG 20261001_b1` (log `logs/stageI_20261001_b1.log`; report
  `<scratchpad>/runner_stageI/`), then an independent Sonnet CHECKER runs §8. Beside it, a second Sonnet runner executes the
  bathymetry pre-flight (F85; scratch only, one process, its timings flagged as measured under contention).

"""
edits.append((A, "\n## 5. Successes", "\n" + f86 + "## 5. Successes"))

Q = "AUTHOR_DECISION_QUEUE.md"
q_old = "and show the runs on a plate before building — *recommended*; (b) adopt K's widths and runs as they are | F85 |\n"
q_new = q_old + (
"| ADQ-181 | **LP's two R13 fjords are still closed off from the sea.** R13 ruled them \"open to the ocean\", but in every partition since v3 a strip of "
"land 4.6–6.7 km wide (the old R12 sill) still separates each from the open sea. The fjords are 62,402 km² and 41,218 km²; the highest land on the "
"cut lines is 80 m and 668 m. The stitch reports this (`fjords_connected: false`) and carries on. Opening them now, before the sea floor is built, "
"lets the bathymetry give each fjord a natural submerged sill at its mouth (Norwegian fjords have them). | (a) open each fjord with a natural mouth "
"cut through the strip (a narrow channel at the shortest crossing, the land graded down to it), then give the mouth a submerged sill in the "
"bathymetry stage; the stitch's LP tiles are recomputed (about 2–3 h of Sonnet-run compute) — *recommended*; (b) leave them as enclosed sea-level "
"water bodies | F86 |\n"
"| ADQ-182 | **LP-ISL-141 shrinks by 36% when its straight clipped edge is completed** (1,494 → 951 km²). The island is a thin strip along the "
"115 km cut, and the completion only works inward: any part of the island 2 cells deep or less becomes sea. The other three islands lose "
"9.8–12.4%. Making the coast bulge outward instead would mean re-hosting the island on its own local frame, which hasn't been built. | (a) "
"accept the inward completion as built (plate `S12_clip_coast/clip_coast_lp_LP-ISL-141.png` once the run lands) — *recommended* (it is "
"small and the cut edge was an artifact); (b) rebuild it with an outward bulge on a local frame, which means a new producer and a small stitch "
"rerun | F86 |\n")
edits.append((Q, q_old, q_new))
q2_old = "### S12, batch 29 (2026-10-01 evening, THE BATHYMETRY FRONT v2 — Worker B1): audit F85;"
q2_new = "### S12, batch 29 (2026-10-01 evening, THE BATHYMETRY FRONT v2 — Worker B1; + the base stitch's two findings, ADQ-181/182, audit F86): audit F85;"
edits.append((Q, q2_old, q2_new))

Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **1 Oct, late evening — R115 (batch 28 answered;"
h_new = ("     **1 Oct, late evening — THE BASE STITCH (F86): Agent N's design installed (16 files, sha256 verified); a Sonnet RUNNER executes\n"
"     `<scratchpad>/agent_N/RUNBOOK_stageI_v1.md` as TAG `20261001_b1` (log `logs/stageI_20261001_b1.log`; report\n"
"     `<scratchpad>/runner_stageI/REPORT_stageI_20261001_b1.md`); then an independent Sonnet CHECKER (§8). On a crash: the chain\n"
"     resumes by rerunning the same STAGEI_STOP_AFTER stage (master / map tiles resume by dependency digest; a finalize interrupted\n"
"     half-way is a STOP). The bathymetry pre-flight runner works beside it (scratch only). Batch 29 now ADQ-178…182.**\n" + h_old)
edits.append((Hf, h_old, h_new))

M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "the trench spec waits for batch 29, ADQ-178…180).**"
m_new = (m_old + " **F86: THE BASE STITCH RUNNING — `c1_stageI_chain_v1.sh 20261001_b1` by a Sonnet runner (the products: "
"`rf1/clip_coast_20261001_b1_cc_*`, `world_stitch_manifest_20261001_b1`, `world_stitch_20261001_b1_v2`, `world_master_20261001_b1_v1`, "
"`world_raster_2km_20261001_b1_v1`, `connectivity_ledger_20261001_b1_v2`, `stitch_rechecks_20261001_b1_v2`, `plates_stitch_20261001_b1_v2`); "
"none is a pointer until the checker and the integrator pass it. Batch 29 = ADQ-178…182.**")
edits.append((M, m_old, m_new))

G = "AGENTS.md"
g_old = "the reef bounds); the pre-flight runbook with a Sonnet runner.**"
g_new = g_old + (" **F86: THE BASE STITCH RUNNING (`20261001_b1`, Sonnet runner; then a Sonnet\n"
"     checker); ADQ-181 (LP's R13 fjords still closed by the R12 sill) and ADQ-182 (LP-ISL-141 −36%) join batch 29.**")
edits.append((G, g_old, g_new))

texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor count {n} in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
