import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []

G = "AGENTS.md"
anchor_g = "     (D32): RECORDED, NOT FIXED (audit F58; ADQ-134…136); Arisca-Ulthwain running from 21:05.**"
gadd = (" **R105 (`AUTHOR_RULINGS_2026-09-28_R105.md`, 21:2x): the small-cell sheets get a\n"
"     CORRECTION before they roll — \"a case in the driver that can add details to those smaller cells without overcarving\n"
"     the bigger ones like Karas Guran\": driver v31 `--small-cell-case` (active only where the cell step < 1.0 km: Kal Torith\n"
"     0.71, Sironia 0.55, Maris 0.40; the large-cell sheets bit-exact) = the texture-preserving envelope fit (D30) + the\n"
"     hill-kind headroom (D31) + optional finer detail; window-proven on Kal Torith by Agent G (patcher\n"
"     `_s12_patchers/make_mountain_lem_v31.py`; plates `S12_small_cell_v31/`). The v30 sequence waiter was STOPPED\n"
"     (Arisca-Ulthwain finishes on v30; its bookkeeping by a watcher; nothing launches after it); then Sironia and Maris\n"
"     on v31, then Alturasia, Karas Guran, Kal Ushar, Polnaria. Kal Torith's own refit on v31 awaits the author's word\n"
"     (ADQ-134/135).**")
edits.append((G, anchor_g, anchor_g + gadd))

M = "CEAROI_CURRENT_STATE_MANIFEST.md"
anchor_m = "Arisca-Ulthwain running from 21:05.**"
madd = (" **R105 (21:2x, 28 Sep): the small-cell correction ordered — driver v31 `--small-cell-case` (Agent G building; "
"window proofs on Kal Torith; plates `S12_small_cell_v31/`); the v30 waiter STOPPED: Arisca-Ulthwain finishes on v30 "
"(a watcher does its bookkeeping, launches nothing), then Sironia and Maris roll on v31, then the large-cell sheets "
"(bit-exact with v30 by construction). Kal Torith's refit on v31: ADQ-134/135, on the author's word.**")
edits.append((M, anchor_m, anchor_m + madd))

Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
anchor_h = "     **HOW TO RESUME after a reboot or crash:** (1) if Kethara's chain died mid-Stage D"
hadd = """     **R105 (21:2x, 28 Sep) — THE SMALL-CELL CORRECTION (`AUTHOR_RULINGS_2026-09-28_R105.md`): "correct the issues found
     with kal toriths lesser variety on the smaller cells for maris and sironia … add a case in the driver that can add
     details to those smaller cells without overcarving the bigger ones like Karas Guran".** The v30 sequence waiter
     (task b5pc3smdk) was STOPPED at 21:2x by killing its loop shell only; Arisca-Ulthwain's chain (bash 9780, Stage D
     from 21:09 on v30, 57 tiles) runs on untouched; a watcher (task balfmdb0x) waits for its DONE line, runs its archive
     top-up and the registry refresh, and launches NOTHING. Driver **v31** `--small-cell-case` is being built by Agent G
     (patcher `_s12_patchers/make_mountain_lem_v31.py`; off = v30 bit-exact; on = active only where the sheet's cell
     step < 1.0 km — Kal Torith 0.71, Sironia 0.55, Maris 0.40; Kal Ushar 1.22, Alturasia 1.49, ET / Kethara / Karas
     Guran 1.76–1.78, LP 2.04, Arisca-Ulthwain 2.08 stay bit-exact): part 1 the texture-preserving envelope fit (a
     range component whose plain fit ratio is < 0.40 is fitted as a 12 km low-pass scaled to the envelope with no floor
     plus its texture at ≥ 0.40, the composite p99 solved onto the envelope; D30), part 2 the hill-kind headroom (KT-1's
     33 m ruled peak margin floored at 150 m, or e99 over plain cells — decided on the window; D31), part 3 optional
     erodibility variation on the case's tiles (0 / 0.3 / 0.5, decided on the plates). Window proofs on Kal Torith's
     tracked field (the largest range system; the KT-1 window; an ET large-cell null), plates
     `Review/overlays and ai output/S12_small_cell_v31/`, notes `<scratchpad>/agent_G/NOTES.md`.
     **THE ORDER FROM HERE:** AU finishes on v30 → (v31 installed, its window proofs checked by the integrator, audit F59)
     → Sironia and Maris on v31 with the case (`ROLLOUT_DRIVER=l3_mountain_lem_v31.py ROLLOUT_EXTRA_D="--small-cell-case"`
     — they have no fjord regions, so no fjord-detail pair) → Alturasia, Karas Guran, Kal Ushar, Polnaria on v31 with the
     flag (inactive on their cells = v30 bit-exact; the report's `small_cell_case_v31` shows the step and the decision)
     → the stitch. Kal Torith's refit on v31 (~11.5 h) only on the author's word (ADQ-134/135). Each sheet by hand:
     `ROLLOUT_DRIVER=l3_mountain_lem_v31.py ROLLOUT_EXTRA_D="--small-cell-case" bash c1_s12_rollout_v2.sh <slug> 20260927_v1
     <scratchpad>/_work_rollout_<slug> > ../logs/rollout_<slug>_20260927_v1.log 2>&1`, then the two bookkeeping commands
     (the archive top-up, the registry) — one tracked run at a time; never while another chain runs.
"""
edits.append((Hf, anchor_h, hadd + anchor_h))

Q = "AUTHOR_DECISION_QUEUE.md"
anchor_q = "### S12, batch 21 (2026-09-28 evening, after Kal Torith rolled):"
qadd = ("**R105 (21:2x, the author): \"correct the issues found with kal toriths lesser variety on the smaller cells for maris and "
"sironia … add a case in the driver that can add details to those smaller cells without overcarving the bigger ones like Karas "
"Guran\" — ADQ-134's D30 part and ADQ-135 are being CORRECTED at source for the sheets still to roll (driver v31 "
"`--small-cell-case`, window-proven on Kal Torith; `AUTHOR_RULINGS_2026-09-28_R105.md`). Still open here: whether Kal Torith "
"itself is refit on v31 (~11.5 h; recommended), the five unproven passes (ADQ-134 part 2), and the fjord strip (ADQ-136).**\n\n")
edits.append((Q, anchor_q, qadd + anchor_q))

texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}"
for f, old, new in edits:
    texts[f] = texts[f].replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
