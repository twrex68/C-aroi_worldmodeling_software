import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []

A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f59 = """**F59 — Driver v31 `--small-cell-case` (R105; Agent G2, 2026-09-28 21:10–23:50; patcher
`_s12_patchers/make_mountain_lem_v31.py` sha256 8decbcae…4e93, installed `l3_mountain_lem_v31.py` sha256
fc9ff4e8…f339, `--check` identical; notes `<scratchpad>/agent_G2/NOTES.md`; plates `S12_small_cell_v31/`). The integrator
re-ran the patcher check and read every proof and plate (23:55).**
- *The flag:* `--small-cell-case [SET]`, keys `rtex, lo, split, margin, hill, capshare, hlo, gain, kvar, ksc, acc`; the case
  is ACTIVE only when the sheet's mean cell step is under `SC_STEP_KM` = 1.0 km (not overridable; the report block
  `small_cell_case_v31` carries the step, the decision and every tile's own step): Kal Torith 0.73, Sironia 0.55, Maris
  0.44 on; Kal Ushar 1.24 … Arisca-Ulthwain 2.10 off. Off = v30 bit-exact; on over large cells = bit-exact.
- *Null proofs (np.array_equal on lem / domain / raw / start, the pass npz files and the report keys):* W1 and W2 (Kal
  Torith windows) flag off, fresh runs = v30 fresh runs; N2 (Ela Tarëm window y5017 x3731 400×400) flag ON with every
  part requested (`split=pos;lo=4;rtex=1.0;kvar=0.5;acc=3`) = flag off; the FULL Kal Torith sheet flag off, resumed from
  the rollout tiles = `mountain_lem_20260927_v1_kal_torith`; the FULL Ela Tarëm sheet flag on = flag off (tile steps
  1.23–1.93 km, none under 1 km). Side finding: ET on v30/v31 (off) differs from its v27 rollout only through v30's
  fallback on the small lone-cluster group 10019 (541 px, s 0.0154) — a v30 change (F57), recorded, not a v31 one.
- *Part 1 (D30), what was built differs from the R105-2 spec:* the literal additive split (broad part scaled to the
  envelope, texture at ≥ 0.40) put 36% of component 32 BELOW its base (min −3.2 km) and 9% in closed hollows — the
  texture's negative half deepens valleys the broad part no longer holds up. v31 keeps three split modes: `soft` (the
  valleys' extra deepening softened above the base), `add` (literal) and `pos` (only the relief ABOVE the local mean is
  kept at r_hi; channels scale uniformly and stay monotone); a component and its R91 margins share one low-pass (fitted
  apart the range–margin seam grew from 112 to 501 m p50; together 54 m). The spec's constants (12 km, 0.40) underperform:
  hypsometry 0.30 (bottom-heavy), 17% of cells near the base, 11% in hollows, the 15–40 km band 2.0× Earth. W1 (the
  largest range system, 500×500 at y3430 x1907), interior range cells, bands / alps Earth at 2–6 / 6–15 / 15–40 km
  (ET 0.58 / 0.65 / 1.13, Kethara 0.60 / 0.69 / 1.10): v30 0.27 / 0.50 / 1.23 with 12.6% within 5 m of the ceiling,
  hypsometry 0.72, coherence 0.61; **`split=pos;lo=4;rtex=1.0` (the pick) 0.52 / 0.90 / 1.42, 0% on the ceiling,
  hypsometry 0.41, coherence 0.50, hollows 2.0% (p99 depth 57 m)**; `soft;lo=2;rtex=1.0` 0.57 / 0.76 / 1.19 but
  coherence 0.43 and straight grid-aligned incisions (axis lock 2.1). Full Kal Torith sheet with the pick, resumed from
  the rollout tiles: within 5 m of the ceiling 5.1% → 0.04% (max component 0.6%; the gate GREEN), the soft ceiling's
  over-before 195,330 → 16,249 cells, hill_at_cap 4.9% → 2.1%, 36 of 40 passes proven (v30 35), the range mean
  3,025 → 2,278 m (record 1,550; v30's mean was inflated by the floored fit's mass at the cap); component 32's crop
  bands 0.32 / 0.59 / 1.32 → 0.58 / 0.99 / 1.51, smooth share 10% → 0. Report caveat: `rescale[].scale` and
  `margin_rescale` still print v30's factors; the case fits are under `small_cell_case_v31.part1`.
- *Part 3 (finer detail):* `kvar` REJECTED (0.3 / 0.5 lower the fine band to 0.49 / 0.48 and worsen coherence — the
  memory's "uplift noise crumples" again). `acc` (the channel-initiation area lowered on the case's cells; v28's lever
  (c), added by the agent beyond the spec): on the pick, `acc=6` gives 0.63 / 1.05 / 1.53 (×2.3 on 2–6 km against
  v30), hypsometry 0.38, coherence 0.46 (better), hollows 2.7%; `acc=3` 0.74 / 1.23 / 1.66, hollows 3.6%. `acc` changes
  the model (fresh tiles; a Kal Torith refit with it needs the 11 h group tile). **The integrator's pick for Sironia and
  Maris: `split=pos;lo=4;rtex=1.0;acc=6`** — the detail comes from the model resolving a denser network on the cells
  that can carry it (6 km² ≈ 12 cells of 0.5 km²; ET's 10 km² is 3 of its cells), the fine band lands at 0.63 of
  Earth (ET 0.58), no noise is laid on the surface; the author may still say otherwise before Maris.
- *Part 2 (D31), the limit:* the KT-1 diagnosis — e99 = 136 comes from the top 1% of above-mean cells, 4,234 plain and
  2,112 hill cells with ~5 m margins and ~2 km of excess, within ~3 km of the lone stamps (their cones' skirts) or in
  a high-target south-east lobe; NOT the region's own dissection. The spec's (a) margin floor alone → s 0.055, plain
  5-cell relief 8 m; (b) e99 over plain cells → e99 still 109, 9 m; (a)+(b) 9 m. Built: (a) + a "keep" fit — the model's
  local relief above a 6 km low-pass added to upl_mean, compressed by a rational soft cap toward tm + 1.4 × margin',
  the mean met by a constant. Full KT-1: plain 5-cell relief 6.5 → 47 m, 9 km relief 18 → 109 m (KE-2 68 m), smooth
  share 57% → 7%, 0% within 5 m of the ceiling, the mean met (+8…+17 m p50 residual per rise band); W2 (y3850 x2600
  400×400): 10.5 → 37 m (`gain=1.5`: 53 m). **The texture is HUMMOCKY, not dendritic** (W2 plate: egg-carton bumps at
  5–10 km; coherence ~0.5 against Norway's 0.31): the compression re-exposes the record's R19 random hill variance and
  the model's diffusion bumps, not valleys. A tanh cap pinned region hills on 8.6% (rejected); the whole model relief
  with a lift sat 270 m above the ruled mean (rejected). *The fix path for D31 proper (for ADQ-135):* the run uplift
  and the fit scaled to a real margin UPSTREAM — the headroom multiplier by the widened margin (~150 m) so the
  transient actually carves valleys at that amplitude — and the lone cones' skirts excluded from the region's e99; a
  model change (fresh tiles for the region), the same for KE-2 / UA-4 on the large-cell sheets; not built tonight.
  Hummocky beats flat for the sheets rolling now; every widened group is reported (`sc_hrep`).
- *Closed hollows:* the case raises them (KT-1 13.7 → 16.7% of cells, range cells 1.8 → 2.7%, shallower: p99 depth
  176 → 109 m) — the integrity pass's fill (≤ 150 m) and breach handle them; recorded for the F55 rows.
- *Inherited from v30 (recorded):* `--help` crashes on the "90% upland" help string; a window that is 100% domain fails
  with "outlets empty". The trigger is the sheet step (R105-2 says "per tile": the tile steps are reported, the decision
  is per sheet — Kal Torith's tiles 0.65–0.82 km, ET's 1.23–1.93: no sheet straddles 1 km).
- *Plates (`Review/overlays and ai output/S12_small_cell_v31/`):* `kal_torith_W1_range_v30_v31.png` (v30 | literal |
  soft 12 | soft 2 | pos 4 | Norway, with 4× zooms), `kal_torith_FULL_comp32_v30_v31rec.png` (the largest range system,
  full sheet), `kal_torith_W1_part3_kvar_acc_levels.png`, `kal_torith_W2_KT1_v30_v31_vertx1.png` / `_vertx5.png` (v30 |
  floor | keep | keep 1.5 | Norway), `kal_torith_FULL_KT1_v30_v31rec_vertx5.png`.
- **The rollout resumes 2026-09-29 00:0x on v31: Sironia, then Maris, with `--small-cell-case
  "split=pos;lo=4;rtex=1.0;acc=6"`; then Alturasia, Karas Guran, Kal Ushar, Polnaria with the same flag (inactive on
  their cells = v30 bit-exact; the report shows the trigger). A waiter runs the six in order, archiving and registering
  each, stopping at the first failure. Kal Torith's refit on v31 (~11.5 h) on the author's word (ADQ-134/135).**

"""
edits.append((A, "\n## 5. Successes", "\n" + f59 + "## 5. Successes"))

