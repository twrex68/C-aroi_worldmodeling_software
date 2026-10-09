import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f66 = """**F66 — The Polnaria set: every S12 producer reads the sheet geometry through one adapter, the polar sheet included
(Agent J, 2026-09-29 21:0x–23:2x; notes `<scratchpad>/agent_J/NOTES.md` §1 audit, §3 numbers, §4 hashes, §5 chain lines;
plates `S12_polnaria_v1/`, 12 + two folders). The integrator re-ran every patcher's `--check` (all identical, 23:30), read
the hashes and the plates, and wrote chain v4 from them.**
- *The audit:* every producer took its geometry from `NativeTransform.from_json(refit_drymatched/<slug>/candidate_transform
  .json)` in five patterns (the per-cell frame via `geom_from_affine`, per-row steps at one column, the step at a point, the
  scalar `mean_step_km`, the integrity stage's numba step kernel); Stage C v20 already carried Polnaria branches through
  `cearoi_sheet_geom_v2` and failed at its row steps (l. 511–516). No new version for `c1_review_sites_v1` (no geometry),
  `c1_fjord_regions_v3` and `plates_fjord_review_v1` (fjord sheets only).
- *The adapter* `cearoi_s12_sheet_geom_v1.py` (sha256 428d84a0…; the name `cearoi_sheet_geom_v1` was taken by an older L8
  module): `sheet_geom(slug, H, W)` with `mean_step_km`, `step_at`, `geom_grid`, `geom_rows`, `geom_point`,
  `kernel_params`, `latlon`, `area_km2` — on the ten sheets the producers' own arithmetic (a unit test shows all nine
  patterns bitwise equal on all ten), on Polnaria the azeq frame (bitwise equal to `l3_detail_sheets_v1.geom_from_azeq`
  over the full 8192² grid). Polnaria's cell is 1.2313 km, aspect 0.989–1.014 on land: never resampled, not a
  small-cell sheet.
- *The versions (each by a patcher in `_s12_patchers/`, sharing `agentj_patchlib_v1.py`; every `--check` identical):*
  `l3_uplift_field_v21` (a1aa7e1d), `l3_mountain_lem_v34` (0125efe7, on v33 66b8fee6 — rebuilt after v33's re-issue; the
  v33-old and v32-based builds kept in agent_J/proto), `l3_seam_grade_v4` (f789e21c), `l3_glacial_v3` (6122e638),
  `l3_plains_stage_v7` (3d13a6de), `l3_drainage_integrity_v4` (b7e10de1; the numba kernel gains an azeq branch),
  `c1_terrain_routing_qa_v3` (6d4d70db), `plates_sheet_build_v4` (6811da72), `plates_review_v2` (2dcd3709),
  `hill_cap_check_v4` (9d556c82; also measures a window run on its own window).
- *Bit-exact proofs:* Stage C v21 = v20 on the full Alturasia and Kal Torith sheets (23 arrays, the plate byte-identical);
  driver v34 = v33 on four windows (Ela Tarëm [3850 3550 500 500] with passes, lones, a bound region; Kal Torith
  [3430 1907 500 500] with the hill headroom, the case and the G5 fjord detail; a Kal Torith fjord window; a Kal Torith
  hill window) — arrays and plates byte-for-byte (the one 39-px plate difference was the tag text); seam v4, glacial v3,
  plains v7, integrity v4, QA v3, plates v4, review v2, hill cap v4 each replayed the tracked Alturasia run of its
  predecessor and came out equal (only timings and identity fields differ).
- *Polnaria (scratch, untracked):* Stage C v21 on the full sheet in 9 min (3 ranges, region PO-1 888,424 cells, 2
  island-contract bodies, the contract areas equal to the inventory's); a Stage D window [3700 3200 1560 950] around the
  largest range in 20 min (10 tiles, native): ALL NINE GATES GREEN, a second run byte-identical; seam, glacial and plains
  gates green on it, integrity 0.30% unresolved. The full-sheet Stage D (4 workers, 1 h 17) 8 of 9 green — pass
  complex 3 has a lower route around it (the lowest nearby crossing 17 m under the control); seam and glacial gates
  green; plains v7's `record_protection_bitexact` and `land_above_sea` red exactly as on the tracked Alturasia v6 run;
  integrity 0.094% unresolved; QA, plates, review and hill cap ran. **Findings recorded, not fixed:** (1) **D34** —
  Polnaria's partition carries the author's range CIRCLES as class 11 (margin): the thin rings become linear ridges and
  the filled circle interiors smooth raised shelves under Stage C's R91 margin rule (5.8% of margin cells within 5 m of
  the ceiling against 0.4% on Alturasia; plates `polnaria_window_w1_FINDING_circle_ring_cls11.png`,
  `polnaria_full_FINDING_margin_shelves_y4950_x4700.png`; the v14 heights show the rings too) — the range + margin class
  the seam grade measures but does not grade (ADQ-137); (2) the integrity pass cuts straight one-cell breach notches
  across Polnaria's flat plains (the azeq kernel agrees with the frame to 4.5e-8 — not the adapter); (3) the glacial
  lowering reaches a p99 of ~2,000 m on the old-glaciated family (≤ 962 m elsewhere); (4) pre-existing in v33/v34: a
  window wholly inside a resampled tile's domain fails with "outlets empty".
- *Limits:* Polnaria's mean step uses the radial length (1.2313 km; the land median 1.230, ≤ 1.2% off); the plates'
  "physical proportions" panels correct by the crop centre's cell lengths only (the azeq plane's small local shear not
  drawn); the resample branches stay affine-only (an azeq tile needing one is refused); the driver's non-Polnaria proofs
  are windows; the downstream proofs are on Alturasia (+ Stage C on Kal Torith). The permission system denied the
  agent's own attempt to stop its full-sheet run when the host was down to 1–2 GB free (it finished normally) — three
  Stage D runs at once is the ceiling of this host's memory.
- **Chain v4** (`c1_s12_rollout_v4.sh` = v3m + the ten names; `ROLLOUT_ISO` kept; written from v3m by
  `<scratchpad>/make_chain_v4.py` with asserted anchors): **Polnaria launched 23:3x on it** (`20260929_v1`, iso fine, no
  case; work `_work_rollout_polnaria2`). The refits and Maris stay on their v3 / v3m producers (bit-exact with v4's on
  those sheets) so their records read as launched.

"""
edits.append((A, "\n## 5. Successes", "\n" + f66 + "## 5. Successes"))
d34 = """- **D34 — Polnaria's partition carries the author's range circles as class 11 (margin): thin ring ridges and smooth
  raised shelves under the R91 margin rule (found 2026-09-29 by Agent J on the first S12 Polnaria run; audit F66).** 5.8% of
  Polnaria's margin cells sit within 5 m of the ceiling (Alturasia 0.4%); the v14 heights show the rings as rims too. The
  range + margin class is measured, not graded, by the seam producer (ADQ-137). *Fix path:* a Polnaria partition
  correction (the circle outlines and interiors reclassified by the R7 60/40 rule as on the other sheets, or the rings
  clipped like the graticule furniture of R33-2) and a Stage C + D rerun of the sheet; or the margin class admitted to
  the seam grade. **Open; recorded; with ADQ-137.**

"""
edits.append((A, "\n## 7. Data and intermediates", "\n" + d34 + "## 7. Data and intermediates"))
Q = "AUTHOR_DECISION_QUEUE.md"
q_old = "| ADQ-137 | **Do RANGE FRONTS count under the seam rule?**"
q_new = ("| ADQ-137 | *(Polnaria, 29 Sep 23:3x — audit F66 / D34: the polar sheet's partition carries your range circles as margin class, so "
"the R91 margin rule raises thin ring ridges and smooth shelves around its ranges — the range + margin class this question is "
"about; plates `S12_polnaria_v1/polnaria_full_FINDING_margin_shelves_y4950_x4700.png`. A partition correction for Polnaria is "
"the other route.)* **Do RANGE FRONTS count under the seam rule?**")
edits.append((Q, q_old, q_new))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **THE ORDER FROM HERE (R106-3):** Maris finishes on v31"
h_new = ("     **23:3x, 29 Sep — THE POLNARIA SET (audit F66): `cearoi_s12_sheet_geom_v1` + Stage C v21, driver v34, seam v4, glacial v3,\n"
"     plains v7, integrity v4, QA v3, plates v4, review v2, hill cap v4 (every patcher `--check` identical; each bit-exact with its\n"
"     predecessor on Alturasia / Kal Torith); **chain v4 = `c1_s12_rollout_v4.sh`** (v3m + the names). **Polnaria launched 23:3x on\n"
"     chain v4** (`20260929_v1`; log `logs/rollout_polnaria_20260929_v1.log`; work `_work_rollout_polnaria2`; ~1 h Stage D at 14\n"
"     workers, then the rest; its own waiter archives and registers it). D34: Polnaria's range circles survive as margin class\n"
"     (ring ridges, smooth shelves) — with ADQ-137. From here every NEW run uses chain v4; the running refits (LP on v32, then\n"
"     Sironia / Kethara / Kal Torith on v33) and Maris (v33) keep their v3 / v3m producers, bit-exact with v4's on those sheets.\n"
"     **After all eleven: the stitch (Stage H / I) and the world-map render; Polnaria's 20% polar reduction (R6 / R8) is applied\n"
"     there, not in the sheet chain.**\n" + h_old)
edits.append((Hf, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "LP running, then Sironia, Kethara, Kal Torith on v33.**"
m_new = (m_old + " **23:3x: THE POLNARIA SET delivered and checked (F66; chain v4 = `c1_s12_rollout_v4.sh`); Polnaria launched on it "
"(`20260929_v1`). D34: Polnaria's range circles as margin class (with ADQ-137).**")
edits.append((M, m_old, m_new))
G = "AGENTS.md"
g_old = "LP, Sironia, Kethara, Kal Torith follow (the last three on v33).**"
g_new = (g_old + " **23:3x: the POLNARIA SET (F66: the geometry adapter `cearoi_s12_sheet_geom_v1` + ten producer versions, all\n"
"     bit-exact elsewhere; chain v4 `c1_s12_rollout_v4.sh`) — Polnaria rolling on it; D34 (its range circles as margin class) with\n"
"     ADQ-137. New runs use chain v4 from here.**")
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