R = "AUTHOR_RULINGS_2026-09-28_R105.md"
r_old = "## What stays open"
r_new = ("## Delivered (integrator's record, 2026-09-28 23:55 — audit F59)\n\n"
"Driver v31 built, null-proven and installed (patcher `_s12_patchers/make_mountain_lem_v31.py`; sha256 fc9ff4e8…f339). What\n"
"differs from the reading above: the literal two-part split sank valleys below the base, so the built fit keeps the texture's\n"
"positive half (`split=pos`) with a 4 km low-pass and the full texture amplitude (`rtex=1.0`); `kvar` was rejected (it\n"
"crumples), the finer detail comes from a lower channel-initiation area on the small cells (`acc=6` km²) — the pick for\n"
"Sironia and Maris is `--small-cell-case \"split=pos;lo=4;rtex=1.0;acc=6\"` (the range bands at 2–6 / 6–15 km reach 0.63 /\n"
"1.05 of Earth against Ela Tarëm's 0.58 / 0.65; the ceiling gate green; plates `S12_small_cell_v31/`). Part 2 (the hill\n"
"regions) is built as a headroom floor plus a \"keep\" fit and lifts KT-1 from flat to 47 m of relief, but the result is\n"
"HUMMOCKY, not dendritic — the real fix (the run uplift scaled to a widened margin, the lone cones' skirts excluded from the\n"
"region fit) is a model change proposed under ADQ-135 for every sheet's low-margin hill regions (KE-2, KT-1, UA-4). The\n"
"rollout resumed 2026-09-29 00:0x with Sironia on v31.\n\n## What stays open")
edits.append((R, r_old, r_new))

Q = "AUTHOR_DECISION_QUEUE.md"
q_old = "Its three compact fjord regions met their band (D32 is the narrow strip's geometry only).*"
q_new = (q_old + " *v31 delivered (audit F59, plates `S12_small_cell_v31/`): the range case rolls on Sironia and Maris with "
"`split=pos;lo=4;rtex=1.0;acc=6`; the hill-region part lifts KT-1 from flat to 47 m of relief but HUMMOCKY (egg-carton bumps, "
"not valleys — W2 plate) — so ADQ-135's real answer is the model change: the run uplift scaled to a ~150 m margin and the lone "
"cones' skirts excluded from the region fit, then KE-2 / KT-1 / UA-4 refit after the rollout (recommended); the hummocky "
"stand-in is what Sironia and Maris get tonight where a hill region's margin is tiny.*")
edits.append((Q, q_old, q_new))

Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **THE ORDER FROM HERE:** AU finishes on v30 →"
h_new = ("     **v31 DELIVERED and CHECKED 23:55 (audit F59; sha256 fc9ff4e8…f339; the null proofs bit-exact incl. the full Kal\n"
"     Torith sheet flag-off and the full Ela Tarëm sheet flag-on). THE ROLLOUT RESUMED 2026-09-29 00:0x — a waiter runs\n"
"     sironia → maris → alturasia → karas_guran → kal_ushar → polnaria on v31 with `ROLLOUT_DRIVER=l3_mountain_lem_v31.py\n"
"     ROLLOUT_EXTRA_D=\"--small-cell-case split=pos;lo=4;rtex=1.0;acc=6\"` (active on Sironia and Maris; inactive = v30\n"
"     bit-exact on the four large-cell sheets), tag `20260927_v1`, logs `logs/rollout_<slug>_20260927_v1.log`, the archive\n"
"     top-up and the registry after each, STOPPING at the first sheet without DONE (resume that sheet by hand with the same\n"
"     command; the partial-folder rule). Kal Torith's refit on v31 waits for the author (ADQ-134/135).**\n" + h_old)
edits.append((Hf, h_old, h_new))

M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "NOTHING launched after it (R105).**"
m_new = (m_old + " **v31 delivered and checked 23:55 (audit F59): THE ROLLOUT RESUMED 2026-09-29 00:0x on v31 — Sironia → Maris "
"(the small-cell case `split=pos;lo=4;rtex=1.0;acc=6`) → Alturasia → Karas Guran → Kal Ushar → Polnaria (the flag inactive = "
"v30 bit-exact), a waiter archiving and registering each, stopping at the first failure.**")
edits.append((M, m_old, m_new))

G = "AGENTS.md"
g_old = "     registry `GENERATION_REGISTRY_20260928_v4`; nothing launched after it — Sironia waits for v31.**"
g_new = (g_old + " **v31 delivered and checked 23:55 (audit F59;\n"
"     `l3_mountain_lem_v31.py` sha256 fc9ff4e8…f339; null proofs bit-exact): the ROLLOUT RESUMED 2026-09-29 00:0x — Sironia →\n"
"     Maris with `--small-cell-case split=pos;lo=4;rtex=1.0;acc=6` (ranges dissected at Ela Tarëm's texture level, the ceiling\n"
"     gate green; the hill-region part hummocky, ADQ-135), then Alturasia, Karas Guran, Kal Ushar, Polnaria (inactive = v30\n"
"     bit-exact); a waiter archives and registers each and stops at the first failure.**")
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
